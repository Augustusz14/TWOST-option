"""EOD levels: các mức theo strike ở lần đóng cửa gần nhất, đứng yên suốt phiên sau.

Quy tắc suy từ mẫu: dòng EOD levels của phiên 21/12 (CR 680, PS 630, GW 680, CR 0DTE 680) trùng Key Levels cuối phiên 18/12, kể cả mức
0DTE của kỳ đã đáo hạn hôm đó. Trang EOD Levels của mẫu trùng Key Levels cả 21 phiên đọc được.
Số lấy từ ảnh trtrade1 lúc đóng cửa: khung 0DTE cuối cùng của phiên, cộng từng kỳ sau mà nguồn trả riêng (tới khoảng 35 ngày).

Phần 0DTE của GEX tính lại chứ không lấy thẳng bảng trtrade1: lúc đóng cửa mẫu tính gamma của kỳ vừa đáo hạn bằng IV của kỳ KẾ TIẾP và
T = 1 ngày lịch, còn trtrade1 cho T về 0 nên GEX dồn hết vào strike sát giá. Số hợp đồng thì hai bên giống nhau, suy từ GEX và DEX trong ngày.

So với trang EOD Levels của mẫu (data/ours/eod-thu), 10–24/12, thứ tự CR, PS, flip, GW, tính gộp chưa mã nào đạt 95%:
  0DTE, QQQ n = 11: 10, 8, 11, 9 (86%); SPY n = 11: 10, 11, 9, 11 (93%). Chín phiên đầu đã dùng để tìm quy tắc. Hai phiên khoá dự đoán trước
  khi đọc mẫu, 23 và 24/12, trúng 16/16; mới hai phiên nên chưa gọi là đạt.
  0DTE, GLD n = 8, dự đoán khoá trước khi đọc mẫu: 2, 1, 0, 2 (16%). Phần lớn phiên GLD của mẫu chỉ có một kỳ, quy tắc trên không đúng ở đó.
  Mọi kỳ, chỉ CR, PS, flip: QQQ n = 11: 7, 2, 9 (55%); SPY n = 11: 6, 6, 8 (61%). Mười strike xếp hạng: cùng nhóm mười 79/110 và 87/110,
  đúng cả thứ hạng 13/110 và 32/110. Mẫu có hợp đồng mà trtrade1 không trả (QQQ kỳ 08/01 khoảng 381 nghìn
  mỗi chân) nên không thể trùng hết.
"""
import datetime as dt
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import gex, trtrade, volatility as vol
from .base import EARLY, ET, SourceError, et

FAR = 38    # ngày: kỳ xa hơn thì trtrade1 không trả riêng, khỏi hỏi
MOST = 10   # số strike xếp hạng: trang EOD Levels của mẫu ghi GEX 1 tới GEX 10, chart mẫu cũng chỉ vẽ tới Γ-10 (25/12/2026)
GREEKS = trtrade.GREEKS
ROOT2 = math.sqrt(2)
WIDTHS = np.geomspace(.1, 60, 500)  # USD: các độ rộng thử khi suy ngược
MATCH = {  # QQQ, SPY đo trên 11 phiên 10–24/12/2026, GLD 8 phiên, xem đầu file
    "QQQ": "Chưa khớp Quantdecay trên 95%: mức 0DTE trùng 86%, mức mọi kỳ khoảng 55% vì mẫu có hợp đồng mà trtrade1 không trả",
    "SPY": "Chưa khớp Quantdecay trên 95%: mức 0DTE trùng 93%, mức mọi kỳ khoảng 61% vì mẫu có hợp đồng mà trtrade1 không trả",
    "GLD": "Hầu như không khớp Quantdecay: mức 0DTE chỉ trùng 16%"}
DUST = 1e3  # USD: GEX hay DEX nhỏ hơn thế thì không đủ để suy số hợp đồng


def _cdf(x):
    return .5 * (1 + np.array([math.erf(v / ROOT2) for v in np.ravel(x)]).reshape(np.shape(x)))


def _width(ks, s, gex_v, dex_v, call):
    """Độ rộng (USD) của phân phối giá mà trtrade1 dùng ở từng strike, suy từ tỉ số DEX / GEX của quyền chọn ngoài tiền."""
    d = (s - ks[:, None]) / WIDTHS
    delta = _cdf(d if call else -d)
    want = np.log(np.abs(dex_v)) - np.log(np.abs(gex_v))
    have = np.log(delta + 1e-300) - np.log(np.exp(-d * d / 2) / math.sqrt(2 * math.pi) / WIDTHS * s * .01 + 1e-300)
    return WIDTHS[np.argmin(np.abs(have - want[:, None]), axis=1)]


