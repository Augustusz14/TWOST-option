"""Dữ liệu cho trang Exposure và các lớp trên chart: GEX/DEX/VEX/CHEX theo strike, mặt 3D, OI x IV, EOD levels, nến.

Quy ước suy từ số Quantdecay hiển thị ngày 21/12/2026 (data/quantdecay/exposure-2026-12-21.json):
  GEX  = dấu x N x 100 x gamma x S^2 x 1%          call dương, put âm, USD mỗi 1% giá
  DEX  = N x 100 x delta x S                       delta có dấu của người giữ, USD
  VEX  = N x 100 x vanna x S x 1%                  không đảo dấu cho put, USD mỗi 1 điểm vol
  CHEX = N x 100 x charm / 365                     không đảo dấu cho put, số cổ phiếu delta mỗi ngày
N là số hợp đồng "live" của server/gex.py.
"""
import datetime as dt
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import gex, model, pricing as px, trtrade, volatility as vol
from .base import EARLY, ET, SourceError, et

GREEKS = ("gex", "dex", "vex", "chex")
RAW = ("gamma", "delta", "vega", "vanna", "charm", "iv")
ROWS = 51
REACH = 0.2  # các cột gửi về: strike cách giá không quá 20%. Chart của mẫu có thanh ở mọi strike từ 515 tới 769 khi giá 650,67 (đọc Replay 17/12/2026); trang Exposure chỉ vẽ ROWS cột gần giá
# GEX của các kỳ sau 0DTE khi phiên đang mở (data/ours/exposure-thu, vòng 21-76). LIVE_RATE: lãi suất của forward mẫu.
# SECOND: ở strike bội số 5 của kỳ thứ Sáu, mẫu có thêm một gamma phi((K-F)/s)/s, F là forward của chính kỳ đó. Bề rộng s tuỳ số nấc 5 điểm giữa strike và
# khoảng [5 sàn(giá/5), +5] đang chứa giá: (các nấc phía dưới, các nấc phía trên), nấc 0 là hai đầu khoảng, xa hơn nữa thì kéo dài bằng bước cuối.
# trtrade1 không có số nào sinh ra s nên bộ số này học từ mẫu ngày 23/12/2026, rồi giữ nguyên để chấm ngày 24/12 (5 lượt, 22:50 tới 00:30 giờ máy):
#   QQQ kỳ từ LIVE_DAYS ngày, n=30: CR 29, PS 30, flip 29, wall 29, từng strike 98%.   SPY, n=29: cả bốn mức 29, từng strike 93%.
# Mới đo khi QQQ ở 670-683 và SPY ở 728-741 (hai ngày), và nấc thứ tư phía dưới của SPY (10.3) là nội suy.
# LIVE_DAYS: từ kỳ mấy ngày thì dùng live_gex. QQQ dùng cho cả kỳ 1-7 ngày dù chưa qua 95%, vì cùng đầu vào thì không mức nào kém cách cũ (23 và 24/12, n=64:
#   CR 56, PS 64, flip 51, wall 50; cách cũ 51, 64, 50, 38). Riêng ngày để riêng 24/12 (n=36) thì bốn mức gần như bằng nhau, 30/36/35/30 so với 29/36/35/29, chỉ
#   từng strike là hơn rõ: 38% lên 47% ở 20 bảng định trước. SPY kỳ 1-7 ngày giữ cách cũ: CR và wall hơn, nhưng PS kém đi (27 so với 33 trên 40).
# ALL_LIVE: mã mà All cộng theo _live_all dù chưa qua 95%, vì hơn hẳn cách cũ. SPY không bật: CR và wall kém cách cũ (3 so với 5 trên 5 lượt).
# est=1 (nút người dùng tự bật, mặc định TẮT): 0DTE và All của QQQ cộng thêm khối lượng 0DTE ƯỚC LƯỢNG từ đường giá (gex.volume_est, bộ số học 08 tới 22/12, không
#   chỉnh lại). Chỉ GEX, chỉ lúc phiên mở. Chấm 23 và 24/12, 16 lượt
#   (data/ours/exposure-thu, vòng 86-90): All flip 11, không cộng thì 6; 0DTE CR 6, PS 4, flip 10, wall 6, không cộng thì 4, 1, 4, 4. Kỳ 1-7 ngày cộng vào không hơn.
#   Phần hơn của All chỉ từ một ngày: flip 23/12 từ 0 lên 7 trên 7, còn 24/12 từ 6 xuống 4 trên 9; từng strike thì hơn ở cả hai ngày. Có phiên mới thì chấm lại.
LIVE_RATE = 0.047
SECOND = {"QQQ": ((3.2, 6.25, 8.64, 10.8, 12.7), (3.67, 6.43, 8.85, 11.1, 13.8)),
          "SPY": ((3.31, 6.0, 8.29, 10.3, 12.3), (3.72, 7.48, 11.5, 14.8))}
LIVE_DAYS = {"QQQ": 1, "SPY": 8}
ALL_LIVE = ("QQQ",)
_SCORE = "chưa đạt 95% so với Quantdecay. Đo lúc phiên mở, {}: Call Resistance {}, Put Support {}, Gamma Flip {}, Gamma Wall và peak {}"
# Câu ghi trên tool cho GEX lúc phiên mở, theo (mã, nhóm kỳ hạn). Số là của đúng cách đang chạy, đo trên dữ liệu đã lưu: v90_sosanh.py (23 và 24/12/2026, trong đó
# SECOND học từ 23/12 nên ngày đó không phải phiên để riêng cho kỳ sau 0DTE), riêng SPY All và kỳ từ 8 ngày lấy từ bản khoá trước 24/12 (cham_nac.py).
NOTES = {("QQQ", "all"): "QQQ, All expiries: " + _SCORE.format("16 lượt trong 2 ngày", "15/16", "15/16", "6/16", "15/16"),
         ("QQQ", "0dte"): "QQQ, 0DTE: " + _SCORE.format("16 lượt trong 2 ngày", "4/16", "1/16", "4/16", "4/16"),
         ("QQQ", "near"): "QQQ, kỳ 1 đến 7 ngày: " + _SCORE.format("64 bảng trong 2 ngày", "56/64", "64/64", "51/64", "50/64"),
         ("QQQ", "far"): "QQQ, kỳ từ 8 ngày: trên 95% so với Quantdecay ở phiên để riêng 24/12/2026 (30 bảng): 29, 30, 29, 29",
         ("SPY", "all"): "SPY, All expiries: " + _SCORE.format("5 lượt ngày 24/12", "5/5", "0/5", "3/5", "5/5"),
         ("SPY", "0dte"): "SPY, 0DTE: " + _SCORE.format("11 lượt trong 2 ngày", "10/11", "1/11", "3/11", "10/11"),
         ("SPY", "near"): "SPY, kỳ 1 đến 7 ngày: " + _SCORE.format("40 bảng trong 2 ngày", "20/40", "33/40", "30/40", "19/40"),
         ("SPY", "far"): "SPY, kỳ từ 8 ngày: trên 95% so với Quantdecay ở phiên để riêng 24/12/2026 (29 bảng): 29, 29, 29, 29"}
