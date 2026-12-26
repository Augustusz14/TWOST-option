"""Bộ Volatility: smile, skew, RR/BF, term structure, surface, expected move, IV và RV trong phiên, IV Rank và VRP.

Mọi số lấy từ trtrade1. Dòng premium cần khối lượng từng hợp đồng nên để trống. Lịch sử ngày chỉ có từ 07/12/2026 và dài
dần mỗi phiên; phần nào chưa đủ số phiên thì để trống kèm lý do trong `note`."""
import datetime as dt
import math

import numpy as np

from . import pricing as px, trtrade
from .base import EARLY, ET, SourceError, et

TICKERS = ("QQQ", "SPY", "GLD")
YEAR_S = 365 * 86400
SESSION_MIN = 390
EXPIRY_HOUR = 17  # giờ New York dùng để tính thời gian tới đáo hạn, suy từ số Quantdecay (docs/suy-nguoc-cong-thuc.md)
HV_WINDOWS = (10, 20, 30)
HRV_SESSIONS = 30
ARV_RETURNS = 5
RATE = 0.04  # lãi suất để quy spot ra forward; khớp nhất với greek trtrade1 kỳ 10 ngày đo 22/12/2026 (0,036–0,045)
AFTER = ("16:45", "16:30", "16:14"), ("13:45", "13:30", "13:14")  # mốc hỏi mặt IV sau khi quyền chọn ngừng khớp (16:15; ngày đóng sớm 13:15)
SIDE = 6  # số strike mỗi phía của giá dùng để đọc IV ATM và kiểm chỗ hở giữa put và call


# ---------- Tiện ích ----------
def _r(x, n=4):
    """Làm tròn; NaN/inf thành None để JSON hợp lệ."""
    if x is None or not math.isfinite(x):
        return None
    return round(float(x), n)


def _list(a, n=4):
    return [_r(v, n) for v in a]


def years_to(exp, at):
    """Số năm theo lịch từ thời điểm `at` tới EXPIRY_HOUR New York ngày đáo hạn."""
    close = dt.datetime.combine(exp, dt.time(EXPIRY_HOUR), ET)
    return (close - at).total_seconds() / YEAR_S


def constant_maturity(ts, ivs, target):
    """Nội suy phương sai tổng (IV^2 * T) về kỳ hạn `target` năm; không ngoại suy."""
    pts = sorted((t, v) for t, v in zip(ts, ivs) if t > 0 and v and math.isfinite(v))
    lo = [p for p in pts if p[0] <= target]
    hi = [p for p in pts if p[0] >= target]
    if not lo or not hi:
        return math.nan
    (t0, v0), (t1, v1) = lo[-1], hi[0]
    if t1 == t0:
        return v0
    w = (target - t0) / (t1 - t0)
    return math.sqrt((v0 * v0 * t0 * (1 - w) + v1 * v1 * t1 * w) / target)


def realised_vol(closes, window, center=True):
    """RV thường niên theo cửa sổ trượt trên lợi suất log ngày (252 phiên).
    center=False: không trừ trung bình, căn bậc hai của trung bình bình phương."""
    r = np.diff(np.log(np.asarray(closes, float)))
    out = np.full(len(closes), np.nan)
    for i in range(window, len(closes)):
        w = r[i - window:i]
        out[i] = (w.std(ddof=1) if center else math.sqrt(np.mean(w * w))) * math.sqrt(252)
    return out


def rank(values, lookback):
    """Vị trí của giá trị cuối giữa đáy và đỉnh của `lookback` phiên gần nhất (0-100)."""
    w = np.asarray(values, float)[-lookback:]
    w = w[np.isfinite(w)]
    if len(w) < 2 or w.max() == w.min():
        return math.nan
    return float((w[-1] - w.min()) / (w.max() - w.min()) * 100)


# ---------- Ảnh chụp mặt IV ----------
def _sides(ks, iv, at):
    """(IV phía put, IV phía call) đọc tại giá `at`, mỗi phía một đường thẳng qua SIDE strike gần nhất. None khi thiếu strike."""
    put, call = ks < at, ks >= at
    if put.sum() < 4 or call.sum() < 4:
        return None
    return tuple(float(np.polyval(np.polyfit(ks[m][cut], iv[m][cut], 1), at)) for m, cut in ((put, slice(-SIDE, None)), (call, slice(SIDE))))


