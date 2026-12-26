"""Đối chiếu từng phiên, từng thẻ với Quantdecay. Mọi số của mình do chính hàm của server tính lại cho phiên cũ, không có công thức riêng ở đây.

Vào:  data/quantdecay/<ngày>.json          số mẫu ghi cuối phiên và bốn mốc trong phiên
      kho trtrade1 trên đĩa                 mặt IV, giá và greek từng phút
      data/ours/heat-oi/q3/nap-<ngày>.npz   QQQ: ô lưới từng phút của Heat Tracker kèm mức của mẫu (tools khác ghi)
      data/quantdecay/replay/, grid/        mức và ô lưới từng phút của mẫu, đọc qua Replay (tools/nghiem_thu.py dùng)
Ra:   docs/doi-chieu-quantdecay.md, data/compare/<ngày>.csv (từng số), data/compare/<ngày>-phut.csv (mức từng phút)
Chạy: python tools/compare_month.py [QQQ] [--tai]     --tai: được gọi trtrade1 khi kho thiếu; không có thì chỉ đọc đĩa
"""
import csv
import datetime as dt
import json
import math
import sys
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import gex, trtrade, volatility as vol  # noqa: E402
from server.base import EARLY, SourceError, et  # noqa: E402

QD, OUT, CELLS = ROOT / "data/quantdecay", ROOT / "data/compare", ROOT / "data/ours/heat-oi/q3"
LEVELS = ("cr", "ps", "flip", "cw2", "cw3", "pw2", "pw3")
PASS = 0.95
HELD = "2026-12-22"  # từ phiên này trở đi: file mẫu ghi sau khi đã chốt công thức của bộ Volatility, nên là phiên để riêng
Point = namedtuple("Point", "card item ours theirs tol why")  # why: lý do không so được, None khi so được
VOLUME = "cần khối lượng từng hợp đồng, trtrade1 không có"

# (thẻ, số, ngưỡng lệch, đơn vị). Ngưỡng lấy từ docs/suy-nguoc-cong-thuc.md, không nới.
ITEMS = [
    ("IV Rank", "IV 30 ngày", 0.3, "điểm vol"), ("IV Rank", "HRV 30 phiên", 0.5, "điểm vol"), ("IV Rank", "Rank", 1, "%"),
    ("VRP", "Implied", 0.3, "điểm vol"), ("VRP", "Realised 20 phiên", 0.5, "điểm vol"),
    ("Term Structure", "IV ATM kỳ từ 4 ngày", 0.5, "điểm vol"), ("Term Structure", "IV ATM kỳ 1–3 ngày", 0.5, "điểm vol"),
    ("Expected Move", "Biên độ", 0.1, "USD"), ("Expected Move", "Giá mốc", 0.25, "USD"),
    ("Volatility Skew", "Call gần giá nhất", 0.5, "điểm vol"), ("Volatility Skew", "Put gần giá nhất", 0.5, "điểm vol"),
    ("Volatility Smile", "ATM kỳ gần nhất", 0.5, "điểm vol"), ("Volatility Smile", "Độ khớp đường cong", 0.5, "điểm vol"),
    ("RR/BF", "RR25 kỳ từ 4 ngày", 0.5, "điểm vol"), ("RR/BF", "BF25 kỳ từ 4 ngày", 0.25, "điểm vol"),
    ("RR/BF", "RR25 kỳ 1–3 ngày", 0.5, "điểm vol"), ("RR/BF", "BF25 kỳ 1–3 ngày", 0.25, "điểm vol"),
    ("RR/BF", "Đánh dấu fit quá lỏng", 0, ""),
    ("Volatility Surface", "Lưới IV", None, ""),
    ("Volatility Flow", "Giá", 0.25, "USD"), ("Volatility Flow", "IV 0DTE", 0.5, "điểm vol"), ("Volatility Flow", "ARV", 0.5, "điểm vol"),
    ("Volatility Flow", "Hợp đồng call, put", None, ""), ("Flow Tracker", "Mọi số", None, ""),
]
TOL = {(c, i): t for c, i, t, _ in ITEMS}


