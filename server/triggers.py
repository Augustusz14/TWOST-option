"""Chạy 22 luật trong docs/trigger-volatility.json mỗi 5 phút của phiên và ghi lại lần bắn.

Luật thiếu dữ liệu hoặc hỏng chốt chất lượng thì im lặng ở nhịp đó, không đoán. Mô tả từng biến nằm ở
docs/trigger-volatility.md. Trạng thái lưu trong data/triggers/ nên khởi động lại không mất.
"""
import ast
import datetime as dt
import json
import math
import re
import threading
import time
import traceback
from pathlib import Path

import numpy as np

from . import record, trtrade
from . import volatility as vol
from .base import EARLY, ET, SourceError, et

ROOT = Path(__file__).resolve().parent.parent
RULES = json.loads((ROOT / "docs" / "trigger-volatility.json").read_text(encoding="utf-8"))
# IV của trtrade1 đã tính sẵn, không kèm bid/ask, nên bỏ riêng chốt độ rộng báo giá; các chốt khác giữ nguyên.
for _r in RULES:
    for _q in _r["data_quality"]:
        _q["expr"] = re.sub(r" and iv(?:7|30)_width_pts <= [\w.]+", "", _q["expr"])
STORE = ROOT / "data" / "triggers"
NO_FLOW = "Không chạy được: trtrade1 không có khối lượng từng hợp đồng"  # các luật FLOW_ (premium, P/C)
SIDE_VI = {"up": "trên", "down": "dưới"}
_lock = threading.Lock()

# ---------- Biểu thức trong JSON ----------
_OK = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.USub, ast.Not, ast.BinOp, ast.Add, ast.Sub,
       ast.Mult, ast.Div, ast.Compare, ast.GtE, ast.LtE, ast.Gt, ast.Lt, ast.Eq, ast.NotEq, ast.Name, ast.Load,
       ast.Constant, ast.Call)
_FN = {"max": max, "min": min, "abs": abs}
_code = {}


def check(expr, names):
    """Tính biểu thức chỉ gồm so sánh, số học và max/min/abs. Thiếu dữ liệu thì trả None."""
    if expr not in _code:
        tree = ast.parse(expr, mode="eval")
        for n in ast.walk(tree):
            if not isinstance(n, _OK) or isinstance(n, ast.Call) and getattr(n.func, "id", "") not in _FN:
                raise ValueError(f"Biểu thức không được phép: {expr}")
        used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} - set(_FN)
        _code[expr] = compile(tree, "<luật>", "eval"), used
    code, used = _code[expr]
    for u in used:
        v = names.get(u)
        if v is None or isinstance(v, float) and not math.isfinite(v):
            return None
    return bool(eval(code, {"__builtins__": {}, **_FN}, names))


# ---------- Bộ máy trạng thái ----------
def fresh(rule):
    return {"armed": rule["init"] == "armed", "streak": 0, "rearm_streak": 0, "last_fire": None, "fired_today": 0}


def new_session(rule, st):
    st.update(streak=0, rearm_streak=0, last_fire=None, fired_today=0)
    if rule["reset_on_session"]:
        st["armed"] = rule["init"] == "armed"


