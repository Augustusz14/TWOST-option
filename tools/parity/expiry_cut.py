"""Heat Tracker của mẫu cộng những kỳ hạn nào: so từng ô lưới mẫu (16, 18, 21/12) ở strike cách giá trên 2,5%, nơi 0DTE gần bằng 0.
(1) cộng dần tới từng ngày cắt; (2) hồi quy trọng số không âm cho từng nhóm kỳ. Kỳ 15/01 và 22/01 của 16/12 mượn số hợp đồng
18/12 (OI kỳ xa đổi chậm). "còn lại" = expiry=all trừ mọi kỳ biết riêng. Chạy: python -m tools.parity.expiry_cut"""
import datetime as dt
import json
import sys

import numpy as np

from tools.parity import cumulative as C
from tools.parity import model as M

BORROW = {"2026-12-16": ("2026-12-18", ("2027-01-15", "2027-01-22"))}


def nnls(x, y, w, rounds=3000):
    """Bình phương tối thiểu có trọng số, hệ số không âm (hạ từng tọa độ)."""
    a, b = (x * w[:, None]).T @ (x * w[:, None]), (x * w[:, None]).T @ (y * w)
    c = np.zeros(len(b))
    for _ in range(rounds):
        for i in range(len(b)):
            if a[i, i] > 0:
                c[i] = max(0, c[i] + (b[i] - a[i] @ c) / a[i, i])
    return c


def parts(day):
    """({kỳ: ma trận cột x strike}, lưới mẫu, strike, giá), triệu USD, cột 5m."""
    d = json.loads((M.ROOT / f"data/quantdecay/grid/QQQ-{day}-5m-gex.json").read_text(encoding="utf-8"))
    g = np.array([[np.nan if v is None else v for v in r] for r in d["gex"]], float)
    g = g if g.shape == (len(d["times"]), len(d["strikes"])) else g.T
    k = np.array(d["strikes"], float)
    ks, px, net, _, _ = C.load(day)
    _, _, full, _, _ = C.load(day, True)
    kf = np.unique(np.concatenate([ks, *[[r[0] for r in v["rows"]] for v in json.loads(
        (M.ROOT / f"data/parity/all/QQQ/{day}.json").read_text(encoding="utf-8")).values()]]))
    end = [min(M.mins(t) - 570 + 4, len(px) - 1) for t in d["times"]]
    hm = [570 + e for e in end]
    s, d0 = px[end], dt.date.fromisoformat(day)

    def pick(src, m):
        out = np.zeros((len(end), len(k)))
        for j, x in enumerate(k):
            i = np.where(src == x)[0]
            if len(i):
                out[:, j] = m[end][:, i[0]] / 1e6
        return out

    def expiry(snaps, dte_there, dte):
        out = np.zeros((len(end), len(k)))
        have = [m for m in snaps if dte_there in snaps[m]]
        for r, t in enumerate(hm):
            kk, nc, np_, sd0, left0 = snaps[min(have, key=lambda m: abs(m - t))][dte_there]
            sd = sd0 * np.sqrt((dte * 1440 + 1020 - t) / left0)
            v = (nc - np_) * 100 * M.gamma(s[r], kk, sd) * s[r] ** 2 * .01 / 1e6
            i = np.isin(k, kk)
            out[r, i] = v[np.searchsorted(kk, k[i])]
        return out

    snaps = M.snapshots("QQQ", day)
    got = {}
    for dte in sorted({x for v in snaps.values() for x in v}):
        got[str(d0 + dt.timedelta(dte))] = expiry(snaps, dte, dte)
    known = pick(ks, net)
    if day in BORROW:
        other, exps = BORROW[day]
        o0, os = dt.date.fromisoformat(other), M.snapshots("QQQ", other)
        for e in exps:
            e_ = dt.date.fromisoformat(e)
            got[e] = expiry(os, (e_ - o0).days, (e_ - d0).days)
            known = known + got[e]
    got["còn lại"] = pick(kf, full) - known
    zero = known - sum(v for e, v in got.items() if e != "còn lại")
    return zero, got, g, k, s


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for day in ("2026-12-16", "2026-12-18", "2026-12-21"):
        zero, got, g, k, s = parts(day)
        away = (np.abs(k / s[:, None] - 1) > .025) & ~np.isnan(g) & (np.abs(zero) < 5)
        y, put = g[away], (k < s[:, None])[away]
        print(f"{day}: {away.sum()} ô xa giá")
        o = zero.copy()
        for e, v in got.items():
            o = o + v
            z = o[away]
            r = lambda m: f"{y[m].sum() / z[m].sum():5.2f}" if m.sum() > 20 else "   – "
            print(f"   tới {e:10} lệch {np.abs(y - z).sum() / np.abs(y).sum():4.0%}  mẫu/mình: put {r(put)} call {r(~put)}  tương quan {np.corrcoef(y, z)[0, 1]:.3f}")
        names = list(got)
        x = np.array([v[away] for v in got.values()]).T
        w = 1 / np.sqrt(np.abs(y) + 20)
        c = nnls(x, y, w)
        print("   trọng số:", " ".join(f"{n[5:] if n[0] == '2' else n}:{v:.2f}" for n, v in zip(names, c)),
              f"| lệch {np.abs(y - x @ c).sum() / np.abs(y).sum():.0%}")
