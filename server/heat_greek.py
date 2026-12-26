"""Ô DEX, VEX, CHEX của Heat Tracker, bản ƯỚC LƯỢNG.

Quantdecay chỉ cộng hợp đồng có khớp lệnh trong cột, mỗi hợp đồng đúng một lần dù khớp bao nhiêu phút: ô khung 5m chỉ có một phút khớp thì
bằng ô của phút đó, ô sát giá phút nào cũng khớp thì bằng 1/5 tổng năm phút (16, 18, 21/12/2026). Hợp đồng trong tiền khớp ít hơn
nhiều nên góp ít; cộng hết theo OI thì DEX sai hẳn: put trong tiền lấn át mọi strike trên giá.

trtrade1 không cho biết hợp đồng nào có khớp, nên mỗi ô ở đây là giá trị trung bình phải có:
    greek x (OI + khối lượng ước lượng) x xác suất hợp đồng có khớp trong cột.
Xác suất đó = 1 - exp(-nhịp x số phút của cột); nhịp tính từ khoảng cách tới giá, trong hay ngoài tiền, kỳ hạn, OI, strike tròn. Hằng số (HS) chọn
trên 7 phiên QQQ khung 1m (docs/heat-tracker-cai-dat.md). Mọi số đầu vào là của trtrade1 và chỉ tới đúng cột đang tính."""
import math

import numpy as np

from .pricing import norm_cdf

GREEKS = ("gex", "dex", "vex", "chex")
YEAR = 365 * 86400
TEN = ("nen", "ky han", "xa gia", "ITM", "ITM xa", "tron5", "tron10", "OI", "put", "co lenh", "nen0", "xa gia0", "ITM0", "ITM xa0", "co lenh0", "xa OTM", "xa ITM",
       "tron50", "tron5 x ky", "tron50 x ky", "ITM x ky", "xa gia x ky", "xa tron10", "xa tron50", "xa xa gia", "trong ngay", "put ITM", "tron100", "tron100 x ky", "xa tron100")
HS = (2.388, -1.885, 0.526, -0.641, -2.088, -0.065, 0.434, 0.219, -0.572, -1.126, 2.833, -1.057, -3.184, 0.351, 0.335, -2.240, -4.188,
      0.259, 0.892, 0.126, 0.001, -0.517, -0.367, 0.002, 0.253, -0.650, 0.353, -0.657, 0.411, 0.494)


def units(k, sg, m, t, px, ratio=1.0):
    """[GEX, DEX, VEX, CHEX] của một hợp đồng, cùng đơn vị với gex.unit. m = sigma x căn T, t tính bằng năm."""
    d1 = np.log(px * ratio / k) / m + m / 2
    pdf, d2 = np.exp(-d1 * d1 / 2) / math.sqrt(2 * math.pi), d1 - m
    return np.stack([sg * 100 * pdf / m * px * .01, 100 * px * (norm_cdf(d1) - (sg < 0)), -px * pdf * d2 * np.sqrt(t) / m, 100 * pdf * d2 / (2 * t) / 365])


def zero_dte(frames, sd, fallback):
    """0DTE theo từng cột: (strike, sigma x căn T [cột, strike], OI [2, cột, strike]). `frames[j]` là khung mới nhất của cột j (None nếu chưa có),
    `sd` là gex._frame_sd. OI = tổng GEX chia tổng gamma của các khung TỚI cột đó. Chưa có khung nào thì lấy `fallback(strike, j)` -> (sigma x căn T, OI call, OI put)."""
    ks = np.unique(np.concatenate([f[2] for f in frames if f])) if any(f is not None for f in frames) else np.zeros(0)
    m, top, low = np.full((len(frames), len(ks)), np.nan), np.zeros((2, len(frames), len(ks))), np.zeros((2, len(frames), len(ks)))
    past = None
    for j, f in enumerate(frames):
        if f:
            at, s, k, tab, *_ = f
            pick = lambda name: np.abs(np.where(k >= s, *tab[name]))
            got = sd(at, s, tuple(k), tuple(pick("gex")), tuple(pick("dex"))) if "dex" in tab else None
            if got:
                past = np.maximum(np.interp(ks, *got), 1e-4)
                i = np.searchsorted(ks, k)
                u = np.abs(units(k, 1.0, past[i], 1.0, s)[0])
                seen = u > 1e-3 * u.max()
                for c in (0, 1):
                    top[c, j, i], low[c, j, i] = np.abs(tab["gex"][c]) * seen, u * seen
        if past is not None:
            m[j] = past
    top, low = np.cumsum(top, 1), np.cumsum(low, 1)
    oi = np.divide(top, low, out=np.zeros(top.shape), where=low > 0)
    for j in np.flatnonzero(np.isnan(m).any(1)) if len(ks) else ():
        m[j], oi[0, j], oi[1, j] = fallback(ks, j)
    return ks, m, oi


