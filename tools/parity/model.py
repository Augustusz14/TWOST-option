"""Tính lại Heat Tracker từng phút chỉ từ số trtrade1, với công thức chỉnh được để hồi quy theo số Quantdecay.

0DTE: GEX từng phút có sẵn trong data/trtrade. Kỳ khác: chỉ có vài ảnh chụp mỗi phiên (data/parity/expiries). Từ mỗi ảnh
suy ngược IV (tỉ lệ DEX/GEX của phía ngoài tiền chỉ phụ thuộc sigma*sqrt(T)) và số hợp đồng, rồi tính lại gamma theo
giá và giờ của từng phút.
"""
import csv
import datetime as dt
import gzip
import json
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
YEAR_MIN = 365 * 1440
LEVELS = ("cr", "ps", "cw2", "cw3", "pw2", "pw3", "flip")
# Cấu hình khởi đầu = cách server/gex.py đang tính (mức mọi kỳ, flip 0DTE, cửa sổ 1,5%).
BASE = dict(n_exp=17, resid=False, round_peak=0.19, round_step=5.0, round_dte=(3, 45), side=True, flip_scope="0dte", flip_window=0.015,
            band=None, weight0=1.0)


def mins(hm):
    return int(hm[:2]) * 60 + int(hm[3:5])


def ncdf(x):
    """Phân phối chuẩn tích luỹ, xấp xỉ Abramowitz-Stegun 26.2.17 (sai số < 1e-7)."""
    z = np.abs(x)
    t = 1 / (1 + 0.2316419 * z)
    p = np.exp(-z * z / 2) / np.sqrt(2 * np.pi) * t * (0.319381530 + t * (-0.356563782 + t * (1.781477937 + t * (
        -1.821255978 + t * 1.330274429))))
    return np.where(x >= 0, 1 - p, p)


def gamma(s, k, sd):
    d1 = np.log(s / k) / sd + sd / 2
    return np.exp(-d1 * d1 / 2) / (np.sqrt(2 * np.pi) * s * sd)


def solve_sd(ratio, s, k, call):
    """sigma*sqrt(T) sao cho |delta| / (gamma*S) = ratio. Hàm tăng theo sd ở phía ngoài tiền nên chia đôi được."""
    lo, hi = np.full(k.shape, 1e-4), np.full(k.shape, 1.5)
    for _ in range(45):
        m = (lo + hi) / 2
        d1 = np.log(s / k) / m + m / 2
        r = ncdf(np.where(call, d1, -d1)) / np.maximum(gamma(s, k, m) * s, 1e-300)
        big = r > ratio
        hi, lo = np.where(big, m, hi), np.where(big, lo, m)
    return (lo + hi) / 2


def invert(rows, s):
    """Từ [[K, call_gex, put_gex, call_dex, put_dex]] ra (K, số call, số put, sd)."""
    a = np.array(rows, float)
    k, cg, pg, cd, pd_ = a.T
    call = k >= s
    g, d = np.where(call, cg, -pg), np.where(call, cd, -pd_)
    ok = (g > 1e3) & (d > 0)
    if ok.sum() < 4:
        return None
    sd_ok = solve_sd(d[ok] / g[ok] / 100, s, k[ok], call[ok])
    good = (sd_ok > 2e-4) & (sd_ok < 1.49)
    sd = np.interp(k, k[ok][good], sd_ok[good])
    unit = 100 * gamma(s, k, sd) * s * s * 0.01
    use = unit > 1e-2
    n = lambda v: np.where(use, v / np.maximum(unit, 1e-2), 0)
    return k, n(cg), n(-pg), sd


