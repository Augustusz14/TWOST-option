"""Nguồn dữ liệu DUY NHẤT của dự án: API option của trtrade1. Key đọc từ .env (TRTRADE_API_KEY), không ghi ra đâu khác.

Có: greek theo strike từng phút (0DTE khoảng 60 strike; kỳ khác tới ±20% giá), mặt IV mọi kỳ hạn, giá từng phút trong phiên,
IV30, IV rank 252 phiên, khoảng 10 phiên gần nhất. Không có: khối lượng và báo giá từng hợp đồng, OI (chỉ suy ra được),
giá ngoài giờ, lịch sử dài. Phần không có thì trả None hoặc báo lỗi rõ, không lấy nguồn khác bù vào.
"""
import datetime as dt
import gzip
import json
import re
import threading
import time
from pathlib import Path

import numpy as np
import requests

from .base import EARLY, ET, SourceError, et

ENV = Path(__file__).resolve().parent.parent / ".env"
BASE = "https://trtrade1.xyz/api/opt/v1/"
GREEKS = ("gex", "dex", "vex", "chex")
STORE = Path(__file__).resolve().parent.parent / "data" / "trtrade"
BAND = 0.2          # dải strike quanh giá xin cho các kỳ sau 0DTE
OPEN, LAST = dt.time(9, 30), dt.time(15, 59)
_cache, _lock, _locks = {}, threading.Lock(), {}
_daily_lock = threading.Lock()
_slots = threading.Semaphore(4)  # tối đa 4 lượt gọi cùng lúc
PAST_GAP = 1.25  # giây giữa hai lượt hỏi số có ngày. API cho 120 lượt mỗi phút, chừa chỗ cho công cụ khác dùng chung key
_turn, _next = threading.Lock(), [0.0]
_newest = {}  # mã -> (phiên đang mở, bản cả phiên tải được gần nhất)


def _key():
    try:
        m = re.search(r"^\s*TRTRADE_API_KEY\s*=\s*[\"']?([^\s\"'#]+)", ENV.read_text(encoding="utf-8-sig"), re.M)
    except OSError:
        m = None
    return m and m.group(1)


def _get(path, ttl, **q):
    """Gọi API có cache. Lỗi cũng được nhớ (tối đa 60 giây) để không gọi dồn dập. Hai yêu cầu trùng nhau chỉ gọi một lần."""
    k = (path, *sorted(q.items()))
    with _lock:
        lock = _locks.setdefault(k, threading.Lock())
    with lock:
        hit = _cache.get(k)
        if hit and time.time() < hit[0]:
            if isinstance(hit[1], Exception):
                raise hit[1]
            return hit[1]
        try:
            out = _kept(path, q)
        except SourceError as e:
            out, ttl = e, min(ttl, 15 if "429" in str(e) else 60)
        with _lock:
            _cache[k] = (time.time() + ttl, out)
            for old in [x for x, v in _cache.items() if time.time() > v[0] + 60]:
                del _cache[old]
                _locks.pop(old, None)
    if isinstance(out, Exception):
        raise out
    return out


def _kept(path, q):
    """Số của phiên đã qua không đổi nữa nên lưu xuống đĩa, mỗi thứ chỉ hỏi API một lần."""
    day = q.get("date")
    old = path in ("gex", "surface", "levels") and day and over(dt.date.fromisoformat(day))
    name = "_".join([path, q.get("minute", "").replace(":", ""), q.get("expiry", "0dte"), str(q.get("band", ""))])
    f = STORE / "past" / q.get("ticker", "") / (day or "") / f"{name}.json.gz"
    if old and f.exists():
        return json.loads(gzip.decompress(f.read_bytes()))
    if day:
        with _turn:
            at = max(time.time(), _next[0])
            _next[0] = at + PAST_GAP
        time.sleep(max(0, at - time.time()))
    with _slots:
        out = _fetch(path, q)
    if old:
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{threading.get_ident()}.tmp")
        tmp.write_bytes(gzip.compress(json.dumps(out).encode()))
        tmp.replace(f)
    return out