def level_forward(ks, iv, spot, t):
    """(forward, IV) sau khi khép chỗ hở giữa phía put và phía call ở giá hiện tại. trtrade1 giải IV với forward = giá x e^(rt), không trừ
    cổ tức, nên put bị cao, call bị thấp: trước 21/12/2026 mọi kỳ từ 21/12 trở đi hở như forward thừa khoảng 1,2 USD, từ phiên 21/12
    thì hết hở. Giữ nguyên giá quyền chọn, dời forward tới khi hai phía gặp nhau. Thiếu strike hay dời quá 1% giá thì trả số gốc."""
    f0 = f = spot * math.exp(RATE * t)
    call, now = ks >= spot, iv
    price = px.black_price(f0, ks, t, iv, call)
    for _ in range(5):
        ok = np.isfinite(now)
        two = _sides(ks[ok], now[ok], spot)
        if not two:
            return f0, iv
        gap = two[1] - two[0]
        if abs(gap) < 2e-4:
            break
        f += gap * spot * math.sqrt(t / (2 * math.pi))  # vega ở giá: 1 điểm IV hở ứng với ngần này USD của forward
        if abs(f - f0) > spot * 0.01:
            return f0, iv
        now = px.implied_vol(price, f, ks, t, call)
    return f, now


def _expiry(exp, ks, iv, spot, at, atm):
    """Số của một kỳ hạn từ IV từng strike của trtrade1. IV ATM là trung bình phía put và phía call đọc tại giá, như mẫu; `atm` là số
    họ công bố, chỉ dùng khi thiếu strike."""
    t = years_to(exp, at)
    if len(ks) < 5 or t <= 60 / YEAR_S:
        return None
    f0 = spot * math.exp(RATE * t)
    atm = atm or float(np.interp(spot, ks, iv))
    keep = np.isfinite(iv) & (iv > px.IV_MIN) & (np.abs(np.log(ks / f0)) <= 6 * atm * math.sqrt(t))
    ks, iv = ks[keep], iv[keep]
    if len(ks) < 5:
        return None
    f, iv = level_forward(ks, iv, spot, t)
    keep = np.isfinite(iv)
    ks, iv = ks[keep], iv[keep]
    two = _sides(ks, iv, spot)
    atm = sum(two) / 2 if two else atm
    x = np.log(ks / f) / (atm * math.sqrt(t))
    return {
        "exp": exp.isoformat(), "dte": (exp - at.date()).days, "t": _r(t, 6),
        "forward": _r(f, 2), "atm_iv": _r(atm), **_smile(ks, x, iv, f, t, atm),
        "strikes": _list(ks, 2), "iv": _list(iv), "side": ["C" if k >= spot else "P" for k in ks],
        "volume": None, "oi": None, "premium": None,
    }


def _smile(ks, x, iv, f, t, atm):
    """Smile trong không gian delta, RR25/BF25 và sai số khớp (điểm vol)."""
    out = {"smile": [], "fit_error": None, "fit_ok": False, "rr25": None, "bf25": None}
    core = np.abs(x) <= 2.5
    if core.sum() < 5:
        return out
    deg = 4 if core.sum() >= 9 else 2
    w = np.exp(-x[core] ** 2 / 6)
    coef = np.polyfit(x[core], iv[core], deg, w=w)
    near = np.abs(x) <= 1.5
    err = float(np.sqrt(np.mean((np.polyval(coef, x[near]) - iv[near]) ** 2)) * 100) if near.any() else math.nan
    # call delta giảm dần theo strike: 0 (put xa) -> 1 trên trục hiển thị
    pos = 1 - px.black_delta(f, ks, t, iv, True)
    grid = np.linspace(max(0.02, pos[core].min()), min(0.98, pos[core].max()), 41)
    xg = np.interp(grid, np.maximum.accumulate(pos[core]), x[core])
    out["smile"] = [[_r(g, 3), _r(v)] for g, v in zip(grid, np.polyval(coef, xg))]
    out["smile_points"] = [[_r(a, 3), _r(b)] for a, b in zip(pos, iv) if 0.02 <= a <= 0.98]
    out["fit_error"] = _r(err, 2)
    out["fit_ok"] = bool(math.isfinite(err) and err <= 0.3 + 4 * atm)
    # RR và BF đọc trên đường cong đã khớp, không đọc từng điểm: kỳ từ 4 ngày, 10 phiên, BF lệch không quá 0,25 ở 71% so với 64%
    fine = np.linspace(x[core].min(), x[core].max(), 401)
    fit = np.polyval(coef, fine)
    order = np.maximum.accumulate(1 - px.black_delta(f, f * np.exp(fine * atm * math.sqrt(t)), t, np.maximum(fit, px.IV_MIN), True))
    if order[0] <= 0.25 and order[-1] >= 0.75:
        ivp25, ivc25 = np.interp([0.25, 0.75], order, fit)
        out["rr25"] = _r((ivc25 - ivp25) * 100, 2)
        out["bf25"] = _r(((ivc25 + ivp25) / 2 - atm) * 100, 2)
    return out


