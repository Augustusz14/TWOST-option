"""Vòng 4: mức tính trên GEX CỘNG DỒN từ 09:30 (phiên "Clone option" tìm ra trên lưới mẫu 21/12), so với cột hiện tại.
Có thể cộng thêm khối lượng 0DTE ƯỚC LƯỢNG từ đường giá: c x tổng exp(-|K - S| / w), x r10 ở strike chia hết 10, x r5 ở strike lẻ 5, chỉ phía ngoài tiền.
Hình dạng này đọc từ lưới mẫu 21/12, nên điểm có thêm bản không tính phiên đó.
Chỉ dùng số trtrade1. Chọn tham số trên các phiên khác, chấm trên phiên để riêng.
Ra: data/parity/cumulative.json. Chạy: python -m tools.parity.cumulative"""
import gzip
import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from tools.parity import model as M

WS = (3.5, 6.0, 10.0)
WINDOW = 0.00684  # quá khoảng này so với giá thì ô flip để trống
GRID = [dict(cum=u, c=c, w=w, r5=r5, r10=r10) for u, c, w, r5, r10 in
        itertools.product((False, True), (0, 15, 30, 60, 100), WS, (1.0, 1.75, 2.5), (1.0, 2.5, 4.0, 6.0))
        if c or (w == WS[0] and r5 == 1.0 and r10 == 1.0)]


def flips(ks, a, s, window):
    """(flip hiện ở từng cột, mọi chỗ đổi dấu). Chỗ đổi dấu gần giá nhất theo cả hai chiều, bỏ qua strike bằng 0, rồi trung
    bình 3 cột gần nhất theo trọng số 3-2-1. Trống khi chỗ đổi dấu của chính cột đó cách giá quá `window`."""
    n = len(a)
    i = np.maximum.accumulate(np.where(a != 0, np.arange(a.shape[1]), 0), 1)[:, :-1]
    x, y, kx = np.take_along_axis(a, i, 1), a[:, 1:], ks[i]
    with np.errstate(divide="ignore", invalid="ignore"):
        every = np.where(x * y < 0, kx - x * (ks[1:] - kx) / (y - x), np.nan)
    d = np.where(np.isnan(every), np.inf, np.abs(every - s[:, None]))
    raw = every[np.arange(n), d.argmin(1)]
    top, low = np.zeros(n), np.zeros(n)
    for lag, w in enumerate((3, 2, 1)):
        v = np.r_[np.full(lag, np.nan), raw[:n - lag]]
        top, low = top + np.where(np.isnan(v), 0, v * w), low + np.where(np.isnan(v), 0, w)
    return np.where(d.min(1) <= s * window, top / np.maximum(low, 1), np.nan), every


REST_SD = 0.13       # độ lệch chuẩn (sigma x căn T) giả định cho các kỳ ngoài 10 kỳ gần nhất, chỉ để dời theo giá trong ngày


def add_rest(day, hms, ks, s, net):
    """Cộng phần các kỳ trtrade1 không trả riêng: GEX gộp mọi kỳ (expiry=all) trừ 0DTE và các kỳ đã có, ở ảnh gần phút đó nhất."""
    p = M.ROOT / f"data/parity/all/QQQ/{day}.json"
    if not p.exists():
        return ks, net
    snaps = json.loads(p.read_text(encoding="utf-8"))
    al = np.unique(np.concatenate([ks] + [[r[0] for r in v["rows"]] for v in snaps.values()]))
    big = np.zeros((len(net), len(al)))
    big[:, np.searchsorted(al, ks)] = net
    at, rest = [], []
    for ts, v in snaps.items():
        j = int(np.argmin([abs(M.mins(h) - M.mins(ts)) for h in hms]))
        k = np.array([r[0] for r in v["rows"]])
        i, full = np.searchsorted(al, k), np.zeros(len(al))
        full[i] = [r[1] for r in v["rows"]]
        have = np.zeros(len(al), bool)
        have[i] = True
        at.append(M.mins(ts))
        rest.append(np.where(have, full - big[j], 0) / np.maximum(M.gamma(v["spot"], al, REST_SD) * v["spot"] ** 2, 1e-9))
    near = [int(np.argmin([abs(a - M.mins(h)) for a in at])) for h in hms]
    return al, big + np.array(rest)[near] * M.gamma(s[:, None], al, REST_SD) * s[:, None] ** 2


