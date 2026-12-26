"""Heat Tracker: GEX ròng theo strike x thời gian, các wall và gamma flip.

GEX mỗi hợp đồng = dấu x số hợp đồng x 100 x gamma x S^2 x 1% (USD cho mỗi 1% giá).
Quy ước phổ biến: call dương, put âm, tức giả định dealer long call và short put. Đây là giả định,
không phải vị thế thật của dealer. OI chỉ cập nhật một lần mỗi ngày.

Số hợp đồng ở chế độ "live", cách tìm flip và GWAP được suy ngược từ số Quantdecay hiển thị ngày
21/12/2026, xem docs/suy-nguoc-cong-thuc.md. Phần nào chưa khớp được ghi rõ ở đó.

Từ 22/12/2026 mọi số chỉ lấy từ trtrade1 (server/trtrade.py). API đó không có khối lượng từng hợp đồng, nên phần
"6% khối lượng" bằng 0, chế độ "volume" báo lỗi và GWAP để trống. OI là số suy ngược từ greek của họ, chỉ gần đúng.
"""
import datetime as dt
import json
import math
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

import numpy as np

from . import heat_greek, model, trtrade
from . import volatility as vol
from .pricing import norm_cdf
from .base import ET, SourceError, et

MODES = ("live", "oi", "volume")
FLOW_SHARE = 0.06   # phần khối lượng trong ngày cộng vào OI của option ngoài tiền kỳ 0DTE
FLIP_WINDOW = 0.015  # flip của DEX, VEX, CHEX: chỉ nhận trong 1,5% quanh giá (chưa đối chiếu lại); GEX dùng cửa sổ dưới
HEAT_FLIP_WINDOW = 0.00684  # riêng Heat Tracker: 11 phiên ghi từng phút, mẫu còn hiện ở 0,682% và để trống từ 0,686% quanh giá
HEAT_FLIP_HOLD = 3  # phút: flip chỉ nhảy sang chỗ đổi dấu khác khi chỗ đó gần giá hơn đủ ngần này phút liền (đo ở khung 1m và 5m)
HEAT_FLIP_WEIGHTS = (3, 2, 1)  # flip hiện ra là trung bình có trọng số của cột này và hai cột trước
# Khối lượng 0DTE ƯỚC LƯỢNG từ đường giá (volume_est), chỉ QQQ và chỉ cho nút "Ước lượng khối lượng", mặc định tắt. Mỗi bộ:
# (hợp đồng mỗi phút, độ rộng theo điểm, hệ số strike lẻ 5, hệ số strike chia hết 10, hệ số phía put). Ra từ data/ours/vol-thu/tim3.py.
EST_TICKERS = ("QQQ",)
EST_FADE = 0.3  # khối lượng mỗi phút giảm theo (phút thứ mấy)^-0,3
EST_CONFIGS = ((25.639, 7.774, 2.099, 3.591, 1.237), (32.881, 6.402, 1.551, 3.882, 1.112), (27.991, 9.965, 2.11, 3.249, 1.217),
              (24.184, 7.527, 3.673, 2.155, 1.28), (30.999, 4.833, 2.283, 4.126, 1.062), (30.648, 5.208, 2.912, 3.567, 1.145),
              (23.142, 6.64, 1.942, 6.333, 1.163), (41.404, 3.099, 1.512, 2.275, 1.018), (36.26, 4.618, 3.902, 1.762, 1.036),
              (27.459, 12.328, 3.846, 3.694, 1.191), (32.649, 3.431, 2.306, 2.251, 1.3), (34.359, 3.241, 1.426, 3.927, 1.276),
              (28.801, 4.884, 2.146, 5.376, 1.038), (36.016, 5.616, 1.271, 1.682, 1.06), (26.04, 5.329, 2.399, 3.365, 1.138))
# Tỉ lệ phút khớp web khi tool chạy bằng số trtrade1: bảng "Trên mọi phút" của docs/nghiem-thu-charts.md. Chấm lại thì sửa ở đây và ở panel/settings.js.
MATCH_NOTE = ("Chưa đạt 90% so với Quantdecay, vì trtrade1 không có khối lượng từng hợp đồng. QQQ khung 1m, 13 phiên: bật ước lượng khối lượng CR 76, PS 77, flip 77%, "
              "wall 2 và 3 từ 22 tới 50%; tắt ước lượng CR 68, PS 71, flip 49%, wall 2 và 3 từ 19 tới 51%")
# Như trên cho DEX, VEX, CHEX (heat_greek): CR, PS, flip lúc bật rồi lúc tắt ước lượng, trên 6 phiên QQQ khung 1m không dùng để chọn hằng số.
GREEK_MATCH = {"dex": (49, 47, 84, 6, 28, 51), "vex": (63, 55, 49, 77, 24, 55), "chex": (70, 88, 64, 70, 87, 31)}
GREEK_EST_NOTE = {g: "Ước lượng hợp đồng nào có khớp lệnh trong cột, chưa đạt 90%. QQQ 1m, 6 phiên: CR {}, PS {}, flip {}% (tắt: {}, {}, {}%)".format(*v) for g, v in GREEK_MATCH.items()}
EST_NOTE = "Ước lượng khối lượng: suy từ đường giá, chưa đạt 90%. QQQ 1m, 13 phiên: CR 76, PS 77, flip 77% (tắt: 68, 71, 49%)"
SCOPES = {"0dte": 1, "week": 5, "all": 18}
# Phần kỳ xa mà trtrade1 không trả riêng (far_part) được cộng vào CR, PS, wall 2 và 3 với hệ số này; ô lưới và flip không cộng.
# Mẫu chỉ hiện các kỳ đó khoảng 5 phút một lần, nên không cộng đủ. Hệ số chọn trên 10 phiên QQQ khung 1m (11 tới 24/12/2026).
FAR_TICKERS = ("QQQ",)
FAR_SHARE = 0.5
NO_FAR = "Chưa có phần kỳ xa của trtrade1 (đang tải, hoặc phiên này không có), nên CR, PS và các wall có thể lệch nhiều hơn"
OLD_IV = "trtrade1 không còn IV của kỳ 0DTE phiên này, tạm dùng IV của kỳ kế tiếp"
HEAT_ROWS = 120  # Quantdecay luôn ghi "grid 120×C": 120 strike gần giá nhất (đọc 21/12/2026)
HEAT_MINUTES = (1, 2, 3, 5, 10, 15, 30, 45, 60, 120, 180)  # cột theo khung biểu đồ, tính từ 09:30; mẫu tắt Heat Tracker ở 4h và D
NO_VOLUME = "trtrade1 không có khối lượng từng hợp đồng"
# Hiệu chỉnh theo mẫu, KHÔNG phải gamma Black-Scholes, CHỈ cho bảng Exposure (Heat Tracker bỏ, xem _plain): Quantdecay cộng
# thêm một phần gamma ở strike bội số 5.
# Chưa rõ lý do. Hằng số đo với QQQ sáng 21/12/2026. Tối 21/12 đo thêm SPY, GLD (kỳ 10 và 25 ngày) bằng chính hằng
# số đó, không chỉnh: sai số ở strike tròn từ x2,2 / x2,9 xuống x1,5 / x1,2. Kỳ 1 và 2 ngày Quantdecay không cộng gì.
# 23/12/2026 BỎ QQQ: chấm lại 123 lượt đọc từng kỳ hạn (1 đến 35 ngày, 10 đến 23/12), bỏ thì CR 65 → 80%, PS 68 → 88%, wall 55 → 74%; riêng bốn phiên để riêng
# (42 lượt) CR 71 → 86, PS 50 → 86, wall 52 → 83%. Phần cộng thêm ở mẫu lúc có lúc không theo phiên, nghi là bản ghi đôi và hợp đồng FLEX
# (data/ours/exposure-thu). SPY, GLD chưa chấm lại nên giữ. Tắt hẳn bằng ROUND_TICKERS = ().
ROUND_TICKERS = ("SPY", "GLD")
ROUND_PEAK, ROUND_STEP, ROUND_DTE = 0.19, 5, (3, 45)


