"""Ô lưới mẫu rơi xuống rồi trở lại sau một cột: mức rơi có bằng phần của một kỳ hạn (hoặc một hợp đồng) không.
Đối chứng: nhân mọi phần đóng góp của ô với một hệ số ngẫu nhiên, giữ nguyên số ứng viên và cỡ số. Không gọi API.
Chạy: python -m tools.parity.dips"""
import datetime as dt
import json
import sys

import numpy as np

from tools.parity import cumulative as C
from tools.parity import model as M

DAYS = ("2026-12-16", "2026-12-18", "2026-12-21")
TOL = 0.05


def grid(day):
    d = json.loads((M.ROOT / f"data/quantdecay/grid/QQQ-{day}-5m-gex.json").read_text(encoding="utf-8"))
    g = np.array([[np.nan if v is None else v for v in r] for r in d["gex"]], float)
    g = g if g.shape == (len(d["times"]), len(d["strikes"])) else g.T
    rows = json.loads((M.ROOT / f"data/quantdecay/grid/QQQ-{day}-5m-levels.json").read_text(encoding="utf-8"))["rows"]
    v = {r[0]: r[1:] for r in rows}
    v = np.array([[np.nan if x is None else x for x in v.get(t, [None] * 4)] for t in d["times"]], float)
    return [M.mins(t) + 5 for t in d["times"]], np.array(d["strikes"], float), g, v


def contracts(day, hm, k, s):
    """Mảng (kỳ, 2, cột, strike) triệu USD: phần call và put của từng kỳ sau 0DTE."""
    snaps = M.snapshots("QQQ", day)
    dtes = sorted({x for v in snaps.values() for x in v})
    out = np.zeros((len(dtes), 2, len(hm), len(k)))
    for a, dte in enumerate(dtes):
        have = [m for m in snaps if dte in snaps[m]]
        for r, t in enumerate(hm):
            kk, nc, np_, sd0, left = snaps[min(have, key=lambda m: abs(m - t))][dte]
            u = 100 * M.gamma(s[r], kk, sd0 * np.sqrt((dte * 1440 + 1020 - t) / left)) * s[r] ** 2 * .01 / 1e6
            i = np.isin(k, kk)
            j = np.searchsorted(kk, k[i])
            out[a, 0, r, i], out[a, 1, r, i] = (nc * u)[j], (-np_ * u)[j]
    return dtes, out


def zero_dte(day, hm, k):
    fr, out = M.frames("QQQ", day), np.zeros((len(hm), len(k)))
    for r, t in enumerate(hm):
        x = fr[f"{(t - 1) // 60:02d}:{(t - 1) % 60:02d}"][1]
        i = np.isin(k, x[:, 0])
        out[r, i] = (x[:, 1] + x[:, 2])[np.searchsorted(x[:, 0], k[i])] / 1e6
    return out