def features(ks, k, sg, oi, m, t, px, ratio, dte):
    """Phần không phụ thuộc hằng số của một nhóm hợp đồng; m, t là [cột, hợp đồng], oi là [hợp đồng] hoặc [cột, hợp đồng]."""
    i = np.searchsorted(ks, k)
    ok = (i < len(ks)) & (ks[np.minimum(i, len(ks) - 1)] == k) & (oi.any(0) if oi.ndim == 2 else oi > 0)
    k, sg, i, oi, m, t, ratio, dte = k[ok], sg[ok], i[ok], oi[..., ok], m[:, ok], t[:, ok], ratio[ok], dte[ok]
    x = sg * np.log(k / px[:, None]) / m
    order = np.argsort(i, kind="stable")
    got = dict(oi=oi, u=units(k, sg, m, t, px[:, None], ratio), z=np.minimum(np.abs(x), 8), itm=(x < 0) * 1.0, ld=np.log1p(dte), lo=np.log((oi + 10) / 1000),
               put=(sg < 0) * 1.0, r5=(k % 5 == 0) * 1.0, r10=(k % 10 == 0) * 1.0, r50=(k % 50 == 0) * 1.0, r100=(k % 100 == 0) * 1.0)
    got = {n: v[..., order] for n, v in got.items()}
    return got | {"at": i[order], "zero": bool(len(dte)) and not dte.any()}


def chance(c, h, tod):
    """Nhịp khớp mỗi phút của từng hợp đồng, [cột, hợp đồng]."""
    base, away, itm, itm_away = h[10:14] if c["zero"] else (h[0], h[2], h[3], h[4])
    log = (base + c["z"] * (away + itm_away * c["itm"] + h[21] * c["ld"]) + c["itm"] * (itm + h[20] * c["ld"] + h[26] * c["put"]) + h[1] * c["ld"] + h[7] * c["lo"] + h[8] * c["put"]
           + c["r5"] * (h[5] + h[18] * c["ld"]) + h[6] * c["r10"] + c["r50"] * (h[17] + h[19] * c["ld"]) + c["r100"] * (h[27] + h[28] * c["ld"]) + h[25] * tod[:, None])
    return np.exp(np.clip(log, -30, 12))


def cells(ks, groups, h, px, tod, minutes=1, gap=None, far=None, pick=(0, 1, 2, 3), flow=True):
    """Ô [greek, cột, strike]. `gap` là số phút giữa hai cột (bỏ trống = `minutes`); `far` = (call, put) của phần kỳ xa, [greek, strike], cả ngày đứng yên."""
    gap, pick = gap or minutes, list(pick)
    out = np.zeros((len(pick), len(px), len(ks)))
    for c in groups:
        if not len(c["at"]):
            continue
        rate = chance(c, h, tod)
        n = c["oi"] + (math.exp(h[14] if c["zero"] else h[9]) * (np.cumsum(rate, 0) - rate / 2) * gap if flow else 0)
        cut = np.flatnonzero(np.r_[True, np.diff(c["at"]) > 0])
        out[:, :, c["at"][cut]] += np.add.reduceat(c["u"][pick] * (n * -np.expm1(-rate * minutes)), cut, 2)
    if far is not None:
        w = h[22] * (ks % 10 == 0) + h[23] * (ks % 50 == 0) + h[29] * (ks % 100 == 0) + h[24] * 20 * np.abs(np.log(ks / px[:, None]))
        otm, share = np.stack([ks > px[:, None], ks <= px[:, None]]), lambda a: 1 - (1 - np.exp(np.minimum(a + w, 0))) ** minutes
        for side in (0, 1):
            out += far[side][pick][:, None] * np.where(otm[side], share(h[15]), share(h[16]))
    return out


def day_part(t, start, minutes):
    """Phút giữa cột tính từ 09:30, dạng log: đầu phiên khớp dày hơn."""
    return np.log(np.maximum((np.asarray(t, float) - start) / 60 - (minutes + 1) / 2 + 15, 1) / 195)
