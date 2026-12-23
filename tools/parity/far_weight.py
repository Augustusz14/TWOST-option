"""Vòng 6: kỳ sau 0DTE có bị cộng thừa không. (1) Tỉ lệ ô mẫu / GEX kỳ xa của mình ở strike cách giá trên 2,5%.
(2) Chấm lại mức cộng dồn, chỉ OI, với kỳ xa nhân f; f chọn trên phiên khác. Chạy: python -m tools.parity.far_weight"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.parity import cumulative as C
from tools.parity import model as M

FS = (0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0)


def split(day):
    """(ks, s, 0DTE, kỳ xa, số mẫu), hai ma trận phút x strike."""
    ks, s, net, _, q = C.load(day)
    zero = np.zeros_like(net)
    fr = [f for f in M.frames("QQQ", day).values()]
    for j, (_, r) in enumerate(fr[:len(net)]):
        zero[j, np.searchsorted(ks, r[:, 0])] = r[:, 1] + r[:, 2]
    return ks, s, zero, net - zero, q


def run(day):
    ks, s, zero, far, q = split(day)
    return day, [C.hits(ks, s, np.cumsum(zero + f * far, 0), q, C.WINDOW)[:3] for f in FS]


def cells(p):
    day = p.name[4:14]
    d = json.loads(p.read_text(encoding="utf-8"))
    g = np.array([[np.nan if v is None else v for v in r] for r in d["gex"]], float)
    g = g if g.shape == (len(d["times"]), len(d["strikes"])) else g.T
    ks, s, zero, far, _ = split(day)
    k = np.array(d["strikes"], float)
    has = np.isin(k, ks)
    i = np.searchsorted(ks, k[has])
    rows = [min(M.mins(t) - 570 + 4, len(s) - 1) for t in d["times"]]
    g, z, f, px = g[:, has] * 1e6, zero[rows][:, i], far[rows][:, i], s[rows][:, None]
    away = (np.abs(k[has] - px) > px * .025) & (np.abs(f) > 1e7) & (np.abs(z) < .1 * np.abs(f))
    empty = np.isnan(g) | (g == 0)
    r = np.where(empty, 0, g)[away] / f[away]
    print(day, f"ô xa giá: {away.sum()}, ô mẫu trống {empty[away].mean():.0%}, tỉ lệ mẫu/mình: tứ phân vị",
          np.round(np.quantile(r, (.25, .5, .75)), 2), f"tổng/tổng {np.abs(np.where(empty, 0, g)[away]).sum() / np.abs(f[away]).sum():.2f}")
    for n, a, b in (("sáng", 0, 24), ("trưa", 24, 54), ("chiều", 54, 78)):
        m = away[a:b]
        print("   ", n, f"tổng/tổng {np.abs(np.where(empty, 0, g)[a:b][m]).sum() / np.abs(f[a:b][m]).sum():.2f}", f"cùng dấu {np.mean((g[a:b][m] * f[a:b][m]) > 0):.0%}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    C.on_their_grid()
    for p in sorted((M.ROOT / "data/quantdecay/grid").glob("QQQ-*-5m-gex.json")):
        cells(p)
    with ProcessPoolExecutor(6) as ex:
        t = dict(ex.map(run, M.days()))
    a, days = np.array(list(t.values())), list(t)
    show = lambda v: "CR {:.1%} PS {:.1%} flip {:.1%}".format(*v)
    for j, f in enumerate(FS):
        print(f"kỳ xa x{f}:", show(a[:, j].mean(0)))
    held = [a[i, int(np.argmax(np.delete(a, i, 0).mean((0, 2))))] for i in range(len(days))]
    print("để riêng:", show(np.mean(held, 0)), "f chọn:", [FS[int(np.argmax(np.delete(a, i, 0).mean((0, 2))))] for i in range(len(days))])