# Cùng 16 lượt, khi nút ước lượng khối lượng đang bật và thật sự có cộng.
_EST = "đang cộng khối lượng 0DTE ước lượng từ đường giá, "
EST_NOTES = {"all": f"QQQ, All expiries: {_EST}" + _SCORE.format("16 lượt trong 2 ngày", "15/16", "15/16", "11/16", "15/16")
             + ". Phần hơn của Gamma Flip chỉ từ ngày 23/12 (0 lên 7 trên 7); ngày 24/12 giảm từ 6 xuống 4 trên 9",
             "0dte": f"QQQ, 0DTE: {_EST}" + _SCORE.format("16 lượt trong 2 ngày", "6/16", "4/16", "10/16", "6/16")}
CLOSED_NOTE = ("Số lúc phiên đã đóng cửa chưa đạt 95% so với Quantdecay: từng kỳ hạn của QQQ, 42 bảng của bốn phiên để riêng, Call Resistance 36, "
               "Put Support 36, Gamma Flip 33, Gamma Wall 35")
# Bảng Replay (at_open), chấm bằng chính hàm đang chạy với 12 phiên QQQ 09 tới 24/12/2026: (nhóm kỳ, số bảng) rồi CR, PS, flip, wall đúng theo từng greek.
# All của ba phiên 09, 10, 11/12 thiếu phần kỳ xa vì nguồn đã bỏ phiên trước; chín phiên có đủ: GEX 35/36, DEX 32/36, VEX 31/36, CHEX 32/36.
_OPEN = {("all", "All expiries", 12): {"gex": (12, 9, 11, 9), "dex": (9, 9, 12, 9), "vex": (10, 8, 11, 9), "chex": (11, 12, 11, 9)},
         ("0dte", "0DTE", 12): {"gex": (12, 12, 10, 12), "dex": (11, 8, 11, 10), "vex": (11, 12, 12, 10), "chex": (11, 12, 12, 11)},
         ("near", "kỳ 1 đến 7 ngày", 55): {"gex": (53, 47, 52, 51), "dex": (45, 48, 53, 48), "vex": (47, 47, 52, 44), "chex": (48, 49, 50, 47)},
         ("far", "kỳ từ 8 ngày", 58): {"gex": (56, 57, 57, 57), "dex": (56, 58, 58, 58), "vex": (53, 55, 56, 52), "chex": (55, 57, 47, 53)}}
OPEN_NOTES = {("QQQ", g, k): f"QQQ, {name}, {k.upper()}: khớp {100 * sum(v) / 4 / n:.0f}% với Quantdecay trong Replay ({n} bảng, 12 phiên): Call Resistance {v[0]}, "
                             f"Put Support {v[1]}, Flip {v[2]}, Wall {v[3]}" for (g, name, n), by in _OPEN.items() for k, v in by.items()}
GREEK_NOTE = "DEX, VEX, CHEX: chưa đạt 95% so với Quantdecay. Mới có 12 bảng Exposure để so (21 và 23/12/2026)"
INTERVALS = {"1m": 1, "3m": 3, "5m": 5, "15m": 15, "30m": 30, "1h": 60, "4h": 240, "D": "D", "W": "W"}


def greeks(f, k, t, sigma, call):
    """Greeks một option trên forward f, t theo năm. charm là thay đổi delta mỗi năm khi thời gian trôi tới."""
    sd = sigma * np.sqrt(t)
    d1 = np.log(f / k) / sd + 0.5 * sd
    d2 = d1 - sd
    pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    nd1 = px.norm_cdf(d1)
    return {"gamma": pdf / (f * sd), "delta": np.where(call, nd1, nd1 - 1), "vega": f * pdf * np.sqrt(t) * 0.01,
            "vanna": -pdf * d2 / sigma, "charm": pdf * d2 / (2 * t), "iv": sigma}


def amounts(greek, b, n, s, t):
    """Exposure từng hợp đồng."""
    if greek == "gex":
        return gex.contract_gex(b, n, s, t)
    g = greeks(s * b["ratio"], b["k"], t, b["iv"], b["sign"] > 0)
    return {"dex": n * 100 * g["delta"] * s, "vex": n * 100 * g["vanna"] * s * 0.01, "chex": n * 100 * g["charm"] / 365}[greek]


def _split(b, v, ks):
    """Cộng theo strike, tách call và put."""
    i = np.searchsorted(ks, b["k"])
    c = b["sign"] > 0
    return (np.bincount(i[c], weights=v[c], minlength=len(ks)), np.bincount(i[~c], weights=v[~c], minlength=len(ks)))


def _levels(ks, net, s):
    """Mức GEX của trang Exposure. CR = GEX ròng dương lớn nhất, PS = âm nhất, KHÔNG giới hạn theo phía giá: mẫu có lúc ghi
    CR dưới giá (11/12: 639, giá 640,22) và PS trên giá (10, 11, 14, 15/12), quy tắc theo phía không ra được các số đó."""
    i, j = (int(np.argmax(net)), int(np.argmin(net))) if len(ks) else (None, None)
    return {"call_resistance": float(ks[i]) if len(ks) and net[i] > 0 else None,
            "put_support": float(ks[j]) if len(ks) and net[j] < 0 else None,
            "gamma_flip": vol._r(gex.flip(ks, net, s), 2), "gamma_wall": float(ks[np.argmax(np.abs(net))]) if len(ks) else None}