def step(rule, st, names, now):
    """Một nhịp của một luật. Trả (có bắn không, lý do im lặng hoặc None). `now` tính bằng giây."""
    names = {**names, **rule["params"], **rule.get("params_by_ticker", {}).get(names.get("ticker"), {})}
    bad = None
    for q in rule["data_quality"]:
        ok = check(q["expr"], names)
        if ok is not True:
            bad = q["why_vi"] if ok is False else "Chưa đủ dữ liệu trong phiên"
            break
    hit = None if bad else check(rule["condition"], names)
    if hit is None:
        st["streak"] = st["rearm_streak"] = 0
        return False, bad or "Chưa đủ dữ liệu"
    if st["armed"]:
        st["streak"] = st["streak"] + 1 if hit else 0
        if st["streak"] < rule["confirm"]:
            return False, None
        st.update(armed=False, streak=0, rearm_streak=0)
        cooling = st["last_fire"] is not None and now - st["last_fire"] < rule["cooldown_min"] * 60
        if rule["once_per_session"] and st["fired_today"] or cooling:
            return False, "Vừa báo, đang trong thời gian nghỉ"
        st["fired_today"] += 1
        st["last_fire"] = now
        return True, None
    if rule["rearm"] != "new_session":
        st["rearm_streak"] = st["rearm_streak"] + 1 if check(rule["rearm"], names) else 0
        if st["rearm_streak"] >= rule["confirm_rearm"]:
            st.update(armed=True, streak=0, rearm_streak=0)
    return False, None


# ---------- Biến đầu vào ----------
def _legs(exps, target, near, far):
    lo = [e for e in exps if near[0] <= e["dte"] <= near[1] and e["t"] <= target]
    hi = [e for e in exps if far[0] <= e["dte"] <= far[1] and e["t"] >= target]
    return (lo[-1], hi[0]) if lo and hi else None


def _between(a, b, key, target):
    va, vb = a.get(key), b.get(key)
    if va is None or vb is None:
        return None
    return va + (vb - va) * (target - a["t"]) / (b["t"] - a["t"]) if b["t"] > a["t"] else va


def chain_inputs(ticker, now, book):
    v = trtrade.surface(ticker)
    at = et(v["time"])
    exps = [x for x in (vol._expiry(e, ks, iv, v["spot"], at, v["atm"].get(e)) for e, (ks, iv) in v["points"].items())
            if x and x["dte"] >= 1]
    ts, ivs = [e["t"] for e in exps], [e["atm_iv"] for e in exps]
    iv7, iv30 = (100 * vol.constant_maturity(ts, ivs, d / 365) for d in (7, 30))
    l7, l30 = _legs(exps, 7 / 365, (1, 7), (7, 21)), _legs(exps, 30 / 365, (14, 30), (30, 60))
    today = [s for s in book["samples"] if s["date"] == at.date().isoformat()]
    q = at.timestamp()
    out = {"quote_time": q, "option_age_min": (now - q) / 60, "iv7": iv7, "iv30": iv30,
           "ts_ratio": iv7 / iv30 if iv30 else None, "iv7_legs_ok": bool(l7), "iv30_legs_ok": bool(l30),
           "chain_stale": len(today) >= 2 and all(s["q"] >= q for s in today[-2:])}
    if at.date() == trtrade.session_day(ticker):
        pts = trtrade.spots(ticker, at.date())
        near = min(pts, key=lambda p: abs(p[0] - q))
        out["fwd_spot_gap_pct"] = 100 * (v["spot"] / near[1] - 1)
    ago = [s for s in today if abs(q - s["q"] - 1800) <= 300 and s.get("iv7")]
    legs_iv = {x["exp"]: x["atm_iv"] for x in l7 or ()}
    if ago:
        a = min(ago, key=lambda s: abs(q - s["q"] - 1800))
        out.update(iv7_ago=a["iv7"], d_iv7=iv7 - a["iv7"])
        moves = [np.sign(v - a["legs"][k]) for k, v in legs_iv.items() if k in a["legs"]]
        out["legs_same_direction"] = len(moves) == 2 and moves[0] == moves[1] != 0
        seq = [s["q"] for s in today if s["q"] >= a["q"]] + [q]
        out["window_gap_max_min"] = max(np.diff(seq)) / 60 if len(seq) > 1 else None
    if l30:
        out.update(rr30=_between(*l30, "rr25", 30 / 365), bf30=_between(*l30, "bf25", 30 / 365),
                   rr_legs_fit_ok=all(x["fit_ok"] and x["rr25"] is not None for x in l30),
                   fit_error_max_pts=max(x["fit_error"] or 99 for x in l30))
    sample = {"date": at.date().isoformat(), "q": q, "iv7": vol._r(iv7, 3), "iv30": vol._r(iv30, 3),
              "legs": legs_iv, "rr30": vol._r(out.get("rr30"), 3), "bf30": vol._r(out.get("bf30"), 3)}
    if not today or q > today[-1]["q"]:
        book["samples"] = today + [sample]
        if at.time() >= dt.time(15, 30):
            book["eod"][sample["date"]] = {k: sample[k] for k in ("iv7", "iv30", "rr30", "bf30")}
    return out


