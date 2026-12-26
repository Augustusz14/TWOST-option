"""Bảng nghiệm thu trang Charts, mã QQQ: ba indicator Heat Tracker, Exposure, EOD levels. Ghi docs/nghiem-thu-charts.md.

    python tools/nghiem_thu.py          bảng công thức của ba indicator
    python tools/nghiem_thu.py heat     Heat Tracker 1m: bốc ngẫu nhiên ngày giờ, tool chạy bằng số trtrade1 cạnh số trên web, mốc trên 90%

Đo riêng CÔNG THỨC: đưa số của chính Quantdecay vào đúng hàm server đang chạy, rồi so với mức Quantdecay hiện. Cột bên cạnh là cùng mức đó
khi server chạy bằng số trtrade1. Không gọi mạng: chỉ đọc thứ đã có trên đĩa.

Quy tắc chấm, phiên nào đã dùng để tìm công thức, ngưỡng số lần đo: khoá trước ở data/ours/nghiem-thu/QUY-TAC.md, mã băm ở khoa.json cùng thư mục.
Có số mẫu mới thì chạy lại đúng lệnh này, không sửa công thức theo chúng.

Đọc từ: data/quantdecay/grid/, replay/                 Heat Tracker, ô và mức từng phút
        data/ours/exposure-thu/mau/, data/quantdecay/exposure/   bảng từng strike và Key Levels; tên kết thúc bằng -cu là lúc đóng cửa
        data/ours/eod-thu/mau-levels.json, mau.json    trang EOD Levels, Key Levels cuối phiên
"""
import datetime as dt
import hashlib
import inspect
import json
import random
import re
import sys
from collections import defaultdict, namedtuple
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from server import eod, exposure, gex  # noqa: E402
from server.base import ET, SourceError  # noqa: E402
from tools import compare_month as cm  # noqa: E402

TICKER = "QQQ"
LOCK = ROOT / "data/ours/nghiem-thu"
DOC = ROOT / "docs/nghiem-thu-charts.md"
TABLES = (ROOT / "data/ours/exposure-thu/mau", ROOT / "data/quantdecay/exposure")
EOD = ROOT / "data/ours/eod-thu"
HEAT_FROM, HEAT_TO = "<!-- heat:bắt đầu -->", "<!-- heat:hết -->"  # phần lệnh `heat` ghi, nằm giữa hai dòng này
KEEP = "## Nguyên nhân và đề xuất"  # từ dòng này trở xuống là chữ viết tay, chạy lại lệnh vẫn giữ

PASS, LEAST, LEAST_DAYS = 0.95, 20, 3
GOAL = 0.90  # mốc của docs/pham-vi.md cho tool chạy bằng số trtrade1
SEED, PER_DAY = 2612, 20  # lệnh `heat`: hạt ngẫu nhiên cố định, số điểm mỗi phiên
NEAR, TIGHT = 0.25, 0.06  # USD: flip lệch tới đâu còn là đúng; ngưỡng chặt chỉ để tham khảo
# (phiên đầu, phiên cuối) đã dùng để tìm công thức; ngoài khoảng đó là chưa dùng. Exposure và EOD tính từ 04/12: Key Levels của 04 tới 09/12 đã
# đọc trước khi có công thức, dù chưa có bảng từng strike.
USED = {"heat": ("2026-12-07", "2026-12-21"), "exposure": ("2026-12-04", "2026-12-23"), "eod": ("2026-12-04", "2026-12-22"), "rank": ("2026-12-08", "2026-12-24")}
CODE = {"heat": (gex.heat_levels, gex.ranked, gex.turns, gex.follow_turn, gex.heat_flip), "exposure": (exposure._levels, gex.flip, gex.turns),
        "eod": (eod.marks, eod.flip, eod.ranks, gex.crossings)}
NAMES = {"cr": "CR", "ps": "PS", "flip": "Flip", "cw2": "Call wall 2", "cw3": "Call wall 3", "pw2": "Put wall 2", "pw3": "Put wall 3", "wall": "Wall",
         "gw": "GW", "rank": "GEX 1 tới 10"}
FOUR = {"cr": "call_resistance", "ps": "put_support", "flip": "gamma_flip", "wall": "gamma_wall"}

TIE = "hai strike hoà sau khi trang làm tròn"
# ok: True, False, hoặc None khi mức của mẫu nằm ngoài bảng nên không chấm được. note: dấu hiệu số đọc có vấn đề ở chỗ sai; vẫn tính là sai.
Point = namedtuple("Point", "part group level day at ours theirs ok note", defaults=("",))


def used(part, day, level=None):
    a, b = USED["rank" if level == "rank" else part]
    return a <= day <= b


def same(level, a, b, near=NEAR):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= (near if level == "flip" else 0.005)


# ---------- Heat Tracker ----------

def heat_points(day, ours=None):
    """Điểm từng phút của một phiên. Bỏ trống `ours` thì tính từ ô của chính mẫu."""
    a, q = cm.from_grid(TICKER, day) if ours is None else ours, cm.replay(TICKER, day)
    return [Point("heat", "1m", c, day, t, a[t][c], q[t][c], same(c, a[t][c], q[t][c])) for t in q if t in a for c in cm.LEVELS
            if q[t][c] is not None or c == "flip"]


