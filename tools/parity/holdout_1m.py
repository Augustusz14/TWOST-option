"""T051: chấm trọng số phần trong tiền (itm.weight, a = 0,4, w = 2, chọn trên 28 cột 09:30-10:04) ở 45 cột mới 10:05-10:49 ngày
22/12/2026. Không chỉnh tham số. Mẫu: CR, PS, flip tính bằng quy tắc đã khớp ngay trên lưới 1m của họ.
Cột trtrade1 không chụp thì giữ ảnh phút trước, như server. Kỳ hạn: các kỳ đã lưu lúc 10:49. Chạy: python -m tools.parity.holdout_1m"""
import datetime as dt
import gzip
import json
import sys

import numpy as np

from server import gex, trtrade
from tools.parity import cumulative as C
from tools.parity import itm

FROZEN, DAY = (0.4, 2.0), dt.date(2026, 12, 22)


def load():
    d = json.loads((C.M.ROOT / "data/ours/live/QD-QQQ-2026-12-22-1m-grid-0930-1049.json").read_text(encoding="utf-8"))
    k, g = np.array(d["strikes"], float), np.array(d["grid_theo_strike"], float).T
    b, _, _, _ = gex._book("QQQ", "all")
    b = {**b, "round": b["round"] * 0}
    frames = trtrade.frames("QQQ", DAY)
    ks = np.unique(np.concatenate([b["k"], k]))
    zero, far, s = np.zeros((len(g), len(ks))), np.zeros((2, len(g), len(ks))), np.zeros(len(g))
    front = b["exp"] == DAY.toordinal()
    held = 0
    for r, t in enumerate(d["times"]):
        end = dt.datetime.combine(DAY, dt.time(*map(int, t.split(":"))), gex.ET).timestamp() + 59
        f = [x for x in frames if x[0] <= end][-1]
        held += end - f[0] > 60
        s[r] = f[1]
        v = gex.contract_gex(b, b["oi"], s[r], gex._years(b["exp"], gex.et(end)))
        for c, sg in enumerate((1, -1)):
            m = ~front & (b["sign"] == sg)
            np.add.at(far[c, r], np.searchsorted(ks, b["k"][m]), v[m])
        i = np.searchsorted(ks, f[2])
        ok = np.isin(f[2], ks)
        zero[r, i[ok]] = (np.asarray(f[3]["gex"][0]) + np.asarray(f[3]["gex"][1]))[ok]
    return d["times"], k, g, ks, s, zero / 1e6, far / 1e6, held


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    times, k, g, ks, s, zero, far, held = load()
    n = times.index("10:05")
    tot = np.cumsum(g, 0)
    fl, _ = C.flips(k, tot, s, C.WINDOW)
    q = dict(cr=k[tot.argmax(1)], ps=k[tot.argmin(1)], flip=fl)
    print(f"{len(times)} cột, {held} cột giữ ảnh phút trước; PS mẫu tính từ lưới đổi ở:",
          [(times[i], q["ps"][i]) for i in range(len(times)) if i == 0 or q["ps"][i] != q["ps"][i - 1]])
    i, res = np.searchsorted(ks, k), {}
    for name, w in (("hiện tại", 1.0), ("a=0,4 w=2", itm.weight(ks, s, *FROZEN))):
        x = zero + (far * w).sum(0)
        cum = np.cumsum(x, 0)
        for part, sel in (("28+7 cột cũ", slice(0, n)), ("45 cột mới", slice(n, None))):
            o, m = x[sel][:, i], g[sel]
            mine, _ = C.flips(ks, cum, s, C.WINDOW)
            a, b_ = mine[sel], q["flip"][sel]
            f_ok = np.where(np.isnan(b_), np.isnan(a), np.abs(a - b_) <= C.M.FLIP_TOL)
            res[name, part] = (np.mean(ks[cum.argmax(1)][sel] == q["cr"][sel]), np.mean(ks[cum.argmin(1)][sel] == q["ps"][sel]), f_ok.mean())
            print(f"{name:10} {part:12} lệch ô {np.abs(o - m).sum() / np.abs(m).sum():.1%}  lệch tổng theo strike "
                  f"{np.abs(o.sum(0) - m.sum(0)).sum() / np.abs(m.sum(0)).sum():.1%}  CR {res[name, part][0]:.1%} PS {res[name, part][1]:.1%} flip {res[name, part][2]:.1%}")
        print("     PS của mình đổi ở:", [(times[j], ks[cum.argmin(1)][j]) for j in range(len(times)) if j == 0 or cum.argmin(1)[j] != cum.argmin(1)[j - 1]])
        print("     cộng dồn 10:49, mình / mẫu:", {int(y): (round(cum[-1, np.searchsorted(ks, y)]), round(tot[-1, np.searchsorted(k, y)])) for y in (630, 650, 660, 665, 667, 668, 669, 670, 680)})