def skew_stats(book, today, x, key, floor):
    h = [v[key] for d, v in sorted(book["eod"].items()) if d < today and v.get(key) is not None][-20:]
    if x is None or not h:
        return {"n_hist": len(h)}
    med = float(np.median(h))
    mad = 1.4826 * float(np.median(np.abs(np.array(h) - med)))
    return {key: x, key + "_med": med, key + "_z": (x - med) / max(mad, floor), "n_hist": len(h)}


def arv_inputs(ticker, q):
    """Biến động thực tế 24 nến 5 phút, đã khử dạng chữ U trong ngày."""
    days = {}
    for d in trtrade.sessions(ticker)[-22:]:
        for b in trtrade.bars(trtrade.spots(ticker, d), 5):
            t = et(b[0])
            i = (t.hour * 60 + t.minute - 570) // 5
            if 0 <= i < 78 and b[0] + 300 <= q:
                days.setdefault(d, {})[i] = (b[1], b[4])
    if not days:
        return {}
    keys = sorted(days)

    def sq(d):
        out = np.full(78, np.nan)
        for i, (o, c) in days[d].items():
            prev = o if i == 0 else days[d].get(i - 1, (None, None))[1]
            if prev:
                out[i] = math.log(c / prev) ** 2
        return out
    past = [d for d in keys[-21:-1] if len(days[d]) >= 70]
    if len(past) < 10:
        return {"diurnal_sessions": len(past)}
    m2 = np.nanmean([sq(d) for d in past], axis=0)
    sm = np.array([np.nanmean(m2[max(0, i - 1):i + 2]) for i in range(78)])
    f = sm / np.nanmean(sm)
    x = sq(keys[-1]) / f
    last = max(days[keys[-1]])
    w = x[max(0, last - 23):last + 1]
    ok = w[np.isfinite(w)]
    return {"diurnal_sessions": len(past), "arv_bars": len(ok),
            "arv": 100 * math.sqrt(252 * 78 * ok.mean()) if len(ok) else None}


def move_inputs(ticker, book, today, now):
    if trtrade.session_day(ticker).isoformat() != today:
        return None, {}
    bars = [b for b in trtrade.bars(trtrade.spots(ticker, dt.date.fromisoformat(today)), 5) if b[0] + 300 <= now]
    if not bars:
        return None, {}
    fz = book.get("frozen")
    if not fz or fz["date"] != today or fz.get("by") != "expected_range":  # bản chốt kiểu cũ (theo IV30) thì chốt lại
        trtrade.fill_daily(ticker)
        day = dt.date.fromisoformat(today)
        fixed = vol.fixed_iv(ticker, day)
        if not fixed:
            raise SourceError("chưa có IV cuối phiên trước của kỳ gần nhất")
        band = vol.expected_move(ticker, fixed[0], day, True)  # đúng dải expected_range vẽ trên chart
        fz = book["frozen"] = {"date": today, "by": "expected_range", "ref": band["ref"], "move": band["move"]}
    b = bars[-1]
    ref, mv = fz["ref"], fz["move"]
    base = {"ref": ref, "move": mv, "em_frozen": True, "px": b[4], "bar_age_min": (now - b[0] - 300) / 60}
    return b[0] + 300, {"up": {**base, "em_close": (b[4] - ref) / mv, "em_touch": (b[2] - ref) / mv},
                        "down": {**base, "em_close": (ref - b[4]) / mv, "em_touch": (ref - b[3]) / mv}}


