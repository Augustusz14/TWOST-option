"""Vòng 3: dò ngưỡng vào trên phiên để chỉnh, và dò y như vậy trên mức giả để biết tỷ lệ cao có phải chỉ do chọn lọc hay không.

Mỗi trigger thử 9 cặp ngưỡng x các điều kiện trong FILTERS, giữ cái có cận dưới cao nhất. Làm đúng việc đó trên mức giả `draws` lượt.
`may_rui` là phần lượt giả ra điểm bằng hoặc cao hơn mức thật, chỉ tính các lượt giả cũng đủ NEED lần (`luot_gia`): từ 5% trở lên thì coi như
chưa thấy gì. Không đụng tới phiên để riêng.
"""
import random
from concurrent.futures import ProcessPoolExecutor

from . import data as D, score as S, triggers as T

GRID = [dict(near=a, arm=b, past=c, hold=d, cross=e, cross_hold=f)
        for (a, c, e) in ((.0003, .0005, .0005), (.0006, .001, .001), (.001, .002, .002)) for (b, d, f) in ((.001, 3, 1), (.0015, 5, 3), (.0025, 10, 10))]
NEED = 10  # cần từng này lần có kết quả thì một cặp ngưỡng mới được xét


def _best(runs):
    """{mã: (cận dưới, thứ tự ngưỡng, điều kiện, điểm)} tốt nhất, từ [các lần báo theo từng ngưỡng]."""
    out = {}
    for g, es in enumerate(runs):
        for c, mine in S._group(es).items():
            for f in T.FILTERS:
                t = S.tally(T.keep(mine, f))
                if t["dung"] + t["sai"] >= NEED and t["khoang"][0] > out.get(c, (-1,))[0]:
                    out[c] = (t["khoang"][0], g, f, t)
    return out


def _scan(job):
    name, seed = job
    ss = [s for s in D.sessions(name) if S.tuning(s["day"])]
    if seed is not None:
        rnd = random.Random(f"{S.SEED}-vong3-{name}-{seed}")
        ss = [S.moved(s, rnd.choice((-1, 1)) * rnd.uniform(*S.SHIFT)) for s in ss]
    tables = [T.outcomes(s["price"]) for s in ss]
    return name, seed, _best([[e for s, t in zip(ss, tables) for e in T.events(s, t, **g)] for g in GRID])


def run(draws=60):
    """[{bo, ma, nguong, dieu_kien, diem, may_rui, gia_giua}] xếp từ trigger khó là may rủi nhất."""
    with ProcessPoolExecutor(6) as pool:
        got = list(pool.map(_scan, [(n, k) for n in D.SETS for k in (None, *range(draws))], chunksize=4))
    real = {n: b for n, k, b in got if k is None}
    out = []
    for n, codes in real.items():
        for c, (low, g, f, t) in codes.items():
            false = [b[c] for m, k, b in got if m == n and k is not None and c in b]
            tops = sorted(x[3]["ty_le"] for x in false)
            out.append({"bo": n, "ma": c, "nguong": GRID[g], "dieu_kien": f, "diem": t, "luot_gia": len(false),
                        "may_rui": sum(x[0] >= low for x in false) / len(false) if false else None, "gia_giua": tops[len(tops) // 2] if tops else None})
    return sorted(out, key=lambda r: (r["may_rui"] is None, r["may_rui"]))