def greek_levels(ks, net, s, greek):
    """Mức theo greek đang chọn, như trục của trang Exposure mẫu đổi nhãn theo greek (VANNA FLIP, CHARM WALL...). Mọi greek dùng chung quy tắc
    của GEX (_levels), riêng CHEX đổi dấu: CR là strike âm nhất, PS là strike dương nhất.
    Trước 25/12/2026 DEX, VEX, CHEX chỉ nhận CR từ giá trở lên, PS từ giá trở xuống. Mẫu không vậy: DEX ngày 23/12 giá 670, CR 660 và PS 695. Trên số
    trtrade1 cùng lúc (3 bảng DEX), CR, PS, wall đúng 0/3 với quy tắc cũ, 3/3 với quy tắc này (data/ours/exposure-thu/v85_peak.py); EOD levels của mẫu, 5 phiên
    16-23/12: DEX CR, PS, flip, wall từ 0, 0, 4, 0 lên 3, 1, 4, 2, còn VEX và CHEX 12 bảng ra giống hệt. Flip trong 0,684% cho ba greek này là lấy
    theo GEX: chưa có lượt đọc nào phân biệt được với cửa sổ 1,5% cũ."""
    lv = _levels(ks, -net if greek == "chex" else net, s)
    return {"call_resistance": lv["call_resistance"], "put_support": lv["put_support"], "flip": lv["gamma_flip"], "wall": lv["gamma_wall"]}


def _balance(call, put):
    """DEALER BALANCE theo greek đang chọn: tổng phần dương của chân call, tổng phần âm của chân put, chỉ trên các
    strike đang vẽ. Kỳ 2026-12-23, cộng trên đúng trục của mẫu (647–740): GEX 424/−137 so với 429/−142 triệu,
    DEX 935/−169 so với 972/−171 triệu, VEX 12,5/−8,9 so với 12,7/−10,5 triệu, CHEX 57K/−1,0K so với 53K/−1K."""
    return [vol._r(call[call > 0].sum(), 0), vol._r(put[put < 0].sum(), 0)]


def _pick(b, mask):
    return {k: v[mask] for k, v in b.items()}


def _load(ticker):
    b, exps, at, q = gex._book(ticker, "all", dead=False)
    s, front = q["spot"], exps[0]
    return b, exps, at, s, front, gex.contracts(b, s, b["vol"], "live", front), gex._years(b["exp"], at)


def _expiry(exps, exp):
    if exp == "all":
        return None
    try:
        d = dt.date.fromisoformat(exp)
    except ValueError:
        d = None
    if d not in exps:
        raise ValueError("exp phải là all hoặc một ngày đáo hạn đang có")
    return d


def _realtime(ticker, exp, front, day):
    """(khung trtrade1, None) hoặc (None, lý do). exp None nghĩa là mọi kỳ hạn."""
    want = exp or front
    if want == front and front == day:
        frames, why = gex._frames(ticker, day, front)
        return (frames[-1] if frames else None), why
    # Kỳ khác, hoặc kỳ gần nhất sau giờ đóng cửa (kỳ ngày mai): OI của trtrade1 theo đúng kỳ đó.
    try:
        return trtrade.one_expiry(ticker, want, day, trtrade.ask_time(day)), None
    except SourceError as e:
        return None, str(e)


def _open(day, now=None):
    """Phiên `day` đang mở. Sau giờ đóng cửa mẫu bật tắt gamma thứ hai theo từng kỳ, không đoán được, nên lúc đó giữ số trtrade1."""
    now = now or dt.datetime.now(ET)
    return now.date() == day and dt.time(9, 30) <= now.time() < dt.time(13 if day.isoformat() in EARLY else 16)


def _live_on(ticker, day, want, now=None):
    """Có dùng live_gex cho kỳ `want` không (None là mọi kỳ)."""
    return ticker in SECOND and want is not None and (want - day).days >= LIVE_DAYS[ticker] and _open(day, now)


def _weekly(e, listed):
    """Kỳ thứ Sáu, hoặc thứ Năm khi thứ Sáu nghỉ lễ (nguồn không có kỳ ngày hôm sau)."""
    return e.weekday() == 4 or e.weekday() == 3 and e + dt.timedelta(1) not in listed


def second_width(ticker, k, s):
    """Bề rộng của gamma thứ hai ở strike `k` khi giá là `s` (SECOND)."""
    down, up = SECOND[ticker]
    low = math.floor(s / 5) * 5
    reach = lambda n, w: np.interp(n, np.arange(len(w)), w) + np.maximum(n - len(w) + 1, 0) * (w[-1] - w[-2])
    return np.where(k <= low, reach((low - k) / 5, down), reach((k - low - 5) / 5, up))


def second_gamma(ticker, k, f, s):
    """Gamma thứ hai của mẫu ở strike bội số 5, 0 ở strike khác."""
    sd = second_width(ticker, k, s)
    return np.where(k % 5 == 0, np.exp(-0.5 * ((k - f) / sd) ** 2) / (sd * math.sqrt(2 * math.pi)), 0)


def live_gex(ticker, frame, smile, s, t, weekly):
    """(call, put) GEX của một kỳ sau 0DTE theo cách của mẫu, trên strike của `frame` (trtrade.one_expiry).
    trtrade1 tính gamma với forward = giá và chụp các kỳ này khoảng 10 phút một lần. Ở đây: giữ giá quyền chọn, giải lại IV với
    forward = giá x exp(LIVE_RATE t), tính gamma ở giá mới nhất `s`, rồi cộng gamma thứ hai nếu là kỳ thứ Sáu."""
    _, s0, k, tab = frame
    grow = math.exp(LIVE_RATE * t)
    v, f = np.interp(k, *smile), s * grow
    base = gex.gamma(s0, k, t, v) * s0 * s0
    near, out = np.abs(k - f) < 12, []
    for amount, call in zip(tab["gex"], (True, False)):
        with np.errstate(all="ignore"):
            g = gex.gamma(f, k, t, px.implied_vol(px.black_price(s0, k, t, v, call), s0 * grow, k, t, call))
            up, plain = g * s * s / base, g / gex.gamma(f, k, t, v)
            side = np.nanmedian(plain[near]) if np.isfinite(plain[near]).any() else 1.0
            more = side * second_gamma(ticker, k, f, s) * s * s / base if weekly else np.zeros(len(k))
        up = np.where(np.isfinite(up) & (up < 5), up, (s / s0) ** 2)
        out.append(amount * (up + np.where(np.isfinite(more) & (more < 50), more, 0)))
    return out


def _live_table(ticker, day, e, frame, s, at):
    """(strikes, call, put) GEX của một kỳ theo live_gex; None khi mặt IV của trtrade1 chưa có kỳ đó."""
    smiles = trtrade.session_surface(ticker, day)["points"]
    if not frame or e not in smiles:
        return None
    t = float(gex._years(np.array([float(e.toordinal())]), at)[0])
    return frame[2], *live_gex(ticker, frame, smiles[e], s, t, _weekly(e, smiles))