def offline():
    """Chỉ đọc đĩa: thứ kho không có thì coi như nguồn trả lời là không có, không gọi mạng."""
    def none(path, q):
        raise SourceError("không có trong kho trên đĩa", gone=True)
    trtrade._fetch, trtrade.PAST_GAP = none, 0


def value(x):
    """Số trong ô {"value": ...} của file mẫu; None khi ô trống."""
    x = x.get("value") if isinstance(x, dict) else x
    return float(x) if x is not None else None


# ---------- Các thẻ Volatility ----------
def cards(ticker, day, qd, first):
    """([Point], giờ của mặt IV cuối phiên "HH:MM" hoặc None) của một phiên. `first`: phiên đầu tiên trtrade1 còn số."""
    out = []

    def put(card, item, ours, theirs, why=None):
        theirs = value(theirs)
        if theirs is None:
            return
        if why is None and (ours is None or not math.isfinite(ours)):
            why = "tool để trống ở mốc này"
        out.append(Point(card, item, None if why else float(ours), theirs, TOL[card, item], why))

    gone = f"trtrade1 chỉ có số từ {first:%d/%m/%Y}" if day < first else None
    snap = flow = None
    if not gone:
        try:
            snap = vol.snapshot(ticker, day=day)
        except SourceError as e:
            gone = f"không dựng được mặt IV: {e}"
    pc = lambda x: None if x is None else 100 * x

    have = sum(1 for d in trtrade.daily(ticker) if d <= day.isoformat())
    lack = lambda n: gone or f"cần {n} phiên liền nhau, trtrade1 mới có từ {first:%d/%m/%Y}" * (have < n) or "có đủ phiên nhưng chưa tính được"
    ivr, vrp = qd["iv_rank"].get("at_close") or qd["iv_rank"], qd["vrp"]
    iv30 = pc(snap and snap["iv30"])
    put("IV Rank", "IV 30 ngày", iv30, ivr["iv"], gone)
    put("IV Rank", "HRV 30 phiên", None, ivr["hrv"], lack(31))
    put("IV Rank", "Rank", None, ivr["rank"], lack(60))
    put("VRP", "Implied", iv30, ivr["iv"] if "at_close" in vrp else vrp["implied"], gone)
    put("VRP", "Realised 20 phiên", None, vrp["realised"], lack(21))

    exps = {e["dte"]: e for e in snap["expiries"]} if snap else {}
    miss = "nguồn không có kỳ hạn này"
    near = lambda n: " kỳ 1–3 ngày" if n < 4 else " kỳ từ 4 ngày"
    for p in qd["term_structure"]["points"]:
        e = exps.get(p["dte"])
        put("Term Structure", "IV ATM" + near(p["dte"]), e and pc(e["atm_iv"]), p["iv"], gone or (None if e else miss))
    for p in qd["rr_bf"]["by_expiry"]:
        e = exps.get(p["dte"])
        for k, name in (("rr25", "RR25"), ("bf25", "BF25")):
            put("RR/BF", name + near(p["dte"]), e and e[k], p[k], gone or (None if e else miss))
        put("RR/BF", "Đánh dấu fit quá lỏng", e and float(not e["fit_ok"]), float(not p["quoted_by_site"]), gone or (None if e else miss))

    move, em, front = qd["expected_move"], snap and snap["expected_move"], snap and snap["expiries"][0]
    put("Expected Move", "Biên độ", em and em["move"], move["move"], gone)
    put("Expected Move", "Giá mốc", em and em["ref"], move["reference"], gone)
    side = lambda s: next(iter(sorted((abs(k - snap["spot"]), v) for k, v, w in zip(front["strikes"], front["iv"], front["side"]) if w == s and v)), (0, None))[1]
    put("Volatility Skew", "Call gần giá nhất", snap and pc(side("C")), qd["skew_atm"]["nearest_call_atm"], gone)
    put("Volatility Skew", "Put gần giá nhất", snap and pc(side("P")), qd["skew_atm"]["nearest_put_atm"], gone)
    put("Volatility Smile", "ATM kỳ gần nhất", front and pc(front["atm_iv"]), qd["smile"]["atm"], gone)
    fit = next((p["fit"] for p in qd["rr_bf"]["by_expiry"] if p["dte"] == value(qd["smile"]["dte"])), None)
    put("Volatility Smile", "Độ khớp đường cong", front and front["fit_error"], fit, gone)
    out.append(Point("Volatility Surface", "Lưới IV", None, None, None, "file mẫu không ghi thẻ này: mẫu chỉ có hình 3D, không có số để đọc"))

    if not gone:
        try:
            flow = {et(r[0]).strftime("%H:%M"): r for r in vol.intraday(ticker, day=day)["rows"]}
        except SourceError as e:
            gone = f"không có khung từng phút: {e}"
    for hm, v in qd["vol_flow"]["at"].items():
        r = flow and flow.get(hm)
        why = gone or (None if r else "trtrade1 không có khung ở mốc này")
        put("Volatility Flow", "Giá", r and r[1], v.get("price"), why)
        put("Volatility Flow", "IV 0DTE", r and pc(r[2]), v.get("iv"), why)
        put("Volatility Flow", "ARV", r and pc(r[3]), v.get("arv"), why)
    out.append(Point("Volatility Flow", "Hợp đồng call, put", None, None, None, VOLUME))
    out.append(Point("Flow Tracker", "Mọi số", None, None, None, VOLUME))
    return out, snap and snap["option_time"][11:16]