def close_surface(ticker, day):
    """Mặt IV của phiên đã đóng cửa. Mẫu chụp SAU khi quyền chọn ngừng khớp lúc 16:15, không phải 15:59: ba phiên 17, 18, 21/12/2026, kỳ từ
    4 ngày, IV ATM của bản 16:45 lệch không quá 0,5 điểm ở 38/38 kỳ. Nguồn không còn bản đó thì lùi dần về bản sớm hơn."""
    early = day.isoformat() in EARLY
    now = dt.datetime.now(ET)
    for minute in AFTER[early]:
        if trtrade.over(day) or f"{now:%H:%M}" > minute:
            try:
                return trtrade.surface(ticker, day, minute)
            except SourceError:
                continue
    return trtrade.session_surface(ticker, day)


def snapshot(ticker, max_expiries=18, day=None):
    """Mọi thẻ dựng từ mặt IV. `day` bỏ trống: phiên mới nhất; có ngày: số cuối phiên đó (tools/compare_month.py)."""
    day = day or trtrade.session_day(ticker)
    v = trtrade.session_surface(ticker, day)
    # Kỳ đáo hạn đúng ngày phiên chỉ còn nghĩa khi đang trong phiên.
    closed = et(v["time"]).time() >= iv_until(day)
    if closed:
        v = close_surface(ticker, day)
    at, spot = et(v["time"]), v["spot"]
    exps = [_expiry(e, ks, iv, spot, at, v["atm"].get(e)) for e, (ks, iv) in v["points"].items() if e > day or not closed]
    exps = [x for x in exps if x][:max_expiries]
    if not exps:
        raise SourceError(f"trtrade1 chưa có IV hợp lệ cho {ticker}")
    ts, ivs = [e["t"] for e in exps], [e["atm_iv"] for e in exps]
    iv30 = v["iv30"] or constant_maturity(ts, ivs, 30 / 365)
    front, month = ivs[0], iv30 if math.isfinite(iv30) else ivs[-1]
    shape = "đảo ngược" if front > month * 1.02 else "dốc lên" if front < month * 0.98 else "phẳng"
    return {
        "ticker": ticker, "spot": _r(spot, 2), "option_time": at.isoformat(timespec="seconds"), "source": "trtrade1",
        "market_state": "CLOSED" if closed else "REGULAR", "rate": RATE, "iv30": _r(iv30),
        "term_shape": shape, "expiries": exps, "surface": _surface(exps, spot),
        **_moves(ticker, day, None if closed else day, front, exps[0]["exp"]),
    }


def fixed_iv(ticker, day):
    """(IV, kỳ hạn, ghi chú) đứng yên cả phiên `day`: IV ATM của kỳ gần nhất ở cuối phiên trước. None khi không có số đó."""
    old = [d for d in trtrade.sessions(ticker) if d < day]
    if not old:
        return None
    try:
        s = close_surface(ticker, old[-1])
    except SourceError:
        return None
    e = next((x for x in s["points"] if x >= day), None)
    got = e and _expiry(e, *s["points"][e], s["spot"], et(s["time"]), s["atm"].get(e))
    return (got["atm_iv"], e.isoformat(), f"cuối phiên {old[-1]:%d/%m/%Y}") if got else None


def _moves(ticker, day, live, front, exp):
    """Hai số Expected Move. `expected_range` là dải trên chart, đứng yên cả ngày như mẫu: IV cuối phiên TRƯỚC của kỳ gần nhất,
    quanh giá 09:30 (mẫu 21/12: 12,2%, đúng số cuối phiên 18/12). `expected_move` là thẻ Volatility: trong phiên dùng cùng IV
    chốt đó, vì IV 0DTE chạy từng phút làm biên độ nhảy; sau giờ đóng cửa là IV cuối phiên của kỳ kế tiếp, như thẻ của mẫu."""
    fixed = fixed_iv(ticker, day)
    now = (front, exp, f"cuối phiên {day:%d/%m/%Y}" if live is None else "lúc này, vì không có số cuối phiên trước")
    card, band = (fixed or now) if live else now, fixed or now
    out = {}
    for name, (iv, e, when), first in (("expected_move", card, False), ("expected_range", band, True)):
        out[name] = {**expected_move(ticker, iv, day, first), "iv": _r(iv), "iv_exp": e, "iv_note": f"IV ATM kỳ {e}, {when}"}
    return out


