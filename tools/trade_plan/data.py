"""Nạp giá từng phút và các mức của một phiên từ số ĐÃ LƯU trên máy. Không gọi mạng.

Bốn bộ mức, chấm riêng từng bộ vì hai nguồn lệch nhau nhiều:
  tr-chot  mức tool tính từ ảnh trtrade1 lúc đóng cửa phiên trước (server/eod.py), đứng yên cả phiên
  tr-phut  Call Wall, Put Wall, Gamma Flip trtrade1 tự ghi ở từng phút
  qd-chot  Key Levels của Quantdecay lúc đóng cửa phiên trước (data/ours/eod-thu)
  qd-phut  mức Heat Tracker của Quantdecay đọc từng phút qua Replay (data/quantdecay/replay)
Mức nào nguồn không có thì để None, không suy thêm.
"""
import csv
import datetime as dt
import gzip
import json
import math
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from server import eod, trtrade
from server.base import EARLY, SourceError

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "trade-plan"
QD = ROOT / "data" / "quantdecay"
SAMPLE = ROOT / "data" / "ours" / "eod-thu"
TICKERS = ("QQQ", "SPY", "GLD")
SETS = ("tr-chot", "tr-phut", "qd-chot", "qd-phut")
FIXED = ("CR", "PS", "FLIP", "GW", "CR0", "PS0", "FLIP0", "GW0", "EMU", "EML")
LIVE = ("CR", "PS", "FLIP", "ZERO")
CLOSED = {"2026-11-26", "2026-12-25", "2027-01-01"}  # ngày nghỉ NYSE trong khoảng số đang có


def previous(day):
    """Ngày giao dịch liền trước, theo lịch NYSE trong khoảng số đang có."""
    d = dt.date.fromisoformat(day) - dt.timedelta(1)
    while d.weekday() > 4 or d.isoformat() in CLOSED:
        d -= dt.timedelta(1)
    return d.isoformat()


def close_time(day):
    return "13:00" if day in EARLY or day == "2026-11-27" else "16:00"


def _minute(t):
    return int(t[:2]) * 60 + int(t[3:5])


def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


@contextmanager
def offline():
    """Trong khối này mọi lượt hỏi trtrade1 chưa có trên đĩa đều coi như nguồn không có, để chấm lại lúc nào cũng ra một số."""
    keep = trtrade._fetch

    def none(path, q):
        raise SourceError("không gọi mạng khi dựng trade plan", gone=True)

    trtrade._fetch = none
    try:
        yield
    finally:
        trtrade._fetch = keep


# ---------- trtrade1 ----------
def _charm(rows):
    """CHEX ròng 0DTE của một khung, put đổi dấu như server/trtrade.py để cùng quy ước dấu với Quantdecay."""
    return sum((r[7] or 0) - (r[8] or 0) for r in rows if len(r) > 8)


@lru_cache(maxsize=None)
def frames(ticker, day):
    """Các khung từng phút trtrade1 đã lưu, chỉ trong giờ phiên chính, bỏ bảng strike. [] khi chưa có file.
    Giữ một bản gọn ở data/trade-plan/gon vì file gốc to: đọc bản gọn nhanh hơn khoảng trăm lần."""
    f, small = trtrade.STORE / ticker / f"{day}.json.gz", OUT / "gon" / f"{ticker}-{day}.json"
    if not f.exists():
        return []
    if small.exists() and small.stat().st_mtime >= f.stat().st_mtime:
        got = json.loads(small.read_text(encoding="utf-8"))
    else:
        got = [{**{k: x.get(k) for k in ("minute", "spot", "levels", "totals")}, "chex": _charm(x.get("rows") or [])}
               for x in json.loads(gzip.decompress(f.read_bytes())).get("frames") or []]
        small.parent.mkdir(parents=True, exist_ok=True)
        small.write_text(json.dumps(got), encoding="utf-8")
    return [x for x in got if x.get("spot") and "09:30" <= x["minute"] < close_time(day)]


