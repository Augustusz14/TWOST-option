"""Chấm trigger: đếm đúng, sai, hết giờ; so với mức giả; khoảng tin cậy.

Tỷ lệ = đúng / (đúng + sai), như lần chấm đầu; số hết giờ luôn ghi kèm. Mức giả: dời mọi mức của một phiên đi cùng một khoảng ngẫu nhiên
0,25% tới 1,25% rồi chạy y nguyên trigger đó, nên mức giả có cùng cách di chuyển và cùng cách chấm, chỉ khác là không có quyền chọn nào ở đó.
"""
import json
import math
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import data as D, triggers as T

SHIFT = (.0025, .0125)
DRAWS = 60
SEED = 20261226
GOAL = .70
TUNE = ("2026-12-07", "2026-12-21")  # phiên để chỉnh; ngoài khoảng này là phiên để riêng
PICK = 6     # chọn điều kiện vào thêm: cần từng này lần có kết quả trên phiên để chỉnh
RULES = Path(__file__).with_name("luat.json")
ENOUGH = 10  # ít hơn 10 lần có kết quả thì không gọi là đạt, dù tỷ lệ bao nhiêu


def tally(events):
    right, wrong = (sum(e["result"] == r for e in events) for r in (1, -1))
    n = right + wrong
    return {"lan": len(events), "dung": right, "sai": wrong, "het_gio": len(events) - n, "ty_le": right / n if n else None,
            "khoang": wilson(right, n), "phien": len({(e["ticker"], e["day"]) for e in events})}


def wilson(k, n, z=1.96):
    """Khoảng tin cậy 95% của một tỷ lệ (Wilson). Coi các lần là độc lập; thật ra các lần cùng phiên dính nhau nên khoảng thật còn rộng hơn."""
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0., mid - half), min(1., mid + half)


def chance(k, n, p):
    """Xác suất mức giả với tỷ lệ `p` tự nhiên đúng từ `k` lần trở lên trong `n` lần."""
    if not n or p is None:
        return None
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def moved(s, by):
    return {**s, "levels": {k: [m and m * (1 + by) for m in v] for k, v in s["levels"].items()}}


def signals(s, table=None, law=None):
    """Các lần báo của một phiên theo luật đã khoá. Trigger có ngưỡng riêng thì chạy cả hai: lần báo theo ngưỡng riêng để chấm trigger đó,
    lần báo theo ngưỡng gốc (`chi_gop`) chỉ để cộng vào dòng gộp và cột chưa chọn lọc."""
    own = {c: x["nguong"] for c, x in (law or {}).items() if x.get("nguong")}
    table = table or T.outcomes(s["price"])
    out = [{**e, "chi_gop": True} if e["code"] in own else e for e in T.events(s, table)]
    for g in sorted({tuple(sorted(x.items())) for x in own.values()}):
        out += [{**e, "rieng_nguong": True} for e in T.events(s, table, **dict(g)) if own.get(e["code"]) == dict(g)]
    return out


def fake(sessions, draws=DRAWS, seed=SEED, law=None):
    """Các lần báo trên mức giả. Hạt giống cố định theo mã và ngày để chạy lại ra y số cũ."""
    out = []
    for s in sessions:
        rnd, table = random.Random(f"{seed}-{s['ticker']}-{s['day']}-{s['set']}"), T.outcomes(s["price"])
        for k in range(draws):
            out += [{**e, "luot": k} for e in signals(moved(s, rnd.choice((-1, 1)) * rnd.uniform(*SHIFT)), table, law)]
    return out


def verdict(real, base):
    """Đạt khi đủ ENOUGH lần có kết quả, tỷ lệ từ 70% và cận dưới khoảng tin cậy còn trên mức giả."""
    n = real["dung"] + real["sai"]
    if n < ENOUGH:
        return "chưa đủ mẫu"
    if real["ty_le"] < GOAL:
        return "không đạt"
    return "đạt" if base is not None and real["khoang"][0] > base else "không đạt: chưa hơn mức giả rõ ràng"


# ---------- Chọn luật và chấm ----------
def tuning(day):
    return TUNE[0] <= day <= TUNE[1]


def pick(events):
    """Tên điều kiện vào thêm có cận dưới cao nhất trong các điều kiện còn từ PICK lần có kết quả. Không cái nào đủ thì mọi lần."""
    best, name = -1., "moi-lan"
    for f in T.FILTERS:
        t = tally(T.keep(events, f))
        if t["dung"] + t["sai"] >= PICK and t["khoang"][0] > best + 1e-9:
            best, name = t["khoang"][0], f
    return name


def _group(events):
    out = {}
    for e in events:
        out.setdefault(e["code"], []).append(e)
    return out


