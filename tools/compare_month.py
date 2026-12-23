"""Đối chiếu từng phút: mức tính theo công thức của mình trên GEX 0DTE của trtrade1, với số Quantdecay hiển thị.

Vào:  data/trtrade/<mã>/<ngày>.json.gz  và  data/quantdecay/replay/<ngày>.csv
      (cột time_ny, price, cr, cw2, cw3, ps, pw2, pw3, flip, gwap, how; ô trống nghĩa là không đọc được)
Ra:   docs/doi-chieu-quantdecay.md và data/compare/<ngày>.csv
Chạy: python tools/compare_month.py [QQQ]
"""
import csv
import datetime as dt
import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import gex  # noqa: E402
from server.base import ET  # noqa: E402


def ours_heat(ticker, day):
    """Số Heat Tracker server tự ghi cuối phiên (server/record.py): đúng công thức, có cả 6% khối lượng.
    Cột bắt đầu lúc t dùng trạng thái lúc t + 5 phút, nên gắn vào phút đó như Replay của Quantdecay."""
    f = ROOT / "data" / "ours" / "heat" / ticker / f"{day}.json"
    if not f.exists():
        return {}
    d = json.loads(f.read_text(encoding="utf-8"))
    step = 300
    hm = lambda t: dt.datetime.fromtimestamp(t + step, ET).strftime("%H:%M")
    out = {hm(t): {"price": None, "flip": v, "cr": None, "ps": None} for t, v in d["flips"]}
    for t, up, dn in d["walls"]:
        out.setdefault(hm(t), {"price": None, "flip": None})
        out[hm(t)].update(cr=up[0] if up else None, ps=dn[0] if dn else None)
    return out


def ours(ticker, day):
    """{HH:MM: {price, flip, cr, ps}}. Có số server ghi trong phiên thì dùng; không thì tính lại từ GEX theo OI
    của trtrade1 (thiếu phần khối lượng, nên chỉ là gần đúng)."""
    got = ours_heat(ticker, day)
    if got:
        return got
    f = ROOT / "data" / "trtrade" / ticker / f"{day}.json.gz"
    if not f.exists():
        return {}
    out = {}
    for fr in json.loads(gzip.decompress(f.read_bytes()))["frames"]:
        rows = sorted((r for r in fr["rows"] if r[1] is not None and r[2] is not None), key=lambda r: r[0])
        if not rows or not fr["spot"]:
            continue
        k, net = np.array([r[0] for r in rows], float), np.array([r[1] + r[2] for r in rows], float)
        up, dn = gex.walls(k, net, fr["spot"])
        fl = gex.flip(k, net, fr["spot"])
        out[fr["minute"]] = {"price": fr["spot"], "flip": None if math.isnan(fl) else round(fl, 2),
                             "cr": up[0] if up else None, "ps": dn[0] if dn else None}
    return out


def theirs(day):
    f = ROOT / "data" / "quantdecay" / "replay" / f"{day}.csv"
    if not f.exists():
        return {}
    num = lambda s: float(s.replace(",", "")) if s and s.strip() else None
    with f.open(encoding="utf-8-sig", newline="") as fh:
        return {r["time_ny"].strip()[:5]: {c: num(r.get(c)) for c in ("price", "flip", "cr", "ps", "gwap")}
                for r in csv.DictReader(fh)}


def compare(a, b):
    """Thống kê trên các phút cả hai bên cùng có số."""
    res, both = {}, sorted(set(a) & set(b))
    for c in ("price", "flip", "cr", "ps"):
        d = np.array([a[t][c] - b[t][c] for t in both if a[t][c] is not None and b[t][c] is not None])
        res[c] = {"n": len(d), "mean": float(np.abs(d).mean()), "near": float((np.abs(d) <= 0.25).mean())} if len(d) else None
    return res, both


def main(ticker="QQQ"):
    sys.stdout.reconfigure(encoding="utf-8")
    days = sorted({p.name[:10] for p in (ROOT / "data/trtrade" / ticker).glob("*.json.gz")}
                  | {p.stem for p in (ROOT / "data/quantdecay/replay").glob("*.csv")})
    out = ROOT / "data" / "compare"
    out.mkdir(parents=True, exist_ok=True)
    lines, missing = [], []
    for day in days:
        a, b = ours(ticker, day), theirs(day)
        if not a or not b:
            missing.append(f"- {day}: thiếu số {'của mình (trtrade1 không còn phiên này)' if not a else 'Quantdecay'}")
            continue
        r, both = compare(a, b)
        with (out / f"{day}.csv").open("w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["time_ny"] + [f"{c}_{s}" for c in ("price", "flip", "cr", "ps") for s in ("minh", "quantdecay")])
            w.writerows([t] + [x[t][c] for c in ("price", "flip", "cr", "ps") for x in (a, b)] for t in both)
        cell = lambda c: f"{r[c]['mean']:.2f} ({r[c]['near']:.0%}, {r[c]['n']} phút)" if r[c] else "không có số"
        src = "đủ công thức" if ours_heat(ticker, day) else "chỉ OI"
        lines.append(f"| {day} | {src} | {cell('price')} | {cell('flip')} | {cell('cr')} | {cell('ps')} |")
    text = ["# Đối chiếu từng ngày với Quantdecay, " + ticker, "",
            "Mỗi ô: lệch trung bình (tỉ lệ phút lệch không quá 0,25 điểm, số phút so được).", ""]
    text += ["Số của mình \"chỉ OI\": tính lại từ GEX theo OI của trtrade1, thiếu phần 6% khối lượng vì hợp đồng đã đáo hạn"
             " không còn khối lượng. \"Đủ công thức\": số server tự ghi trong phiên (từ 22/12/2026).", "",
             "| Ngày | Số của mình | Giá | Gamma flip | Call wall | Put wall |", "|---|---|---|---|---|---|", *lines] if lines else ["Chưa có ngày nào đủ số của cả hai bên."]
    text += ["", "## Ngày chưa so được", "", *missing] if missing else []
    (ROOT / "docs" / "doi-chieu-quantdecay.md").write_text("\n".join(text) + "\n", encoding="utf-8")
    print("\n".join(text))


if __name__ == "__main__":
    main(*sys.argv[1:2])
