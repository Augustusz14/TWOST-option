"""Hiệu chỉnh strike bội số 5 của server (ROUND_PEAK 0,19, bước 5, kỳ 3 đến 45 ngày) đúng hay sai: chỉ OI, 10 kỳ, bật và tắt.
(1) ô lưới mẫu 16, 18, 21/12; (2) mức từng phút 10 phiên. Chạy: python -m tools.parity.round_strike"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.parity import cumulative as C
from tools.parity import model as M

PEAKS = (0.0, 0.01, 0.02, 0.05, 0.1, 0.19)


def boost(day, ks, s):
    """GEX thêm vào ở strike tròn khi đỉnh = 1 (tuyến tính theo đỉnh)."""
    out = np.zeros((len(s), len(ks)))
    for j, x in enumerate(s):
        k1, a = M.far("QQQ", day, f"{(570 + j) // 60:02d}:{(570 + j) % 60:02d}", 17, 1.0, 5.0, 3, 45, x)
        k0, b = M.far("QQQ", day, f"{(570 + j) // 60:02d}:{(570 + j) % 60:02d}", 17, 0, 5.0, 3, 45, x)
        i = np.isin(k1, ks)
        out[j, np.searchsorted(ks, k1[i])] = (a - b)[i]
    return out


def run(day):
    ks, s, net, _, q = C.load(day)
    add = boost(day, ks, s)
    score = [C.hits(ks, s, np.cumsum(net + p * add, 0), q, C.WINDOW)[:3] for p in PEAKS]
    f = M.ROOT / f"data/quantdecay/grid/QQQ-{day}-5m-gex.json"
    if not f.exists():
        return day, score, None
    d = json.loads(f.read_text(encoding="utf-8"))
    g = np.array([[np.nan if v is None else v for v in r] for r in d["gex"]], float)
    g = g if g.shape == (len(d["times"]), len(d["strikes"])) else g.T
    k = np.array(d["strikes"], float)
    end = [min(M.mins(t) - 570 + 4, len(s) - 1) for t in d["times"]]
    has = np.isin(k, ks)
    i = np.searchsorted(ks, k[has])
    g, k, px = g[:, has], k[has], s[end][:, None]
    near = (np.abs(k - px) <= 15) & ~np.isnan(g)
    cell = {}
    for name, m in (("bội số 5", near & (k % 5 == 0)), ("strike khác", near & (k % 5 != 0))):
        cell[name] = [float(np.abs(g[m] - ((net + p * add)[end][:, i] / 1e6)[m]).sum() / np.abs(g[m]).sum()) for p in PEAKS]
    return day, score, cell


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(5) as ex:
        got = list(ex.map(run, M.days()))
    print("đỉnh hiệu chỉnh:", *PEAKS)
    for day, _, cell in got:
        for n, v in (cell or {}).items():
            print(day, f"lệch ô cách giá ≤15, {n:12}", *(f"{x:.0%}" for x in v))
    a = np.array([x[1] for x in got])
    for j, p in enumerate(PEAKS):
        print(f"đỉnh {p}: CR {a[:, j, 0].mean():.1%} PS {a[:, j, 1].mean():.1%} flip {a[:, j, 2].mean():.1%}")
    held = [int(np.argmax(np.delete(a, i, 0).mean((0, 2)))) for i in range(len(a))]
    print("để riêng: đỉnh chọn", [PEAKS[j] for j in held], "CR {:.1%} PS {:.1%} flip {:.1%}".format(*np.mean([a[i, j] for i, j in enumerate(held)], 0)))