def load(day, rest=False):
    """Ma trận phút x strike: GEX ròng mọi kỳ, GEX một hợp đồng 0DTE, phía ngoài tiền, và số mẫu từng phút.
    rest=True cộng cả kỳ xa lấy từ expiry=all; mặc định tắt vì phần put xa thành thừa so với lưới mẫu (research.md)."""
    b = json.loads(gzip.decompress((M.ROOT / "data/trtrade/QQQ" / f"{day}.json.gz").read_bytes()))
    cols, q = [], M.theirs(day)
    for f in b["frames"]:
        r = np.array([x[:5] for x in f["rows"] if None not in x[:5]], float)
        if not f.get("spot") or not len(r):
            continue
        r, s = r[np.argsort(r[:, 0])], float(f["spot"])
        got = M.invert(r, s)
        kf, nf = M.far("QQQ", day, f["minute"], 17, 0, 5.0, 3, 45, s)
        cols.append((f["minute"], s, r, got, kf, nf))
    ks = np.unique(np.concatenate([x for c in cols for x in (c[2][:, 0], c[4])]))
    net, unit = np.zeros((len(cols), len(ks))), np.zeros((len(cols), len(ks)))
    for j, (_, s, r, got, kf, nf) in enumerate(cols):
        i = np.searchsorted(ks, r[:, 0])
        net[j, i] += r[:, 1] + r[:, 2]
        net[j, np.searchsorted(ks, kf)] += nf
        if got:
            unit[j, i] = 100 * M.gamma(s, r[:, 0], np.maximum(got[3], 1e-4)) * s * s * .01
    s = np.array([c[1] for c in cols])
    if rest:
        old, (ks, net) = ks, add_rest(day, [c[0] for c in cols], ks, s, net)
        wide = np.zeros((len(cols), len(ks)))
        wide[:, np.searchsorted(ks, old)] = unit
        unit = wide
    col = lambda c: np.array([(q.get(x[0]) or {}).get(c) or np.nan for x in cols], float)
    return ks, s, net, unit, {c: col(c) for c in ("cr", "ps", "flip")}


def ranked(ks, row, n=3):
    """n strike lớn nhất của một hàng, bỏ strike sát ±1 của mức đã chọn (quy tắc wall 2, 3 đọc trên lưới mẫu 21/12)."""
    got = []
    for i in np.argsort(-row):
        if row[i] <= 0 or len(got) == n:
            break
        if all(abs(ks[i] - k) > 1 for k in got):
            got.append(float(ks[i]))
    return got + [None] * (n - len(got))


def day_levels(day):
    """{HH:MM: các mức} theo GEX mọi kỳ cộng dồn từ 09:30, chỉ OI, không có ước lượng nào."""
    ks, s, net, _, _ = load(day)
    a, out = np.cumsum(net, 0), {}
    fl, _ = flips(ks, a, s, WINDOW)
    hm = [f["minute"] for f in json.loads(gzip.decompress((M.ROOT / "data/trtrade/QQQ" / f"{day}.json.gz").read_bytes()))["frames"]
          if f.get("spot") and any(None not in x[:5] for x in f["rows"])]
    for j, t in enumerate(hm):
        up, dn = ranked(ks, a[j]), ranked(ks, -a[j])
        out[t] = dict(price=float(s[j]), cr=up[0], cw2=up[1], cw3=up[2], ps=dn[0], pw2=dn[1], pw3=dn[2],
                      flip=None if np.isnan(fl[j]) else round(float(fl[j]), 2))
    return out


def hits(ks, s, a, q, window):
    ok = ~np.isnan(q["cr"])
    fl, every = flips(ks, a, s, window)
    blank = np.isnan(q["flip"])
    f = np.where(blank, np.isnan(fl), np.abs(fl - q["flip"]) <= M.FLIP_TOL)
    near = blank | (np.nanmin(np.where(np.isnan(every), np.inf, np.abs(every - q["flip"][:, None])), axis=1) <= M.FLIP_TOL)
    return [float(v[ok].mean()) for v in (ks[a.argmax(1)] == q["cr"], ks[a.argmin(1)] == q["ps"], f, near)]


