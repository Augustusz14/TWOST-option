"""Tải GEX gộp MỌI kỳ hạn (gex?expiry=all) của phiên cũ ở vài mốc giờ. Hỏi từng kỳ thì trtrade1 chỉ giữ khoảng 10 kỳ gần nhất.
Ra: data/parity/all/QQQ/<ngày>.json {ts: {spot, total, rows: [[strike, GEX ròng]]}}. Chạy: python -m tools.parity.fetch_all"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from tools.parity import model as M
from tools.parity.fetch_expiries import get, wait_turn

MINUTES = ("09:32", "10:30", "12:00", "14:00", "15:50")


def one(job):
    day, minute = job
    wait_turn()
    try:
        g = get("gex", ticker="QQQ", date=day, minute=minute, expiry="all", band=0.2)["gex"]
    except Exception as e:  # noqa: BLE001 - ghi lý do thiếu, không bù số
        return day, minute, str(e)[:100]
    if g.get("expiry") != "all":
        return day, minute, f"API trả kỳ {g.get('expiry')}"
    return day, g["ts"], dict(spot=g["spot"], total=g["total"], rows=[[r[0], (r[2] or 0) + (r[3] or 0)] for r in g["data"]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    out = M.ROOT / "data/parity/all/QQQ"
    out.mkdir(parents=True, exist_ok=True)
    got = {}
    with ThreadPoolExecutor(4) as ex:
        for day, ts, r in ex.map(one, [(d, m) for d in M.days() for m in MINUTES]):
            if isinstance(r, str):
                print(day, ts, "thiếu:", r)
            else:
                got.setdefault(day, {})[ts] = r
    for day, v in got.items():
        (out / f"{day}.json").write_text(json.dumps(v), encoding="utf-8")
        print(day, {t: len(r["rows"]) for t, r in v.items()})