def gamma(s, k, t, sigma):
    sd = sigma * np.sqrt(t)
    d1 = np.log(s / k) / sd + 0.5 * sd
    return np.exp(-0.5 * d1 * d1) / (math.sqrt(2 * math.pi) * s * sd)


def round_gamma(f, k, on):
    """Phần gamma cộng thêm ở strike tròn, giảm theo khoảng cách từ strike tới forward."""
    return on * ROUND_PEAK / (1 + np.abs(k - f) / ROUND_STEP) ** 2


def _round(ticker, k, dte):
    """1 ở hợp đồng được hiệu chỉnh, 0 ở chỗ khác."""
    return ((k % ROUND_STEP == 0) & (dte >= ROUND_DTE[0]) & (dte <= ROUND_DTE[1]) & (ticker in ROUND_TICKERS)).astype(float)


def _plain(b):
    """Bộ hợp đồng không có hiệu chỉnh strike tròn, dùng cho Heat Tracker. Hiệu chỉnh đó đo trên bảng Exposure; với Heat Tracker QQQ
    nó sai: 10 phiên từng phút, khung 1m, bật 65,8 / 54,7 / 39,6% (CR / PS / flip), tắt 69,7 / 71,7 / 49,7%. SPY chưa có số mẫu để đo."""
    return {**b, "round": np.zeros(len(b["k"]))}


def now(ticker, day=None):
    """Mốc của phiên `day` (bỏ trống: phiên mới nhất): {day, spot, at} lấy từ phút cuối có số của trtrade1."""
    day = day or trtrade.session_day(ticker)
    t, spot = trtrade.spots(ticker, day)[-1]
    return {"day": day, "spot": spot, "at": et(t)}


def implied_oi(sign, k, f, s, t, iv, value_gex, value_dex):
    """OI suy ngược từ GEX (từ ATM ra ngoài tiền) hoặc DEX (sâu trong tiền) của trtrade1. Sai số vài phần trăm vì
    họ không công bố IV riêng của từng hợp đồng (đo 22/12/2026)."""
    sd = iv * np.sqrt(t)
    d1 = np.log(f / k) / sd + 0.5 * sd
    g = 100 * gamma(f, k, t, iv) * s * s * 0.01
    d = 100 * s * np.abs(norm_cdf(d1) - (sign < 0))
    by_g = np.divide(np.abs(value_gex), g, out=np.zeros(len(k)), where=g > 1)
    by_d = np.divide(np.abs(value_dex), d, out=np.zeros(len(k)), where=d > 1)
    return np.where(sign * d1 > 2, by_d, by_g)


_missing, _tables, _busy = {}, {}, set()
ASK_DAYS = 38  # ngày: kỳ xa hơn thì trtrade1 không trả riêng (như eod.FAR). Phiên cũ thì khỏi hỏi: mỗi lần hỏi hụt mất hơn một giây
_far, _far_at, _far_wait = {}, {}, {}  # (mã, phiên) -> phần kỳ xa đã có, mốc giờ sẽ hỏi tiếp, lúc được thử lại
_far_sides = {}  # (mã, phiên) -> (giá, strike, {greek: (call, put)}) của cùng phần kỳ xa đó
_far_job, _far_gate = {}, threading.Lock()  # (mã, phiên) -> luồng đang tải phần đó; khung 1m và 5m hỏi cùng lúc thì chỉ một bên mở luồng


@lru_cache(16)
def _saved_file(ticker, day):
    f = trtrade.STORE.parent / "parity" / "expiries" / ticker / f"{day.isoformat()}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def _saved(ticker, exp, day):
    """Bảng GEX, DEX của một kỳ, ảnh trtrade1 muộn nhất trong phiên mà tools/parity/fetch_expiries.py đã lưu trước khi nguồn bỏ phiên đó
    (08 và 09/12/2026). None khi không có."""
    got = [v for k, v in _saved_file(ticker, day).items() if k.endswith(f"|{exp}") and v.get("rows")]
    if not got:
        return None
    v = max(got, key=lambda x: x["ts"])
    r = np.array(sorted(v["rows"]), float)
    return trtrade._stamp(day, v["ts"]), float(v["spot"]), r[:, 0], {"gex": (r[:, 1], r[:, 2]), "dex": (r[:, 3], r[:, 4])}


def _on_disk(ticker, day, ask, name):
    """Câu trả lời của nguồn cho mốc `ask` của phiên cũ đã nằm trong kho trên đĩa chưa (trtrade._kept)."""
    return (trtrade.STORE / "past" / ticker / day.isoformat() / f"gex_{ask:%H%M}_{name}_{trtrade.BAND}.json.gz").exists()


def _table(ticker, exp, day, ask, ttl):
    """Bảng greek của một kỳ hạn; None khi nguồn trả lời là không có, False khi lỗi tạm thời (429, quá giờ, mất mạng).
    Kỳ nguồn không có thì 30 phút sau mới hỏi lại: trtrade1 chỉ có kỳ 0DTE của GLD, hỏi lại các kỳ kia mỗi lần mất gần một
    phút. Riêng trước 10:00 thì mốc 5 phút sau hỏi lại ngay, vì kỳ mới niêm yết lên muộn (QQQ kỳ 05/01/2027 ngày
    22/12/2026: 09:35 chưa có, 09:40 có)."""
    if time.time() < _missing.get((ticker, exp, day), 0) or trtrade.over(day) and (exp - day).days > ASK_DAYS:
        return None
    try:
        return trtrade.one_expiry(ticker, exp, day, ask, ttl)
    except SourceError as e:
        if not e.gone:
            return False
        if exp != day and ask.time() >= dt.time(10):
            _missing[ticker, exp, day] = time.time() + 1800
        return None


def _all_tables(ticker, exps, day, ask):
    """Bảng của mọi kỳ hạn, None và False như `_table`. Lần đầu thì chờ tải; sang mốc 5 phút mới thì trả ngay bản đang có và
    tải bản mới ở nền. Còn kỳ lỗi tạm thời thì 20 giây sau tải lại, không đợi mốc mới."""
    k = (ticker, day, tuple(exps))

    def load():
        old = trtrade.over(day)
        ask_one = lambda e: old and e != day and not _on_disk(ticker, day, ask, e) and _saved(ticker, e, day) or _table(ticker, e, day, ask, 600)
        try:
            with ThreadPoolExecutor(4) as ex:
                got = list(ex.map(ask_one, exps[:3]))
                # Phiên cũ mà hai kỳ ngay sau 0DTE đều không có thì nguồn không còn kỳ nào khác (08, 09/12/2026; GLD): khỏi hỏi cả chục kỳ
                skip = old and len(got) == 3 and got[1] is None and got[2] is None
                got += [None] * len(exps[3:]) if skip else list(ex.map(ask_one, exps[3:]))
            last = _tables.get(k, (None, [None] * len(exps)))[1]
            got = [n or o or n for n, o in zip(got, last)]
            _tables[k] = (ask, got, time.time() + 20 if any(g is False for g in got) else math.inf)
        finally:
            _busy.discard(k)
    if k not in _tables:
        load()
    elif (_tables[k][0] != ask or time.time() >= _tables[k][2]) and k not in _busy:
        _busy.add(k)
        threading.Thread(target=load, daemon=True).start()
    for old in [x for x in _tables if x[0] == ticker and x[1] < day]:
        _tables.pop(old, None)
    return _tables[k][1]