def _fetch(path, q):
    key = _key()
    if not key:
        raise SourceError("Chưa có TRTRADE_API_KEY trong .env")
    try:
        r = requests.get(BASE + path, params=q, headers={"X-API-Key": key}, timeout=(5, 25), allow_redirects=False)
        body = r.json()
    except (requests.RequestException, ValueError) as e:
        raise SourceError(f"trtrade1 không trả lời được ({type(e).__name__})") from None
    if r.status_code != 200 or not body.get("ok"):
        raise SourceError(f"trtrade1 báo lỗi {r.status_code}", gone=r.status_code == 404)
    return body


def _stamp(day, minute):
    return dt.datetime.combine(day, dt.time.fromisoformat(minute), ET).timestamp()


def _table(rows, cols):
    """{greek: (call, put)}. VEX và CHEX của put được đổi dấu về dấu tự nhiên, giống cách Quantdecay hiển thị."""
    out = {}
    for g, c, p in cols:
        flip = -1 if g in ("vex", "chex") else 1
        out[g] = (rows[:, c], flip * rows[:, p])
    return out


# ---------- Phiên ----------
def session_day(ticker):
    """Phiên mới nhất đã có số: hôm nay nếu đã mở cửa, không thì phiên gần nhất trước đó."""
    now = dt.datetime.now(ET)
    if now.weekday() < 5 and now.time() >= dt.time(9, 31):
        try:
            _replay(ticker, now.date())
            return now.date()
        except SourceError:
            pass
    days = [d["date"] for d in _get("history", 300, ticker=ticker).get("days") or [] if d.get("gex")]
    if not days:
        raise SourceError(f"trtrade1 chưa có phiên nào của {ticker}")
    return dt.date.fromisoformat(max(days))


def over(day):
    """Phiên `day` đã qua hẳn (sang ngày khác, giờ New York)."""
    return dt.datetime.now(ET).date() > day


def last(day):
    """Phút cuối phiên: 15:59, ngày đóng cửa sớm 12:59. Hỏi greek sau giờ đóng thì nguồn trả 404 (24/12/2026: 13:05 còn kỳ xa, 15:55 hết)."""
    return dt.time(12, 59) if day.isoformat() in EARLY else LAST


def ask_time(day):
    """Giờ hỏi số của phiên: lúc này nếu đang trong phiên, phút cuối phiên nếu đã đóng cửa."""
    now = dt.datetime.now(ET)
    end = dt.datetime.combine(day, last(day), ET)
    return min(now, end)


def _file(ticker, day):
    return STORE / ticker / f"{day.isoformat()}.json.gz"


def _inside(day, b):
    """Bản cả phiên, bỏ các khung sau giờ đóng cửa (16:00, ngày đóng sớm 13:00). Ngày 24/12/2026 nguồn còn trả khung 13:14; nơi nào lấy khung
    cuối làm số đóng cửa thì lệch (EOD DEX 0DTE của QQQ: CR 675 thay cho 685)."""
    return {**b, "frames": [f for f in b.get("frames") or [] if f["minute"] <= f"{last(day).hour + 1}:00"]}


def _replay(ticker, day):
    """Cả phiên theo phút. Phiên đã xong đọc từ đĩa; chưa có thì tải một lần rồi lưu, vì API chỉ giữ khoảng 10 phiên."""
    f = _file(ticker, day)
    k = ("file", ticker, day)
    if k in _cache:
        return _cache[k][1]
    done = over(day) or dt.datetime.now(ET).time() >= dt.time(16, 20)
    if f.exists():
        b = _inside(day, json.loads(gzip.decompress(f.read_bytes())))
    else:
        try:
            whole = _get("replay", 300 if done else 25, ticker=ticker, date=day.isoformat(), step=1)
        except SourceError as e:
            # Lỗi tạm thời (429, mất mạng) giữa phiên: giữ bản vừa có. Nếu không, session_day sẽ lùi về phiên trước.
            if e.gone or done or _newest.get(ticker, (None,))[0] != day:
                raise
            return _newest[ticker][1]
        b = _inside(day, whole)
        if not b["frames"]:
            raise SourceError(f"trtrade1 chưa có khung nào của {ticker} phiên {day}")
        if not done:
            _newest[ticker] = day, b
            return b
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(gzip.compress(json.dumps(whole).encode()))  # lưu nguyên bản nguồn trả
    _cache[k] = (time.time() + 6 * 3600, b)
    return b