_rest = {}  # mã -> (phiên, strike, call, put) của phần kỳ xa lấy được gần nhất


def _rest_part(ticker, day, ask, used):
    """(strike, call, put) GEX của các kỳ trtrade1 không trả riêng: bản gộp mọi kỳ trừ các bảng `used` và khung 0DTE cùng giờ.
    Có lúc nguồn không còn bản gộp ở mốc đang hỏi (404): giữ phần lấy được gần nhất trong phiên; chưa có lần nào thì lùi tối đa 6 mốc
    5 phút, vẫn không có thì None."""
    r = {}
    for back in range(1 if _rest.get(ticker, (None,))[0] == day else 6):
        minute = f"{ask - dt.timedelta(minutes=5 * back):%H:%M}"
        try:
            r = trtrade._get("gex", 300, ticker=ticker, date=day.isoformat(), minute=minute, expiry="all", band=trtrade.BAND)["gex"]
            break
        except SourceError as e:
            if not e.gone:  # lỗi tạm thời: lần gọi sau hỏi lại, không dồn thêm lượt
                break
    if r.get("expiry") == "all" and r.get("data"):
        d = {x[0]: x for x in r["data"]}
        ks = np.array(sorted(d), float)
        left = [np.array([d[k][c] or 0 for k in ks], float) for c in (2, 3)]
        for f in [*used, *[f for f in trtrade.frames(ticker, day) if f"{et(f[0]):%H:%M}" <= r["ts"]][-1:]]:
            i = np.searchsorted(ks, f[2])
            ok = (i < len(ks)) & (ks[np.minimum(i, len(ks) - 1)] == f[2])
            for side, v in zip(left, f[3]["gex"]):
                side[i[ok]] -= v[ok]
        _rest[ticker] = day, ks, *left
    kept = _rest.get(ticker)
    return kept[1:] if kept and kept[0] == day else None


def _live_all(ticker, day, s, at, front_b, frame):
    """(strikes, call, put) GEX của mọi kỳ lúc phiên mở: 0DTE như front_sides, từng kỳ sau theo live_gex, cộng phần kỳ xa thô.
    None khi chưa có phần kỳ xa: thiếu nó thì Put Support lệch hẳn, thà giữ cách cũ."""
    smiles, ask = trtrade.session_surface(ticker, day)["points"], trtrade.ask_time(day)
    ask -= dt.timedelta(minutes=ask.minute % 5)
    exps = [e for e in smiles if e >= day][:gex.SCOPES["all"]]  # cùng danh sách và mốc giờ với gex._book, nên không tải thêm bảng nào
    have = [(e, f) for e, f in zip(exps, gex._all_tables(ticker, exps, day, ask)) if f and e > day]
    rest = _rest_part(ticker, day, ask, [f for _, f in have])
    if rest is None:
        return None
    k0 = np.unique(np.concatenate([front_b["k"], frame[2] if frame else []]))
    parts = [_live_table(ticker, day, e, f, s, at) for e, f in have]
    parts += [(k0, *gex.front_sides(front_b, day, k0, s, et(frame[0]) if frame else at, front_b["vol"], "live", frame, "gex")), rest]
    ks = np.unique(np.concatenate([x[0] for x in parts]))
    call, put = np.zeros(len(ks)), np.zeros(len(ks))
    for k, c, p in parts:
        i = np.searchsorted(ks, k)
        call[i] += c
        put[i] += p
    return ks, call, put


def _group(want, day):
    """Nhóm kỳ hạn dùng để chấm: all, 0dte, near (1-7 ngày), far (từ 8 ngày)."""
    n = None if want is None else (want - day).days
    return "all" if n is None else "0dte" if n <= 0 else "near" if n < 8 else "far"


def _with_est(ticker, day, s, frame, table):
    """`table` (strikes, call, put) GEX có 0DTE bên trong, cộng khối lượng 0DTE ước lượng từ đường giá tới lúc này (gex.volume_est).
    Không có gì để cộng thì trả lại đúng `table`, để nơi gọi biết là số chưa đổi."""
    ks, call, put = table
    prices = [p for _, p in trtrade.held(trtrade.spots(ticker, day))[0]]
    if not frame or not prices:
        return table
    calls, puts = (v[-1] for v in gex.volume_est(ks, prices))
    add = gex.est_cell(frame, ks, s, calls, puts)
    if not np.any(add):
        return table
    return ks, call + np.maximum(add, 0), put + np.minimum(add, 0)


def _round_ratio(one, frame, s):
    """GEX trtrade1 là gamma thường, nên nhân theo tỉ lệ phần hiệu chỉnh ở strike tròn (gex.round_gamma).
    Heat Tracker bỏ hiệu chỉnh này (gex._plain) còn Exposure giữ, vì số đo khác nhau. Trang Exposure của mẫu, 21/12/2026 18:50, lệch ở
    strike bội số 5 khi bật / tắt: SPY kỳ 10 ngày 34% / 62%, SPY 25 ngày 39% / 70%, QQQ 3 ngày 50% / 51%. Vẫn lệch nhiều: chưa phải công thức đúng.
    QQQ đã bỏ ngày 23/12/2026 vì chấm trên nhiều phiên thì các mức kém đi (gex.ROUND_TICKERS)."""
    ks, out = frame[2], np.ones(len(frame[2]))
    if not one["round"].any():
        return out
    k, i = np.unique(one["k"], return_index=True)
    t = gex._years(one["exp"][i], et(frame[0]))
    f = s * one["ratio"][i]
    up = 1 + gex.round_gamma(f, k, one["round"][i]) / np.maximum(gex.gamma(f, k, t, one["iv"][i]), 1e-9)
    j = np.searchsorted(k, ks)
    ok = (j < len(k)) & (k[np.minimum(j, len(k) - 1)] == ks)
    out[ok] = up[j[ok]]
    return out