def server_heat(day):
    """({HH:MM: mức} khi tắt, khi bật ước lượng khối lượng) từ đúng hàm gex.heat mà trang web gọi, khung 1m. Bảng trtrade1 nào đĩa chưa có thì coi như nguồn
    không có; tải bù một lần bằng data/ours/nghiem-thu/tai_heat.py. Khoá là giờ đóng nến, như con trỏ Replay của mẫu."""
    d = dt.date.fromisoformat(day)
    ready, gex.far_ready = gex.far_ready, lambda tk, dd, exps, now: next((x for _ in range(14) if (x := gex.far_part(tk, dd, exps, now))), None)  # web tải phần kỳ xa ở nền, ở đây chờ xong
    try:
        r = gex.heat(TICKER, "all", "live", 1, "gex", d)
    finally:
        gex.far_ready = ready
    def levels(walls, flips):
        out = {}
        for (t, up, dn), (_, flip, _) in zip(walls, flips):
            up, dn = ((x + [None] * 3)[:3] for x in (up, dn))
            out[dt.datetime.fromtimestamp(t + 60, ET).strftime("%H:%M")] = {"flip": flip} | dict(zip(("cr", "cw2", "cw3", "ps", "pw2", "pw3"), up + dn))
        return out
    return levels(r["walls"], r["flips"]), levels(r["est"]["walls"], r["est"]["flips"]) if r["est"] else {}


def tool_heat(day):
    """Mức từng phút của tool trên số trtrade1, cài đặt mặc định: bật ước lượng khối lượng (người dùng chọn 26/12/2026)."""
    off, on = server_heat(day)
    return heat_points(day, on or off)


def draw(day, n=PER_DAY, seed=SEED):
    """n phút bốc ngẫu nhiên của một phiên trong những phút web có số. Hạt cố định theo ngày, nên thêm phiên không làm đổi điểm của phiên khác."""
    q = cm.replay(TICKER, day)
    times = [t for t, v in q.items() if v["cr"] is not None or v["ps"] is not None or v["flip"] is not None]
    return sorted(random.Random(f"{seed}-{day}").sample(times, min(n, len(times))))


def heat_side(day):
    """Mọi phút của một phiên: [(giờ, web, tool tắt ước lượng, tool bật, công thức chạy trên ô của web)]."""
    q, (off, on), own = cm.replay(TICKER, day), server_heat(day), cm.from_grid(TICKER, day)
    return [(t, q[t], off.get(t), on.get(t), own.get(t)) for t in q if t in off]


def shown(level, v):
    return "trống" if v is None else (f"{v:.2f}" if level == "flip" else f"{v:g}").replace(".", ",")


def share(rows, i, level):
    """(đúng, số điểm) của cột i trong heat_side; bỏ phút web không có số của mức đó (wall 2, 3 trước 22/12 chỉ đọc vài phút mỗi phiên)."""
    got = [same(level, r[i][level], r[1][level]) for r in rows if r[i] and (r[1][level] is not None or level == "flip")]
    return sum(got), len(got)


def gap(level, web, tool):
    """Chỗ sai lệch cỡ nào: strike thì tính theo điểm giá, flip theo USD."""
    if web is None or tool is None:
        return "một bên trống"
    d = abs(web - tool)
    if level == "flip":
        return "tới 1 USD" if d <= 1 else "1 tới 3 USD" if d <= 3 else "trên 3 USD"
    return "tới 5 điểm" if d <= 5 else "6 tới 15 điểm" if d <= 15 else "16 tới 35 điểm" if d <= 35 else "trên 35 điểm"


def heat_misses(sides):
    """Bảng phân loại chỗ sai trên mọi phút, tắt và bật ước lượng: lệch bao nhiêu, web có nằm ở hạng 2, 3 của tool không, giờ nào."""
    rows = [r for x in sides.values() for r in x]
    pct = lambda a, n: f"{100 * a / n:.0f}%" if n else "–"
    out = ["### Chỗ sai lệch bao nhiêu", "", "Phần trăm trong số phút sai của mức đó, tắt / bật ước lượng.", "", "| Lệch | CR | PS |", "|---|---|---|"]
    bad = {(i, c): [(r[1][c], r[i][c], r[i]) for r in rows if r[i] and not same(c, r[i][c], r[1][c])] for i in (2, 3) for c in ("cr", "ps", "flip")}
    both = lambda f, c: " / ".join(pct(sum(map(f, bad[i, c])), len(bad[i, c])) for i in (2, 3))
    out += [f"| {g} | {both(lambda x: gap('cr', x[0], x[1]) == g, 'cr')} | {both(lambda x: gap('ps', x[0], x[1]) == g, 'ps')} |" for g in ("tới 5 điểm", "6 tới 15 điểm", "16 tới 35 điểm", "trên 35 điểm")]
    out += [f"| Mức của web đúng là hạng 2 hoặc 3 của tool | {both(lambda x: x[0] in (x[2]['cw2'], x[2]['cw3']), 'cr')} | {both(lambda x: x[0] in (x[2]['pw2'], x[2]['pw3']), 'ps')} |"]
    out += ["", "| Flip lệch | Tắt / bật |", "|---|---|"] + [f"| {g} | {both(lambda x: gap('flip', x[0], x[1]) == g, 'flip')} |" for g in ("tới 1 USD", "1 tới 3 USD", "trên 3 USD", "một bên trống")]
    out += ["", "### Theo giờ New York", "", "Phần trăm số phút khớp, tắt / bật ước lượng.", "", "| Giờ | CR | PS | Flip |", "|---|---|---|---|"]
    for h in range(9, 16):
        part = [r for r in rows if h * 60 < int(r[0][:2]) * 60 + int(r[0][3:]) <= h * 60 + 60]
        out.append(f"| {max(h * 60, 570) // 60}:{'30' if h == 9 else '00'} tới {h + 1}:00 | " + " | ".join(" / ".join(pct(*share(part, i, c)) for i in (2, 3)) for c in ("cr", "ps", "flip")) + " |")
    return out