def ok(p):
    """Đạt ngưỡng chưa. Cộng chút dư để số vừa đúng bằng ngưỡng sau khi mẫu làm tròn không bị rơi vì dấu phẩy động."""
    return p.why is None and abs(p.ours - p.theirs) <= p.tol + 1e-9


# ---------- Mức từng phút của Heat Tracker ----------
def minute_levels(ticker, day, est):
    """({HH:MM: {price, flip, cr, ps, các wall 2 và 3}} của mình, của mẫu) khung 1 phút, từ ô lưới đã lưu, qua đúng các hàm mức của server/gex.py.
    est=True: bật nút ước lượng khối lượng 0DTE."""
    f = CELLS / f"nap-{day}.npz"
    if ticker != "QQQ" or not f.exists():
        return {}, {}
    z = dict(np.load(f))
    ks, spot, far = z["k"], z["s"], float(z["khop"]) >= 0.5  # bản gộp mọi kỳ lấy đúng giờ thì mới dùng phần kỳ xa
    base = np.cumsum(z["N"], 0)
    guess = np.cumsum(z["N"] + z["V"], 0) if est else base
    add = gex.FAR_SHARE * np.cumsum(z["L"], 0) if far else np.zeros(base.shape)
    ours, theirs, raw, hold = {}, {}, [], []
    num = lambda x: None if not math.isfinite(x) else float(x)
    for i, s in enumerate(spot):
        up = gex.heat_levels(ks, guess[i] + add[i], s)[0]
        dn = gex.heat_levels(ks, (base if far else guess)[i] + add[i], s)[1]  # có kỳ xa thì put wall không dùng ước lượng, như server
        raw.append(gex.follow_turn(gex.turns(ks, guess[i]), s, hold, 3))
        hm = "%02d:%02d" % divmod(571 + i, 60)
        up, dn = ((x + [None] * 3)[:3] for x in (up, dn))
        ours[hm] = {"price": float(s), "flip": num(gex.heat_flip(raw, s))} | dict(zip(("cr", "cw2", "cw3", "ps", "pw2", "pw3"), up + dn))
        if not math.isinf(z["flip"][i]):  # inf: phút không đọc được số của mẫu
            theirs[hm] = {"price": None, "flip": num(z["flip"][i]), "cr": num(z["cr"][i]), "ps": num(z["ps"][i])}
    return ours, theirs


def compare(a, b):
    """Thống kê trên các phút cả hai bên cùng có số."""
    res, both = {}, sorted(set(a) & set(b))
    for c in ("price", "flip", "cr", "ps"):
        d = np.array([a[t][c] - b[t][c] for t in both if a[t][c] is not None and b[t][c] is not None])
        res[c] = {"n": len(d), "mean": float(np.abs(d).mean()), "near": float((np.abs(d) <= 0.25).mean())} if len(d) else None
    return res, both