def coverage(q):
    """Số kỳ hạn có số, số kỳ cần, và số kỳ đang chờ tải lại vì lỗi tạm thời."""
    want, wait = q.get("want", 0), q.get("wait", 0)
    return {"expiries_have": want - q.get("gone", 0) - wait, "expiries_want": want, "expiries_waiting": wait}


def lack_note(q):
    """Ghi chú khi thiếu kỳ hạn: nguồn không có (GLD chỉ có 0DTE), hoặc đang tải lại vì lỗi tạm thời. None khi đủ."""
    want, gone, wait = q.get("want", 0), q.get("gone", 0), q.get("wait", 0)
    return "; ".join(x for x in (
        gone and f"trtrade1 chỉ có greek theo strike của {want - gone}/{want} kỳ hạn {q['ticker']}",
        wait and f"đang tải thiếu {wait} kỳ hạn, các mức có thể đổi khi tải xong") if x) or None


def _book(ticker, scope, dead=True, session=None, exact=False):
    """(hợp đồng, kỳ hạn, giờ số, now) của phiên mới nhất, hoặc của phiên cũ `session`: strike, dấu, OI suy ra, khối lượng (luôn 0), IV,
    ngày đáo hạn, tỉ lệ forward/spot. dead=False: sang ngày mới thì bỏ kỳ đã đáo hạn cùng phiên.
    exact=True: OI giải riêng từng hợp đồng (model.solve) và IV theo cách của bảng mẫu (model.table_iv), dùng cho bảng Exposure trong Replay."""
    q = now(ticker, session)
    day, at = q["day"], q["at"]
    iv = trtrade.session_surface(ticker, day)["points"]
    own = _own_frame(ticker, day) if session else None
    if own and day not in iv:  # 09/12/2026: nguồn không còn IV của kỳ 0DTE, chỉ còn khung từng phút
        iv, q["guess"] = {day: iv[min(iv)], **iv}, True
    first = day if dead or not trtrade.over(day) else day + dt.timedelta(1)
    exps = [e for e in iv if e >= first][:SCOPES[scope]]
    ask = trtrade.ask_time(day)
    ask5 = ask if ask.time() >= trtrade.last(day) else ask - dt.timedelta(minutes=ask.minute % 5)  # OI đứng yên cả ngày
    got = _all_tables(ticker, exps, day, ask5)
    if own and exps[0] == day and not got[0]:  # 08 và 09/12/2026: nguồn không còn bảng cuối phiên, lấy khung cuối cùng
        got = [own, *got[1:]]
    if not dead and got and all(f is None for f in got) and first > day:  # GLD sáng hôm sau: kỳ duy nhất nguồn có đã đáo hạn, giữ số phiên vừa rồi
        return _book(ticker, scope)
    q.update(ticker=ticker, want=len(exps), gone=sum(f is None for f in got), wait=sum(f is False for f in got))
    asked, exps = exps, [e for e, f in zip(exps, got) if f is not None] or exps
    cols = {n: [] for n in ("k", "sign", "oi", "iv", "exp", "ratio")}
    for f, e in zip(got, asked):
        if not f:
            continue
        when, s, ks, tab = f
        pk, pv = iv[e]
        ks_iv = np.interp(ks, pk, pv)
        eo = np.full(len(ks), float(e.toordinal()))
        t = _years(eo, et(when))
        ratio = np.full(len(ks), math.exp((model.RATE if exact else vol.RATE) * t[0]))
        sides = [(np.full(len(ks), sign), tab["gex"][c], tab["dex"][c]) for c, sign in ((0, 1.0), (1, -1.0))]
        if exact:
            solved = [model.solve(sg, ks, s, t[0], g, d, ks_iv) for sg, g, d in sides]
            one_iv = model.table_iv(ks, s, t[0], *(np.where(np.isfinite(v), v, ks_iv) for _, v in solved))
        for c, (sg, g, d) in enumerate(sides):
            n = implied_oi(sg, ks, s * (1 if exact else ratio), s, t, ks_iv, g, d)
            if exact:
                n = np.where(np.isfinite(solved[c][0]), solved[c][0], n)
            for name, v in zip(cols, (ks, sg, n, one_iv if exact else ks_iv, eo, ratio)):
                cols[name].append(v)
    if not cols["k"]:
        raise SourceError(f"trtrade1 chưa có greek theo strike của {ticker} phiên {day}")
    b = {n: np.concatenate(v) for n, v in cols.items()}
    b["vol"] = np.zeros(len(b["k"]))
    b["round"] = _round(ticker, b["k"], b["exp"] - day.toordinal())
    b["same_day"] = (b["exp"] == day.toordinal()).astype(float)
    return b, exps, at, q


def _own_frame(ticker, day):
    """Khung 0DTE cuối cùng của phiên, cùng dạng với trtrade.one_expiry; None khi phiên không có."""
    try:
        return trtrade.frames(ticker, day)[-1][:4]
    except SourceError:
        return None


def _years(exp_ord, at):
    close = np.array([dt.datetime.combine(dt.date.fromordinal(int(o)), dt.time(vol.EXPIRY_HOUR), ET).timestamp()
                      for o in np.unique(exp_ord)])
    t = (close - at.timestamp()) / vol.YEAR_S
    return np.maximum(dict_map(exp_ord, t), 5 * 60 / vol.YEAR_S)


def dict_map(keys, values):
    u, inv = np.unique(keys, return_inverse=True)
    return values[inv]


def contract_gex(b, n, s, t):
    f = s * b["ratio"]
    g = gamma(f, b["k"], t, b["iv"]) + round_gamma(f, b["k"], b.get("round", 0))
    return b["sign"] * n * 100 * g * s * s * 0.01


def unit(name, b, s, t):
    """Giá trị USD của một hợp đồng. gex: mỗi 1% giá; dex: delta x giá; vex: vanna mỗi 1 điểm vol;
    chex: charm mỗi ngày, tính bằng số cổ phiếu. gex tính put âm; ba loại kia giữ dấu tự nhiên của greek."""
    if name == "gex":
        return contract_gex(b, 1, s, t)
    sd = b["iv"] * np.sqrt(t)
    d1 = np.log(s * b["ratio"] / b["k"]) / sd + 0.5 * sd
    pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    if name == "dex":
        return 100 * s * (norm_cdf(d1) - (b["sign"] < 0))
    if name == "vex":
        return -100 * s * pdf * (d1 - sd) / b["iv"] * 0.01
    return 100 * pdf * (d1 - sd) / (2 * t) / 365


def contracts(b, s, vol_now, mode, front):
    """Số hợp đồng dùng để tính GEX. "live" = OI, cộng FLOW_SHARE x khối lượng nếu là 0DTE ngoài tiền."""
    if mode == "oi":
        return b["oi"].copy()
    if mode == "volume":
        return vol_now.copy()
    return b["oi"] + flow(b, s, vol_now, front)


def flow(b, s, vol_now, front):
    """Phần hợp đồng cộng thêm từ khối lượng trong ngày: chỉ 0DTE ngoài tiền."""
    otm = np.where(b["sign"] > 0, b["k"] > s, b["k"] < s) & (b["exp"] == front.toordinal())
    if "same_day" in b:
        otm &= b["same_day"] > 0
    return FLOW_SHARE * vol_now * otm