def heat_report(sides, made):
    """Phần `heat` của docs/nghiem-thu-charts.md. sides: {ngày: heat_side}."""
    kinds = ((2, "Tool, tắt ước lượng khối lượng"), (3, "Tool, mặc định (bật ước lượng)"), (4, "Công thức của tool trên ô của web"))
    pick = {d: [r for r in rows if r[0] in set(draw(d))] for d, rows in sides.items()}
    rate = lambda t: "–" if not t[1] else f"{t[0]}/{t[1]} = {vn(t[0] / t[1])}" + (" **đạt**" if t[0] / t[1] > GOAL else "")
    total = lambda src, i, c: tuple(map(sum, zip(*(share(rows, i, c) for rows in src.values()))))
    head = "| Bản | " + " | ".join(NAMES[c] for c in cm.LEVELS) + " |"
    out = [HEAT_FROM, "", "## Heat Tracker: tool chạy bằng số trtrade1 so với web", "",
           f"Lệnh `python tools/nghiem_thu.py heat`, ngày {made:%d/%m/%Y}. Đây là con số để xét mốc của `docs/pham-vi.md`: từng mức phải khớp trên {GOAL:.0%}. Số của tool lấy từ đúng hàm `gex.heat` mà trang web gọi.", "",
           f"Khung 1m, {len(pick)} phiên, mỗi phiên {PER_DAY} phút bốc ngẫu nhiên với hạt cố định {SEED}, tổng {sum(map(len, pick.values()))} điểm. CR, PS, wall phải trùng strike; flip lệch không quá {NEAR:g} USD.".replace("0.25", "0,25"),
           "Wall 2, 3 của web trước 22/12 chỉ đọc được vài phút mỗi phiên nên ít điểm hơn.", "", "### Trên các điểm bốc ngẫu nhiên", "", head, "|---" * 8 + "|"]
    out += [f"| {name} | " + " | ".join(rate(total(pick, i, c)) for c in cm.LEVELS) + " |" for i, name in kinds]
    out += ["", "### Trên mọi phút, để đối chứng", "", head, "|---" * 8 + "|"]
    out += [f"| {name} | " + " | ".join(rate(total(sides, i, c)) for c in cm.LEVELS) + " |" for i, name in kinds]
    out += ["", "### Từng phiên, mọi phút", "", "Mỗi ô: tắt / bật ước lượng, phần trăm số phút khớp.", "", "| Phiên | CR | PS | Flip |", "|---|---|---|---|"]
    pct = lambda t: "–" if not t[1] else f"{100 * t[0] / t[1]:.0f}"
    out += [f"| {d[8:]}/{d[5:7]} | " + " | ".join(f"{pct(share(rows, 2, c))} / {pct(share(rows, 3, c))}" for c in ("cr", "ps", "flip")) + " |" for d, rows in sides.items()]
    out += ["", *heat_misses(sides)]
    out += ["", "<details><summary>Từng điểm bốc ngẫu nhiên: web, tool tắt ước lượng, tool bật ước lượng</summary>", "",
            "Số in đậm là khác web.", "", "| Phiên | Giờ | " + " | ".join(NAMES[c] for c in cm.LEVELS) + " |", "|---" * 9 + "|"]
    for d, rows in pick.items():
        for r in rows:
            cells = []
            for c in cm.LEVELS:
                if r[1][c] is None and c != "flip":
                    cells.append("–")
                    continue
                cells.append(" · ".join([shown(c, r[1][c])] + [shown(c, x[c]) if same(c, x[c], r[1][c]) else f"**{shown(c, x[c])}**" for x in r[2:4] if x]))
            out.append(f"| {d[8:]}/{d[5:7]} | {r[0]} | " + " | ".join(cells) + " |")
    return "\n".join(out + ["", "</details>", "", HEAT_TO])


