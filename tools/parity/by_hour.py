"""Tỉ lệ khớp theo giờ trong phiên. Thiếu khối lượng thì càng về cuối ngày càng lệch. Chạy sau report."""
import collections
import csv
from tools.parity import model as M
acc = collections.defaultdict(lambda: [0, 0])
for r in csv.DictReader((M.ROOT / "data/parity/minutes.csv").open(encoding="utf-8-sig")):
    slot = r["gio_ny"][:2] if r["gio_ny"] >= "10:00" else "09:31-09:39" if r["gio_ny"] < "09:40" else "09:40-09:59"
    for c in ("cr", "ps", "flip"):
        if r[c + "_khop"]:
            acc[c, slot][0] += int(r[c + "_khop"])
            acc[c, slot][1] += 1
for c in ("cr", "ps", "flip"):
    print(c, "  ".join(f"{s}: {a / n:.0%}" for (k, s), (a, n) in sorted(acc.items()) if k == c))