def sides(b, value, ks):
    """(call, put) cộng theo strike."""
    return tuple(_by_strike(b, value * (b["sign"] == c), ks) for c in (1, -1))


def front_sides(front, f0, ks, s, when, vol_now, mode, frame=None, name="gex"):
    """(call, put) theo strike của kỳ 0DTE. Có `frame` của trtrade1 thì phần OI lấy từ đó."""
    if frame and mode != "volume":
        s = frame[1]
    u = unit(name, front, s, _years(front["exp"], when))
    if mode == "volume":
        return sides(front, u * vol_now, ks)
    out = list(sides(front, u * front["oi"], ks))
    if frame:
        i = np.searchsorted(ks, frame[2])
        # GEX lấy thẳng số trtrade1. Ba greek kia tính lại từ số hợp đồng suy ra từ GEX của họ: so với
        # Quantdecay thì sát hơn, vì họ dùng giờ đáo hạn khác.
        g1 = sides(front, unit("gex", front, s, _years(front["exp"], when)), ks) if name != "gex" else None
        u1 = sides(front, u, ks) if g1 else None
        for c in (0, 1):
            if not g1:
                out[c][i] = frame[3][name][c]
                continue
            ok = np.abs(g1[c][i]) > 1
            n = np.divide(frame[3]["gex"][c], g1[c][i], out=np.zeros(len(i)), where=ok)
            out[c][i] = np.where(ok, n * u1[c][i], out[c][i])
    if mode == "live":
        extra = sides(front, u * flow(front, s, vol_now, f0), ks)
        out = [a + e for a, e in zip(out, extra)]
    return tuple(out)


def _frames(ticker, day, f0):
    """Khung realtime của hôm nay, hoặc [] và lý do nếu không dùng được."""
    if f0 != day:
        return [], "hôm nay không có 0DTE"
    try:
        return trtrade.frames(ticker, day), None
    except SourceError as e:
        return [], str(e)


def _frame_at(frames, end, max_age=600):
    """Khung mới nhất không muộn hơn `end` và không cũ quá `max_age` giây."""
    got = [f for f in frames if f[0] <= end]
    return got[-1] if got and end - got[-1][0] <= max_age else None


def crossings(ks, net):
    """Mọi chỗ GEX ròng đổi dấu từ âm sang dương giữa hai strike kề nhau, nội suy tuyến tính."""
    i = np.where((net[:-1] < 0) & (net[1:] > 0))[0]
    return ks[i] - net[i] * (ks[i + 1] - ks[i]) / (net[i + 1] - net[i])


def flip(ks, net, s):
    """Chỗ GEX đổi dấu gần giá nhất, cả hai chiều, nếu cách giá không quá HEAT_FLIP_WINDOW. Trên số của chính mẫu, bốn phiên để riêng, quy tắc
    này đúng 56/60, còn quy tắc cũ (chỉ âm sang dương, trong 1,5%) đúng 44/60 (data/ours/exposure-thu, 23/12/2026)."""
    x = turns(ks, net)
    if not len(x):
        return math.nan
    j = np.argmin(np.abs(x - s))
    return float(x[j]) if abs(x[j] - s) <= s * HEAT_FLIP_WINDOW else math.nan


def flip_note(ks, net, s):
    """Lý do flip trống, hoặc None khi có flip."""
    if not math.isnan(flip(ks, net, s)):
        return None
    x = turns(ks, net)
    pct = lambda v: f"{v:.1%}".replace(".", ",")
    if not len(x):
        return f"GEX ròng không đổi dấu ở strike nào (từ {ks[0]:g} đến {ks[-1]:g})"
    near = float(x[np.argmin(np.abs(x - s))])
    return f"Không có chỗ đổi dấu trong ±{pct(HEAT_FLIP_WINDOW)} quanh giá; gần nhất ở {near:.2f}, cách giá {pct(abs(near - s) / s)}"


def gwap(k, gammas, volumes):
    """Strike bình quân luỹ kế từ đầu phiên, trọng số = gamma lúc giao dịch x khối lượng của từng nến.
    gammas, volumes: ma trận hợp đồng x nến."""
    w = gammas * volumes
    top, bottom = np.cumsum((w * k[:, None]).sum(0)), np.cumsum(w.sum(0))
    return np.where(bottom > 0, top / np.maximum(bottom, 1e-300), np.nan)


def walls(ks, net, s, n=3):
    """Call wall: n strike GEX dương lớn nhất từ spot trở lên. Put wall: n strike âm lớn nhất từ spot trở xuống."""
    order = np.argsort(net)
    up = [float(ks[i]) for i in order[::-1] if net[i] > 0 and ks[i] >= s][:n]
    dn = [float(ks[i]) for i in order if net[i] < 0 and ks[i] <= s][:n]
    return up, dn


def ranked(ks, total, n=3):
    """n strike lớn nhất của `total`, bỏ strike sát ±1 mức đã chọn. Mức của Heat Tracker, đọc trên lưới mẫu 18 và 21/12."""
    got = []
    for i in np.argsort(-total, kind="stable"):
        if total[i] <= 0 or len(got) == n:
            break
        if all(abs(ks[i] - k) > 1 for k in got):
            got.append(float(ks[i]))
    return got


def turns(ks, net):
    """Mọi chỗ GEX ròng đổi dấu theo cả hai chiều, bỏ qua strike bằng 0."""
    k, v = ks[net != 0], net[net != 0]
    i = np.where(v[:-1] * v[1:] < 0)[0]
    return k[i] - v[i] * (k[i + 1] - k[i]) / (v[i + 1] - v[i])


def gwap_est(points):
    """Đường ƯỚC LƯỢNG thay cho GWAP khi không có khối lượng: giá bình quân luỹ kế từ 09:30, trọng số (phút thứ mấy)^1,5.
    points: [(epoch, giá)] từng phút. So với GWAP của Quantdecay trên QQQ, 11 phiên 08 đến 22/12/2026: lệch trung bình khoảng
    2 điểm, chỉ khoảng 8% số phút lệch dưới 0,25 điểm (data/ours/gwap-thu). SPY và GLD chưa đo."""
    if not points:
        return np.array([])
    w = np.arange(1.0, len(points) + 1) ** 1.5
    return np.cumsum(w * np.array([p for _, p in points], float)) / np.cumsum(w)


@lru_cache(4000)
def _frame_sd(at, s, k, gex_v, dex_v):
    """(strike, sigma x căn T) của một khung 0DTE, suy từ tỉ số DEX/GEX phía ngoài tiền; None nếu thiếu số.
    Phải lấy từng phút: IV cuối phiên cho mức khác hẳn (22/12/2026: chỉ 29% số phút ra cùng flip)."""
    k, g, d = (np.array(x) for x in (k, gex_v, dex_v))
    ok = (g > 1e3) & (d > 0)
    if ok.sum() < 4:
        return None
    ratio, kk, side = d[ok] / g[ok] / 100, k[ok], np.where(k[ok] >= s, 1.0, -1.0)
    lo, hi = np.full(len(kk), 1e-4), np.full(len(kk), 1.5)
    for _ in range(30):
        m = (lo + hi) / 2
        big = norm_cdf(side * (np.log(s / kk) / m + m / 2)) / np.maximum(gamma(s, kk, 1.0, m) * s, 1e-300) > ratio
        hi, lo = np.where(big, m, hi), np.where(big, lo, m)
    sd = (lo + hi) / 2
    good = (sd > 2e-4) & (sd < 1.49)
    return (kk[good], sd[good]) if good.any() else None