@lru_cache(None)
def snapshots(ticker, day):
    """{phút của ảnh: [(dte, K, số call, số put, sd, phút tới 17:00 ngày đáo hạn lúc chụp)]}"""
    raw = json.loads((ROOT / "data/parity/expiries" / ticker / f"{day}.json").read_text())
    out, d0 = {}, dt.date.fromisoformat(day)
    for key, v in raw.items():
        if "rows" not in v:
            continue
        _, e = key.split("|")
        dte = (dt.date.fromisoformat(e) - d0).days
        m = mins(v["ts"])
        got = invert(v["rows"], v["spot"])
        if got:
            out.setdefault(m, {})[dte] = (*got, dte * 1440 + 1020 - m)
    return out


@lru_cache(None)
def frames(ticker, day):
    b = json.loads(gzip.decompress((ROOT / "data/trtrade" / ticker / f"{day}.json.gz").read_bytes()))
    out = {}
    for f in b["frames"]:
        r = np.array([x[:3] for x in f["rows"] if None not in x[:3]], float)
        if f.get("spot") and len(r):
            out[f["minute"]] = (float(f["spot"]), r[np.argsort(r[:, 0])])
    return out


@lru_cache(None)
def theirs(day):
    num = lambda s: float(s.replace(",", "")) if s and s.strip() else None
    with (ROOT / "data/quantdecay/replay" / f"{day}.csv").open(encoding="utf-8-sig", newline="") as fh:
        return {r["time_ny"][:5]: {c: num(r.get(c)) for c in ("price", *LEVELS, "gwap")} for r in csv.DictReader(fh)}


@lru_cache(None)
def days(ticker="QQQ"):
    a = {p.name[:10] for p in (ROOT / "data/trtrade" / ticker).glob("*.json.gz")}
    b = {p.stem for p in (ROOT / "data/quantdecay/replay").glob("*.csv")}
    c = {p.stem for p in (ROOT / "data/parity/expiries" / ticker).glob("*.json")}
    return tuple(sorted(a & b & c))


@lru_cache(200000)
def far(ticker, day, hm, n_exp, peak, step, dte_lo, dte_hi, s):
    """(K, GEX ròng) của các kỳ sau 0DTE tại phút hm, giá s. Mỗi kỳ dùng ảnh gần phút đó nhất."""
    t, snaps, tot = mins(hm), snapshots(ticker, day), {}
    dtes = sorted({d for v in snaps.values() for d in v})[:n_exp]
    for dte in dtes:
        m = min((m for m in snaps if dte in snaps[m]), key=lambda m: abs(m - t))
        k, nc, np_, sd0, left0 = snaps[m][dte]
        sd = sd0 * np.sqrt(max(dte * 1440 + 1020 - t, 5) / left0)
        g = gamma(s, k, sd)
        if peak and dte_lo <= dte <= dte_hi:
            g = g + (k % 5 == 0) * peak / (1 + np.abs(k - s) / step) ** 2
        for kk, v in zip(k, (nc - np_) * 100 * g * s * s * 0.01):
            tot[kk] = tot.get(kk, 0) + v
    ks = np.array(sorted(tot))
    return ks, np.array([tot[x] for x in ks])


@lru_cache(None)
def nodes(ticker, day):
    """{phút: (giá, {strike: GEX ròng mọi kỳ})}: 5 strike lớn nhất trên MỌI kỳ hạn theo trtrade1."""
    f = ROOT / "data/parity/levels" / ticker / f"{day}.json"
    if not f.exists():
        return {}
    return {mins(v["ts"]): (v["spot"], {float(k): g for k, g in v["nodes"]})
            for v in json.loads(f.read_text()).values() if "nodes" in v}


@lru_cache(None)
def residual(ticker, day):
    """{strike: [(phút, phần GEX của các kỳ mà bản lưu phiên cũ không có)]} = top_nodes trừ 0DTE và trừ các kỳ đã có."""
    out = {}
    for m, (s, nd) in nodes(ticker, day).items():
        hm = f"{m // 60:02d}:{m % 60:02d}"
        fr = frames(ticker, day).get(hm)
        if not fr:
            continue
        z = dict(zip(fr[1][:, 0], fr[1][:, 1] + fr[1][:, 2]))
        kf, nf = far(ticker, day, hm, 99, 0, 5.0, 3, 45, s)
        fz = dict(zip(kf, nf))
        for k, g in nd.items():
            out.setdefault(k, []).append((m, g - z.get(k, 0) - fz.get(k, 0)))
    return out


