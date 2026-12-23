"""Bảng test: từng phút (data/parity/minutes.csv) và tổng hợp (docs/doi-chieu-heat-tracker.md).
Chạy: python -m tools.parity.report   (chạy tools.parity.cumulative trước). Mức tính trên GEX cộng dồn, chỉ OI."""
import csv
import json
import re
import sys

from tools.parity import cumulative as C
from tools.parity import model as M

GOAL = 0.95
NAMES = dict(cr="CR", ps="PS", cw2="Call wall 2", cw3="Call wall 3", pw2="Put wall 2", pw3="Put wall 3", flip="Flip")


def minutes():
    rows = []
    for day in M.days():
        mine = C.day_levels(day)
        for hm, b in M.theirs(day).items():
            a = mine.get(hm) if b["cr"] is not None else None
            row = {"ngay": day, "gio_ny": hm, "gia_mau": b["price"], "gia_minh": a and a["price"]}
            for c in M.LEVELS:
                ok = M.same(c, a[c], b[c]) if a else None
                row |= {f"{c}_minh": a and a[c], f"{c}_mau": b[c], f"{c}_khop": "" if ok is None else int(ok)}
            row["ghi_chu"] = "" if a else "mẫu chưa có mức lúc này" if b["cr"] is None else "trtrade1 không có khung phút này"
            rows.append(row)
    return rows


def rate(rows, c):
    v = [r[f"{c}_khop"] for r in rows if r[f"{c}_khop"] != ""]
    return (sum(v) / len(v), len(v)) if v else (None, 0)


def cell(x):
    return "không có số" if x[0] is None else f"{x[0]:.1%} ({x[1]})"


def settings():
    """52 mục trong checklists/parity.md: (số, tên, mẫu, chuột, phím, kết luận)."""
    out = []
    for line in (M.ROOT / "specs/002-heat-tracker-exposure/checklists/parity.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.split("|")[1:-1]]
        if len(c) < 5 or not re.fullmatch(r"\d+", c[0]):
            continue
        ran, seen = "đạt" in (c[3], c[4]), c[2].startswith("đã thấy")
        out.append((*c[:5], "giống mẫu" if ran and seen else "nút chạy, chưa có số mẫu" if ran else "chưa thử"))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cum = json.loads((M.ROOT / "data/parity/cumulative.json").read_text(encoding="utf-8"))
    guess = dict(zip(("cr", "ps", "flip"), cum["cộng dồn, có ước lượng"]["heldout"]))
    rows = minutes()
    with (M.ROOT / "data/parity/minutes.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    t = ["# Bảng test Heat Tracker: bản của mình và Quantdecay, QQQ", "",
         "Do `python -m tools.parity.report` tạo ra. Số của mình chỉ lấy từ trtrade1; số Quantdecay đọc từ Replay.", "",
         "Cách chấm: wall phải trùng đúng strike; flip lệch không quá 0,25 điểm, hoặc cả hai bên cùng trống. "
         f"Đạt khi trên {GOAL:.0%} số phút khớp. Trong ngoặc là số phút so được.", "", "## Kết quả từng mức", "",
         "| Mức | Khớp, chỉ OI | Khớp khi thêm khối lượng ước lượng (phiên để riêng) | Phiên thấp nhất | Kết luận |", "|---|---|---|---|---|"]
    days = sorted({r["ngay"] for r in rows})
    for c in M.LEVELS:
        x = rate(rows, c)
        low = min(((rate([r for r in rows if r["ngay"] == d], c)[0], d) for d in days
                   if rate([r for r in rows if r["ngay"] == d], c)[1]), default=(None, ""))
        held = guess.get(c)
        t.append(f"| {NAMES[c]} | {cell(x)} | {'–' if held is None else f'{held:.1%}'} | {low[0]:.1%} ({low[1]}) | "
                 f"{'đạt' if x[0] > GOAL else 'chưa đạt'} |")
    t += ["", "## Từng phiên", "", "| Phiên | " + " | ".join(NAMES[c] for c in M.LEVELS) + " |", "|---" * 8 + "|"]
    t += [f"| {d} | " + " | ".join(cell(rate([r for r in rows if r["ngay"] == d], c)) for c in M.LEVELS) + " |" for d in days]
    t += ["", "Mức tính trên GEX mọi kỳ hạn cộng dồn từ 09:30. trtrade1 không có khối lượng 0DTE; cột ước lượng suy khối lượng từ đường giá,",
          "là ước lượng chứ không phải số đo. Phần đã chứng minh và phần mới suy ra: `specs/003-heat-parity/research.md`."]
    s = settings()
    n = lambda k: sum(r[5] == k for r in s)
    t += ["", "## Từng cài đặt", "", f"{len(s)} mục: {n('giống mẫu')} giống mẫu, {n('nút chạy, chưa có số mẫu')} chạy được nhưng chưa "
          f"quan sát trên mẫu, {n('chưa thử')} chưa thử. Kết quả bấm thử lấy từ `specs/002-heat-tracker-exposure/checklists/parity.md`.", "",
          "| # | Mục | Mẫu | Chuột | Phím | Kết luận |", "|---|---|---|---|---|---|"]
    t += ["| " + " | ".join(r) + " |" for r in s]
    (M.ROOT / "docs/doi-chieu-heat-tracker.md").write_text("\n".join(t) + "\n", encoding="utf-8")
    print("\n".join(t[:28 + len(days)]))


if __name__ == "__main__":
    main()