def frame_unit(frame, ks, s):
    """GEX USD của một hợp đồng 0DTE theo strike ở giá s, IV lấy từ khung của phút đó; 0 ngoài dải strike của khung."""
    if not frame:
        return np.zeros(len(ks))
    at, fs, k, tab, *_ = frame
    pick = lambda name: np.abs(np.where(k >= fs, *tab[name]))
    got = _frame_sd(at, fs, tuple(k), tuple(pick("gex")), tuple(pick("dex"))) if "dex" in tab else None
    if not got:
        return np.zeros(len(ks))
    return np.where((ks >= k[0]) & (ks <= k[-1]), 100 * gamma(s, ks, 1.0, np.maximum(np.interp(ks, *got), 1e-4)) * s * s * 0.01, 0)


def est_cell(frame, ks, s, calls, puts):
    """Phần cộng vào ô lưới GEX cho số hợp đồng 0DTE ước lượng: `calls` ở strike trên giá, `puts` ở strike từ giá trở xuống."""
    return frame_unit(frame, ks, s) * np.where(ks > s, calls, -puts)


def volume_est(ks, prices):
    """Số hợp đồng 0DTE cộng thêm ƯỚC LƯỢNG, luỹ kế từ 09:30: (phía call, phía put), mỗi cái là ma trận phút x strike.
    Mỗi phút cộng một lượng giảm theo khoảng cách từ strike tới giá phút đó, strike tròn nhiều hơn; trung bình của EST_CONFIGS.
    Chỉ dùng giá tới đúng phút đó. Phía nào áp dụng (ngoài tiền) do nơi gọi chọn theo giá đang xem."""
    s = np.asarray(prices, float)
    if not len(s):
        return np.zeros((0, len(ks))), np.zeros((0, len(ks)))
    fade = np.arange(1.0, len(s) + 1) ** -EST_FADE / (np.arange(1.0, 391) ** -EST_FADE).mean()
    away = np.abs(ks - s[:, None])
    call, put = np.zeros(away.shape), np.zeros(away.shape)
    for c, w, r5, r10, p in EST_CONFIGS:
        v = c * np.cumsum(np.exp(-away / w) * fade[:, None], 0) * np.where(ks % 10 == 0, r10, np.where(ks % 5 == 0, r5, 1))
        call, put = call + v, put + v * p
    return call / len(EST_CONFIGS), put / len(EST_CONFIGS)


def _dropped(ticker, day):
    """Phiên cũ mà API không còn giữ greek (nguồn giữ khoảng 10 phiên): chỉ còn thứ đã lưu trên đĩa, hỏi nữa cũng vô ích."""
    if not trtrade.over(day):
        return False
    try:
        return not any(d["date"] == day.isoformat() and d.get("gex") for d in trtrade._get("history", 300, ticker=ticker).get("days") or [])
    except SourceError:
        return False


def far_part(ticker, day, exps, until):
    """(giá lúc chụp, strike, GEX ròng) của các kỳ trtrade1 không trả riêng: bản gộp mọi kỳ trừ các kỳ trong `exps` lấy cùng mốc.
    Dùng bản gộp đầu tiên của phiên cho cả ngày, vì phần này gần như đứng yên (24/12/2026, strike 650: -369 triệu lúc 09:33, -351 triệu
    lúc 11:55). Chưa có thì trả None; lần gọi sau tìm tiếp từ mốc đang dở, mỗi lần tối đa 6 mốc 5 phút."""
    k = (ticker, day)
    if k in _far:
        return _far[k]
    left, lost = 6, _dropped(ticker, day)
    while left:
        ask = _far_at.get(k) or dt.datetime.combine(day, dt.time(9, 35), ET)
        if ask > until or ask.time() > dt.time(16):
            return None
        if lost and not _on_disk(ticker, day, ask, "all"):
            _far_at[k] = ask + dt.timedelta(minutes=5)
            continue
        left -= 1
        q = dict(ticker=ticker, date=day.isoformat(), minute=f"{ask:%H:%M}", expiry="all", band=trtrade.BAND)
        try:
            b = trtrade._get("gex", 600, **q)
            g = b["gex"]
        except SourceError as e:
            if not e.gone:
                return None
            g = {}
        if g.get("expiry") == "all" and g.get("data"):
            with ThreadPoolExecutor(4) as ex:
                part = list(ex.map(lambda e: _table(ticker, e, day, ask, 600), exps))
            if any(p is False for p in part):  # lỗi tạm thời: thiếu một kỳ thì phần còn lại sai, lần sau làm lại
                return None
            rows = {float(r[0]): (r[2] or 0) + (r[3] or 0) for r in g["data"]}
            at = trtrade._stamp(day, g["ts"])
            if all(abs(p[0] - at) <= 600 for p in part if p):
                for p in filter(None, part):
                    for x, v in zip(p[2], p[3]["gex"][0] + p[3]["gex"][1]):
                        if x in rows:
                            rows[x] -= v
                ks = np.array(sorted(rows))
                _far_sides[k] = float(g["spot"]), ks, _sides_left(b, ks, [p for p in part if p])
                _far[k] = float(g["spot"]), ks, np.array([rows[x] for x in ks])
                return _far[k]
        _far_at[k] = ask + dt.timedelta(minutes=5)
    return None


_whole, _whole_at, _whole_gate = {}, {}, threading.Lock()  # (mã, phiên) -> kết quả của far_whole; (mốc hỏi tiếp, kỳ còn thiếu, lúc được thử lại)


def far_whole(ticker, day, exps):
    """(giá, strike, {greek: (call, put)}, giờ chụp) của phần kỳ xa một phiên ĐÃ ĐÓNG CỬA, cho bảng Exposure trong Replay. Khác far_part ở hai chỗ:
    - Chỉ nhận mốc mà MỌI kỳ trong `exps` đều có bảng riêng. Kỳ nào lúc đó nguồn chưa trả thì nằm lại trong phần này và bị cộng hai lần: 09:35 các ngày
      11, 14, 15, 17/12/2026 phần kỳ xa thành gấp đôi. Heat Tracker vẫn dùng far_part: hệ số FAR_SHARE của nó dò trên chính số đó, đổi thì CR hơn mà PS kém.
    - 0DTE lấy khung cùng phút với bản gộp, vì gamma 0DTE đổi nhanh theo giá: ngày 11/12 bảng 09:40 trừ vào bản gộp 09:38, giá lệch 0,55 USD, đưa Put
      Support của All từ 640 xuống 620.
    Mỗi lần gọi tìm tối đa 8 mốc; chưa có thì None, lần sau tìm tiếp. Hết phiên vẫn không có thì nửa giờ sau mới tìm lại từ đầu."""
    k, open_at = (ticker, day), dt.datetime.combine(day, dt.time(9, 35), ET)
    with _whole_gate:
        if k in _whole:
            return _whole[k]
        ask, late, wait = _whole_at.get(k, (open_at, None, 0))
        if time.time() < wait:
            return None
        lost, left = _dropped(ticker, day), 8
        while left:
            if ask.time() > dt.time(16):
                _whole_at[k] = open_at, None, time.time() + 1800
                return None
            _whole_at[k] = ask, late, 0
            step = dt.timedelta(minutes=5)
            if lost and not _on_disk(ticker, day, ask, "all"):
                ask += step
                continue
            left -= 1
            if late and _table(ticker, late, day, ask, 600) is None:  # kỳ lần trước còn thiếu vẫn chưa có: khỏi hỏi cả chục kỳ kia
                ask += 3 * step
                continue
            try:
                b = trtrade._get("gex", 600, ticker=ticker, date=day.isoformat(), minute=f"{ask:%H:%M}", expiry="all", band=trtrade.BAND)
            except SourceError as e:
                if not e.gone:
                    return None
                b = {"gex": {}}
            g = b["gex"]
            if g.get("expiry") == "all" and g.get("data"):
                with ThreadPoolExecutor(4) as ex:
                    part = list(ex.map(lambda e: _table(ticker, e, day, ask, 600), exps))
                if any(p is False for p in part):
                    return None
                late = next((e for e, p in zip(exps, part) if p is None), None)
                at = trtrade._stamp(day, g["ts"])
                if late is None and all(abs(p[0] - at) <= 600 for p in part):
                    part = [_same_minute(ticker, day, at) or p if e == day else p for e, p in zip(exps, part)]
                    ks = np.array(sorted(float(r[0]) for r in g["data"]))
                    _whole[k] = float(g["spot"]), ks, _sides_left(b, ks, part), at
                    return _whole[k]
            ask += step
    return None