def level_count(a, b, c):
    """(số phút đúng, số phút so được). Flip: hai bên cùng trống cũng là đúng. Mức khác: phút mẫu không có số thì bỏ. Mình trống là sai."""
    both = [(a[t][c], b[t][c]) for t in a if t in b and (b[t][c] is not None or c == "flip")]
    return sum((x is None and y is None) or (x is not None and y is not None and abs(x - y) <= (0.25 if c == "flip" else 0.005)) for x, y in both), len(both)


def level_rate(a, b, c):
    hit, n = level_count(a, b, c)
    return hit / n if n else None


def read_levels(path):
    """{HH:MM: {price, cr, ps, flip, cw2…}} từ file từng phút, của mẫu (time_ny, price) hoặc của mình (gio_ny, gia). Bỏ phút chưa có CR:
    trước nến đầu tiên, hoặc chưa đọc được dòng trạng thái. Trống khi chưa có file."""
    if not path.exists():
        return {}
    num = lambda x: float(x.replace(",", "")) if x and x.strip() else None
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = [({c: num(r.get(c)) for c in LEVELS} | {"price": num(r.get("price", r.get("gia")))}, r.get("time_ny") or r["gio_ny"]) for r in csv.DictReader(f)]
    return {t.strip()[:5]: v for v, t in rows if v["cr"] is not None}


def replay(ticker, day):
    """Mức từng phút của mẫu. QQQ nằm ngay trong replay/, mã khác trong thư mục riêng. Ngày đóng cửa sớm chỉ lấy tới 13:00."""
    got = read_levels(QD / "replay" / ("" if ticker == "QQQ" else ticker) / f"{day}.csv")
    return {t: v for t, v in got.items() if t <= ("13:00" if day in EARLY else "16:00")}


def from_grid(ticker, day):
    """Mức tính bằng hàm của server trên lưới 1 phút của CHÍNH mẫu, để tách lỗi công thức với lỗi do thiếu số. Trống khi chưa có lưới."""
    f = QD / "grid" / f"{ticker}-{day}-1m-gex.json"
    if not f.exists():
        return {}
    g = json.loads(f.read_text(encoding="utf-8"))
    cells = np.nan_to_num(np.array([[np.nan if v is None else v for v in r] for r in g["gex"]], float))
    return walk(np.array(g["strikes"], float), np.cumsum(cells, 0), [x and x[1] for x in g["oc"]], g["times"])


def walk(ks, total, close, times):
    """{phút nến đóng: mức} từ GEX cộng dồn từng phút (hàng) theo strike (cột) và giá đóng của từng nến."""
    out, raw, hold = {}, [], []
    num = lambda x: float(x) if math.isfinite(x) else None
    for t, row, s in zip(times, total, close):
        if not s or not row.any():
            continue
        up, dn, _ = gex.heat_levels(ks, row, s)
        up, dn = ((x + [None] * 3)[:3] for x in (up, dn))
        raw.append(gex.follow_turn(gex.turns(ks, row), s, hold, gex.HEAT_FLIP_HOLD))
        m = int(t[:2]) * 60 + int(t[3:]) + 1
        out["%02d:%02d" % divmod(m, 60)] = dict(zip(("cr", "cw2", "cw3", "ps", "pw2", "pw3"), up + dn), price=float(s), flip=num(gex.heat_flip(raw, s)))
    return out