def _surface(exps, spot):
    """Lưới IV theo strike (±12% quanh spot) và kỳ hạn; chỉ nội suy trong dải strike có báo giá."""
    ks = np.linspace(spot * 0.88, spot * 1.12, 41)
    rows, dtes = [], []
    for e in exps:
        if not 1 <= e["dte"] <= 120:
            continue
        rows.append(_list(np.interp(ks, e["strikes"], e["iv"], left=np.nan, right=np.nan)))
        dtes.append(e["dte"])
    return {"strikes": _list(ks, 1), "dte": dtes, "iv": rows}


def percentile(values, lookback):
    """Phần trăm số phiên trong `lookback` phiên gần nhất có giá trị không lớn hơn giá trị cuối."""
    w = np.asarray(values, float)[-lookback:]
    w = w[np.isfinite(w)]
    return float(np.mean(w <= w[-1]) * 100) if len(w) > 1 else math.nan


def expected_move(ticker, iv, day, at_open=False):
    """Biên độ 1 phiên = giá mốc x IV x sqrt(1/252). Thẻ của Quantdecay lấy giá mốc lúc 09:00; dùng số server ghi lúc đó nếu
    có, không thì giá phút đầu phiên (`ref_time` ghi rõ là lúc nào). at_open=True: luôn là giá phút đầu phiên."""
    pts = trtrade.spots(ticker, day)
    ref, when = trtrade.daily(ticker).get(day.isoformat(), {}).get("ref0900"), "09:00"
    if at_open or not ref:
        ref, when = pts[0][1], et(pts[0][0]).strftime("%H:%M")
    mv = ref * iv * math.sqrt(1 / 252)
    return {"ref": _r(ref, 2), "ref_time": when, "move": _r(mv, 2), "pct": _r(mv / ref), "upper": _r(ref + mv, 2),
            "lower": _r(ref - mv, 2), "path": [[t, _r(p, 2)] for t, p in pts]}


# ---------- Trong phiên ----------
def frame_iv(frame, exp):
    """IV ATM 0DTE suy từ một khung greek: với cùng một hợp đồng, DEX/GEX chỉ phụ thuộc d1 và sigma*căn(t), nên tìm được
    sigma mà không cần OI. Trung bình call và put ở strike gần giá nhất; strike đó thiếu số thì lấy strike kế tiếp."""
    when, s, ks, tab = frame[:4]
    t = years_to(exp, et(when))
    sds = np.linspace(2e-4, 0.12, 3000)
    for i in np.argsort(np.abs(ks - s), kind="stable")[:2]:
        out = []
        d1 = np.log(s / ks[i]) / sds + sds / 2
        pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
        for c in (0, 1):
            g, d = abs(tab["gex"][c][i]), abs(tab["dex"][c][i])
            if g < 1e4 or not d:
                continue
            nd = px.norm_cdf(d1 if c == 0 else -d1)
            err = np.abs(np.log(np.maximum(nd * sds, 1e-12) / np.maximum(pdf * 0.01, 1e-12) * g / d))
            j = int(np.argmin(err))
            if err[j] < 0.02 and 0 < j < len(sds) - 1:
                out.append(sds[j] / math.sqrt(t))
        if out:
            return float(np.mean(out))
    return math.nan


def iv_until(day):
    """Giờ cuối còn suy được IV 0DTE: 10 phút trước khi đóng cửa. Sau đó phép suy ngược vọt lên: so với số cuối phiên của
    Quantdecay qua 10 phiên, độ lệch trung vị là 7% lúc 15:50, 12% lúc 15:52 và 40% lúc 15:55."""
    return dt.time(12, 50) if day.isoformat() in EARLY else dt.time(15, 50)


def arv(prices):
    """Vol thực tế của nến, thường niên: căn(tổng bình phương ARV_RETURNS lợi suất 1 phút cuối / (ARV_RETURNS + 1) x 252 x 390). Tính trên
    giá từng phút của chính Quantdecay thì khớp 44/44 mốc khung 5 phút, 11 phiên 07-21/12/2026, lệch lớn nhất 0,2 điểm."""
    r = np.diff(np.log(np.asarray(prices, float)[-ARV_RETURNS - 1:]))
    return math.sqrt(float(np.sum(r * r)) / (ARV_RETURNS + 1) * 252 * SESSION_MIN) if len(r) == ARV_RETURNS else math.nan