@lru_cache(maxsize=None)
def closing(ticker, day, fresh=False):
    """Mức chốt lúc đóng cửa phiên `day`, tính bằng server/eod.py từ ảnh đã lưu; nhớ lại ở data/trade-plan/muc."""
    f = OUT / "muc" / f"{ticker}.json"
    book = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if day in book and not fresh:
        return book[day]
    d = dt.date.fromisoformat(day)
    fs = frames(ticker, day)
    if not fs:
        return None
    if _minute(close_time(day)) - _minute(fs[-1]["minute"]) > 5:  # phiên còn dở: chưa phải mức chốt, cũng không nhớ lại
        return {"loi": f"số trtrade1 của phiên {day} mới tới {fs[-1]['minute']}"}
    with offline():
        try:
            at, spot, tables, _ = eod.closing(ticker, d)
            zero = eod.expired(ticker, d)
        except SourceError as e:
            return {"loi": str(e)}
        nets = [zero] + [(k, t["gex"][0] + t["gex"][1]) for _, k, t in tables[1:]]
        ks, net = eod.total(nets) if len(nets) > 1 else ((), ())
        every, own = eod.marks(ks, net, spot), eod.marks(*zero, spot)
        view = trtrade.surface(ticker, d)
    exp = next((e for e in sorted(view["atm"]) if e > d), None)
    pick = lambda m, tail: {a + tail: m[b] for a, b in (("CR", "call_resistance"), ("PS", "put_support"), ("FLIP", "gamma_flip"), ("GW", "gamma_wall"))}
    out = {**pick(every, ""), **pick(own, "0"), "spot": float(spot), "ky": len(nets), "net": float(sum(net)) if len(nets) > 1 else None,
           "net0": float(sum(zero[1])), "iv": view["atm"].get(exp), "iv_ky": exp and exp.isoformat(), "iv30": view["iv30"],
           "iv_rank": view["rank"].get("iv_rank"), "gio": dt.datetime.fromtimestamp(at, trtrade.ET).strftime("%H:%M")}
    out = {k: float(v) if hasattr(v, "dtype") else v for k, v in out.items()}
    book[day] = out
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(sorted(book.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


# ---------- Quantdecay ----------
@lru_cache(maxsize=None)
def sample_closing():
    """{mã: {phiên: {mức}}} Key Levels lúc đóng cửa do các session trước đọc trên trang của họ."""
    out = {t: {} for t in TICKERS}
    names = {"cr": "CR", "ps": "PS", "flip": "FLIP", "gw": "GW", "cr0": "CR0", "ps0": "PS0", "flip0": "FLIP0", "gw0": "GW0"}
    for name in ("mau.json", "mau-spy.json", "mau-gld.json"):
        f = SAMPLE / name
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        for t in TICKERS:
            for day, row in (d.get(t) or {}).items():
                got = dict(zip(d["cot"], row))
                out[t][day] = {b: _num(got.get(a)) for a, b in names.items()}
                if _num(got.get("call_ty")) is not None and _num(got.get("put_ty")) is not None:
                    out[t][day]["net"] = got["call_ty"] + got["put_ty"]
    f = SAMPLE / "mau-levels.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for t in TICKERS:
        for day, row in (d.get(t) or {}).items():
            if day not in out[t]:
                a, z = (list(row.get(k) or []) + [None] * 4 for k in ("all", "0dte"))
                out[t][day] = {**dict(zip(("CR", "PS", "FLIP", "GW"), a)), **dict(zip(("CR0", "PS0", "FLIP0", "GW0"), z))}
    return out


@lru_cache(maxsize=None)
def replay(day):
    """Các dòng Replay QQQ có giá, từ 09:30 tới giờ đóng cửa."""
    f = QD / "replay" / f"{day}.csv"
    if not f.exists():
        return []
    with f.open(encoding="utf-8-sig", newline="") as h:
        return [r for r in csv.DictReader(h) if _num(r.get("price")) and "09:30" <= r["time_ny"] < close_time(day)]


@lru_cache(maxsize=None)
def sample_iv(day):
    """IV ATM kỳ gần nhất Quantdecay ghi ở cuối phiên `day` (dạng thập phân)."""
    f = QD / "summary.csv"
    if not f.exists():
        return None
    with f.open(encoding="utf-8-sig", newline="") as h:
        v = next((_num(r.get("front_atm_iv")) for r in csv.DictReader(h) if r["date"] == day), None)
    return v and v / 100


# ---------- Một phiên ----------
def band(ref, iv):
    """Biên expected move một phiên quanh `ref`: ref ± ref x IV x căn(1/252), như thẻ Volatility của tool."""
    if not ref or not iv:
        return None, None
    mv = ref * iv * math.sqrt(1 / 252)
    return round(ref + mv, 2), round(ref - mv, 2)


def session(name, ticker, day):
    """{ticker, day, set, minutes, price, levels: {mức: [từng phút]}, net: [từng phút]} hoặc None khi bộ này không có phiên đó.
    `net` là GEX ròng biết được lúc đó, chỉ dùng dấu: của ảnh đóng cửa phiên trước (bộ chốt, thiếu mọi kỳ thì lấy 0DTE), của 0DTE từng phút
    (tr-phut), hoặc giá đứng trên hay dưới flip (qd-phut, trống khi mẫu không ghi flip)."""
    src, kind = name.split("-")
    if src == "qd" and kind == "phut":
        rows = replay(day) if ticker == "QQQ" else []
        rows = [r for r in rows if _num(r["cr"]) or _num(r["ps"])]  # phút 09:30 mẫu chưa có mức
        if not rows:
            return None
        col = {"CR": "cr", "PS": "ps", "FLIP": "flip"}
        price, lv = [float(r["price"]) for r in rows], {k: [_num(r[c]) for r in rows] for k, c in col.items()}
        return dict(ticker=ticker, day=day, set=name, close=close_time(day), minutes=[r["time_ny"] for r in rows], price=price, levels=lv,
                    net=[f and p - f for p, f in zip(price, lv["FLIP"])], chex=None)
    fs = frames(ticker, day)
    if kind == "phut":
        if not fs or not any(f.get("levels") for f in fs):
            return None
        col = {"CR": "call_wall", "PS": "put_wall", "FLIP": "gamma_flip", "ZERO": "zero_gamma"}
        return dict(ticker=ticker, day=day, set=name, close=close_time(day), minutes=[f["minute"] for f in fs], price=[float(f["spot"]) for f in fs],
                    levels={k: [_num((f.get("levels") or {}).get(c)) for f in fs] for k, c in col.items()},
                    net=[_num((f.get("totals") or {}).get("gex")) for f in fs], chex=[f.get("chex") for f in fs])
    if fs:
        minutes, price = [f["minute"] for f in fs], [float(f["spot"]) for f in fs]
    elif src == "qd" and ticker == "QQQ" and replay(day):
        minutes, price = [r["time_ny"] for r in replay(day)], [float(r["price"]) for r in replay(day)]
    else:
        return None
    old = previous(day)
    if src == "tr":
        got = closing(ticker, old)
        iv = (got or {}).get("iv")
    else:
        got = sample_closing()[ticker].get(old)
        iv = sample_iv(old) if ticker == "QQQ" else None
    if (not got or "loi" in got) and not iv:
        return None
    got = got or {}
    marks = {k: got.get(k) for k in FIXED if not k.startswith("EM")}
    marks["EMU"], marks["EML"] = band(price[0], iv) if minutes[0] <= "09:35" else (None, None)
    n, net = len(price), got.get("net") if got.get("net") is not None else got.get("net0")
    return dict(ticker=ticker, day=day, set=name, close=close_time(day), minutes=minutes, price=price, levels={k: [v] * n for k, v in marks.items()},
                net=[net] * n, chex=None)


def days(name, ticker):
    """Các phiên có thể có số của bộ này, cũ trước mới sau."""
    out = {f.name[:10] for f in (trtrade.STORE / ticker).glob("????-??-??.json.gz")}
    if name.startswith("qd") and ticker == "QQQ":
        out |= {f.stem for f in (QD / "replay").glob("????-??-??.csv")}
    return sorted(out)


def sessions(name, tickers=TICKERS, before="9999"):
    """Mọi phiên dùng được của một bộ mức, chỉ lấy phiên trước ngày `before`."""
    got = (session(name, t, d) for t in tickers for d in days(name, t) if d < before)
    return [s for s in got if s and len(s["price"]) >= 60]


def early_price(ticker, day):
    """Giá 09:00 trước giờ mở cửa mà tool đã ghi (data/trtrade/daily), None khi hôm đó không mở tool."""
    f = trtrade.STORE / "daily" / f"{ticker}.json"
    return (json.loads(f.read_text(encoding="utf-8")).get(day) or {}).get("ref0900") if f.exists() else None