def exposure(ticker, greek="gex", exp="all", est=False):
    """Greek theo strike của phiên mới nhất. Sang ngày mới thì kỳ đã đáo hạn không còn trong tổng.
    est: cộng khối lượng 0DTE ước lượng vào GEX của 0DTE và All (chỉ gex.EST_TICKERS, lúc phiên mở); mặc định không cộng."""
    full, exps, at, q = gex._book(ticker, "all", dead=False)
    front_b, fexp, *_ = gex._book(ticker, "0dte", dead=False)
    s, front, day = q["spot"], fexp[0], q["day"]
    want = _expiry(exps, exp)
    fr, why = _realtime(ticker, want, front, day)
    fr0 = fr if want is None or want == front else _realtime(ticker, front, front, day)[0]
    live = _live_table(ticker, day, want, fr, s, at) if _live_on(ticker, day, want) else None
    if want is None and ticker in ALL_LIVE and front == day and _open(day):
        live = _live_all(ticker, day, s, at, front_b, fr)

    def table(name, e, frame):
        if e is None:
            return gex._all_sides(full, front_b, front, s, at, frame, name)
        if e == front:
            ks = np.unique(np.concatenate([front_b["k"], frame[2] if frame else []]))
            return ks, *gex.front_sides(front_b, front, ks, s, et(frame[0]) if frame else at, front_b["vol"], "live", frame, name)
        one = _pick(full, full["exp"] == e.toordinal())
        if not len(one["k"]) and not frame:
            raise SourceError("Kỳ đáo hạn này chưa có OI hay khối lượng")
        ks = np.unique(np.concatenate([one["k"], frame[2] if frame else []]))
        c, p = gex.sides(one, gex.unit(name, one, s, gex._years(one["exp"], at)) * one["oi"], ks)
        if frame:
            up = _round_ratio(one, frame, s) if name == "gex" else 1
            i = np.searchsorted(ks, frame[2])
            c[i], p[i] = frame[3][name][0] * up, frame[3][name][1] * up
        return ks, c, p

    opened = front == day and _open(day)
    on = est and opened and greek == "gex" and ticker in gex.EST_TICKERS
    plus = lambda t: _with_est(ticker, day, s, fr0, t) if on else t
    plain = live or table("gex", want, fr)
    main = plus(plain) if want is None or want == front else plain
    gk, gc, gp = main
    ks, call, put = (gk, gc, gp) if greek == "gex" else table(greek, want, fr)
    plain0 = plain if want == front else table("gex", front, fr0)
    zero = main if want == front else plus(plain0)
    zk, zc, zp = zero
    k0, c0, p0 = (ks, call, put) if want == front else (zk, zc, zp) if greek == "gex" else table(greek, front, fr0)
    real = (call != 0) | (put != 0)  # nguồn trả cả strike không có hợp đồng, toàn số 0
    ks, call, put = ks[real], call[real], put[real]
    if not len(ks):
        raise SourceError("Kỳ đáo hạn này chưa có số")
    mid = int(np.argmin(np.abs(ks - s)))
    lo = max(0, min(mid - ROWS // 2, len(ks) - ROWS))
    part, wide = slice(lo, lo + ROWS), (np.abs(ks / s - 1) <= REACH) & _plain(ks)
    added, group = main is not plain, _group(want, day)
    note = GREEK_NOTE if greek != "gex" else EST_NOTES[group] if added else NOTES.get((ticker, group)) if opened else CLOSED_NOTE if ticker in SECOND else None
    return {
        "ticker": ticker, "greek": greek, "exp": exp, "spot": vol._r(s, 2), "option_time": at.isoformat(timespec="seconds"),
        **gex.coverage(q), "source": "trtrade1", "source_note": "; ".join(x for x in (why, gex.lack_note(q), note) if x) or None,
        "match_note": note,  # câu cho người xem: nhóm đang chọn đã qua 95% so với mẫu chưa
        "est": bool(est), "estimated": added, "estimated_0dte": zero is not plain0,  # nút đang bật; nhóm đang xem, và hàng 0DTE, có thật sự cộng ước lượng
        "adjusted": greek == "gex" and want != front and (bool(live) or ticker in gex.ROUND_TICKERS),
        "gex_time": (et(fr[0]) if fr else at).isoformat(timespec="seconds"),
        "unit": "usd",  # CHEX: số cổ phiếu delta mỗi ngày; mẫu ghi số này kèm "$" (khớp kỳ 23/12)
        "expiries": [{"exp": e.isoformat(), "dte": (e - day).days} for e in exps],
        "rows": [[vol._r(k, 2), vol._r(c, 0), vol._r(p, 0)] for k, c, p in zip(ks[wide], call[wide], put[wide])],
        # Các mức là định nghĩa theo gamma nên luôn tính từ GEX; `peak` là strike lớn nhất của greek đang xem.
        "levels": _levels(gk, gc + gp, s), "levels_0dte": _levels(zk, zc + zp, s),
        "greek_levels": greek_levels(ks, call + put, s, greek),
        "flip_note": gex.flip_note(gk, gc + gp, s),
        "peak": float(ks[np.argmax(np.abs(call + put))]),
        "front": front.isoformat(), "balance": [vol._r(gc.sum(), 0), vol._r(gp.sum(), 0)],
        "greek_levels_0dte": greek_levels(k0, c0 + p0, s, greek), "greek_balance": _balance(call[part], put[part]),
    }


def surface(ticker, kind="gex", max_exp=8, points=41):
    """Lưới strike x kỳ hạn. kind là một exposure (USD ròng theo strike) hoặc một greek của một hợp đồng call."""
    b, exps, at, s, _front, n, t = _load(ticker)
    v = amounts(kind, b, n, s, t) if kind in GREEKS else None
    grid = np.linspace(s * 0.94, s * 1.06, points)
    rows, used = [], []
    for e in exps:
        m = b["exp"] == e.toordinal()
        if len(used) >= max_exp or m.sum() < 6:
            continue
        ks = np.unique(b["k"][m])
        if v is not None:
            c, p = _split(_pick(b, m), v[m], ks)
            # Strike thưa ở kỳ xa: chia cho khoảng cách strike để các kỳ so được với nhau.
            z = np.interp(grid, ks, (c + p) / np.maximum(np.gradient(ks), 0.5), left=0, right=0)
        else:
            i = np.searchsorted(b["k"][m], ks, sorter=np.argsort(b["k"][m], kind="stable"))
            iv = b["iv"][m][np.argsort(b["k"][m], kind="stable")[i]]
            f = s * b["ratio"][m][0]
            z = greeks(f, grid, t[m][0], np.interp(grid, ks, iv), True)[kind]
        rows.append(vol._list(z, 6))
        used.append(e)
    if len(rows) < 2:
        raise SourceError("Chưa đủ kỳ đáo hạn để dựng bề mặt")
    return {"ticker": ticker, "kind": kind, "spot": vol._r(s, 2), "option_time": at.isoformat(timespec="seconds"),
            "strikes": vol._list(grid, 1), "expiries": [e.isoformat() for e in used],
            "dte": [(e - at.date()).days for e in used], "z": rows,
            # Exposure ghi kèm $ như mẫu (CHEX: số cổ phiếu delta mỗi ngày); greek của một hợp đồng thì không có đơn vị tiền.
            "unit": "usd" if v is not None else None}


def layers(ticker):
    """OI x IV của kỳ gần nhất, và EOD levels: các mức chỉ theo OI tại giá đóng cửa phiên trước."""
    b, exps, at, s, front, n, t = _load(ticker)
    today = trtrade.session_day(ticker)
    m = b["exp"] == front.toordinal()
    ks = np.unique(b["k"][m])
    c, p = _split(_pick(b, m), b["oi"][m], ks)
    iv = np.array([b["iv"][m & (b["k"] == k)][0] for k in ks])
    days = [d for d in trtrade.sessions(ticker) if d < today]
    prev = trtrade.spots(ticker, days[-1])[-1][1] if days else s
    g = gex.contract_gex(b, b["oi"], prev, t)

    def at_close(mask):
        k = np.unique(b["k"][mask])
        cc, pp = _split(_pick(b, mask), g[mask], k)
        return k, cc + pp
    ak, an = at_close(np.ones(len(b["k"]), bool))
    zk, zn = at_close(m)
    top = zk[np.argsort(-np.abs(zn))][:6]
    near = np.abs(ks - s) <= s * 0.06
    return {
        "ticker": ticker, "exp": front.isoformat(), "option_time": at.isoformat(timespec="seconds"), "spot": vol._r(s, 2),
        "source": "trtrade1", "source_note": "OI suy ngược từ greek của trtrade1, sai số vài phần trăm",
        "oi": {"rows": [[vol._r(k, 2), int(a), int(q), vol._r(i)] for k, a, q, i in zip(ks[near], c[near], p[near], iv[near])],
               "call": int(c.sum()), "put": int(p.sum()), "most_at": float(ks[np.argmax(c + p)]), "atm_iv": vol._r(float(np.interp(s, ks, iv)))},
        "eod": {"close": vol._r(prev, 2), "date": days[-1].isoformat() if days else None, **_levels(ak, an, prev),
                "zero": _levels(zk, zn, prev), "gamma_ranks": [float(k) for k in top]},
    }


def flow(ticker, which=0, minutes=5):
    """Flow Tracker cần giá và khối lượng từng hợp đồng; nguồn trtrade1 không có."""
    raise SourceError(gex.NO_VOLUME + ", nên Flow Tracker không có số")


def bars(ticker, interval="5m"):
    """Nến trong giờ chính (09:30 đến 16:00) của các phiên trtrade1 còn giữ hoặc đã lưu trên máy. Không có khối lượng."""
    n = INTERVALS[interval]
    days = trtrade.sessions(ticker)
    out = []
    for d in days[-5:] if n in (1, 3) else days:
        try:
            pts = trtrade.spots(ticker, d)
        except SourceError:
            continue
        if n not in ("D", "W"):
            out += [list(b) for b in trtrade.bars(trtrade.held(pts)[0], n)]
            continue
        p = [v for _, v in pts]
        b = [pts[0][0], p[0], max(p), min(p), p[-1]]
        if n == "W" and out and et(out[-1][0]).isocalendar()[:2] == d.isocalendar()[:2]:
            o = out[-1]
            o[2], o[3], o[4] = max(o[2], b[2]), min(o[3], b[3]), b[4]
        else:
            out.append(b)
    if not out:
        raise SourceError("Nguồn chưa trả nến nào")
    step = {"D": 86400, "W": 604800}.get(n) or n * 60
    return {"ticker": ticker, "interval": interval, "step": step, "columns": ["t", "open", "high", "low", "close", "volume"],
            "source": "trtrade1", "source_note": "Một giá mỗi phút, chỉ trong giờ chính; không có khối lượng",
            "rows": [[r[0], *(vol._r(v, 2) for v in r[1:5]), 0] for r in out[-1500:]]}


def _session(ticker, text):
    """Ngày phiên từ ô "Session (blank = latest)": None nghĩa là phiên mới nhất."""
    if not text:
        return None
    try:
        day = dt.date.fromisoformat(text)
    except ValueError:
        raise ValueError("session phải có dạng YYYY-MM-DD") from None
    if day.weekday() >= 5:
        raise ValueError("session phải là ngày giao dịch (thứ Hai đến thứ Sáu)")
    return day


def exposure_at(ticker, greek="gex", exp="all", session=None, est=False):
    """Như exposure(), cộng trường "session". Phiên cũ thì lấy số trtrade1 lúc 15:59 của phiên đó."""
    latest = trtrade.session_day(ticker)
    if session and session > latest:
        raise ValueError(f"session {session} chưa diễn ra; phiên mới nhất là {latest}")
    if not session or session == latest:
        return dict(exposure(ticker, greek, exp, est), session=latest.isoformat())
    return dict(_past(ticker, greek, exp, session), est=est, estimated=False, estimated_0dte=False)


def _past(ticker, greek, exp, day):
    """Exposure một phiên cũ, theo số trtrade1 lưu lúc 15:59 của phiên đó."""
    when = dt.datetime.combine(day, trtrade.last(day), ET)
    iv = trtrade.surface(ticker, day)["points"]
    cands = [e for e in iv if e >= day][:gex.SCOPES["all"]]
    if exp != "all":
        try:
            cands = [dt.date.fromisoformat(exp)]
        except ValueError:
            raise ValueError("exp phải là all hoặc một ngày đáo hạn") from None

    # 08 và 09/12/2026 nguồn đã bỏ: hỏi từng kỳ mất tới một phút rồi vẫn trống, nên lấy ảnh trtrade1 đã lưu của chính ngày đó, như Heat Tracker.
    gone = gex._dropped(ticker, day)
    if gone and exp == "all" and day not in cands:
        cands = [day, *cands]

    def get(e):
        if gone and e != day and not gex._on_disk(ticker, day, when, e):
            return e, gex._saved(ticker, e, day)
        try:
            return e, trtrade.one_expiry(ticker, e, day, when)
        except SourceError:
            return e, gex._own_frame(ticker, day) if gone and e == day else None

    with ThreadPoolExecutor(6) as pool:
        got = [(e, f) for e, f in pool.map(get, cands) if f and greek in f[3]]  # ảnh đã lưu chỉ có GEX và DEX: kỳ không có greek này thì không kể là có
    if not got:
        raise SourceError(f"trtrade1 không có số của {ticker} phiên {day}" + ("" if exp == "all" else f", kỳ {exp}"))
    ks = np.unique(np.concatenate([f[2] for _, f in got]))
    spot = next((f[1] for e, f in got if e == day), got[0][1][1])

    def total(name, only=None):
        c, p = np.zeros(len(ks)), np.zeros(len(ks))
        for e, f in got:
            if only and e != only:
                continue
            i = np.searchsorted(ks, f[2])
            up = _past_round(ticker, iv.get(e), e, day, f, when) if name == "gex" else 1
            c[i] += f[3][name][0] * up
            p[i] += f[3][name][1] * up
        return c, p

    gc, gp = total("gex")
    call, put = (gc, gp) if greek == "gex" else total(greek)
    zc, zp = total("gex", day)
    yc, yp = (zc, zp) if greek == "gex" else total(greek, day)
    note = GREEK_NOTE if greek != "gex" else CLOSED_NOTE if ticker in SECOND else None
    return {
        **_sheet(ticker, greek, exp, day, spot, ks, (gc, gp), (call, put), (zc, zp), (yc, yp)),
        "option_time": when.isoformat(timespec="seconds"), "source": "trtrade1",
        "source_note": f"Phiên cũ: số trtrade1 lúc {when:%H:%M}{' (nguồn đã bỏ phiên này, lấy ảnh muộn nhất đã lưu của từng kỳ)' if gone else ''}; riêng 0DTE chỉ có các strike quanh giá khoảng 5%." + (f" {note}" if note else ""),
        "match_note": note,
        "adjusted": greek == "gex" and ticker in gex.ROUND_TICKERS,
        "gex_time": et(max(f[0] for _, f in got)).isoformat(timespec="seconds"),
        "expiries": [{"exp": e.isoformat(), "dte": (e - day).days} for e, _ in got],
    }


def _plain(ks):
    """Bỏ strike lẻ kiểu 524,78 của hợp đồng điều chỉnh sau cổ tức: 12 phiên 09–24/12/2026 của mẫu không có strike nào như vậy, mà để lại thì 18 strike đó làm
    mọi thanh trên chart mảnh còn 2 px. Giữ nấc nửa điểm vì có mã dùng nấc 2,5."""
    return ks * 2 % 1 == 0


def _sheet(ticker, greek, exp, day, spot, ks, gamma, shown, gamma0, shown0, around=None):
    """Phần số chung của bảng một phiên cũ: các cột quanh giá, các mức, cân bằng. Mỗi cặp là (call, put) theo strike `ks`: GEX và greek đang chọn,
    rồi hai thứ đó của riêng kỳ đáo hạn ngày `day`. around: giá ở giữa khoảng REACH, trống thì là `spot`."""
    (gc, gp), (call, put), (zc, zp), (yc, yp) = gamma, shown, gamma0, shown0
    real = (call != 0) | (put != 0)
    k, call, put = ks[real], call[real], put[real]
    if not len(k):
        raise SourceError(f"trtrade1 không có số {greek.upper()} khác 0 của {ticker} phiên {day}")
    mid = int(np.argmin(np.abs(k - spot)))
    lo = max(0, min(mid - ROWS // 2, len(k) - ROWS))
    wide = (np.abs(k / (around or spot) - 1) <= REACH) & _plain(k)
    return {
        "ticker": ticker, "greek": greek, "exp": exp, "spot": vol._r(spot, 2), "session": day.isoformat(),
        "unit": "usd",  # CHEX: số cổ phiếu delta mỗi ngày; mẫu ghi số này kèm "$" (khớp kỳ 23/12)
        "rows": [[vol._r(a, 2), vol._r(b, 0), vol._r(c, 0)] for a, b, c in zip(k[wide], call[wide], put[wide])],
        "levels": _levels(ks, gc + gp, spot), "levels_0dte": _levels(ks, zc + zp, spot) if (zc != 0).any() or (zp != 0).any() else None,
        "greek_levels": greek_levels(k, call + put, spot, greek),
        "flip_note": gex.flip_note(ks, gc + gp, spot),
        "peak": float(k[np.argmax(np.abs(call + put))]) if len(k) else None,
        "front": day.isoformat(), "balance": [vol._r(gc.sum(), 0), vol._r(gp.sum(), 0)],
        "greek_levels_0dte": greek_levels(ks, yc + yp, spot, greek) if (yc != 0).any() or (yp != 0).any() else None,
        "greek_balance": _balance(call[lo:lo + ROWS], put[lo:lo + ROWS]),
    }


_solved = {}  # (mã, phiên) -> bộ hợp đồng đã giải của một phiên đã đóng cửa: không đổi nữa, mà giải lại mất gần nửa giây


def _prior_book(ticker, prior):
    got = _solved.get((ticker, prior))
    if got is None:
        got = gex._book(ticker, "all", session=prior, exact=True)
        if not got[3].get("wait"):  # còn kỳ đang tải thì lần sau hỏi lại
            _solved[ticker, prior] = got
            while len(_solved) > 40:
                _solved.pop(next(iter(_solved)))
    return got


def _far_open(ticker, prior, exps, spot):
    """(strike, {greek: (call, put)}) ở giá `spot` của các kỳ xa trong danh sách của mẫu mà trtrade1 chỉ trả gộp (model.near_part). None khi chưa có."""
    got = gex.far_whole(ticker, prior, exps) if ticker in gex.FAR_TICKERS else None
    if not got:
        return None
    s, ks, sides, at = got
    smiles = {e: v for e, v in trtrade.session_surface(ticker, prior)["points"].items() if e not in exps}
    part = model.near_part(ks, s, et(at), sides, smiles, prior, spot) if "dex" in sides else None
    whole = _plain(ks)
    return part and (ks[whole], {g: tuple(v[whole] for v in pair) for g, pair in part.items()})


def at_open(ticker, greek, exp, day, oi=None):
    """Bảng Exposure trong Replay của ngày `day`, từ 09:31 tới hết phiên. Mẫu lấy nguyên bảng cuối phiên TRƯỚC (OI, IV từng hợp đồng, thời gian tính từ
    16:00 phiên đó tới 17:00 ngày đáo hạn, lãi suất 4,5%), chỉ thay giá bằng giá mở cửa, rồi đứng yên tới 17:00. Tìm ra bằng cách giải ngược bốn greek thật
    từng hợp đồng của mẫu (server/model.py). Độ khớp: OPEN_NOTES.
    oi: ngày ở ô Session. Mẫu vẫn dùng giá của ngày đang xem, chỉ đổi sang bảng của phiên đó; ngày nghỉ thì lùi về phiên liền trước, còn từ phiên trước
    của `day` trở đi thì như để trống (đọc ở Replay 17/12/2026 11:00)."""
    sessions = trtrade.sessions(ticker)
    if day not in sessions:
        raise ValueError(f"trtrade1 không có số của {ticker} phiên {day}")
    prior = max((d for d in sessions if d < day and (oi is None or d <= oi)), default=None)
    if prior is None:
        raise SourceError(f"trtrade1 không có số của {ticker} từ {oi} trở về trước" if oi and oi < day else
                          f"{day} là phiên đầu tiên trtrade1 có số của {ticker}, không có phiên trước để lấy OI")
    b, exps, _, q = _prior_book(ticker, prior)
    prices = trtrade.spots(ticker, day)
    if not prices:
        raise SourceError(f"trtrade1 không có giá đầu phiên của {ticker} phiên {day}")
    spot, when = prices[0][1], dt.datetime.combine(day, dt.time(9, 31), ET)
    b = _pick(b, (b["exp"] >= day.toordinal()) & _plain(b["k"]))
    have = [e for e in exps if (b["exp"] == e.toordinal()).any()]
    want = _expiry(have, exp)
    t = gex._years(b["exp"], dt.datetime.combine(prior, dt.time(16), ET))
    every = dict(zip(model.GREEKS, model.greeks(spot, b["k"], b["sign"], t, b["iv"]) * b["oi"]))
    far = _far_open(ticker, prior, exps, spot) if want is None else None
    ks = np.unique(np.concatenate([b["k"], far[0]])) if far else np.unique(b["k"])

    def total(name, only=None):
        mask = np.ones(len(b["k"]), bool) if only is None else b["exp"] == only.toordinal()
        pair = _split(_pick(b, mask), every[name][mask], ks)
        if far and only is None:
            for side, v in zip(pair, far[1][name]):
                side[np.searchsorted(ks, far[0])] += v
        return pair

    note = OPEN_NOTES.get((ticker, _group(want, day), greek), f"Chưa có bảng Replay mẫu của {ticker} để so")
    lack = "trtrade1 chưa trả số gộp các kỳ xa của phiên trước nên All thiếu các kỳ đó" if want is None and not far else None
    return {
        **_sheet(ticker, greek, exp if want else "all", day, spot, ks, total("gex", want), total(greek, want), total("gex", day), total(greek, day),
                 around=(trtrade.spots(ticker, prior) or [(0, None)])[-1][1]),  # mẫu lấy strike quanh giá đóng cửa phiên trước: 17/12/2026 là 515–769, đóng cửa 640,61
        "option_time": when.isoformat(timespec="seconds"), "gex_time": when.isoformat(timespec="seconds"), "oi_session": prior.isoformat(), "source": "trtrade1",
        "source_note": "; ".join(x for x in (f"Replay như mẫu: OI và IV cuối phiên {prior}, giá mở cửa ngày {day}, đứng yên cả phiên", lack, note) if x),
        "match_note": note, "adjusted": False, "est": False, "estimated": False, "estimated_0dte": False,
        "expiries": [{"exp": e.isoformat(), "dte": (e - day).days} for e in have],
    }


def _past_round(ticker, smile, e, day, frame, when):
    """Hệ số strike tròn (gex.round_gamma) cho một kỳ của phiên cũ, theo IV của chính phiên đó."""
    ks, out = frame[2], np.ones(len(frame[2]))
    on = gex._round(ticker, ks, (e - day).days)
    if smile is None or not on.any():
        return out
    t = gex._years(np.full(len(ks), e.toordinal()), when)
    f = frame[1] * math.exp(vol.RATE * t[0])
    return 1 + gex.round_gamma(f, ks, on) / np.maximum(gex.gamma(f, ks, t, np.interp(ks, *smile)), 1e-9)


def route(path, ticker, q):
    """Các lệnh mới; trả (khoá cache, số giây giữ, hàm tính) hoặc None nếu không phải lệnh của file này."""
    one = lambda name, default, allowed: _one(q, name, default, allowed)
    if path == "/api/gex/exposure":
        g, e = one("greek", "gex", GREEKS), q.get("exp", ["all"])[0]
        day = _session(ticker, q.get("session", [""])[0].strip())
        past = day is not None and day < dt.datetime.now(ET).date()  # phiên đã đóng thì số không đổi nữa
        est = one("est", "0", ("0", "1")) == "1"
        if one("replay", "0", ("0", "1")) == "1":  # bảng của Replay; ngày đang xem có thể là phiên mới nhất. Giữ 60 giây thôi: lượt đầu có thể còn thiếu kỳ xa
            if day is None:
                raise ValueError("replay=1 cần kèm session")
            text = q.get("oi", [""])[0].strip()
            try:
                oi = dt.date.fromisoformat(text) if text else None
            except ValueError:
                raise ValueError("oi phải có dạng YYYY-MM-DD") from None
            return ("expo-open", ticker, g, e, day, est, oi), 60, lambda: dict(at_open(ticker, g, e, day, oi), est=est)
        return ("expo", ticker, g, e, day, est), 3600 if past else 30, lambda: exposure_at(ticker, g, e, day, est)
    if path == "/api/gex/surface":
        k = one("kind", "gex", GREEKS + RAW)
        return ("surf", ticker, k), 60, lambda: surface(ticker, k)
    if path == "/api/gex/flow":
        w, m = int(one("exp", "0", ("0", "1", "2"))), int(one("minutes", "5", ("1", "5", "15")))
        return ("flow", ticker, w, m), 150, lambda: flow(ticker, w, m)
    if path == "/api/gex/layers":
        return ("layers", ticker), 60, lambda: layers(ticker)
    if path == "/api/bars":
        i = one("interval", "5m", tuple(INTERVALS))
        return ("bars", ticker, i), 15, lambda: bars(ticker, i)
    return None


def _one(q, name, default, allowed):
    v = q.get(name, [default])[0]
    if v not in allowed:
        raise ValueError(f"{name} phải là một trong {list(allowed)}")
    return v
