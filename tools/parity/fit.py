"""Hồi quy công thức: chọn cấu hình trên các phiên khác, chấm trên phiên để riêng (lần lượt từng phiên).
CR, PS, wall và flip chọn riêng, vì mẫu có thể tính chúng từ hai tập kỳ hạn khác nhau.
Ra: data/parity/best.json. Chạy: python -m tools.parity.fit [bước phút, mặc định 3]"""
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.parity import model as M

WALL = [dict(side=s, round_peak=p, weight0=w, resid=r) for s, p, w, r in
        itertools.product((True, "cr", "ps", False), (0, 0.05, 0.19), (0.85, 1.0, 1.2), (False, True))]
FLIP = [dict(flip_scope=s, flip_window=w, round_peak=p, weight0=v, resid=r) for s, w, p, v, r in
        [*itertools.product(("0dte",), (None, 0.015, 0.01, 0.0075, 0.005), (0,), (1.0,), (False,)),
         *itertools.product(("all",), (None, 0.015, 0.01, 0.0075, 0.005), (0, 0.05, 0.19), (0.85, 1.0, 1.2, 1.5, 2.0), (False, True))]]
WALLS = tuple(c for c in M.LEVELS if c != "flip")


def run(job):
    day, every = job
    rate = lambda cfg, cs: [(lambda a: a[0] / a[1] if a[1] else np.nan)(r[c]) for r in [M.score({**M.BASE, **cfg}, only=[day], every=every)[day]] for c in cs]
    return day, [rate(c, WALLS) for c in WALL], [rate(c, ("flip",)) for c in FLIP]


def main(every="3"):
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(6) as ex:
        res = sorted(ex.map(run, [(d, int(every)) for d in M.days()]))
    w, f = np.array([r[1] for r in res]), np.array([r[2] for r in res])   # phiên x cấu hình x mức
    main_w = w[:, :, :2].mean(2)                                         # chọn theo CR và PS, có số ở mọi phút
    held = {c: [] for c in M.LEVELS}
    for i, (day, *_) in enumerate(res):
        j, k = int(np.argmax(np.delete(main_w, i, 0).mean(0))), int(np.argmax(np.delete(f[:, :, 0], i, 0).mean(0)))
        for n, c in enumerate(WALLS):
            held[c].append(w[i, j, n])
        held["flip"].append(f[i, k, 0])
        print(day, "CR %.0f%% PS %.0f%% flip %.0f%%" % tuple(100 * x for x in (w[i, j, 0], w[i, j, 1], f[i, k, 0])), WALL[j], FLIP[k])
    order = np.argsort(-main_w.mean(0))[:6]
    print("Xếp hạng trên mọi phiên:")
    for i in order:
        print("  ", " ".join(f"{c}={np.nanmean(w[:, i, n]):.0%}" for n, c in enumerate(WALLS)), WALL[i])
    for i in np.argsort(-f[:, :, 0].mean(0))[:3]:
        print("  ", f"flip={f[:, i, 0].mean():.0%}", FLIP[i])
    out = {"config": {**M.BASE, **WALL[order[0]]}, "flip_config": {**M.BASE, **FLIP[int(np.argmax(f[:, :, 0].mean(0)))]}, "heldout": {c: float(np.nanmean(v)) for c, v in held.items()}}
    (M.ROOT / "data/parity/best.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("để riêng:", {c: f"{v:.1%}" for c, v in out["heldout"].items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