def crossing(ks, net, s, window):
    i = np.where((net[:-1] < 0) & (net[1:] > 0))[0]
    if not len(i):
        return None
    x = ks[i] - net[i] * (ks[i + 1] - ks[i]) / (net[i + 1] - net[i])
    v = float(x[np.argmin(np.abs(x - s))])
    return round(v, 2) if window is None or abs(v - s) <= s * window else None


def levels(ticker, day, hm, cfg):
    """Các mức của mình tại một phút, hoặc None nếu trtrade1 không có khung phút đó."""
    fr = frames(ticker, day).get(hm)
    if not fr:
        return None
    s, r = fr
    k0, n0 = r[:, 0], (r[:, 1] + r[:, 2]) * cfg["weight0"]
    kf, nf = far(ticker, day, hm, cfg["n_exp"], cfg["round_peak"], cfg["round_step"], *cfg["round_dte"], s)
    ks = np.union1d(k0, kf)
    net = np.zeros(len(ks))
    net[np.searchsorted(ks, k0)] += n0
    net[np.searchsorted(ks, kf)] += nf
    if cfg.get("resid", True):
        t = mins(hm)
        for k, v in residual(ticker, day).items():
            i = np.searchsorted(ks, k)
            if i < len(ks) and ks[i] == k:
                net[i] += min(v, key=lambda x: abs(x[0] - t))[1]
    w = np.ones(len(ks), bool) if cfg["band"] is None else np.abs(ks - s) <= s * cfg["band"]
    o = np.argsort(net)
    up = [float(ks[i]) for i in o[::-1] if net[i] > 0 and w[i] and (ks[i] >= s or cfg["side"] not in (True, "cr"))]
    dn = [float(ks[i]) for i in o if net[i] < 0 and w[i] and (ks[i] <= s or cfg["side"] not in (True, "ps"))]
    pick = lambda a, i: a[i] if len(a) > i else None
    fl = crossing(k0, n0, s, cfg["flip_window"]) if cfg["flip_scope"] == "0dte" else crossing(ks, net, s, cfg["flip_window"])
    return dict(price=s, cr=pick(up, 0), ps=pick(dn, 0), cw2=pick(up, 1), cw3=pick(up, 2), pw2=pick(dn, 1),
                pw3=pick(dn, 2), flip=fl)


FLIP_TOL = 0.25


def same(level, a, b):
    """True/False, hoặc None khi không so được. Flip trống ở cả hai bên tính là khớp; chỉ một bên trống là lệch."""
    if level == "flip":
        if a is None or b is None:
            return a is None and b is None
        return abs(a - b) <= FLIP_TOL
    return None if b is None else a == b


def score(cfg, ticker="QQQ", only=None, every=1):
    """{ngày: {mức: [khớp, tổng]}} trên các phút hai bên cùng có số."""
    out = {}
    for day in only or days(ticker):
        q, acc = theirs(day), {c: [0, 0] for c in LEVELS}
        for i, (hm, b) in enumerate(q.items()):
            if b["cr"] is None or (i % every and b["cw2"] is None):
                continue
            a = levels(ticker, day, hm, cfg)
            if a is None:
                continue
            for c in LEVELS:
                ok = same(c, a[c], b[c])
                if ok is not None:
                    acc[c][0] += ok
                    acc[c][1] += 1
        out[day] = acc
    return out


def total(res, level):
    n = sum(r[level][1] for r in res.values())
    return sum(r[level][0] for r in res.values()) / n if n else float("nan")
