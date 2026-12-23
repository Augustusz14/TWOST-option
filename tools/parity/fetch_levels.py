"""Tải các mức MỌI kỳ hạn (top_nodes: 5 strike |GEX ròng| lớn nhất) của trtrade1 trong phiên cũ.

Ra:   data/parity/levels/<mã>/<ngày>.json  {"HH:MM": {ts, spot, nodes: [[strike, gex]], total, gamma_call_wall, ...}}
Chạy: python -m tools.parity.fetch_levels QQQ <bước phút> [ngày ...]   (chạy lại thì chỉ tải phần còn thiếu)
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from tools.parity.fetch_expiries import ROOT, get, wait_turn

OUT = ROOT / "data" / "parity" / "levels"
KEEP = ("ts", "spot", "call_wall", "put_wall", "gamma_call_wall", "gamma_put_wall", "gamma_flip", "zero_gamma")


def one(ticker, day, minute):
    wait_turn()
    try:
        v = get("levels", ticker=ticker, date=day, minute=minute)["levels"]
        return {**{k: v.get(k) for k in KEEP}, "total": v["totals"]["gex"], "nodes": [r[:2] for r in v["top_nodes"]["data"]]}
    except Exception as e:  # noqa: BLE001 - ghi lý do thiếu, không bù số
        return {"missing": f"{type(e).__name__}: {str(e)[:100]}"}


def main(ticker="QQQ", step="15", *days):
    sys.stdout.reconfigure(encoding="utf-8")
    days = days or sorted(p.stem for p in (ROOT / "data/quantdecay/replay").glob("*.csv"))
    (OUT / ticker).mkdir(parents=True, exist_ok=True)
    slots = [f"{m // 60:02d}:{m % 60:02d}" for m in (571, *range(570 + int(step), 960, int(step)), 959)]
    with ThreadPoolExecutor(4) as ex:
        for day in days:
            f = OUT / ticker / f"{day}.json"
            have = json.loads(f.read_text()) if f.exists() else {}
            need = [m for m in slots if "nodes" not in have.get(m, {})]
            have.update(zip(need, ex.map(lambda m: one(ticker, day, m), need)))
            f.write_text(json.dumps(have))
            bad = sorted({v["missing"] for v in have.values() if "missing" in v})
            print(day, len(have), "mốc, thiếu", sum("missing" in v for v in have.values()), bad[:2], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