def _same_minute(ticker, day, at):
    """Khung 0DTE chụp cùng lúc với bản gộp (lệch không quá 90 giây), không có thì None."""
    try:
        f = min(trtrade.frames(ticker, day), key=lambda x: abs(x[0] - at))[:4]
    except (SourceError, ValueError):
        return None
    return f if abs(f[0] - at) <= 90 else None


def _sides_left(b, ks, part):
    """{greek: (call, put)} của bản gộp `b` trừ các kỳ trả riêng `part`, cùng dấu và đơn vị với trtrade.one_expiry; greek nào nguồn không trả thì bỏ."""
    out = {}
    for name in heat_greek.GREEKS:
        g = b.get("cex" if name == "chex" else name) or {}
        if not g.get("data") or any(name not in p[3] for p in part):
            continue
        flip, by = -1 if name in ("vex", "chex") else 1, float(b["gex"]["spot"]) if name == "chex" else 1.0
        rows = {float(r[0]): r for r in g["data"]}
        out[name] = tuple(np.array([(rows.get(x) or [0] * 4)[c] or 0 for x in ks], float) * w / by for c, w in ((2, 1), (3, flip)))
        for p in part:
            i = np.searchsorted(ks, p[2])
            ok = (i < len(ks)) & (ks[np.minimum(i, len(ks) - 1)] == p[2])
            for c in (0, 1):
                out[name][c][i[ok]] -= p[3][name][c][ok]
    return out


def _greek_groups(full, front, f0, frames, px, ends, rows):
    """Hai nhóm hợp đồng cho heat_greek.cells: các kỳ khác trong `full`, rồi 0DTE. `px`, `ends`: giá và lúc đóng của từng cột."""
    close = lambda e: dt.datetime.combine(dt.date.fromordinal(int(e)), dt.time(vol.EXPIRY_HOUR), ET).timestamp()
    left = lambda e: np.maximum(e - ends[:, None], 300) / vol.YEAR_S
    on = (full["exp"] != f0.toordinal()) & (full["oi"] > 0) & np.isfinite(full["iv"]) & (full["iv"] > .02)
    r = {n: full[n][on] for n in ("k", "sign", "oi", "iv", "exp", "ratio")}
    t = left(np.array([close(e) for e in np.unique(r["exp"])])[np.unique(r["exp"], return_inverse=True)[1]])
    groups = [heat_greek.features(rows, r["k"], r["sign"], r["oi"], r["iv"][None] * np.sqrt(t), t, px, r["ratio"], r["exp"] - f0.toordinal())]
    t0 = left(close(f0.toordinal()))
    fk = np.unique(front["k"])

    def fallback(ks, j):  # chưa có khung nào: OI và IV của bảng 0DTE
        put = [np.interp(ks, fk, _by_strike(front, front["oi"] * (front["sign"] == c), fk)) * np.isin(ks, fk) for c in (1, -1)]
        iv = np.interp(ks, fk, _by_strike(front, front["iv"] * (front["sign"] > 0), fk))
        return np.maximum(iv * math.sqrt(t0[j, 0]), 1e-4), *put

    got = [_frame_at(frames, e) for e in ends]
    if not any(got):
        got = [None] * len(ends)
        k0, m0 = fk, np.stack([fallback(fk, j)[0] for j in range(len(ends))])
        oi0 = np.stack([np.repeat(x[None], len(ends), 0) for x in fallback(fk, 0)[1:]])
    else:
        k0, m0, oi0 = heat_greek.zero_dte(got, _frame_sd, fallback)
    n = len(k0)
    groups.append(heat_greek.features(rows, np.tile(k0, 2), np.repeat([1.0, -1.0], n), np.concatenate(list(oi0), 1), np.tile(m0, 2), np.repeat(t0, 2 * n, 1), px, np.ones(2 * n), np.zeros(2 * n)))
    return groups


def greek_est(greek, scope, b, full, front, f0, frames, live, minutes, at, spot, ks, far, flow):
    """Bản ước lượng của DEX, VEX, CHEX, cùng dạng với phần `est` của GEX: ô, CR, PS, wall và flip từ heat_greek. Mức xét đúng 120 strike gần giá nhất như mẫu."""
    step, px = minutes * 60, np.array([x[4] for x in live], float)
    ends = np.array([x[0] + step for x in live], float)
    ends[-1] = min(ends[-1], max(at.timestamp(), live[-1][0] + 60))
    start = dt.datetime.combine(et(live[0][0]).date(), dt.time(9, 30), ET).timestamp()
    rows = nearest_rows(np.unique(np.concatenate([full["k"], front["k"], *(f[2] for f in frames)])), spot)
    pick = [heat_greek.GREEKS.index(greek)]
    def run(book, rows, own_far, parts=slice(None), vol_on=True):
        wide = None
        if own_far and greek in far[2]:
            wide = np.zeros((2, len(heat_greek.GREEKS), len(rows)))
            for c in (0, 1):
                wide[c, pick[0]] = np.interp(rows, far[1], far[2][greek][c]) * np.isin(rows, far[1])
        groups = _greek_groups(book, front, f0, frames, px, ends, rows)[parts]
        return heat_greek.cells(rows, groups, heat_greek.HS, px, heat_greek.day_part(ends, start, minutes), minutes, far=wide, pick=pick, flow=vol_on)[0]
    every = run(full, rows, bool(far))
    grid = every if scope == "all" and flow and np.array_equal(rows, ks) else run(b, ks, bool(far) and scope == "all", slice(1, None) if scope == "0dte" else slice(None), flow)
    need, hold, raw, out = max(1, math.ceil(HEAT_FLIP_HOLD / minutes)), [], [], {"flips": [], "walls": [], "grid": [vol._list(r, 0) for r in grid], "note": GREEK_EST_NOTE[greek]}
    for x, total in zip(live, np.cumsum(every, 0)):
        up, dn, _ = heat_levels(rows, total, x[4])
        turn = follow_turn(turns(rows, total), x[4], hold, need)
        raw.append(turn)
        out["flips"].append([x[0], vol._r(heat_flip(raw, x[4]), 2), vol._r(turn, 3)])
        out["walls"].append([x[0], up, dn])
    return out