def daily_inputs(ticker, day):
    """IV Rank và VRP tính tới hết ngày `day`, theo IV30 của trtrade1. Các luật ngày đòi 60 phiên nên im lặng tới khi đủ."""
    h = vol.history(ticker, 60, 20)
    rows = [r for r in h["rows"] if r[0] <= day]
    if not rows or rows[-1][0] != day:
        return {}
    iv = np.array([np.nan if r[7] is None else r[7] * 100 for r in rows])
    vrp = np.array([np.nan if None in (r[7], r[4]) else (r[7] - r[4]) * 100 for r in rows])
    w = iv[-60:]
    return {"iv_index": iv[-1], "ivr": vol.rank(iv, 60), "ivr_range_pts": float(np.nanmax(w) - np.nanmin(w)),
            "n_hist": int(min(np.isfinite(iv).sum(), 60)), "rv20": (rows[-1][4] or math.nan) * 100,
            "rv_returns": 20 if rows[-1][4] is not None else 0, "vrp": vrp[-1], "vrp_rank60": vol.rank(vrp, 60),
            "index_time": time.time()}


# ---------- Mỗi nhịp ----------
def _load(ticker):
    f = STORE / f"{ticker}.json"
    b = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return {"session": None, "daily_done": None, "state": {}, "samples": [], "eod": {}, "flow": {}, "events": [],
            "status": {}, **b}


def _save(ticker, book):
    STORE.mkdir(parents=True, exist_ok=True)
    book["events"] = book["events"][-400:]
    for k in ("flow", "eod"):
        book[k] = dict(sorted(book[k].items())[-40:])
    tmp = STORE / f"{ticker}.tmp"
    tmp.write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    tmp.replace(STORE / f"{ticker}.json")


def _try(name, errors, fn, *args):
    try:
        return fn(*args)
    except SourceError as e:
        errors.append(f"{name}: {e}")
    except Exception:
        traceback.print_exc()
        errors.append(f"{name}: lỗi tính toán")
    return None


