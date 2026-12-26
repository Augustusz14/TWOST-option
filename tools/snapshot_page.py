"""Chụp Option Desk thành một trang tĩnh: giao diện trong panel/ kèm số của phiên mới nhất, không cần server để xem.

Chạy khi server đang mở (start.bat):  python tools/snapshot_page.py
Kết quả ở data/snapshot/ (không lên GitHub, vì chứa số tính từ trtrade1). Số đứng yên tại lúc chụp; muốn số mới thì chạy lại.
"""
import json
import posixpath
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUT, SERVER = ROOT / "data" / "snapshot", "http://127.0.0.1:8765"
TICKERS, GREEKS = ("QQQ", "SPY", "GLD"), ("gex", "dex", "vex", "chex")
INTERVALS = ("1m", "3m", "5m", "15m", "30m", "1h", "4h", "D", "W")
HEAT_MINUTES = (1, 3, 5, 15, 30, 60)
KINDS = GREEKS + ("gamma", "delta", "vega", "vanna", "charm", "iv")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Option Desk</title>
<meta name="claude:search" content="Option Desk, a dark options dashboard for QQQ, SPY and GLD with four pages: a price chart with a gamma heat map, dealer exposure by strike, volatility charts, and rule triggers. The numbers are a snapshot of one session and do not update. Also called a GEX dashboard or gamma exposure terminal.">
<style>
html,body{margin:0;background:#000;color-scheme:dark}
#say{position:fixed;z-index:60;left:50%;bottom:84px;transform:translateX(-50%);box-sizing:border-box;width:max-content;max-width:min(560px,calc(100vw - 32px));margin:0;padding:10px 14px;border:1px solid #6b5426;border-radius:10px;background:#1a1610;color:#ffd08a;font:13px/1.45 "Hanken Grotesk",system-ui,sans-serif}
#say[hidden]{display:none}
</style>
</head>
<body>
<div id="app"></div>
<p id="say" role="status" hidden></p>
<script type="module">
import { mount } from "./main.js";
// Panel code asks a server for /api/... ; here the answers come from the saved files in data/.
const DAY = "__DAY__", SHOWN = 12000, say = document.getElementById("say");
const real = window.fetch.bind(window), files = new Map();
const read = (name) => {
  if (!files.has(name)) files.set(name, real(`data/${name}.json`).then((r) => { if (!r.ok) throw new Error(`data/${name}.json: ${r.status}`); return r.json(); }).catch((e) => { files.delete(name); throw e; }));
  return files.get(name);
};
// A card that already has numbers keeps them, only dimmed, when an answer is an error. So the reason is also said here, once per selection.
const good = new Set(); // path and ticker that have answered with numbers
let told = "", timer = 0;
const tell = (url, why) => {
  if (url === told) return;
  told = url; say.textContent = why; say.hidden = false;
  clearTimeout(timer); timer = setTimeout(() => { say.hidden = true; }, SHOWN);
};
const lost = (url) => {
  const day = new URLSearchParams(url.split("?")[1]).get("session");
  return day ? `This snapshot holds the ${DAY} session only, not ${day}. To see another session, run start.bat and open the desk there.` : "This selection is not in the snapshot.";
};
const answer = async (url) => {
  const file = (await read("index"))[url];
  return file ? (await read(file))[url] : [404, { error: lost(url) }];
};
window.fetch = async (input, init) => {
  if (!String(input).startsWith("/api/")) return real(input, init);
  const url = String(input).replace(`&session=${DAY}`, ""), card = url.split("&")[0]; // the saved session, picked by date
  const [status, body] = await answer(url).catch((e) => [503, { error: `The saved numbers could not be loaded (${e.message}). Reload the page.` }]);
  if (status === 200) good.add(card);
  else if (status === 404 || good.has(card)) tell(url, body.error);
  return { ok: status === 200, status, json: async () => body };
};
mount(document.getElementById("app"));
</script>
</body>
</html>
"""


def urls(ticker, expiries):
    """(nhóm, địa chỉ) của mọi lựa chọn trên giao diện, viết đúng từng ký tự như các file trong panel/ gọi.
    Không chụp ô Session (phiên cũ): mỗi phiên tốn tới 18 lượt hỏi trtrade1 cho một mã, nên trang nói lý do thay vì có số.
    est=1 là nút "Ước lượng khối lượng": chụp ngoài giờ thì câu trả lời là số thường, kèm chữ "market hours only"."""
    t = f"ticker={ticker}"
    for g in GREEKS:
        for m in HEAT_MINUTES:
            yield f"{ticker}-heat-{m}m", f"/api/gex/heat?{t}&scope=all&mode=live&greek={g}&minutes={m}"
        for e in ("all", *expiries):
            for est in ("", "&est=1"):
                yield f"{ticker}-exposure", f"/api/gex/exposure?{t}&greek={g}&exp={e}{est}"
        yield f"{ticker}-chart", f"/api/gex/eod?{t}&greek={g}"
    for i in INTERVALS:
        yield f"{ticker}-chart", f"/api/bars?{t}&interval={i}"
    for path in ("gex/layers", "triggers", "vol/snapshot"):
        yield f"{ticker}-chart", f"/api/{path}?{t}"
    for e in (0, 1, 2):
        for m in (1, 5, 15):
            yield f"{ticker}-vol", f"/api/vol/intraday?{t}&exp={e}&minutes={m}"
            yield f"{ticker}-vol", f"/api/gex/flow?{t}&exp={e}&minutes={m}"
    for look, window in ((60, 20), (20, 20), (120, 20), (60, 10), (60, 30)):
        yield f"{ticker}-vol", f"/api/vol/history?{t}&lookback={look}&window={window}"
    for k in KINDS:
        yield f"{ticker}-surface", f"/api/gex/surface?{t}&kind={k}"


def panel(day):
    """{tên file: nội dung} của giao diện: main.js, theme.css và mọi file được import. Chữ nói số đang chạy được đổi cho đúng với bản chụp."""
    out, todo = {}, ["main.js", "theme.css"]
    while todo:
        name = todo.pop()
        if name in out:
            continue
        out[name] = (ROOT / "panel" / name).read_text(encoding="utf-8")
        todo += [posixpath.normpath(posixpath.join(posixpath.dirname(name), used))
                 for used in re.findall(r'(?:from|import)\s*\(?\s*"(\.[^"]+)"', out[name])]
    for name, old, new in (("main.js", 'class: "tag", text: "Local"', f'class: "tag", text: "Snapshot {day[8:]}/{day[5:7]}"'),
                           ("main.js", "Live dealer exposure by strike", "Dealer exposure by strike"),
                           ("exposure.js", 'h("i"), "LIVE"', 'h("i"), "SNAPSHOT"'),
                           ("exposure.js", "Refreshes every minute; the time", "Saved numbers that do not refresh; the time")):
        if out[name].count(old) != 1:
            raise SystemExit(f"panel/{name} không còn chữ {old!r}, xem lại bản chụp")
        out[name] = out[name].replace(old, new)
    return {**out, "index.html": PAGE.replace("__DAY__", day)}


def capture(ticker):
    """[(nhóm, địa chỉ, mã trả lời, nội dung)] của một mã."""
    web = requests.Session()
    first = web.get(f"{SERVER}/api/gex/exposure?ticker={ticker}&greek=gex&exp=all", timeout=300).json()
    out = []
    for group, url in urls(ticker, [e["exp"] for e in first["expiries"]]):
        r = web.get(SERVER + url, timeout=300)
        out.append((group, url, r.status_code, r.json()))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    groups, index, days = {}, {}, set()
    with ThreadPoolExecutor(len(TICKERS)) as pool:  # mỗi mã một luồng; server tự giới hạn số lượt hỏi trtrade1
        taken = list(pool.map(capture, TICKERS))
    for ticker, rows in zip(TICKERS, taken):
        bad = {}
        for group, url, code, body in rows:
            if code != 200:
                bad.setdefault((code, body.get("error")), []).append(url)
            elif body.get("option_time"):
                days.add(body["option_time"][:10])
            groups.setdefault(group, {})[url] = [code, body]
            index[url] = group
        print(ticker, len(rows), "lựa chọn")
        for (code, error), where in bad.items():
            print(f"  {code} {error}: {len(where)} lựa chọn, ví dụ {where[0]}")
    print("Ngày của số:", ", ".join(sorted(days)))
    files = panel(max(days))
    for name, body in {**groups, "index": index}.items():
        files[f"data/{name}.json"] = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
    shutil.rmtree(OUT, ignore_errors=True)
    for name, text in files.items():
        (OUT / name).parent.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"{OUT}: {sum(f.is_file() for f in OUT.rglob('*'))} file, {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