def far_ready(ticker, day, exps, now):
    """Phần kỳ xa nếu đã tải xong, không thì None và tải ở nền (khoảng 20 lượt hỏi, một lần mỗi phiên). Chưa được thì một phút sau thử lại.
    Phiên cũ trong Replay thì chờ tải xong, tối đa 45 giây: số không được đổi giữa lúc đang so (17/12/2026 11:00, CR 670 rồi mới thành 680)."""
    k, job = (ticker, day), ("far", ticker, day)
    old = k not in _far and day < trtrade.session_day(ticker)
    def load():
        try:
            for _ in range(3 if old else 1):
                if far_part(ticker, day, exps, now):
                    break
        finally:
            _far_wait[k] = time.time() + 60
            _busy.discard(job)
    with _far_gate:
        if k not in _far and job not in _busy and time.time() >= _far_wait.get(k, 0):
            _busy.add(job)
            _far_job[k] = threading.Thread(target=load, daemon=True)
            _far_job[k].start()
    if old and hasattr(_far_job.get(k), "join"):  # bản chạy trong trình duyệt (pages/desk.py) không có luồng để chờ
        _far_job[k].join(45)
    return _far.get(k)


def heat_levels(ks, total, s):
    """(call walls, put walls, chỗ đổi dấu gần giá nhất) của Heat Tracker. `total` là GEX ròng mọi kỳ hạn cộng dồn từ
    09:30 qua các cột của khung đang mở, nên mức ở khung 1m và 5m khác nhau. Không giới hạn phía trên hay dưới giá.
    Chỗ đổi dấu ở đây chưa làm mượt, chưa xét khoảng cách: heat_flip làm hai việc đó."""
    x = turns(ks, total)
    return ranked(ks, total), ranked(ks, -total), float(x[np.argmin(np.abs(x - s))]) if len(x) else math.nan


def follow_turn(x, s, hold, need):
    """Chỗ đổi dấu mà flip đang theo. `x`: mọi chỗ đổi dấu của cột (turns), `s`: giá, `hold`: danh sách rỗng, hàm tự nhớ giữa các cột.
    Chỗ khác gần giá hơn phải đứng đó đủ `need` cột liền thì flip mới nhảy sang; chỗ đang theo biến mất, hoặc ra
    ngoài HEAT_FLIP_WINDOW quanh giá, thì nhảy ngay. Trên lưới của mẫu: khung 1m, 11 phiên không dùng để tìm quy tắc (20/11 tới 07/12/2026), need = 3 khớp 99,1% số phút; khung 5m, need = 1 khớp 234/234 cột (data/ours/flip-1m)."""
    if not len(x):
        return math.nan
    near = float(x[np.argmin(np.abs(x - s))])
    if hold:
        now, rival, run = hold
        stay = float(x[np.argmin(np.abs(x - now))])
        if abs(stay - now) <= 1 and near != stay and abs(stay - s) <= s * HEAT_FLIP_WINDOW:
            run = run + 1 if run and abs(near - rival) <= 1 else 1
            if run < need:
                hold[:] = stay, near, run
                return stay
    hold[:] = near, math.nan, 0
    return near


def heat_flip(raw, s):
    """Số flip hiện ở cột cuối. `raw` là chỗ đổi dấu của từng cột, `s` là giá. Trống khi chỗ đổi dấu của chính cột này cách
    giá quá HEAT_FLIP_WINDOW; cột trước bị trống vẫn được tính vào trung bình. Khớp mẫu 198/200 cột (16, 18, 21/12/2026).
    Đường vẽ thì khác: trung bình đối xứng 1-2-3-2-1 và không bao giờ ngắt, panel tự tính từ `raw` (flipPath)."""
    if not raw or not abs(raw[-1] - s) <= s * HEAT_FLIP_WINDOW:
        return math.nan
    got = [(v, w) for v, w in zip(raw[::-1], HEAT_FLIP_WEIGHTS) if not math.isnan(v)]
    return sum(v * w for v, w in got) / sum(w for _, w in got)


def _by_strike(b, g, ks):
    """Cộng GEX theo strike; ks phải được sắp tăng dần."""
    i = np.searchsorted(ks, b["k"])
    ok = (i < len(ks)) & (ks[np.minimum(i, len(ks) - 1)] == b["k"])
    return np.bincount(i[ok], weights=g[ok], minlength=len(ks))


def nearest_rows(ks, spot, n=HEAT_ROWS):
    """n strike gần giá nhất, xếp tăng dần."""
    return np.sort(ks[np.argsort(np.abs(ks - spot), kind="stable")[:n]])