# ---------- Ghi ra ----------
def _write(path, head, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def tally(points):
    """(số đạt, số so được, lệch trung bình) của một nhóm số; None khi không so được số nào."""
    got = [p for p in points if p.why is None]
    return (sum(map(ok, got)), len(got), float(np.mean([abs(p.ours - p.theirs) for p in got]))) if got else None


def verdict(every, held, late):
    """Chữ cột Kết quả, từ ba nhóm tally: mọi phiên, phiên để riêng, phiên có mặt IV lúc 16:45."""
    rate = lambda t: t[0] / t[1]
    if not every:
        return "không so được"
    if rate(every) >= PASS:
        return "**đạt**" if not held or rate(held) >= PASS else f"**đạt**, riêng phiên để riêng {rate(held):.0%}"
    if held and late and min(rate(held), rate(late)) >= PASS:
        return "**đạt** khi có mặt IV 16:45"
    return "chưa đạt"


def report(ticker, table, times, levels, made):
    """Chữ của docs/doi-chieu-quantdecay.md. table: {ngày: [Point]}, times: {ngày: giờ mặt IV}, levels: {ngày: {(mức, est): tỉ lệ}}."""
    days = sorted(table)
    can = [d for d in days if any(p.why is None for p in table[d])]
    old, held = [d for d in can if d < HELD], [d for d in can if d >= HELD]
    late = [d for d in can if times[d] and times[d] >= ("13:40" if d in EARLY else "16:40")]
    pick = lambda ds, c, i: [p for d in ds for p in table[d] if (p.card, p.item) == (c, i)]
    cell = lambda t: f"{t[0]}/{t[1]} ({t[0] / t[1]:.0%})" if t else "–"
    dm = lambda d: f"{d[8:]}/{d[5:7]}"
    text = [f"# Đối chiếu từng phiên với Quantdecay, {ticker}", "",
            f"Bảng do `tools/compare_month.py` ghi ngày {made:%d/%m/%Y}. Số của mình tính bằng chính hàm của server trên dữ liệu trtrade1 đã lưu; số của mẫu đọc trên màn hình Quantdecay.", "",
            f"- Có {len(days)} phiên mẫu, từ {dm(days[0])} tới {dm(days[-1])}/2026. So được {len(can)} phiên, không so được {len(days) - len(can)} phiên.",
            f"- Công thức của bộ Volatility chọn trên {len(old)} phiên ({dm(old[0])} tới {dm(old[-1])})." + (f" {len(held)} phiên {', '.join(map(dm, held))} để riêng: số mẫu chỉ ghi sau khi đã chốt công thức." if held else "") if old else "",
            "- trtrade1 thay số của cả phiên sau giờ đóng cửa. Mọi số của mình ở đây là bản SAU đóng cửa, kể cả các mốc trong phiên, nên có thể khác số từng hiện lúc phiên đang mở.",
            f"- Mẫu chụp mặt IV sau khi quyền chọn ngừng khớp. trtrade1 chỉ còn bản 16:45 của {len(late)} phiên ({', '.join(map(dm, late))}); các phiên khác phải dùng bản sớm hơn. Từ nay server hỏi đúng bản đó mỗi phiên.",
            f"- Đạt là từ {PASS:.0%} số trở lên nằm trong mức lệch cho phép.", "",
            "## Từng thẻ", "",
            f"| Thẻ | Số | Lệch cho phép | Mọi phiên | Phiên chọn công thức | Phiên để riêng | {len(late)} phiên có mặt IV 16:45 | Lệch trung bình | Kết quả |", "|---" * 9 + "|"]
    whys = {}
    for c, i, tol, unit in ITEMS:
        a, b, both, full = (tally(pick(ds, c, i)) for ds in (old, held, can, late))
        for p in pick(can, c, i):
            if p.why:
                whys.setdefault(p.why, {}).setdefault(f"{c}: {i}", 0)
                whys[p.why][f"{c}: {i}"] += 1
        flow = c == "Volatility Flow"  # số trong phiên, không lấy từ mặt IV cuối phiên
        text.append(f"| {c} | {i} | {f'{tol:g} {unit}'.replace('.', ',') if tol else '–'} | {cell(both)} | {cell(a)} | {cell(b)} | {'–' if flow else cell(full)} | "
                    + (f"{both[2]:.2f} {unit}".replace(".", ",") if both and unit else "–") + f" | {verdict(both, b, None if flow else full)} |")
    text += ["", "## Từng phiên", "", "Mỗi ô: số đạt / số so được. Dấu – là không so được, lý do ở cuối trang.", ""]
    show = [x for x in ITEMS if tally(pick(can, x[0], x[1]))]
    text += ["| Phiên | " + " | ".join(f"{c}: {i}" for c, i, *_ in show) + " |", "|---" * (len(show) + 1) + "|"]
    for d in days:
        cells = [tally(pick([d], c, i)) for c, i, *_ in show]
        text.append(f"| {dm(d)} | " + " | ".join(f"{t[0]}/{t[1]}" if t else "–" for t in cells) + " |")
    if levels:
        text += ["", "## Mức của Heat Tracker, khung 1 phút", "",
                 "Tỉ lệ phút khớp trong phiên (CR, PS đúng strike; flip lệch không quá 0,25 điểm hoặc cùng trống). \"Bật\" là bật nút ước lượng khối lượng 0DTE, mặc định tắt.",
                 "GWAP cần khối lượng từng hợp đồng nên không chấm. Vì sao chưa đạt: `specs/003-heat-parity/research.md`.", "",
                 "| Phiên | CR tắt | PS tắt | Flip tắt | CR bật | PS bật | Flip bật |", "|---|---|---|---|---|---|---|"]
        keys = [(c, e) for e in (False, True) for c in ("cr", "ps", "flip")]
        text += [f"| {dm(d)} | " + " | ".join(f"{levels[d][k]:.0%}" for k in keys) + " |" for d in sorted(levels)]
        text.append(f"| **Trung bình {len(levels)} phiên** | " + " | ".join(f"**{np.mean([v[k] for v in levels.values()]):.0%}**" for k in keys) + " |")
    text += ["", "## Không so được", ""]
    dead = {}
    for d in days:
        if d not in can:
            dead.setdefault(next((p.why for p in table[d] if p.card == "Term Structure" and p.why), "không có số"), []).append(d)
    text += [f"- {len(ds)} phiên {', '.join(map(dm, ds))}: {why}." for why, ds in dead.items()]
    text += [f"- {why}: " + "; ".join(f"{k} ({n} số)" if n > 1 else k for k, n in who.items()) + "." for why, who in sorted(whys.items())]
    return "\n".join(x for x in text if x is not None) + "\n"


def one_day(ticker, day, first, tai):
    """(ngày, [Point], giờ mặt IV, {(mức, est): tỉ lệ}) của một phiên; ghi luôn hai file csv của phiên đó."""
    if not tai:
        offline()
    points = when = rate = None
    f = QD / f"{day}.json"
    qd = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if qd.get("ticker") == ticker:
        points, when = cards(ticker, dt.date.fromisoformat(day), qd, first)
        _write(OUT / f"{day}.csv", ["the", "so", "minh", "mau", "lech", "cho_phep", "dat", "ly_do_khong_so"],
               [[p.card, p.item, *(("", p.theirs, "", p.tol, "", p.why) if p.why else (round(p.ours, 3), p.theirs, round(p.ours - p.theirs, 3), p.tol, int(ok(p)), ""))] for p in points])
    got = {e: minute_levels(ticker, day, e) for e in (False, True)}
    ours, est, theirs = got[False][0], got[True][0], got[False][1]
    if theirs:
        rate = {(c, e): level_rate(*got[e], c) for e in got for c in ("cr", "ps", "flip")}
        cols = ("flip", "cr", "ps")
        _write(OUT / f"{day}-phut.csv", ["gio_ny", "gia", *(f"{c}_{s}" for c in cols for s in ("tat", "bat", "mau"))],
               [[t, *(None if v is None else round(v, 2) for v in (r["price"], *(x[t][c] for c in cols for x in (ours, est, theirs))))] for t, r in ours.items() if t in theirs])
    return day, points, when, rate


def main(args):
    sys.stdout.reconfigure(encoding="utf-8")
    ticker, tai = next((a for a in args if not a.startswith("-")), "QQQ"), "--tai" in args
    if not tai:
        offline()
    OUT.mkdir(parents=True, exist_ok=True)
    first = trtrade.sessions(ticker)[0]
    days = sorted({f.stem for f in QD.glob("20??-??-??.json")} | {f.stem[4:] for f in CELLS.glob("nap-*.npz")})
    if tai:  # một tiến trình, để nhịp gọi trtrade1 vẫn do trtrade.PAST_GAP giữ
        got = [one_day(ticker, d, first, tai) for d in days]
    else:
        with ProcessPoolExecutor(4) as pool:
            got = list(pool.map(one_day, *zip(*((ticker, d, first, tai) for d in days))))
    table, times = {g[0]: g[1] for g in got if g[1]}, {g[0]: g[2] for g in got}
    text = report(ticker, table, times, {g[0]: g[3] for g in got if g[3]}, dt.date.today())
    (ROOT / "docs" / "doi-chieu-quantdecay.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:])