def place(old, block):
    """Đặt phần `heat` vào file: thay phần cũ, chưa có thì ngay sau đoạn mở đầu."""
    if HEAT_FROM in old:
        return old[:old.index(HEAT_FROM)] + block + old[old.index(HEAT_TO) + len(HEAT_TO):]
    at = old.index("\n## ") + 1
    return old[:at] + block + "\n\n" + old[at:]


# ---------- Exposure ----------

def money(text):
    """'+$3.5M' -> (3,5 triệu, 0,05): số và nửa đơn vị làm tròn, đều theo triệu USD. None khi không đọc được."""
    m = re.fullmatch(r"([+−-]?)\$([\d.,]+)([KMB]?)", (text or "").strip())
    if not m:
        return None
    unit = {"": 1e-6, "K": 1e-3, "M": 1.0, "B": 1e3}[m[3]]
    digits = m[2].replace(",", "")
    v = float(digits) * unit
    return (-v if m[1] in ("−", "-") else v), 0.5 * unit * 10.0 ** -len(digits.partition(".")[2])


def expiry(shown, day):
    """'1DTE · Dec 24' -> '2026-12-24'; 'All expiries' -> 'all'."""
    if shown.startswith("All"):
        return "all"
    d = dt.date.fromisoformat(day)
    e = dt.datetime.strptime(f"{shown.split('·')[1].strip()} {d.year}", "%b %d %Y").date()
    return (e if e >= d else e.replace(year=e.year + 1)).isoformat()


def key_levels(text):
    """Chữ ở khung Key Levels -> {cr, ps, flip, wall}."""
    out = {}
    for c, label in (("cr", "CALL RESISTANCE"), ("ps", "PUT SUPPORT"), ("flip", "GAMMA FLIP"), ("wall", "GAMMA WALL")):
        m = re.search(label + r" (?:\$([\d.,]+)|—)", text)
        out[c] = float(m[1].replace(",", "")) if m and m[1] else None
    return out


def read_tables(path):
    """[{exp, spot, want, ks, net, round, slow, mixed}] của một file đọc trang Exposure. Bỏ lượt trùng hệt bảng của kỳ ngay trước: trang chưa kịp đổi kỳ."""
    day, last, out = path.name[4:14], None, []
    for r in json.loads(path.read_text(encoding="utf-8"))["lan_doc"]:
        if r.get("missing") or r.get("greek", "GEX") != "GEX":
            continue
        if last and r["shown"] != last["shown"] and (r["key"] == last["key"] or sum(a == b for a, b in zip(r["rows"], last["rows"])) > len(r["rows"]) / 2):
            continue
        big = lambda x: (v := money(x[1])) and abs(v[0]) >= 1  # dòng nhỏ hơn 1 triệu dễ trùng tình cờ
        mixed, last = sum(a == b and bool(big(a)) for a, b in zip(r["rows"], last["rows"])) if last and last["shown"] != r["shown"] else 0, r
        rows = sorted((float(x[0]), *(money(x[1]) or (0.0, 0.0))) for x in r["rows"])
        ks, net, half = (np.array(z) for z in zip(*rows))
        spot = next((float(x.split()[1]) for x in r["labels"] if x.startswith("SPOT")), None)
        out.append({"exp": expiry(r["shown"], day), "spot": spot, "want": key_levels(r["key"]), "ks": ks, "net": net, "round": half, "mixed": mixed,
                    "slow": (clock(r["t1"]) - clock(r["t0"])) % 86400})
    if path.stem.endswith("-cu"):  # lúc đóng cửa mọi kỳ dùng chung một giá
        s = [t["spot"] for t in out if t["spot"]]
        for t in out:
            t["spot"] = t["spot"] or (float(np.median(s)) if s else None)
    return out


def clock(text):
    h, m, s = map(int, text.split(":"))
    return 3600 * h + 60 * m + s


def files():
    return sorted((f for d in TABLES for f in d.glob(f"{TICKER}-20??-??-??-*.json")), key=lambda f: f.name)


def reading(t, level, a, b):
    """Dấu hiệu số đọc có vấn đề ở một chỗ sai: hoà do làm tròn, bảng lẫn dòng của kỳ trước, thiếu strike cạnh flip, đọc lâu. Trống khi không thấy gì."""
    if level != "flip":
        i, j = (np.where(t["ks"] == x)[0] for x in (a, b))
        if len(i) and len(j) and abs(abs(t["net"][i[0]]) - abs(t["net"][j[0]])) <= t["round"][i[0]] + t["round"][j[0]] + 1e-9:
            return TIE
    elif b is not None and (lost := [k for k in sorted({np.floor(b), np.round(b), np.ceil(b)}) if k not in t["ks"]]):
        return f"bảng đọc thiếu strike {lost[0]:g}, ngay chỗ flip của mẫu"
    if t["mixed"] >= 2:
        return f"bảng đọc lẫn {t['mixed']} dòng của kỳ đọc ngay trước"
    return f"đọc bảng mất {t['slow']} giây" if t["slow"] >= 10 else ""