def heat(ticker, scope="0dte", mode="live", minutes=5, greek="gex", session=None):
    """Lưới của phiên mới nhất, hoặc của phiên cũ `session` (cùng phép tính, số của đúng ngày đó). Lưới theo `greek`, `scope` và `mode`. CR, PS, wall 2, 3 và flip lấy từ chính `greek` đó, mọi kỳ hạn CỘNG DỒN từ 09:30 (heat_levels),
    không đổi theo `scope` và `mode`. Tính trên lưới GEX của mẫu, khung 5m, quy tắc khớp CR và PS 234/234 cột, flip
    198/200 cột (16, 18, 21/12/2026). Nhưng trtrade1 không có khối lượng 0DTE nên số của mình chỉ từ OI và CHƯA đạt 95% (docs/doi-chieu-heat-tracker.md).
    DEX, VEX, CHEX dùng nguyên quy tắc của GEX; CHEX KHÔNG đảo dấu như trang Exposure (exposure.greek_levels). Trên lưới của mẫu quy tắc này ra đúng
    455/456 số trong chú giải lúc 12:00 (38 phiên 02/11 tới 24/12/2026, bốn greek). Phần `est` của ba greek này từ greek_est, của GEX từ volume_est.
    GWAP est. chỉ có cho GEX."""
    if mode == "volume":
        raise SourceError(NO_VOLUME)
    full, _all, at, q = _book(ticker, "all", session=session)
    front, fexp, *_ = _book(ticker, "0dte", session=session)
    full, front = _plain(full), _plain(front)
    b, exps = (full, _all) if scope == "all" else (front, fexp) if scope == "0dte" else _book(ticker, scope, session=session)[:2]
    b = _plain(b) if b is not full and b is not front else b
    spot, today = q["spot"], q["day"]
    points, kept = trtrade.held(trtrade.spots(ticker, today))
    live = trtrade.bars(points, minutes)
    step = minutes * 60
    f0 = fexp[0]
    ks = nearest_rows(np.unique(b["k"]), spot)

    frames, why = _frames(ticker, today, f0)
    grid, flips, wall_path, raw, real = [], [], [], [], 0
    nowf = front["vol"]
    fks = np.unique(np.concatenate([front["k"], *(f[2] for f in frames)]))
    if b is front:
        ks = nearest_rows(fks, spot)
    show = np.searchsorted(fks, ks)
    sum_ks = np.unique(np.concatenate([full["k"], fks]))
    total = np.zeros(len(sum_ks))
    need, hold, hold2 = max(1, math.ceil(HEAT_FLIP_HOLD / minutes)), [], []
    minute_at = np.array([t for t, _ in points])
    wants_far = ticker in FAR_TICKERS and bool(points)
    far = far_ready(ticker, today, _all, dt.datetime.now(ET)) if wants_far else None
    no_far = wants_far and not far
    if greek != "gex":  # số chính của DEX, VEX, CHEX không cộng kỳ xa; chỉ bản ước lượng (greek_est) dùng, vì cộng nguyên thì sai hơn
        far = None
    far_net = np.interp(sum_ks, far[1], far[2]) * np.isin(sum_ks, far[1]) if far else np.zeros(len(sum_ks))
    far_sum = np.zeros(len(sum_ks))
    guess = volume_est(sum_ks, [p for _, p in points]) if greek == "gex" and ticker in EST_TICKERS and f0 == today and points else None
    total2, raw2, est = np.zeros(len(sum_ks)), [], {"flips": [], "walls": [], "grid": [], "note": EST_NOTE} if guess else None
    for j, x in enumerate(live):
        # Nến cuối chưa đóng: dùng giờ của số mới nhất, nhưng không sớm hơn đầu nến.
        last = j == len(live) - 1
        end = x[0] + step
        fr = _frame_at(frames, end)
        when = et(fr[0] if fr else max(at.timestamp(), x[0]) if last else end)
        px = x[4]
        real += fr is not None
        if b is front:
            fl = front_sides(front, f0, fks, px, when, nowf, "live", fr)
            c, p = fl if mode == "live" and greek == "gex" else front_sides(front, f0, fks, px, when, nowf, mode, fr, greek)
            cell = (c + p)[show]
        else:  # cùng cách tính với các mức bên dưới: kỳ 0DTE lấy từ khung của phút đó, các kỳ khác từ OI
            gk, gc, gp = both = _all_sides(b, front, f0, px, when, fr, greek, nowf, mode)
            cell = np.zeros(len(ks))
            at_k = np.searchsorted(ks, gk)
            on = (at_k < len(ks)) & (ks[np.minimum(at_k, len(ks) - 1)] == gk)
            cell[at_k[on]] = (gc + gp)[on]
        grid.append(vol._list(cell, 0))
        ak, ac, ap = both if b is full and mode == "live" else _all_sides(full, front, f0, px, when, fr, greek, nowf)
        total[np.searchsorted(sum_ks, ak)] += ac + ap
        far_sum += far_net * (px / far[0]) ** 2 if far else 0
        up, dn, _ = heat_levels(sum_ks, total + FAR_SHARE * far_sum, px)
        turn = follow_turn(turns(sum_ks, total), px, hold, need)
        raw.append(turn)
        flips.append([x[0], vol._r(heat_flip(raw, px), 2), vol._r(turn, 3)])  # [giờ, số hiện ra, chỗ đổi dấu chưa làm mượt]
        wall_path.append([x[0], up, dn])
        if est:  # cùng cách tính mức, cộng thêm khối lượng ước lượng ở phía ngoài tiền; số chính ở trên không đổi. Chỉ GEX: cộng vào ô DEX, VEX, CHEX thì lệch mẫu hơn (đo 23/12)
            m = int(np.searchsorted(minute_at, end)) - 1
            total2[np.searchsorted(sum_ks, ak)] += ac + ap
            total2 += frame_unit(fr, sum_ks, px) * np.where(sum_ks > px, guess[0][m], -guess[1][m])
            est["grid"].append(vol._list(cell + est_cell(fr, ks, px, *(np.interp(ks, sum_ks, v[m]) for v in guess)), 0))
            up, dn2, _ = heat_levels(sum_ks, total2 + FAR_SHARE * far_sum, px)
            # Có kỳ xa thì put wall giữ số chính (8 phiên: PS 90%, dùng ước lượng còn 73%); không có thì ước lượng vẫn hơn (5 phiên: 73 so với 56%).
            dn = dn if far else dn2
            turn = follow_turn(turns(sum_ks, total2), px, hold2, need)
            raw2.append(turn)
            est["flips"].append([x[0], vol._r(heat_flip(raw2, px), 2), vol._r(turn, 3)])
            est["walls"].append([x[0], up, dn])
    if greek != "gex" and ticker in EST_TICKERS and f0 == today and points and live:
        est = greek_est(greek, scope, b, full, front, f0, frames, live, minutes, at, spot, ks, _far_sides.get((ticker, today)), mode == "live")
    gwaps = [[x[0], None] for x in live]  # GWAP cần khối lượng từng hợp đồng (hàm gwap)
    mean = gwap_est(points)
    # GWAP của mẫu đổi theo greek, còn đường ước lượng mới đo với GWAP của GEX: greek khác thì để trống.
    gwaps_est = [[x[0], vol._r(mean[i - 1], 2) if i and greek == "gex" else None] for x in live for i in [int(np.searchsorted(minute_at, x[0] + step))]]

    gwap_note = "đường GWAP est. là ước lượng từ giá, trên QQQ lệch trung bình khoảng 2 điểm" if greek == "gex" else f"GWAP est. chỉ làm cho GEX, nên {greek.upper()} để trống"
    greek_note = None if greek == "gex" else f"{greek.upper()}: {GREEK_EST_NOTE[greek]}" if est else f"CR, PS, wall và flip của {greek.upper()} chỉ tính từ OI, lệch nhiều so với Quantdecay"
    fr = frames[-1] if frames else None
    allk, call, put = _all_sides(full, front, f0, spot, at, fr, "gex")
    net = call + put
    return {
        "ticker": ticker, "session": today.isoformat(), "spot": vol._r(spot, 2), "scope": scope, "mode": mode, "greek": greek, "minutes": minutes,
        "unit": "usd",
        "option_time": at.isoformat(timespec="seconds"), "expiries": [e.isoformat() for e in exps],
        "levels": {"call_walls": wall_path[-1][1], "put_walls": wall_path[-1][2], "flip": flips[-1][1],
                   "gwap": None,
                   "net_gex": vol._r(net.sum(), 0), "gross_gex": vol._r(np.abs(call).sum() + np.abs(put).sum(), 0)},
        **coverage(q), "source": "trtrade1", "source_note": "; ".join(x for x in (why, MATCH_NOTE if greek == "gex" and ticker in EST_TICKERS else None, lack_note(q), NO_FAR if no_far else None, f"trtrade1 không có ảnh ở {len(kept)} phút, giữ số của phút liền trước" if kept and minutes == 1 else None, OLD_IV if q.get("guess") else None, greek_note, f"{NO_VOLUME}, nên không có GWAP; {gwap_note}") if x),
        "gex_time": et(fr[0]).isoformat(timespec="seconds") if fr else at.isoformat(timespec="seconds"),
        "volume_time": None, "realtime_columns": real, "held_minutes": kept,
        "strikes": vol._list(ks, 2), "times": [x[0] for x in live], "grid": grid,
        "flips": flips, "gwaps": gwaps, "gwaps_est": gwaps_est, "walls": wall_path, "est": est, "odd_oi": [],
        "candles": [[x[0], *(vol._r(v, 2) for v in x[1:])] for x in live],
        "profile": [[vol._r(k, 2), vol._r(v, 0)] for k, v in zip(allk, net) if abs(k - spot) <= spot * 0.05],
    }


def _all_sides(full, front, f0, spot, at, frame, name, volume=None, mode="live"):
    """(strikes, call, put) của mọi kỳ hạn: kỳ 0DTE theo front_sides, các kỳ khác theo OI suy ra.
    `volume` là khối lượng 0DTE tới lúc đó; bỏ trống thì lấy cả phiên."""
    ks = np.unique(np.concatenate([full["k"], front["k"], frame[2] if frame else []]))
    rest = full["oi"] * (full["exp"] != f0.toordinal())
    c, p = sides(full, unit(name, full, spot, _years(full["exp"], at)) * rest, ks)
    fc, fp = front_sides(front, f0, ks, spot, et(frame[0]) if frame else at,
                         front["vol"] if volume is None else volume, mode, frame, name)
    return ks, c + fc, p + fp