def dips(g):
    """(cột, strike, mức đổi) của ô lệch hẳn hai cột kề, trong khi hai cột kề gần bằng nhau. Bỏ cột đầu và cuối."""
    base = (g[:-2] + g[2:]) / 2
    drop = base - g[1:-1]
    ok = (np.abs(drop) > 25) & (np.abs(drop) > .2 * np.abs(base)) & (np.abs(g[:-2] - g[2:]) < .15 * np.abs(drop))
    r, c = np.where(ok)
    return r + 1, c, drop[r, c], base[r, c]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rng, pool = np.random.default_rng(0), []
    for day in DAYS:
        hm, k, g, v = grid(day)
        s = v[:, 0]
        dtes, part = contracts(day, hm, k, s)
        r, c, drop, base = dips(g)
        toward = np.sign(drop) == np.sign(base)
        print(f"{day}: {len(r)} ô nhảy một cột rồi trở lại; {toward.mean():.0%} là rơi về 0; mức rơi trung vị {np.median(np.abs(drop) / np.maximum(np.abs(base), 1)):.0%} giá trị ô")
        for name, cand in (("cả kỳ", part.sum(1)), ("một hợp đồng", part.reshape(-1, *part.shape[2:]))):
            x = cand[:, r, c]                                    # ứng viên x ô
            near = lambda f: (np.abs(x * f - drop) < TOL * np.abs(drop)).any(0)
            real = near(1.0)
            fake = np.array([near(np.exp(rng.uniform(.12, .5, len(r)) * rng.choice([-1, 1], len(r)))).mean() for _ in range(400)])
            print(f"   {name:12} khớp trong {TOL:.0%}: {real.mean():.1%}   đối chứng {fake.mean():.1%} (cao nhất trong 400 lần {fake.max():.1%})")
        ours = part.sum((0, 1)) + zero_dte(day, hm, k)
        pool.append((part[:, :, r, c], drop, base, np.abs(ours[r, c] - base) < .15 * np.abs(base)))
        far = np.abs(k[c] / s[r] - 1)
        for lo, hi in ((0, .01), (.01, .025), (.025, .2)):
            m = (far >= lo) & (far < hi)
            print(f"   cách giá {lo:.1%}-{hi:.1%}: {m.sum()} ô nhảy trên {((np.abs(k / s[:, None] - 1) >= lo) & (np.abs(k / s[:, None] - 1) < hi) & (np.abs(g) > 25)).sum()} ô")
        # cùng cột có nhiều ô nhảy không
        n = np.bincount(r, minlength=len(hm))
        print("   ô nhảy theo cột: trung vị", int(np.median(n)), "nhiều nhất", sorted(((int(a), f"{(hm[i] - 5) // 60:02d}:{(hm[i] - 5) % 60:02d}") for i, a in enumerate(n)), reverse=True)[:4])
        # điểm mất: lấp ô nhảy bằng trung bình hai cột kề, rồi tính lại mức trên chính lưới mẫu
        f = np.nan_to_num(g.copy())
        f[r, c] = base
        up = np.nan_to_num(g.copy())                            # lấp mạnh hơn: trung vị trượt 5 cột
        for i in range(len(up)):
            up[i] = np.nanmedian(np.nan_to_num(g)[max(0, i - 2):i + 3], 0)
        q = dict(cr=v[:, 1], ps=v[:, 2], flip=v[:, 3])
        for name, a in (("lưới gốc", np.nan_to_num(g)), ("lấp ô nhảy", f), ("làm phẳng 5 cột", up)):
            print(f"   {name:16}", "CR {:.1%} PS {:.1%} flip {:.1%}".format(*C.hits(k, s, np.cumsum(a, 0), q, C.WINDOW)))
    # đối chứng chặt: xáo tỉ lệ mức rơi / giá trị ô giữa các ô, nên "rơi gần về 0" không tự tạo ra trùng khớp
    print("gộp ba phiên (p = tỉ lệ lần đối chứng khớp bằng hoặc hơn số thật)")
    cand = np.concatenate([p for p, *_ in [(np.pad(p, ((0, 12 - len(p)), (0, 0), (0, 0))),) for p, *_ in pool]], 2)
    drop, base, ok = (np.concatenate([x[i] for x in pool]) for i in (1, 2, 3))
    big = np.abs(base) > 25                                     # chia được cho giá trị ô
    for label, m in (("mọi ô nhảy", big), ("ô mà tổng của mình khớp mẫu trong 15%", big & ok)):
        for name, x in (("cả kỳ", cand.sum(1)[:, m]), ("một hợp đồng", cand.reshape(-1, cand.shape[2])[:, m])):
            hit = lambda d, tol: (np.abs(x - d) < tol * np.abs(d)).any(0).mean()
            for tol in (.05, .1):
                real, frac = hit(drop[m], tol), drop[m] / base[m]
                fake = np.array([hit(rng.permutation(frac) * base[m], tol) for _ in range(2000)])
                print(f"   {label}, {name}, sai số {tol:.0%}: {real:.1%} của {m.sum()} ô, xáo {fake.mean():.1%}, p = {np.mean(fake >= real):.3f}")
