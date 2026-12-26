"""Quy ước greek của bảng Exposure mẫu và của trtrade1, và cách đổi số bên này sang bên kia.

Mẫu (giải ngược bốn greek thật từng hợp đồng, QQQ, 12 phiên 09 tới 24/12/2026, sai số trung vị 0,05%): Black-Scholes lãi suất 4,5%, đáo hạn 17:00 New York,
mỗi strike một IV lấy từ quyền ngoài tiền. trtrade1: lãi suất 0 (forward = giá); giả định đó cho OI khớp mẫu trong khoảng 0,5% ở mọi kỳ 1 tới 38 ngày, còn
giả định 4% thì kỳ 16-38 ngày lệch 5%. Cách đo: data/ours/exposure-replay (lai_web2.py, heso2.py, XA.md)."""
import datetime as dt
import math

import numpy as np

from .pricing import black_price, implied_vol, norm_cdf

RATE = 0.045      # lãi suất của mẫu; từng kỳ khớp nhất ở 0,0445 tới 0,046
YEAR_S = 365 * 86400
GREEKS = ("gex", "dex", "vex", "chex")
_IV = np.exp(np.linspace(math.log(.04), math.log(3), 400))[:, None]  # lưới IV để giải ngược


def greeks(s, k, sign, t, iv, rate=RATE):
    """[GEX, DEX, VEX, CHEX] của một hợp đồng, xếp như GREEKS: USD mỗi 1% giá (put âm), delta x giá, vanna mỗi 1 điểm vol, charm mỗi ngày (số cổ phiếu)."""
    sd = iv * np.sqrt(t)
    d1 = (np.log(s / k) + rate * t) / sd + 0.5 * sd
    pdf = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    return np.stack([sign * s * pdf / sd, 100 * s * (norm_cdf(d1) - (sign < 0)), -s * pdf * (d1 - sd) / iv, 100 * pdf * ((d1 - sd) / (2 * t) - rate / sd) / 365])


def solve(sign, k, s, t, gex, dex, hint):
    """OI và IV riêng của từng hợp đồng từ GEX và DEX của trtrade1: tỉ số hai số đó chỉ phụ thuộc IV. Trong tiền có thể có hai nghiệm, lấy nghiệm gần
    `hint` (mặt IV). Không giải được thì NaN."""
    g, d = np.abs(gex), np.abs(dex)
    ok = (g > 500) & (d > 500)
    with np.errstate(all="ignore"):
        u = np.abs(greeks(s, k, sign, t, _IV, 0.0)[:2])
        h = np.log(u[1] / u[0]) - np.log(np.where(ok, d / np.maximum(g, 1), 1))
    iv = np.full(len(k), np.nan)
    for i in np.flatnonzero(ok):
        j = np.flatnonzero(np.isfinite(h[:-1, i]) & np.isfinite(h[1:, i]) & (np.sign(h[:-1, i]) != np.sign(h[1:, i])))
        if len(j):
            a = j[np.argmin(np.abs(np.log(_IV[j, 0] / hint[i])))]
            iv[i] = _IV[a, 0] * (_IV[a + 1, 0] / _IV[a, 0]) ** (h[a, i] / (h[a, i] - h[a + 1, i]))
    with np.errstate(all="ignore"):
        return g / np.abs(greeks(s, k, sign, t, iv, 0.0)[0]), iv


def same_price_iv(k, s, t, call, iv, old, new):
    """IV cho cùng giá quyền chọn khi đổi lãi suất từ `old` sang `new`; không giải được thì giữ IV cũ."""
    price = black_price(s * math.exp(old * t), k, t, iv, call, df=math.exp(-old * t))
    got = implied_vol(price, s * math.exp(new * t), k, t, call, df=math.exp(-new * t))
    return np.where(np.isfinite(got), got, iv)


def table_iv(k, s, t, call_iv, put_iv):
    """IV của mẫu: mỗi strike một số, lấy từ quyền ngoài tiền của trtrade1 rồi đổi sang lãi suất của mẫu."""
    call = k > s
    return same_price_iv(k, s, t, call, np.where(call, call_iv, put_iv), 0.0, RATE)


