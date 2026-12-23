"""Black-76 trên giá forward: giá, delta và giải ngược IV (vector hoá bằng numpy).

Option QQQ/SPY/GLD là kiểu Mỹ. Ở đây dùng công thức kiểu Âu trên forward suy ra từ
put-call parity và chỉ dùng option OTM, nơi giá trị thực hiện sớm rất nhỏ.
"""
import math

import numpy as np

_erfc = np.frompyfunc(math.erfc, 1, 1)
IV_MIN, IV_MAX = 1e-3, 10.0


def norm_cdf(x):
    x = np.asarray(x, dtype=float)
    return 0.5 * _erfc(-x / math.sqrt(2.0)).astype(float)


def _d1(f, k, t, sigma):
    sd = sigma * np.sqrt(t)
    return np.log(f / k) / sd + 0.5 * sd


def black_price(f, k, t, sigma, is_call, df=1.0):
    f, k, t, sigma = (np.asarray(a, dtype=float) for a in (f, k, t, sigma))
    d1 = _d1(f, k, t, sigma)
    d2 = d1 - sigma * np.sqrt(t)
    call = f * norm_cdf(d1) - k * norm_cdf(d2)
    return df * np.where(is_call, call, call - f + k)


def black_delta(f, k, t, sigma, is_call):
    """Delta theo forward: call trong (0, 1), put trong (-1, 0)."""
    nd1 = norm_cdf(_d1(np.asarray(f, float), np.asarray(k, float), t, np.asarray(sigma, float)))
    return np.where(is_call, nd1, nd1 - 1.0)


def implied_vol(price, f, k, t, is_call, df=1.0, iters=46):
    """Giải IV bằng chia đôi. Trả NaN khi giá nằm ngoài vùng không chênh lệch giá."""
    price, f, k, t, is_call = np.broadcast_arrays(
        np.asarray(price, float), np.asarray(f, float), np.asarray(k, float),
        np.asarray(t, float), np.asarray(is_call, bool))
    target = price / df
    intrinsic = np.where(is_call, np.maximum(f - k, 0), np.maximum(k - f, 0))
    upper = np.where(is_call, f, k)
    ok = np.isfinite(target) & (target > intrinsic + 1e-9) & (target < upper) & (t > 0)
    out = np.full(price.shape, np.nan)
    if not ok.any():
        return out
    p, ff, kk, tt, cc = target[ok], f[ok], k[ok], t[ok], is_call[ok]
    lo, hi = np.full(p.shape, IV_MIN), np.full(p.shape, IV_MAX)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        above = black_price(ff, kk, tt, mid, cc) > p
        hi, lo = np.where(above, mid, hi), np.where(above, lo, mid)
    iv = 0.5 * (lo + hi)
    iv[(iv < IV_MIN * 1.5) | (iv > IV_MAX * 0.999)] = np.nan
    out[ok] = iv
    return out