def _held(s, ks, t):
    """Số hợp đồng (call, put) của một khung. Độ rộng chỉ suy ở bên ngoài tiền rồi dùng chung cho cả hai bên: bên trong tiền phép suy có
    hai nghiệm, nhảy qua lại giữa các khung. Strike xa giá quá 3 lần độ rộng thì bỏ (nan)."""
    out = np.full((2, len(ks)), np.nan)
    call = ks >= s
    g, d = (np.where(call, t[n][0], t[n][1]) for n in ("gex", "dex"))
    ok = (np.abs(g) >= DUST) & (np.abs(d) >= DUST)
    if ok.sum() < 3:
        return out
    w = np.full(len(ks), np.nan)
    for c in (True, False):
        i = ok & (call == c)
        if i.any():
            w[i] = _width(ks[i], s, g[i], d[i], c)
    w = np.interp(ks, ks[ok], w[ok])
    up = _cdf((s - ks) / w)
    for j, delta in enumerate((up, 1 - up)):
        i = (np.abs(t["dex"][j]) >= DUST) & (np.abs(ks - s) < 3 * w) & (delta > 1e-4)
        out[j, i] = np.abs(t["dex"][j][i]) / (100 * s * delta[i])
    return out


def contracts(fs, step=15):
    """(strikes, call, put): số hợp đồng 0DTE của phiên, trung vị qua các khung cách nhau `step` phút (bỏ đầu và cuối phiên)."""
    seen = {}
    for _, s, ks, t, *_ in fs[5:-10:step] or fs:
        for j, row in enumerate(_held(s, ks, t)):
            for k, n in zip(ks, row):
                if np.isfinite(n):
                    seen.setdefault(float(k), ([], []))[j].append(n)
    ks = np.array(sorted(seen))
    return ks, *(np.array([np.median(seen[k][j]) if seen[k][j] else 0. for k in ks]) for j in (0, 1))


def expired(ticker, day):
    """GEX (strikes, ròng) của kỳ đáo hạn đúng ngày `day`, tính như mẫu lúc đóng cửa: IV của kỳ kế tiếp, T = 1 ngày lịch."""
    fs = trtrade.frames(ticker, day)
    s = fs[-1][1]
    pts = trtrade.surface(ticker, day)["points"]
    after = [e for e in sorted(pts) if e > day]
    if not after:
        raise SourceError(f"trtrade1 không có IV của kỳ sau {day} để tính mức 0DTE của {ticker}")
    ks, call, put = contracts(fs)
    if not len(ks):
        raise SourceError(f"khung 0DTE của {ticker} phiên {day} không đủ số để suy số hợp đồng")
    k, iv = pts[after[0]]
    return ks, (call - put) * gex.gamma(s, ks, 1 / 365, np.interp(ks, k, iv)) * 100 * s * s * .01


def flip(ks, net, s):
    """Chỗ GEX ròng đổi dấu gần giá nhất, chiều nào cũng nhận, trong HEAT_FLIP_WINDOW quanh giá. None khi không có."""
    ks, net = ks[net != 0], net[net != 0]
    x = np.concatenate([gex.crossings(ks, net), gex.crossings(ks, -net)])
    if not len(x):
        return None
    v = float(x[np.argmin(np.abs(x - s))])
    return round(v, 2) if abs(v - s) <= s * gex.HEAT_FLIP_WINDOW else None


def marks(ks, net, s, greek="gex"):
    """Bốn mức của một tổng theo strike. GEX và DEX: CR dương lớn nhất, PS âm nhất, GW trị tuyệt đối lớn nhất, không giới hạn phía giá.
    DEX theo mẫu ở Replay 16-23/12 (vd 22/12: CR 650, PS 715, nằm sâu trong tiền). CHEX, VEX dùng quy tắc của trang Exposure."""
    if not len(ks) or not np.any(net):
        return dict.fromkeys(("call_resistance", "put_support", "gamma_flip", "gamma_wall"))
    if greek in ("chex", "vex"):
        from .exposure import greek_levels  # exposure gọi file này, nên nạp lúc cần
        g = greek_levels(ks, net, s, greek)
        return {"call_resistance": g["call_resistance"], "put_support": g["put_support"], "gamma_flip": g["flip"], "gamma_wall": g["wall"]}
    i, j = int(np.argmax(net)), int(np.argmin(net))
    return {"call_resistance": float(ks[i]) if net[i] > 0 else None, "put_support": float(ks[j]) if net[j] < 0 else None,
            "gamma_flip": flip(ks, net, s), "gamma_wall": float(ks[np.argmax(np.abs(net))])}


def ranks(ks, net, named=(), most=MOST):
    """Các strike xếp theo trị tuyệt đối, lớn trước; bỏ strike bằng 0 và các mức mọi kỳ trong `named`, rồi mới đánh số từ 1.
    Mẫu, 13 phiên 08-24/12/2026, QQQ và SPY: CR, PS mọi kỳ không lần nào nằm trong GEX 1-10, còn strike của mức 0DTE thì có 15/26 lần."""
    i = np.argsort(-np.abs(net), kind="stable")
    return [float(ks[k]) for k in i if net[k] and ks[k] not in named][:most]


