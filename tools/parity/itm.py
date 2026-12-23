"""Giả thuyết: mẫu chỉ cộng hợp đồng có khớp lệnh, nên hợp đồng trong tiền của các kỳ sau 0DTE thường vắng mặt.
Thay bằng trọng số trung bình chỉ dựa vào khoảng cách trong tiền: a + (1 - a) exp(-độ sâu / w), độ sâu tính theo % giá. Kỳ 0DTE giữ nguyên.
Chấm: mức từng phút 10 phiên (chọn tham số trên phiên khác) và ô lưới 5m. Chỉ số trtrade1, không gọi API.
Chạy: python -m tools.parity.itm"""
import datetime as dt
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.parity import cumulative as C
from tools.parity import dips as D
from tools.parity import model as M

GRID = [(1.0, 1.0)] + list(itertools.product((0.0, 0.2, 0.4, 0.6, 0.8), (0.001, 0.5, 1.0, 2.0, 4.0)))   # (a, w)


def far_parts(day, hms, ks, s):
    """GEX call, put của các kỳ sau 0DTE: (2, phút, strike), USD."""
    out = D.contracts(day, hms, ks, s)[1]
    return out.sum(0) * 1e6


def borrowed(day, hms, ks, s, last="2027-01-22"):
    """Như far_parts, cho các kỳ tới `last` mà phiên này thiếu: mượn số hợp đồng của phiên sau gần nhất có kỳ đó."""
    d0, out, src = dt.date.fromisoformat(day), np.zeros((2, len(hms), len(ks))), {}
    mine = {x for v in M.snapshots("QQQ", day).values() for x in v}
    for other in (d for d in M.days() if d > day):
        o0 = dt.date.fromisoformat(other)
        for dte in {x for v in M.snapshots("QQQ", other).values() for x in v}:
            e = o0 + dt.timedelta(dte)
            if str(e) <= last and (e - d0).days not in mine and e not in src:
                src[e] = (other, dte)
    for e, (other, dte) in src.items():
        snaps, n = M.snapshots("QQQ", other), (e - d0).days
        have = [m for m in snaps if dte in snaps[m]]
        for r, t in enumerate(hms):
            kk, nc, np_, sd0, left = snaps[min(have, key=lambda m: abs(m - t))][dte]
            u = 100 * M.gamma(s[r], kk, sd0 * np.sqrt((n * 1440 + 1020 - t) / left)) * s[r] ** 2 * .01
            i = np.isin(ks, kk)
            j = np.searchsorted(kk, ks[i])
            out[0, r, i] += (nc * u)[j]
            out[1, r, i] -= (np_ * u)[j]
    return out, sorted(str(e) for e in src)


def weight(ks, s, a, w):
    """(2, phút, strike): trọng số call, put. Call trong tiền khi strike dưới giá, put thì ngược lại."""
    x = (s[:, None] - ks) / s[:, None] * 100
    f = lambda depth: np.where(depth > 0, a + (1 - a) * np.exp(-np.maximum(depth, 0) / w), 1.0)
    return np.stack([f(x), f(-x)])


def run(job):
    day, fill = job
    ks, s, net, _, q = C.load(day)
    hms = [570 + j for j in range(len(s))]
    far = far_parts(day, hms, ks, s)
    zero = net - far.sum(0)
    if fill:
        far = far + borrowed(day, hms, ks, s)[0]
    score, cell = [], []
    f = M.ROOT / f"data/quantdecay/grid/QQQ-{day}-5m-gex.json"
    if f.exists():
        hm, k, g, _ = D.grid(day)
        end = [min(t - 571, len(s) - 1) for t in hm]
        has = np.isin(k, ks)
        i, g = np.searchsorted(ks, k[has]), g[:, has]
    for a, w in GRID:
        x = zero + (far * (1 if a == 1 else weight(ks, s, a, w))).sum(0)
        score.append(C.hits(ks, s, np.cumsum(x, 0), q, C.WINDOW)[:3])
        if f.exists():
            o, ok = x[end][:, i] / 1e6, ~np.isnan(g)
            cell.append(np.abs(o - g)[ok].sum() / np.abs(g[ok]).sum())
    return day, score, cell


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for fill in (False, True):
        print("=== bù các kỳ thiếu tới 22/01 bằng hợp đồng phiên sau" if fill else "=== chỉ kỳ có sẵn")
        with ProcessPoolExecutor(5) as ex:
            got = list(ex.map(run, [(d, fill) for d in M.days()]))
        a, days = np.array([x[1] for x in got]), [x[0] for x in got]
        show = lambda v: "CR {:.1%} PS {:.1%} flip {:.1%}".format(*v)
        for day, _, cell in got:
            if cell:
                j = int(np.argmin(cell))
                print(day, f"lệch ô 5m: đủ trọng số {cell[0]:.1%}, tốt nhất {cell[j]:.1%} ở a, w = {GRID[j]}")
        for j in np.argsort(-a.mean((0, 2)))[:6]:
            print("a, w =", GRID[j], show(a[:, j].mean(0)))
        print("không giảm phần trong tiền:", show(a[:, 0].mean(0)))
        held = []
        for i, d in enumerate(days):
            j = int(np.argmax(np.delete(a, i, 0).mean((0, 2))))
            held.append(a[i, j])
            print("  ", d, "trước", show(a[i, 0]), "| để riêng", show(a[i, j]), GRID[j])
        print("để riêng, trung bình:", show(np.mean(held, 0)))