def group(exp, day):
    return "Mọi kỳ" if exp == "all" else "0DTE" if exp == day else "Từng kỳ sau 0DTE"


def against(part, grp, day, at, got, want, t=None):
    """Điểm của bốn mức. t: bảng của mẫu đã đưa vào; mức nào của mẫu nằm ngoài bảng thì không chấm được. Không có giá thì bỏ flip."""
    out = []
    for c in ("cr", "ps", "flip", "wall"):
        a, b = got[FOUR[c]], want[c]
        if t is not None and c == "flip" and t["spot"] is None:
            continue
        outside = t is not None and c != "flip" and b is not None and b not in t["ks"]
        ok = None if outside else same(c, a, b)
        out.append(Point(part, grp, c, day, at, a, b, ok, reading(t, c, a, b) if ok is False and t is not None else ""))
    return out


def exposure_points(path):
    day = path.name[4:14]
    return [p for t in read_tables(path) if t["want"]["cr"] is not None or t["want"]["ps"] is not None
            for p in against("exposure", group(t["exp"], day), day, f"{path.stem[15:]} {t['exp']}", exposure._levels(t["ks"], t["net"], t["spot"] or 0.0), t["want"], t)]


def tool_exposure(path):
    """Cùng các bảng cuối phiên, server tính bằng số trtrade1 (exposure._past). Lượt trong phiên không dựng lại được, xem NOTES."""
    day, out = path.name[4:14], []
    cm.offline()
    for t in read_tables(path) if path.stem.endswith("-cu") else []:
        try:
            got = exposure._past(TICKER, "gex", t["exp"], dt.date.fromisoformat(day))["levels"]
        except (SourceError, FileNotFoundError):
            continue
        out += against("exposure", group(t["exp"], day), day, f"cu {t['exp']}", got, t["want"])
    return out


def noted():
    """{(nhóm, mức): (đúng, số bảng)} lúc phiên mở, từ câu server ghi trên tool (exposure.NOTES)."""
    out = defaultdict(lambda: [0, 0])
    for key, grp in (("all", "Mọi kỳ"), ("0dte", "0DTE"), ("near", "Từng kỳ sau 0DTE"), ("far", "Từng kỳ sau 0DTE")):
        text = exposure.NOTES.get((TICKER, key), "")
        got = [tuple(map(int, x)) for x in re.findall(r"(\d+)/(\d+)(?!/)", text) if not text.count(f"{x[0]}/{x[1]}/")]
        if key == "far" and (m := re.search(r"\((\d+) bảng\): (\d+), (\d+), (\d+), (\d+)", text)):
            got = [(int(v), int(m[1])) for v in m.groups()[1:]]
        for c, (hit, n) in zip(("cr", "ps", "flip", "wall"), got if len(got) == 4 else []):
            out[grp, c][0] += hit
            out[grp, c][1] += n
    return dict(out)


# ---------- EOD levels ----------

def eod_pages():
    """{ngày: {nhóm: {cr, ps, flip, wall}, "rank": [strike]}} của trang EOD Levels. GW mọi kỳ thiếu ở vài phiên thì lấy ở Key Levels cuối phiên."""
    page = json.loads((EOD / "mau-levels.json").read_text(encoding="utf-8")).get(TICKER, {}) if (EOD / "mau-levels.json").exists() else {}
    keys = json.loads((EOD / "mau.json").read_text(encoding="utf-8")).get(TICKER, {}) if (EOD / "mau.json").exists() else {}
    names = ("cr", "ps", "flip", "wall")
    out = {}
    for d in sorted({*page, *keys}):
        k = keys.get(d)
        every, zero = (dict(zip(names, k[1:5])), dict(zip(names, k[5:9])) if k[9] == d else None) if k else (None, None)
        if d in page:
            gw = page[d]["all"][3] if page[d]["all"][3] is not None else every and every["wall"]
            every, zero = dict(zip(names, page[d]["all"][:3] + [gw])), dict(zip(names, page[d]["0dte"]))
        out[d] = {"Mọi kỳ": every, "0DTE": zero, "rank": page.get(d, {}).get("gex")}
    return out


def in_order(ours, theirs, inside=None):
    """[(strike mình, strike mẫu)] theo thứ hạng. inside: các strike có trong bảng; hạng của mẫu nằm ngoài thì bỏ, phần còn lại dồn lên."""
    left = [k for k in theirs if inside is None or k in inside]
    return list(zip((list(ours) + [None] * len(left))[:len(left)], left)), len(theirs) - len(left)