def run(day):
    ks, s, net, unit, q = load(day)
    sign = np.where(ks > s[:, None], 1, -1)
    ker = {w: np.cumsum(np.exp(-np.abs(ks - s[:, None]) / w), 0) for w in WS}
    out = []
    for g in GRID:
        a = net + unit * sign * g["c"] * ker[g["w"]] * np.where(ks % 10 == 0, g["r10"], np.where(ks % 5 == 0, g["r5"], 1))
        out.append(hits(ks, s, np.cumsum(a, 0) if g["cum"] else a, q, WINDOW))
    return day, out


def on_their_grid():
    """Khung 5m, ba phiên có lưới, so với đúng số họ hiện ở khung 5m: quy tắc trên lưới của họ, rồi cùng quy tắc trên số trtrade1."""
    for p in sorted((M.ROOT / "data/quantdecay/grid").glob("QQQ-*-5m-gex.json")):
        d, day = json.loads(p.read_text(encoding="utf-8")), p.name[4:14]
        g = np.array([[np.nan if v is None else v for v in r] for r in d["gex"]], float)
        g = np.nan_to_num(g if g.shape == (len(d["times"]), len(d["strikes"])) else g.T)
        rows = {r[0]: r[1:] for r in json.loads((p.parent / p.name.replace("gex", "levels")).read_text(encoding="utf-8"))["rows"]}
        v = np.array([[np.nan if x is None else x for x in rows.get(t, [None] * 4)] for t in d["times"]], float)
        s, num = v[:, 0], dict(cr=v[:, 1], ps=v[:, 2], flip=v[:, 3])
        ks, px, net, _, _ = load(day)
        end = [min(M.mins(t) - 570 + 4, len(px) - 1) for t in d["times"]]
        for name, k, a, price in (("lưới mẫu, cột hiện tại", np.array(d["strikes"], float), g, s),
                                  ("lưới mẫu, cộng dồn", np.array(d["strikes"], float), np.cumsum(g, 0), s),
                                  ("số trtrade1, cộng dồn", ks, np.cumsum(net[end], 0), px[end])):
            print(day, f"5m {name:24} CR {{:.1%}} PS {{:.1%}} flip {{:.1%}}".format(*hits(k, price, a, num, WINDOW)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    on_their_grid()
    with ProcessPoolExecutor(6) as ex:
        t = dict(ex.map(run, M.days()))
    a, days = np.array(list(t.values())), list(t)
    show = lambda v: "CR {:.1%} PS {:.1%} flip {:.1%} | trần flip {:.1%}".format(*v)
    out = {}
    for name, cum, vol in (("cột hiện tại, chỉ OI", False, False), ("cộng dồn, chỉ OI", True, False),
                           ("cột hiện tại, có ước lượng", False, True), ("cộng dồn, có ước lượng", True, True)):
        idx = [i for i, g in enumerate(GRID) if g["cum"] == cum and (vol or g["c"] == 0)]
        sub = a[:, idx]
        held = []
        for i, d in enumerate(days):
            j = int(np.argmax(np.delete(sub, i, 0)[:, :, :3].mean((0, 2))))
            held.append(sub[i, j])
            if cum and vol:
                print("  ", d, show(sub[i, j]), GRID[idx[j]])
        out[name] = dict(heldout=np.mean(held, 0).tolist(), per_day={d: v.tolist() for d, v in zip(days, held)},
                         config=GRID[idx[int(np.argmax(sub[:, :, :3].mean((0, 2))))]])
        rest = np.mean([v for d, v in zip(days, held) if d != "2026-12-21"], 0)
        out[name]["heldout_without_1221"] = rest.tolist()
        print("   không tính 21/12:", show(rest))
        print(f"{name:28} để riêng: {show(np.mean(held, 0))}   tốt nhất {out[name]['config']}")
    (M.ROOT / "data/parity/cumulative.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
