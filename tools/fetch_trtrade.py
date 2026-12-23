"""Lưu các phiên còn trên API trtrade1 về data/trtrade/<mã>/<ngày>.json.gz (bước 1 phút).
Đọc TRTRADE_API_KEY từ .env, không in key. Phiên đã lưu thì bỏ qua; phiên hôm nay luôn bỏ qua."""
import gzip
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "trtrade"
BASE = "https://trtrade1.xyz/api/opt/v1/"
KEY = re.search(r"^\s*TRTRADE_API_KEY\s*=\s*[\"']?([^\s\"']+)",
                (ROOT / ".env").read_text(encoding="utf-8-sig"), re.M).group(1)


def get(path, **q):
    for wait in (5, 15, None):
        r = requests.get(BASE + path, params=q, headers={"X-API-Key": KEY}, timeout=(5, 60), allow_redirects=False)
        if r.status_code != 429 or wait is None:
            break
        time.sleep(wait)
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.status_code != 200 or not body.get("ok"):
        raise RuntimeError(f"HTTP {r.status_code} {body.get('err', '')}")
    return body


def save(job):
    t, d = job
    f = OUT / t / f"{d}.json.gz"
    if f.exists():
        return f"{t} {d} đã có"
    try:
        b = get("replay", ticker=t, date=d, step=1)
    except (RuntimeError, requests.RequestException) as e:
        return f"{t} {d} LỖI {type(e).__name__}: {str(e)[:120]}"
    fr = b.get("frames") or []
    if not fr:
        return f"{t} {d} rỗng"
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_bytes(gzip.compress(json.dumps(b).encode()))
    tmp.replace(f)
    flips = [(x["spot"], (x.get("levels") or {}).get("gamma_flip")) for x in fr]
    odd = sum(1 for s, v in flips if s and v and abs(v / s - 1) > 0.05)
    return (f"{t} {d} {len(fr)} khung {fr[0]['minute']}-{fr[-1]['minute']} "
            f"{f.stat().st_size // 1024}KB thiếu flip {sum(v is None for _, v in flips)} flip lệch >5% {odd}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    jobs = []
    for t in ("QQQ", "SPY", "GLD"):
        h = get("history", ticker=t)
        print(t, json.dumps(h["days"]))
        jobs += [(t, d["date"]) for d in h["days"] if d["gex"] and d["date"] != h["today"]]
    with ThreadPoolExecutor(3) as ex:
        for line in ex.map(save, jobs):
            print(line, flush=True)


if __name__ == "__main__":
    main()