def tick(ticker, now=None):
    now = now or time.time()
    today = et(now).date().isoformat()
    with _lock:
        book, errors = _load(ticker), []
        if book["session"] != today:
            for r in RULES:
                for side in r["sides"] or [""]:
                    k = f"{r['id']}:{side}"
                    new_session(r, book["state"].setdefault(k, fresh(r)))
            book.update(session=today, status={})
        bar_t, em = _try("giá", errors, move_inputs, ticker, book, today, now) or (None, {})
        ch = _try("option", errors, chain_inputs, ticker, now, book) or {}
        q = ch.get("quote_time")
        fresh_day = q and et(q).date().isoformat() == today
        arv = (_try("ARV", errors, arv_inputs, ticker, q) or {}) if fresh_day else {}
        if ch.get("iv7") and arv.get("arv"):
            arv["iv_arv"] = ch["iv7"] - arv["arv"]
        clocks = {"bar_time": bar_t, "quote_time": q if fresh_day else None}
        close = "at_early_close" if today in EARLY else "at"
        daily = None
        if clocks["quote_time"] and book["daily_done"] != today:
            at = next(r["schedule"][close] for r in RULES if r["schedule"]["mode"] == "daily")
            if et(q).strftime("%H:%M") >= at:
                daily = _try("ngày", errors, daily_inputs, ticker, today)
                if daily:
                    t = daily.pop("index_time")
                    daily["index_age_min"] = (now - t) / 60 if t else None
                    book["daily_done"] = today
        fired = []
        for r in RULES:
            sch = r["schedule"]
            clock = clocks[sch["clock"]]
            if sch["mode"] == "daily":
                ready = daily is not None
            else:
                hhmm = et(clock).strftime("%H:%M") if clock else ""
                ready = bool(clock) and sch["from"] <= hhmm <= sch["to_early_close" if today in EARLY else "to"]
            for side in r["sides"] or [""]:
                k = f"{r['id']}:{side}"
                if r["id"].startswith("FLOW_"):
                    book["status"][k] = NO_FLOW
                    continue
                if not ready:
                    if sch["mode"] != "daily" or book["daily_done"] != today:
                        book["status"][k] = "Chạy cuối phiên" if sch["mode"] == "daily" else f"Chạy {sch['from']}–{sch['to']}"
                    continue
                names = {"ticker": ticker, "side_vi": SIDE_VI.get(side, side), **ch, **arv, **em.get(side, {}),
                         **(daily or {} if sch["mode"] == "daily" else {})}
                if r["module"] != "expected_move" and r["id"].startswith(("RR25", "BF25")):
                    key = "rr30" if r["id"].startswith("RR25") else "bf30"
                    names.update(skew_stats(book, today, ch.get(key), key, r["params"]["mad_floor_pts"]))
                hit, why = step(r, book["state"][k], names, now)
                book["status"][k] = why or ("Đang theo dõi" if book["state"][k]["armed"] else "Chờ về vùng bình thường")
                if hit:
                    p = {**names, **r["params"], **r.get("params_by_ticker", {}).get(ticker, {})}
                    fired.append((r, side, r["message_vi"].format(**p)))
        gone = {(i, s) for r, s, _ in fired for i in r["suppresses"]}
        for r, side, msg in fired:
            if (r["id"], side) not in gone:
                book["events"].append({"time": et(now).isoformat(timespec="seconds"), "id": r["id"], "side": side,
                                       "severity": r["severity"], "message": msg, "estimate": r["estimate"]})
        book["last_tick"] = et(now).isoformat(timespec="seconds")
        book["errors"] = errors
        _save(ticker, book)
        return book


def view(ticker):
    book = _load(ticker)
    today = dt.datetime.now(ET).date().isoformat()
    # Lần bắn FLOW_ ngày 21/12 tính bằng khối lượng Yahoo, nguồn đã bỏ: vẫn nằm trong file nhưng không hiện ra nữa.
    book["events"] = [e for e in book["events"] if not e["id"].startswith("FLOW_")]
    return {"ticker": ticker, "last_tick": book.get("last_tick"), "errors": book.get("errors", []),
            "events": [e for e in reversed(book["events"]) if e["time"][:10] == today][:50],
            "older": [e for e in reversed(book["events"]) if e["time"][:10] < today][:20],
            "skew_days": len(book["eod"]),
            "rules": [{"id": r["id"], "side": s, "name": r["name_vi"], "severity": r["severity"],
                       "status": NO_FLOW if r["id"].startswith("FLOW_") else book["status"].get(f"{r['id']}:{s}", "Chưa chạy"),
                       "verified": r["verification"] != "unverified"} for r in RULES for s in r["sides"] or [""]]}


def loop(stop):
    """Mỗi 5 phút, khoảng 20 giây sau khi nến đóng, trong giờ giao dịch (thêm 30 phút để lưu phiên)."""
    while not stop.is_set():
        n = dt.datetime.now(ET)
        if n.weekday() < 5 and dt.time(9) <= n.time() <= dt.time(16, 30):
            for t in vol.TICKERS:
                try:
                    if n.time() < dt.time(9, 6):
                        trtrade.mark_open(t)
                    if n.time() < dt.time(9, 35):
                        continue
                    tick(t)
                    if n.time() >= dt.time(16, 15):  # số Heat Tracker cả phiên, để đối chiếu với Replay Quantdecay
                        record.save(t)
                    if n.time() >= dt.time(16, 20):  # API chỉ giữ khoảng 10 phiên, nên lưu lại phiên vừa xong
                        trtrade.fill_daily(t)
                except Exception:
                    traceback.print_exc()
        stop.wait(300 - (time.time() - 20) % 300)