def eod_points(day):
    """Bốn mức và mười hạng, tính từ bảng cuối phiên của chính mẫu."""
    page, out = eod_pages().get(day), []
    tables = {t["exp"]: t for f in files() if f.name.startswith(f"{TICKER}-{day}-cu") for t in read_tables(f)}
    if not page:
        return out
    for grp, exp in (("Mọi kỳ", "all"), ("0DTE", day)):
        t, want = tables.get(exp), page[grp]
        if not t or not want or t["spot"] is None:
            continue
        got = eod.marks(t["ks"], t["net"], t["spot"])
        want = {c: v for c, v in want.items()}
        out += [p for p in against("eod", grp, day, exp, got, want, t) if not (p.level == "wall" and want["wall"] is None)]
        if exp == "all" and page["rank"]:
            # Mức nào của mẫu nằm ngoài bảng thì lấy số của mẫu để bỏ, không để mức tính từ bảng cụt chiếm mất một hạng.
            named = {got[FOUR[c]] if want[c] in t["ks"] else want[c] for c in ("cr", "ps", "wall")}
            pairs, cut = in_order(eod.ranks(t["ks"], t["net"], named), page["rank"], t["ks"])
            out += [Point("eod", grp, "rank", day, str(i + 1), a, b, a == b, "" if a == b else reading(t, "rank", a, b)) for i, (a, b) in enumerate(pairs)]
            out += [Point("eod", grp, "rank", day, "ngoài", None, None, None)] * cut
    return out


def tool_eod(day):
    """Cùng các mức, server tính bằng số trtrade1 (eod.levels)."""
    page, out = eod_pages().get(day), []
    cm.offline()
    try:
        got = eod.levels(TICKER, "gex", dt.date.fromisoformat(day) + dt.timedelta(1))
    except (SourceError, FileNotFoundError):
        return out
    if got["date"] != day or not page:
        return out
    if page["0DTE"]:
        out += against("eod", "0DTE", day, day, got["zero"], page["0DTE"])
    if page["Mọi kỳ"] and not got["lack"]:
        out += [p for p in against("eod", "Mọi kỳ", day, "all", got, page["Mọi kỳ"]) if p.level != "wall" or p.theirs is not None]
        out += [Point("eod", "Mọi kỳ", "rank", day, str(i + 1), a, b, a == b) for i, (a, b) in enumerate(in_order(got["ranks"], page["rank"] or [])[0])]
    return out


# ---------- Cộng và ghi ----------

def count(points):
    """(đúng, số lần đo, số phiên, số lần ngoài bảng)."""
    seen = [p for p in points if p.ok is not None]
    return sum(p.ok for p in seen), len(seen), len({p.day for p in seen}), len(points) - len(seen)


def verdict(points):
    """Kết luận của một mức, từ các điểm ở phiên CHƯA dùng để tìm công thức."""
    hit, n, days, _ = count(points)
    if n < LEAST or days < LEAST_DAYS:
        return "chưa kết luận"
    return "**đạt**" if hit / n > PASS else "**chưa đạt**"


def vn(x):
    return f"{x:.1%}".replace(".", ",")


def cell(points):
    hit, n, days, _ = count(points)
    return "–" if not n else f"{hit}/{n} = {vn(hit / n)}, {days} phiên"


def table(points, tool, rows, live=None):
    """Bảng của một indicator. rows: [(nhóm hoặc None, mức)]; mức "four" là bốn mức gộp."""
    out = ["| Mức | Sai số cho phép | Phiên chưa dùng | Kết luận | Phiên đã dùng | Ngoài bảng | Chạy bằng số trtrade1 |", "|---" * 7 + "|"]
    for grp, c in rows:
        pick = lambda ps: [p for p in ps if (grp is None or p.group == grp) and (p.level in FOUR if c == "four" else p.level == c)]
        mine, real = pick(points), pick(tool)
        new, old = [p for p in mine if not used(p.part, p.day, p.level)], [p for p in mine if used(p.part, p.day, p.level)]
        side = cell(real)
        if live and (grp, c) in live:
            hit, n = live[grp, c]
            side = f"cuối phiên {side}; trong phiên {hit}/{n} = {vn(hit / n)}"
        gap = {"flip": "0,25 USD", "rank": "đúng strike, đúng hạng", "four": "như từng mức"}.get(c, "đúng strike")
        name = "Gộp bốn mức" if c == "four" else "GW" if c == "wall" and mine and mine[0].part == "eod" else NAMES[c]
        out.append(f"| {grp + ', ' if grp else ''}{name} | {gap} | {cell(new)} | {verdict(new)} | {cell(old)} | {count(mine)[3] or '–'} | {side} |")
    return out


def by_day(points, levels, part):
    """Tỉ lệ từng phiên của Heat Tracker."""
    out = ["| Phiên | Dùng để tìm công thức | " + " | ".join(NAMES[c] for c in levels) + " |", "|---" * (len(levels) + 2) + "|"]
    for d in sorted({p.day for p in points}):
        rate = []
        for c in levels:
            hit, n, *_ = count([p for p in points if p.day == d and p.level == c])
            rate.append("–" if not n else f"{vn(hit / n)}" + (f" ({n} lần)" if n < 100 else ""))
        out.append(f"| {d[8:]}/{d[5:7]} | {'rồi' if used(part, d) else 'chưa'} | " + " | ".join(rate) + " |")
    return out