# Phần kỳ xa của All. trtrade1 chỉ trả gộp mọi kỳ, còn mẫu chỉ cộng các kỳ tới FAR_DAYS ngày. Tách làm hai nhóm (tới FAR_DAYS ngày, và xa hơn) bằng tỉ số
# DEX/GEX của chính phần gộp. Hằng số dò trên 5 phiên (14, 16, 18, 22, 24/12/2026), khoá rồi chấm một lần trên 15, 17, 21, 23/12: Put Support 9/9.
FAR_DAYS = 120
LONG_DAYS = 270                         # kỳ đại diện của nhóm xa là kỳ gần mốc này nhất
WEEKLY = 0.1                            # tỉ trọng OI của kỳ tuần, kỳ cuối tháng so với kỳ tháng
SHARE, SHARE_SD, NOISE = 0.6, 0.25, 0.03  # tỉ lệ chung của nhóm gần, độ rộng quanh nó, sai số tương đối của GEX và DEX nguồn
DEEP = 0.05                             # trong tiền quá mức này thì đổi từ DEX của nguồn, vì gamma ở đó quá nhỏ
MATE_SD = 0.15                          # bên trong tiền nghiêng về tỉ lệ của quyền ngoài tiền cùng strike, độ rộng này. Dò trên 5 phiên trên, chấm một
                                        # lần trên 4 phiên còn lại: DEX từ 11 lên 16/16, VEX từ 15 xuống 13, GEX và CHEX giữ nguyên (xa_doi.py)


def _monthly(e):
    return e.weekday() in (3, 4) and 15 <= e.day <= 21


def near_part(ks, s, at, sides, smiles, prior, spot):
    """{greek: (call, put)} ở giá `spot`, theo quy ước của mẫu, của các kỳ tới FAR_DAYS ngày mà nguồn không trả riêng.
    s, at: giá và giờ chụp của bản gộp; sides: {greek: (call, put)} của bản gộp đã trừ ĐỦ mọi kỳ trả riêng; smiles: {kỳ: (strike, IV)} của các kỳ không
    trả riêng; prior: phiên của bản gộp. Mặt IV không có kỳ nào xa hơn FAR_DAYS thì mọi strike dùng tỉ lệ chung."""
    near = [e for e in smiles if 0 < (e - prior).days <= FAR_DAYS]
    if not near:
        return None
    far = min((e for e in smiles if (e - prior).days > FAR_DAYS), key=lambda e: abs((e - prior).days - LONG_DAYS), default=None)
    left = lambda e, hour, start: (dt.datetime.combine(e, dt.time(hour), at.tzinfo) - start).total_seconds() / YEAR_S
    close, five = dt.datetime.combine(prior, dt.time(16), at.tzinfo), ks % 5 == 0
    weight = {e: np.where(five, 1.0 if _monthly(e) else WEEKLY, 0.0 if _monthly(e) else WEEKLY) for e in near}
    legs = []
    for c, sign in ((0, 1.0), (1, -1.0)):
        sg, g, d = np.full(len(ks), sign), sides["gex"][c], sides["dex"][c]
        def source(e):
            t, iv = left(e, 16, at), np.interp(ks, *smiles[e])
            return np.nan_to_num(greeks(s, ks, sg, t, same_price_iv(ks, s, t, sign > 0, iv, RATE, 0.0), 0.0)[:2])
        with np.errstate(all="ignore"):
            u = sum(weight[e] * source(e) for e in near)
            model = sum(weight[e] * greeks(spot, ks, sg, left(e, 17, close), np.interp(ks, *smiles[e])) for e in near)
            ratio = lambda a: np.abs(a[1]) / np.maximum(np.abs(a[0]), 1e-12)
            rn, rf, own, trust = ratio(u), None, np.full(len(ks), SHARE), np.zeros(len(ks))
            if far:
                rf = ratio(source(far))
                apart = np.where(np.abs(rf - rn) < 1e-9, 1e-9, rf - rn)
                own = np.clip((rf - ratio((g, d))) / apart, 0, 1)
                trust = (np.abs(apart) / (NOISE * math.sqrt(2) * rf + 1e-12)) ** 2
        legs.append((sign, np.where(g * sign > 0, g, 0), np.where(d * sign > 0, d, 0), u, model, rn, rf, own, trust))
    # Tỉ lệ nhóm gần trong GEX. Gamma của call và put cùng strike bằng nhau, nên hai bên có tỉ lệ gần nhau; bên ngoài tiền đo chắc hơn, bên trong tiền nghiêng theo nó.
    lean = lambda own, trust, base, sd: (own * trust + base / sd ** 2) / (trust + 1 / sd ** 2)
    first = [lean(own, trust, SHARE, SHARE_SD) for *_, own, trust in legs]
    out = {g: [] for g in GREEKS}
    for c, (sign, g, d, u, model, rn, rf, own, trust) in enumerate(legs):
        share = np.where(sign * (ks - s) < 0, lean(own, trust, first[1 - c], MATE_SD), first[c])
        per = lambda v, unit: v / np.where(np.abs(unit) < 1e-9, np.inf, unit)
        in_dex = share * rn / np.maximum(share * rn + (1 - share) * rf, 1e-12) if far else share  # cùng tỉ lệ đó, tính trong DEX
        size = np.where(sign * (ks - s) < -DEEP * s, np.where(five, in_dex, 1.0) * per(d, u[1]), np.where(five, share, 1.0) * per(g, u[0]))
        for name, v in zip(GREEKS, np.nan_to_num(size * model)):
            out[name].append(v)
    return {n: tuple(v) for n, v in out.items()}