def intraday(ticker, which=0, minutes=5, day=None):
    """IV ATM 0DTE và vol thực tế của từng nến. Số của trtrade1 ghi ở phút m là lúc phút m bắt đầu, nên nến t đóng ở khung t + `minutes`:
    lấy khung đó thì giá trùng giá của mẫu (lệch trung vị 0,03 điểm; khung trước đó 0,24). Premium để trống vì nguồn không có khối lượng."""
    day = day or trtrade.session_day(ticker)
    pts = trtrade.held(trtrade.spots(ticker, day))[0]
    if len(pts) < 3:
        raise SourceError("Phiên hôm nay chưa có đủ số")
    step, note = minutes * 60, "trtrade1 không có khối lượng từng hợp đồng, nên không có dòng premium"
    bar = lambda t: max((t - 60) // step * step, pts[0][0] // step * step)  # nến mà khung ghi lúc t đóng lại
    ivs = {}
    if which == 0:
        for f in trtrade.frames(ticker, day):
            if et(f[0]).time() <= iv_until(day):
                ivs[bar(f[0])] = f  # khung cuối của mỗi nến
        ivs = {t: frame_iv(f, day) for t, f in ivs.items()}
    else:
        note += "; IV từng nến chỉ có cho 0DTE"
    price, real, flat = {}, {}, [p for _, p in pts]
    for i, (t, p) in enumerate(pts):
        price[bar(t)], real[bar(t)] = p, arv(flat[:i + 1])
    rows = [[t, _r(price[t], 2), _r(ivs.get(t, math.nan)), _r(real[t]), None, None, None] for t in sorted(price)]
    exps = [e for e in trtrade.session_surface(ticker, day)["points"] if e >= day]
    e = exps[min(which, len(exps) - 1)]
    return {"ticker": ticker, "exp": e.isoformat(), "dte": (e - day).days, "minutes": minutes, "strikes": [], "flow_strikes": 0,
            "option_time": et(pts[-1][0]).isoformat(timespec="seconds"), "source": "trtrade1", "source_note": note,
            "columns": ["t", "price", "iv", "arv", "call_premium", "put_premium", "net_contracts"], "rows": rows}


# ---------- Lịch sử ngày ----------
def history(ticker, lookback=60, window=20):
    """IV Rank và VRP theo ngày, từ IV30 và giá cuối phiên của trtrade1 (có từ 08/12/2026, dài dần).
    rv = vol `window` phiên có trừ trung bình (thẻ VRP); hrv = vol 30 phiên không trừ trung bình (thẻ IV Rank).
    `rank` chỉ có khi đủ `lookback` phiên; `rank_252` là IV rank 252 phiên trtrade1 tự tính."""
    trtrade.fill_daily(ticker)
    got = {d: v for d, v in trtrade.daily(ticker).items() if v.get("close")}
    days = sorted(got)
    if not days:
        raise SourceError(f"trtrade1 chưa có phiên nào của {ticker}")
    close = [got[d]["close"] for d in days]
    iv = np.array([got[d].get("iv30") or math.nan for d in days])
    rv, hrv = realised_vol(close, window), realised_vol(close, HRV_SESSIONS, center=False)
    ranks = np.array([rank(iv[: i + 1], lookback) if i + 1 >= lookback else math.nan for i in range(len(days))])
    vrp = (iv - rv) * 100
    full = trtrade.surface(ticker)["rank"]
    n, lack = len(days), []
    if n < lookback:
        lack.append(f"IV Rank {lookback} phiên cần thêm {lookback - n} phiên")
    if n < window + 1:
        lack.append(f"HV{window} và VRP cần thêm {window + 1 - n} phiên")
    if n < HRV_SESSIONS + 1:
        lack.append(f"HRV30 cần thêm {HRV_SESSIONS + 1 - n} phiên")
    return {
        "ticker": ticker, "vol_index": None, "lookback": lookback, "window": window, "source": "trtrade1",
        "rank": _r(ranks[-1], 1), "rank_index": None, "own_days": n,
        "rank_252": full.get("iv_rank"), "percentile_252": full.get("iv_percentile"),
        "note": f"trtrade1 mới có {n} phiên. " + "; ".join(lack) if lack else None,
        "vrp": _r(vrp[-1], 2), "vrp_rank": _r(percentile(vrp, 200), 1) if np.isfinite(vrp[-1]) and np.isfinite(vrp).sum() >= 60 else None,
        "columns": ["date", "close", "iv_index", "iv_atm30", "rv", "rank", "vrp", "iv", "hrv", "estimated"],
        "rows": [[d, _r(c, 2), None, _r(i), _r(h), _r(k, 1), _r(v, 2), _r(i), _r(z), False]
                 for d, c, i, h, k, v, z in zip(days, close, iv, rv, ranks, vrp, hrv)],
    }