def wrong(points, most=30):
    """Các chỗ sai, gom những phút cùng một cặp số mà không xen cặp khác."""
    runs = []
    for p in sorted((p for p in points if p.ok is False), key=lambda p: (p.part, p.group, p.level, p.day)):
        a, b = (None if v is None else round(v, 2) for v in (p.ours, p.theirs))
        if runs and runs[-1][0] == (p.part, p.group, p.level, p.day) and p.level != "flip" and runs[-1][1:3] == [a, b]:
            runs[-1][4] = p.at
            runs[-1][5] += 1
        else:
            runs.append([(p.part, p.group, p.level, p.day), a, b, p.at, p.at, 1, p.note])
    show = lambda v: "trống" if v is None else f"{v:g}".replace(".", ",")
    out = ["| Mức | Phiên | Lúc | Công thức ra | Mẫu | Số lần | Ghi chú |", "|---" * 7 + "|"]
    for (a, g, c, d), x, y, t0, t1, n, note in sorted(runs, key=lambda r: (r[0][0], r[0][1], -r[5]))[:most]:
        out.append(f"| {'' if g == '1m' else g + ', '}{'GW' if a == 'eod' and c == 'wall' else NAMES[c]} | {d[8:]}/{d[5:7]} | {t0 if t0 == t1 else f'{t0} tới {t1}'} | {show(x)} | {show(y)} | {n} | {note} |")
    return out if len(runs) <= most else out + ["", f"Còn {len(runs) - most} chỗ ít lần hơn không liệt kê."]


def digest(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode()).hexdigest()


def lock_state():
    """(chữ mô tả, danh sách file mẫu về sau khi khoá)."""
    f = LOCK / "khoa.json"
    if not f.exists():
        return ["Chưa khoá mã băm."], []
    k = json.loads(f.read_text(encoding="utf-8"))
    moved = [p for p, h in k["server"].items() if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h]
    code = [n for n, h in k["ham"].items() if digest("\n".join(inspect.getsource(x) for x in CODE[n])) != h]
    const = {"HEAT_FLIP_WINDOW": gex.HEAT_FLIP_WINDOW, "HEAT_FLIP_HOLD": gex.HEAT_FLIP_HOLD, "HEAT_FLIP_WEIGHTS": list(gex.HEAT_FLIP_WEIGHTS), "MOST": eod.MOST}
    code += [n for n, v in k["hang_so"].items() if const.get(n) != v]
    rule = hashlib.sha256((LOCK / "QUY-TAC.md").read_bytes()).hexdigest() == k["quy_tac"]["bam"]
    when = lambda s: f"{dt.datetime.fromisoformat(s).astimezone(ET):%H:%M %d/%m/%Y}"
    text = [f"- Mã băm ba file server khoá lúc {when(k['luc'])} giờ New York, quy tắc chấm khoá lúc {when(k['quy_tac']['luc'])}" + ("." if rule else ". **Quy tắc đã bị sửa sau khi khoá.**"),
            "- File server đổi từ lúc khoá: " + (", ".join(f"`{p}`" for p in moved) or "không có") + ". Hàm và hằng số tính mức: " + (f"**đã đổi ở {', '.join(code)}**." if code else "không đổi.")]
    old = {*k["luoi_da_co"], *(Path(x).name for x in k["mau_exposure_da_co"])}
    late = [p.name for p in [*(ROOT / "data/quantdecay/grid").glob(f"{TICKER}-*-1m-gex.json"), *files()] if p.name not in old]
    text.append(f"- File mẫu về sau khi khoá: {len(late)}" + (f" ({', '.join(sorted(late)[:6])}{'…' if len(late) > 6 else ''})." if late else "."))
    return text, late