def total(tables):
    """Cộng (strikes, ròng) của nhiều kỳ."""
    if not tables:
        return np.array([]), np.array([])
    ks = np.unique(np.concatenate([k for k, _ in tables]))
    out = np.zeros(len(ks))
    for k, v in tables:
        out[np.searchsorted(ks, k)] += v
    return ks, out


def _end(day):
    """Khung cuối phiên phải từ giờ này trở đi mới coi là ảnh đóng cửa."""
    return dt.time(12, 45) if day.isoformat() in EARLY else dt.time(15, 45)


def closing(ticker, day):
    """Ảnh lúc đóng cửa: (epoch, giá, [(kỳ, strikes, {greek: (call, put)})], các kỳ nguồn không trả). 0DTE đứng đầu nếu có.
    Kỳ nào hỏi lỗi tạm thời (mất mạng, quá hạn mức) thì báo lỗi luôn, để không vẽ mức từ một tổng thiếu."""
    at, spot, k0, t0, _ = trtrade.frames(ticker, day)[-1]
    if et(at).time() < _end(day):
        raise SourceError(f"trtrade1 thiếu khung cuối phiên {day} của {ticker}: khung sau cùng là {et(at):%H:%M}")
    when = dt.datetime.combine(day, trtrade.last(day), ET)
    exps = [e for e in trtrade.surface(ticker, day)["points"] if 0 < (e - day).days <= FAR]

    def get(e):
        try:
            return e, trtrade.one_expiry(ticker, e, day, when)
        except SourceError as x:
            if not x.gone:
                raise
            return e, None

    got = [get(e) for e in exps[:2]]
    if any(f for _, f in got):
        with ThreadPoolExecutor(4) as pool:
            got += pool.map(get, exps[2:])
    else:  # hai kỳ gần nhất đều không có (GLD): nguồn chỉ trả 0DTE, khỏi hỏi thêm cả chục kỳ
        got = [(e, None) for e in exps]
    return at, spot, [(day, k0, t0)] + [(e, f[2], f[3]) for e, f in got if f], [e for e, f in got if not f]


def shut(day):
    """Phiên `day` đã đóng cửa chưa."""
    now = dt.datetime.now(ET)
    return now.date() > day or now.date() == day and now.time() >= dt.time(13 if day.isoformat() in EARLY else 16)


def before(ticker, session=None):
    """(phiên đang xem, phiên lấy ảnh đóng cửa). Phiên lấy ảnh là phiên liền trước; bỏ trống `session` mà phiên mới nhất đã đóng cửa thì là chính nó.
    Mẫu cũng vậy: chart QQQ 24/12/2026 trong phiên (Replay) ghi mức chốt 23/12, sau đóng cửa ghi mức chốt 24/12."""
    now = session or trtrade.session_day(ticker)
    if session is None and shut(now):
        got = trtrade.frames(ticker, now)
        if got and et(got[-1][0]).time() >= _end(now):  # nguồn chưa đủ khung cuối phiên thì còn dùng phiên trước
            return now, now
    days = [d for d in trtrade.sessions(ticker) if d < now]
    if not days:
        raise SourceError(f"trtrade1 chưa có phiên nào trước {now} của {ticker}")
    return now, days[-1]


def levels(ticker, greek="gex", session=None):
    """Các mức EOD dùng cho `session`. Mức mọi kỳ để trống kèm lý do khi nguồn chỉ có 0DTE (GLD)."""
    session, day = before(ticker, session)
    at, spot, tables, lack = closing(ticker, day)
    nets = [(k, t[greek][0] + t[greek][1]) for _, k, t in tables]
    if greek == "gex":
        nets[0] = expired(ticker, day)
    zk, zn = nets[0]
    ak, an = total(nets) if len(nets) > 1 else (np.array([]), np.array([]))
    why = None if len(ak) else f"trtrade1 chỉ có kỳ 0DTE của {ticker}, nên không có mức mọi kỳ hạn"
    note = f"Ảnh trtrade1 lúc {et(at):%H:%M} phiên {day}, {len(tables)} kỳ tới {tables[-1][0]}; không có các kỳ xa hơn"
    note += f". {MATCH.get(ticker, 'Chưa đối chiếu với Quantdecay')}" if greek == "gex" else ". Chưa đối chiếu với Quantdecay"
    every, zero = marks(ak, an, spot, greek), marks(zk, zn, spot, greek)
    rk, rn, top = (ak, an, every) if len(ak) else (zk, zn, zero)
    return {"ticker": ticker, "greek": greek, "session": session.isoformat(), "date": day.isoformat(), "close": vol._r(spot, 2),
            "source": "trtrade1", "source_note": note, "lack": why, "expiries": [e.isoformat() for e, *_ in tables],
            "missing": [e.isoformat() for e in lack], **every, "zero": zero,
            "ranks": ranks(rk, rn, {top[k] for k in ("call_resistance", "put_support", "gamma_wall")})}