def sessions(ticker):
    """Các phiên có số, cũ trước mới sau: phiên đã lưu trên đĩa cộng phiên còn trên API."""
    have = {f.name[:10] for f in (STORE / ticker).glob("????-??-??.json.gz")}
    try:
        have |= {d["date"] for d in _get("history", 300, ticker=ticker).get("days") or [] if d.get("gex")}
        have.add(session_day(ticker).isoformat())
    except SourceError:
        if not have:
            raise
    return [dt.date.fromisoformat(d) for d in sorted(have)]


def spots(ticker, day):
    """[(epoch, giá)] từng phút trong phiên."""
    return [(_stamp(day, f["minute"]), float(f["spot"])) for f in _replay(ticker, day)["frames"] if f.get("spot")]


def held(points, most=10):
    """(điểm giá đủ từng phút, các phút giữ số). trtrade1 chụp khoảng 70 giây một lần nên có phút không có ảnh; hỏi đúng phút đó thì
    nguồn trả ảnh của phút liền trước, nên ở đây cũng giữ số phút trước. Trống quá `most` phút thì để trống, không giữ."""
    out, kept = [], []
    for i, (t, p) in enumerate(points):
        out.append((t, p))
        n = round((points[i + 1][0] - t) / 60) if i + 1 < len(points) else 1
        if 1 < n <= most:
            kept += [t + 60 * j for j in range(1, n)]
            out += [(t + 60 * j, p) for j in range(1, n)]
    return out, kept


def bars(points, minutes):
    """Nến (t, mở, cao, thấp, đóng) từ giá mỗi phút, mốc tính từ phút đầu phiên. API chỉ cho một giá mỗi phút, nên cao và
    thấp là của các giá đó, không phải của từng lệnh khớp."""
    if not points:
        return []
    anchor = dt.datetime.combine(et(points[0][0]).date(), OPEN, ET).timestamp()
    step, out = minutes * 60, {}
    for i, (t, p) in enumerate(points):
        end = points[i + 1][1] if i + 1 < len(points) and points[i + 1][0] - t <= 120 else p
        k = anchor + (t - anchor) // step * step
        b = out.setdefault(k, [k, p, p, p, p])
        b[2], b[3], b[4] = max(b[2], p, end), min(b[3], p, end), end
    return [tuple(out[k]) for k in sorted(out)]


# ---------- Kho ngày ----------
def daily(ticker):
    """{ngày: {close, iv30, ref0900}} tự gom từ trtrade1, để lịch sử dài dần vì API chỉ giữ khoảng 10 phiên."""
    f = STORE / "daily" / f"{ticker}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _keep(ticker, day, **values):
    with _daily_lock:
        d = daily(ticker)
        d.setdefault(day.isoformat(), {}).update(values)
        f = STORE / "daily" / f"{ticker}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(sorted(d.items())), indent=0), encoding="utf-8")
        tmp.replace(f)


def fill_daily(ticker):
    """Bổ sung giá cuối phiên và IV30 của các phiên đã xong mà kho chưa có."""
    have = daily(ticker)
    for day in sessions(ticker):
        done = over(day) or dt.datetime.now(ET).time() >= dt.time(16, 20)
        if not done or {"close", "iv30"} <= set(have.get(day.isoformat(), {})):
            continue
        got = {}
        try:
            got["close"] = spots(ticker, day)[-1][1]
            got["iv30"] = surface(ticker, day, "16:14")["iv30"]  # bản sau đóng cửa sát IV của Quantdecay hơn bản 15:59
        except SourceError:
            pass
        if got.get("iv30"):
            _keep(ticker, day, **got)


def mark_open(ticker):
    """Ghi giá lúc 09:00 làm mốc expected move, như Quantdecay."""
    day = dt.datetime.now(ET).date()
    if "ref0900" in daily(ticker).get(day.isoformat(), {}):
        return
    v = _get("levels", 30, ticker=ticker)["levels"]
    if v.get("spot") and str(v.get("date")) == day.isoformat():
        _keep(ticker, day, ref0900=float(v["spot"]))