def report(points, tool, state, made):
    pick = lambda part, ps=points: [p for p in ps if p.part == part]
    text = ["# Nghiệm thu trang Charts, mã QQQ", "",
            f"File này do lệnh `python tools/nghiem_thu.py` tạo ngày {made:%d/%m/%Y}; mục cuối là chữ viết tay. Bảng này kiểm công thức theo quy tắc đã khoá: đạt là trên 95% ở phiên chưa dùng. Mốc hoàn thành của dự án là chuyện khác: tool chạy bằng số trtrade1 phải khớp trên 90% (`docs/pham-vi.md`), tức là nhìn cột cuối.", "",
            "**Đọc bảng thế nào.** Cột \"Phiên chưa dùng\" và \"Phiên đã dùng\" đo riêng công thức: đưa số của chính Quantdecay vào hàm server đang chạy, rồi so với mức Quantdecay hiện. "
            "Cột cuối là thứ người xem thấy trên màn hình, vì tool chạy bằng số trtrade1. **Công thức đạt không có nghĩa số trên màn hình đã đạt.**", "",
            f"- Kết luận chỉ xét phiên chưa dùng để tìm công thức. Dưới {LEAST} lần đo hoặc dưới {LEAST_DAYS} phiên thì ghi \"chưa kết luận\".",
            "- Phiên đã dùng: " + ", ".join(f"{name} {a[8:]}/{a[5:7]} tới {b[8:]}/{b[5:7]}" for name, (a, b) in zip(("Heat Tracker", "Exposure", "bốn mức EOD", "GEX 1 tới 10"), USED.values())) + ". Còn lại là chưa dùng.",
            "- \"Ngoài bảng\": trang Exposure chỉ cho đọc 51 strike quanh giá, mức nào của mẫu nằm ngoài đó thì không chấm được và không tính vào tỉ lệ.",
            "- Số trtrade1 lấy sau giờ đóng cửa, cài đặt mặc định, có phần kỳ xa: Heat Tracker bật ước lượng khối lượng, Exposure tắt.", *state,
            "", "## Heat Tracker, khung 1 phút", "", *table(pick("heat"), pick("heat", tool), [(None, c) for c in cm.LEVELS]), "",
            "Công thức theo từng phiên, chạy trên ô của mẫu:", "", *by_day(pick("heat"), cm.LEVELS, "heat"),
            "", "## Exposure trên chart, GEX", "",
            *table(pick("exposure"), pick("exposure", tool), [(g, c) for g in ("Mọi kỳ", "0DTE", "Từng kỳ sau 0DTE") for c in ("cr", "ps", "flip", "wall")], noted()),
            "", "Số \"trong phiên\" ở cột cuối đo ngày 23 và 24/12, chép từ câu server ghi trên tool.",
            "", "## EOD levels", "",
            *table(pick("eod"), pick("eod", tool), [("0DTE", c) for c in ("cr", "ps", "flip", "wall", "four")] + [("Mọi kỳ", c) for c in ("cr", "ps", "flip", "wall", "four", "rank")]),
            "", "Mỗi phiên chỉ có một lần đo cho mỗi mức, nên dòng \"Gộp bốn mức\" để tham khảo, không thay kết luận của từng mức.",
            "", "## Flip ở ngưỡng chặt", "", f"Flip lệch không quá {TIGHT:g} USD".replace(".", ",") + ", mọi phiên: " + "; ".join(
                f"{name} {vn(sum(same('flip', p.ours, p.theirs, TIGHT) for p in f) / len(f))} ({len(f)} lần)" for name, part in (("Heat Tracker", "heat"), ("Exposure", "exposure"), ("EOD", "eod"))
                if (f := [p for p in pick(part) if p.level == "flip"])) + ".",
            "", "## Chỗ công thức còn sai", "",
            f"Tổng cộng {sum(p.ok is False for p in points)} chỗ. Những phút cùng một cặp số, không xen cặp khác, gom thành một dòng. Cột \"Ghi chú\" là dấu hiệu số đọc có vấn đề; những chỗ đó vẫn tính là sai."]
    for name, part in (("Heat Tracker", "heat"), ("Exposure", "exposure"), ("EOD levels", "eod")):
        text += ["", f"### {name}", "", *wrong(pick(part))]
    return "\n".join(text) + "\n"


def job(task):
    kind, arg = task
    return kind.startswith("tool"), {"heat": heat_points, "exposure": exposure_points, "eod": eod_points, "tool_heat": tool_heat, "tool_exposure": tool_exposure, "tool_eod": tool_eod}[kind](arg)


def heat_job(day):
    cm.offline()
    return day, heat_side(day)


def main_heat():
    days = sorted(f.name[4:14] for f in (ROOT / "data/quantdecay/grid").glob(f"{TICKER}-*-1m-gex.json"))
    with ProcessPoolExecutor(4) as pool:
        sides = dict(pool.map(heat_job, days))
    block = heat_report(sides, dt.date.today())
    DOC.write_text(place(DOC.read_text(encoding="utf-8"), block), encoding="utf-8", newline="\n")
    LOCK.mkdir(parents=True, exist_ok=True)
    (LOCK / "heat.json").write_text(json.dumps(sides, ensure_ascii=False), encoding="utf-8")
    print(block)


def main():
    days = sorted(f.name[4:14] for f in (ROOT / "data/quantdecay/grid").glob(f"{TICKER}-*-1m-gex.json"))
    tasks = [(k, d) for d in days for k in ("tool_heat", "heat")] + [(k, f) for f in files() for k in ("exposure", "tool_exposure")] + [(k, d) for d in eod_pages() for k in ("eod", "tool_eod")]
    points, tool = [], []
    with ProcessPoolExecutor(4) as pool:
        for real, got in pool.map(job, tasks):
            (tool if real else points).extend(got)
    state, _ = lock_state()
    text = report(points, tool, state, dt.date.today())
    old = DOC.read_text(encoding="utf-8") if DOC.exists() else ""
    if HEAT_FROM in old:
        text = place(text, old[old.index(HEAT_FROM):old.index(HEAT_TO) + len(HEAT_TO)])
    if KEEP in old:
        text += "\n" + old[old.index(KEEP):]
    DOC.write_text(text, encoding="utf-8", newline="\n")
    LOCK.mkdir(parents=True, exist_ok=True)
    (LOCK / "diem.json").write_text(json.dumps({"cong_thuc": points, "trtrade1": tool}, ensure_ascii=False), encoding="utf-8")
    print(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main_heat() if sys.argv[1:] == ["heat"] else main()
