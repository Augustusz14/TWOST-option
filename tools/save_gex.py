"""Lưu GEX theo strike của mọi kỳ hạn trtrade1 đang có, vì phiên cũ không còn đủ kỳ để đối chiếu.

    python -m tools.save_gex            # QQQ, SPY, GLD, phút hiện tại (đóng cửa rồi thì 15:59)
    python -m tools.save_gex QQQ 15:59

Ghi nguyên câu trả lời của API vào data/ours/gex-ky-han/<mã>/<ngày>/<HHMM>/<kỳ hạn>.json.gz, kèm danh-sach.json ghi kỳ nào có, kỳ nào
nguồn không trả và vì sao. Tệp all.json.gz là bản gộp mọi kỳ, gồm cả kỳ xa mà nguồn không trả riêng; bản này thưa, giờ thật nằm ở gex.ts.
Kỳ đã lưu, và kỳ nguồn đã báo 404 trong cùng ngày, thì bỏ qua. Mỗi mã khoảng 16 lượt gọi, đi chung hạn mức với server.
"""
import datetime as dt
import gzip
import json
import sys
from pathlib import Path

from server import trtrade
from server.base import ET, SourceError

ROOT = Path(__file__).resolve().parent.parent / "data" / "ours" / "gex-ky-han"


def save(ticker, minute=None):
    day = trtrade.session_day(ticker)
    at = minute or f"{trtrade.ask_time(day):%H:%M}"
    out = ROOT / ticker / day.isoformat() / at.replace(":", "")
    out.mkdir(parents=True, exist_ok=True)
    got, missing = [], {}
    gone = {k for f in out.parent.glob("*/danh-sach.json") for k, v in json.loads(f.read_text(encoding="utf-8"))["khong"].items() if "404" in v}
    for exp in [*sorted({day, *trtrade.session_surface(ticker, day)["points"]}), "all"]:
        name = str(exp)
        f = out / f"{name}.json.gz"
        if not f.exists():
            if name in gone and name != "all":
                missing[name] = "404 ở lần lưu trước cùng ngày"
                continue
            q = dict(ticker=ticker, date=day.isoformat(), minute=at)
            if exp != day:
                q.update(expiry=name, band=trtrade.BAND)
            try:
                b = trtrade._get("gex", 55, **q)
            except SourceError as e:
                missing[name] = str(e)
                continue
            g = b.get("gex") or {}
            if g.get("expiry") not in (name, "0dte" if exp == day else None) or not g.get("data"):
                missing[name] = "nguồn trả kỳ hạn khác hoặc trống"
                continue
            tmp = f.with_suffix(".tmp")
            tmp.write_bytes(gzip.compress(json.dumps(b).encode()))
            tmp.replace(f)
        got.append(name)
    (out / "danh-sach.json").write_text(json.dumps(dict(ma=ticker, ngay=day.isoformat(), phut_hoi=at, luu_luc=dt.datetime.now(ET).isoformat(timespec="seconds"), co=got, khong=missing), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{ticker} {day} {at}: lưu {len(got)} bản ({got[0] if got else '-'} đến {got[-1] if got else '-'}), nguồn không có {len(missing)} kỳ", *(f"  {k}: {v}" for k, v in missing.items()), sep="\n")


if __name__ == "__main__":
    a = [x.upper() for x in sys.argv[1:]]
    at = next((x for x in a if ":" in x), None)
    for t in [x for x in a if ":" not in x] or ("QQQ", "SPY", "GLD"):
        save(t, at)