def _set(job):
    """Mọi lần báo của một bộ mức ở một mã, và của mức giả, chỉ ở những phiên được phép xem."""
    name, ticker, held, draws, law, before = job
    ss = [s for s in D.sessions(name, (ticker,), before) if held or tuning(s["day"])]
    return [e for s in ss for e in signals(s, law=law)], fake(ss, draws, law=law), [(s["ticker"], s["day"]) for s in ss]


def collect(held, draws=DRAWS, law=None, sets=D.SETS, before="9999"):
    """{bộ mức: (lần báo, lần báo trên mức giả, các phiên)}. held=False thì không đụng tới phiên để riêng."""
    jobs = [(n, t, held, draws, (law or {}).get(n), before) for n in sets for t in D.TICKERS]
    out = {n: ([], [], []) for n in sets}
    with ProcessPoolExecutor(4) as pool:
        for job, got in zip(jobs, pool.map(_set, jobs)):
            for a, b in zip(out[job[0]], got):
                a.extend(b)
    return out


def once(events):
    """Bỏ lần trùng khi gộp nhiều mức: hai mức ở cùng strike báo cùng lúc, cùng hướng thì chỉ là một lần."""
    busy, out = {}, []
    for e in sorted(events, key=lambda e: (e["ticker"], e["day"], e["minute"])):
        k = e["ticker"], e["day"], e["way"], e.get("luot")
        if e["minute"] > busy.get(k, ""):
            busy[k] = e["end"]
            out.append(e)
    return out


def choose(tried=()):
    """{bộ mức: {mã trigger: {dieu_kien, nguong}}} chọn trên phiên để chỉnh. `tried` là kết quả vòng dò ngưỡng (loop.run): chỉ nhận ngưỡng mới
    khi may rủi dưới 5% và có từ 20 lượt giả để so."""
    law = {n: {c: {"dieu_kien": pick(es)} for c, es in sorted(_group(r).items())} for n, (r, _, _) in collect(False, 0).items()}
    for x in tried:
        if x["luot_gia"] >= 20 and x["may_rui"] < .05:
            law[x["bo"]][x["ma"]] = {"dieu_kien": x["dieu_kien"], "nguong": x["nguong"]}
    return law


def rules():
    return json.loads(RULES.read_text(encoding="utf-8")) if RULES.exists() else {}


def _part(real, false, f, kind):
    """Điểm của một trigger ở một nhóm phiên với một điều kiện."""
    t = tally(T.keep(real, f))
    b = {"ty_le": .5, "dung": 0, "sai": 0} if kind in T.NO_LEVEL else tally(T.keep(false, f))
    return {**t, "gia": b["ty_le"], "gia_lan": b["dung"] + b["sai"], "may_rui": chance(t["dung"], t["dung"] + t["sai"], b["ty_le"]),
            "ket_luan": verdict(t, b["ty_le"])}


def board(got, law):
    """Bảng điểm: mỗi trigger một dòng, rồi mỗi kiểu trigger một dòng gộp mọi mức (mã bắt đầu bằng *, luôn tính mọi lần, bỏ lần trùng).
    `chinh` là phiên để chỉnh, `rieng` là phiên để riêng, `tat_ca` là mọi phiên với mọi lần báo và ngưỡng gốc, tức là chưa chọn lọc gì. `loai_70`: `tat_ca` có từ ENOUGH lần có kết quả và cả khoảng tin cậy nằm dưới 70%."""
    out = []
    for n, (real, false, _) in got.items():
        rows = {**{c: ([], []) for c in sorted({e["code"] for e in real})}, **{"*-" + k: ([], []) for k in T.KINDS}}
        for i, es in enumerate((real, false)):
            for e in es:
                if e["code"] in rows:
                    rows[e["code"]][i].append(e)
                if not e.get("rieng_nguong"):
                    rows["*-" + e["kind"]][i].append(e)
        for c, (r, f) in rows.items():
            if not r:
                continue
            if c[0] == "*":
                r, f = once(r), once(f)
            x, kind = (law.get(n) or {}).get(c) or {}, r[0]["kind"]
            name, row = x.get("dieu_kien", "moi-lan"), {"bo": n, "ma": c, "kieu": kind}
            row.update(dieu_kien=name, nguong=x.get("nguong"))
            for key, side in (("chinh", True), ("rieng", False)):
                a, b = ([e for e in es if tuning(e["day"]) == side and (c[0] == "*" or not e.get("chi_gop"))] for es in (r, f))
                row[key] = _part(a, b, name, kind)
            t = row["tat_ca"] = _part(*([e for e in es if not e.get("rieng_nguong")] for es in (r, f)), "moi-lan", kind)
            row["loai_70"] = bool(t["dung"] + t["sai"] >= ENOUGH and t["khoang"][1] < GOAL)
            out.append(row)
    return out
