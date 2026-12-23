"""Tải GEX/DEX theo strike của MỌI kỳ hạn ở vài mốc giờ trong phiên cũ, để tính lại CR/PS như Heat Tracker.

Ra:   data/parity/expiries/<mã>/<ngày>.json  {"HH:MM|kỳ": {ts, spot, rows: [[strike, call_gex, put_gex, call_dex, put_dex]]}}
Chạy: python -m tools.parity.fetch_expiries [QQQ] [ngày ...]   (chạy lại thì chỉ tải phần còn thiếu)
Nguồn duy nhất là trtrade1; tối đa 4 lượt gọi cùng lúc. Key đọc từ .env, không in ra.
"""
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from fetch_trtrade import get  # noqa: E402

OUT = ROOT / "data" / "parity" / "expiries"
MINUTES = ("09:50", "11:45", "13:45", "15:50")
KEPT = 11            # phiên cũ trtrade1 chỉ giữ khoảng 10 kỳ gần nhất sau 0DTE
GAP = 1.05           # giây giữa hai lượt: API cho 120 lượt dữ liệu cũ mỗi phút, phiên server dùng chung key nên giữ dưới 60
_turn, _next = threading.Lock(), [0.0]


def wait_turn():
    with _turn:
        now = time.time()
        at = max(now, _next[0])
        _next[0] = at + GAP
    time.sleep(at - now)


def one(ticker, day, minute, exp):
    wait_turn()
    try:
        b = get("gex", ticker=ticker, date=day, minute=minute, expiry=exp, band=0.2)
    except Exception as e:  # noqa: BLE001 - ghi lý do thiếu, không bù số
        return {"missing": str(e)[:120]}
    dex = {r[0]: r for r in (b.get("dex") or {}).get("data") or []}
    g = b["gex"]
    if g.get("expiry") != exp:
        return {"missing": f"API trả kỳ {g.get('expiry')}"}
    rows = [[r[0], r[2] or 0, r[3] or 0, *(((dex.get(r[0]) or [0] * 4)[2:4]))] for r in g["data"]]
    return {"ts": g["ts"], "spot": g["spot"], "rows": rows}


def main(ticker="QQQ", *days):
    sys.stdout.reconfigure(encoding="utf-8")
    days = days or sorted(p.name[:10] for p in (ROOT / "data/trtrade" / ticker).glob("*.json.gz"))
    (OUT / ticker).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for day in days:
            f = OUT / ticker / f"{day}.json"
            have = json.loads(f.read_text()) if f.exists() else {}
            sf = get("surface", ticker=ticker, date=day, minute="15:59")["surface"]
            exps = [e["expiry"] for e in sf["vol"]["expiries"] if e["expiry"] > day][:KEPT]
            jobs = [(m, e) for m in MINUTES for e in exps if "rows" not in have.get(f"{m}|{e}", {})
                    and "404" not in have.get(f"{m}|{e}", {}).get("missing", "")]
            for (m, e), r in zip(jobs, ex.map(lambda j: one(ticker, day, *j), jobs)):
                have[f"{m}|{e}"] = r
            f.write_text(json.dumps(have))
            bad = {k: v["missing"] for k, v in have.items() if "missing" in v}
            print(day, len(have) - len(bad), "có,", len(bad), "thiếu", sorted({v[:40] for v in bad.values()}), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