# ---------- Mặt IV ----------
def surface(ticker, day=None, minute=None):
    """{time: epoch, spot, iv30, points: {ngày đáo hạn: (strikes, iv)}, atm: {ngày đáo hạn: iv}, rank}.
    day bỏ trống: bản mới nhất. Phiên cũ hoặc đã đóng cửa: bản cuối phiên."""
    q = dict(ticker=ticker)
    if day:
        q.update(date=day.isoformat(), minute=minute or f"{last(day):%H:%M}")
    b = _get("surface", 3600 if day else 120, **q)
    v = b.get("surface") or {}
    pts, atm = {}, {}
    for e, k, iv in v.get("data") or []:
        if iv and iv > 0:
            pts.setdefault(dt.date.fromisoformat(e), []).append((float(k), float(iv)))
    if not pts:
        raise SourceError(f"trtrade1 chưa có mặt IV của {ticker}")
    for e in v["vol"]["expiries"]:
        if e.get("atm_iv"):
            atm[dt.date.fromisoformat(e["expiry"])] = e["atm_iv"]
    out = {e: tuple(np.array(c, float) for c in zip(*sorted(p))) for e, p in sorted(pts.items())}
    return {"time": dt.datetime.fromisoformat(v["published_at"]).timestamp(), "spot": float(v["spot"]), "points": out,
            "atm": atm, "iv30": (v["vol"].get("iv") or {}).get("30"), "rank": b.get("iv_rank") or {}}


def session_surface(ticker, day):
    """Mặt IV đủ kỳ hạn của phiên: bản mới nhất khi đang trong phiên, bản cuối phiên khi đã đóng cửa."""
    if over(day) or dt.datetime.now(ET).time() >= dt.time(last(day).hour + 1):
        got = surface(ticker, day)
        if day not in got["points"]:  # GLD: bản 15:59 đã bỏ kỳ đáo hạn cùng ngày, bản 15:55 còn
            try:
                early = surface(ticker, day, f"{last(day):%H}:55")
            except SourceError:
                return got
            if day in early["points"]:
                got = {**got, "points": {day: early["points"][day], **got["points"]},
                       "atm": {**({day: early["atm"][day]} if day in early["atm"] else {}), **got["atm"]}}
        return got
    return surface(ticker)


# ---------- Greek theo strike ----------
def frames(ticker, day):
    """Các khung 0DTE từng phút của phiên: [(epoch, spot, strikes, {greek: (call, put)}, levels)], cũ trước mới sau."""
    b = _replay(ticker, day)
    out = []
    for f in b.get("frames") or []:
        rows = np.array([r for r in f["rows"] if None not in r[:5]], dtype=float)
        if f.get("spot") and len(rows):
            rows = np.nan_to_num(rows[np.argsort(rows[:, 0])])
            out.append((_stamp(day, f["minute"]), float(f["spot"]), rows[:, 0],
                        _table(rows, [(g, 1 + 2 * i, 2 + 2 * i) for i, g in enumerate(GREEKS)]), f.get("levels") or {}))
    if not out:
        raise SourceError(f"trtrade1 chưa có khung 0DTE nào của {ticker} phiên {day}")
    return out


def one_expiry(ticker, exp, day, now, ttl=55):
    """Greeks mới nhất của một kỳ hạn: (epoch, spot, strikes, {greek: (call, put)}).
    Kỳ đáo hạn đúng ngày `day` (0DTE của phiên đó) trtrade1 chỉ trả khi không ghi expiry."""
    q = dict(ticker=ticker, date=day.isoformat(), minute=f"{now:%H:%M}")
    if exp != day:
        q.update(expiry=exp.isoformat(), band=BAND)
    b = _get("gex", ttl, **q)
    g0 = b["gex"]
    if g0.get("expiry") not in (exp.isoformat(), "0dte" if exp == day else None) or not g0.get("data"):
        raise SourceError(f"trtrade1 không có kỳ hạn {exp} của {ticker}", gone=True)
    ks = np.array(sorted(r[0] for r in g0["data"]), float)
    t = {}
    for g in GREEKS:
        d = {r[0]: r for r in (b.get("cex" if g == "chex" else g) or {}).get("data") or []}
        s = -1 if g in ("vex", "chex") else 1
        t[g] = (np.array([(d.get(k) or [0] * 4)[2] or 0 for k in ks], float),
                s * np.array([(d.get(k) or [0] * 4)[3] or 0 for k in ks], float))
    spot = float(g0["spot"])
    t["chex"] = tuple(v / spot for v in t["chex"])  # đổi USD sang số cổ phiếu
    return _stamp(day, g0["ts"]), spot, ks, t
