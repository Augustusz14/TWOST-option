"""Hai bản xem không cần server. Trang GitHub: gói chỉ có mã, chạy từng nhịp (pages/desk.py) ra đúng số như server. Bản chụp: đủ mọi lựa chọn."""
import json
import re
import shutil
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qsl, urlsplit

from tools import snapshot_page
from tools.build_pages import ROOT, site

# Chạy ở tiến trình riêng vì desk.py thay vài thứ trong server/. Nguồn giả: mỗi lượt gọi "tốn" một nhịp.
RUN = r'''
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, "pages")
import desk
from server import app, trtrade
sent, slow = [], [0]
def send(url, key):
    sent.append((url, key)); slow[0] += 1
    return [401, '{"ok": false}'] if key == "sai" else [200, json.dumps({"ok": True, "days": [], "n": len(sent), "url": url})]
desk.install(send)
trtrade.STORE = Path(tempfile.mkdtemp())
out = {"bad": desk.login("sai"), "good": desk.login("dung")}
desk.SLICE = 0  # mỗi nhịp đúng một lượt gọi
trtrade.PAST_GAP = 0
def three(path, q):
    return {"urls": [trtrade._get("gex", 60, ticker="QQQ", expiry=str(i), date="2026-12-24")["url"] for i in range(3)]}
app.api = three
before, turns, got = len(sent), 0, None
while got is None:
    turns += 1; got = desk.call("/api/x?ticker=QQQ")
out.update(turns=turns, calls=len(sent) - before, urls=len(set(json.loads(got)[1]["urls"])), code=json.loads(got)[0])
def fail(path, q): raise ValueError("sai lựa chọn")
app.api = fail
out["fail"] = json.loads(desk.call("/api/x"))
done = []
def load(n): done.append(n)
for n in (1, 1, 2): desk.Later(load, (n,)).start()
while desk.idle(): pass
out["done"] = done
out["hosts"] = sorted({u.split("/api/")[0] for u, _ in sent})
print(json.dumps(out))
'''

# Phiên đang mở, 11:20 ngày 22/12/2026, với nguồn giả tự dựng bằng Black-Scholes. argv[1]: "server" gọi thẳng, "page" chạy từng nhịp như trên trang.
OPEN = r'''
import datetime as dt, json, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, parse_qsl, urlencode, urlsplit
from zoneinfo import ZoneInfo
sys.path.insert(0, "pages")
class Clock(dt.datetime):
    @classmethod
    def now(cls, tz=None): return cls(2026, 12, 22, 11, 20, 30, tzinfo=ZoneInfo("America/New_York")).astimezone(tz)
dt.datetime = Clock
import numpy as np
from server import app, gex, trtrade
from server.pricing import norm_cdf
DAY, BEFORE = "2026-12-22", "2026-12-21"
AFTER = {"2026-12-23": 1.2, "2026-12-24": 2, "2026-12-28": 6, "2027-01-08": 17}
KS = np.arange(640., 721)
minutes = lambda day: [f"{m // 60:02d}:{m % 60:02d}" for m in range(570, 681 if day == DAY else 960)]
spot = lambda day, i: round(680 + 2.5 * np.sin(i / 23) - (day == BEFORE) * 1.5, 2)
smile = lambda s: .16 + .4 * np.abs(KS / s - 1)
def rows(days, s):  # [strike, gex call, put, dex call, put, vex, vex, chex, chex]
    n = (400 + 3000 * (KS % 5 == 0)) * np.exp(-np.abs(KS - s) / 18)
    call, put, t = n * np.where(KS > s, 1.4, .7), n * np.where(KS > s, .6, 1.3), days / 365
    sd = smile(s) * np.sqrt(t)
    d1 = np.log(s / KS) / sd + sd / 2
    g, up = gex.gamma(s, KS, t, smile(s)) * s * s, norm_cdf(d1)
    return np.stack([KS, call * g, -put * g, 100 * s * call * up, -100 * s * put * (1 - up), call * d1 * 900, put * d1 * 900, call * d1 * 7, put * d1 * 7], 1).round(2)
def table(exp, day, at):
    i = minutes(day).index(at); s = spot(day, i)
    if exp == "0dte": return s, rows(max(.03, (389 - i) / 1440), s)
    if exp in AFTER: return s, rows(AFTER[exp], s)
    every = [table(e, day, at)[1] for e in ("0dte", *AFTER)]
    far = rows(60, s); far[:, 1:] *= .5
    out = sum(every) + far; out[:, 0] = KS
    return s, out
def answer(path, q):
    day, at = q.get("date", DAY), min(q.get("minute", "11:20"), minutes(q.get("date", DAY))[-1])
    if path == "history": return {"days": [{"date": BEFORE, "gex": True}, {"date": DAY, "gex": True}]}
    if day not in (DAY, BEFORE): return None
    if path == "replay": return {"frames": [{"minute": m, "spot": table("0dte", day, m)[0], "rows": table("0dte", day, m)[1].tolist(), "levels": {}} for m in minutes(day)]}
    if path == "surface":
        s, exps = table("0dte", day, at)[0], [day, *AFTER, "2027-02-19"]
        return {"surface": {"published_at": f"{day}T{at}:00-05:00", "spot": s, "data": [[e, k, v] for e in exps for k, v in zip(KS, smile(s))], "vol": {"iv": {"30": .17}, "expiries": [{"expiry": e, "atm_iv": .16} for e in exps]}}}
    exp = q.get("expiry", "0dte")
    if path != "gex" or exp not in ("0dte", "all", *AFTER): return None
    s, r = table(exp, day, at)
    return {n: {"expiry": exp, "ts": at, "spot": s, "data": [[k, c + p, c, p] for k, c, p in zip(KS, r[:, 1 + 2 * i], r[:, 2 + 2 * i])]} for i, n in enumerate(("gex", "dex", "vex", "cex"))}
def send(url, key=None):
    u = urlsplit(url); b = answer(u.path.rsplit("/", 1)[1], dict(parse_qsl(u.query)))
    return [404, json.dumps({"ok": False})] if b is None else [200, json.dumps({"ok": True, **b})]
def get(url, params=None, **_):
    code, text = send(f"{url}?{urlencode(params)}"); return SimpleNamespace(status_code=code, json=lambda: json.loads(text))
E, H = "/api/gex/exposure?ticker=QQQ&greek=", "/api/gex/heat?ticker=QQQ&scope=all&mode=live&greek="
URLS = [E + x + e for x in ("gex&exp=all", f"gex&exp={DAY}", "gex&exp=2027-01-08", "dex&exp=all", f"gex&exp=all&session={BEFORE}", f"gex&exp=all&session={DAY}&replay=1") for e in ("", "&est=1")]
URLS += [H + "gex&minutes=5", H + "vex&minutes=1"] + ["/api/gex/eod?ticker=QQQ&greek=" + g for g in trtrade.GREEKS] + ["/api/bars?ticker=QQQ&interval=1m", "/api/vol/snapshot?ticker=QQQ", "/api/vol/intraday?ticker=QQQ&exp=0&minutes=5", "/api/vol/history?ticker=QQQ&lookback=60&window=20"]
if sys.argv[1] == "page":
    import desk
    desk.install(send); desk.SLICE = 0
    def ask(u):
        while (got := desk.call(u)) is None: pass
        return json.loads(got)
    def rest():
        while desk.idle(): pass
else:
    trtrade.requests, trtrade._key = SimpleNamespace(get=get, RequestException=OSError), lambda: "x"
    def ask(u):
        p = urlsplit(u); return [200, json.loads(json.dumps(app.api(p.path, parse_qs(p.query))))]
    def rest():
        end = time.time() + 30
        while not gex._far and time.time() < end: time.sleep(.02)
trtrade.STORE, trtrade.PAST_GAP = Path(tempfile.mkdtemp()), 0
if sys.argv[1] == "page": assert desk.login("x") == ""
ask(next(u for u in URLS if u.startswith(H))); rest(); app._cache.clear()  # phần kỳ xa của Heat Tracker tải ở nền
print(json.dumps({u: ask(u) for u in URLS}))
'''


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = site()
        cls.all = "\n".join(cls.files.values())

    def test_no_key(self):
        env = ROOT / ".env"
        m = re.search(r"TRTRADE_API_KEY\s*=\s*[\"']?([^\s\"'#]+)", env.read_text(encoding="utf-8-sig")) if env.exists() else None
        if m:
            self.assertFalse(m.group(1) in self.all, "gói có chứa key")  # không in key ra khi trượt

    def test_only_code(self):
        self.assertEqual({n.split("/")[0] for n in self.files}, {"index.html", "desk.js", "worker.js", "panel", "files.json", ".nojekyll"})
        inside = json.loads(self.files["files.json"])
        self.assertTrue(all(n.endswith(".py") or n == "docs/trigger-volatility.json" for n in inside))

    def test_policy_lets_the_key_go_to_trtrade1_only(self):
        connect = re.search(r"connect-src ([^;]+);", self.files["index.html"]).group(1).split()
        self.assertEqual(connect, ["'self'", "https://trtrade1.xyz", "https://cdn.jsdelivr.net/pyodide/", "https://fastly.jsdelivr.net/pyodide/"])

    def test_reload_gets_the_new_version(self):
        self.assertRegex(self.files["index.html"], r'src="desk\.js\?v=[0-9a-f]{10}"')


class Slices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = subprocess.run([sys.executable, "-c", RUN], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_login(self):
        self.assertEqual((self.out["bad"], self.out["good"]), ("trtrade1 báo lỗi 401", ""))

    def test_replay_never_asks_twice(self):
        """Ba lượt gọi, mỗi nhịp một lượt: xong sau ba nhịp và không hỏi lại lượt nào."""
        self.assertEqual([self.out[k] for k in ("turns", "calls", "urls", "code")], [3, 3, 3, 200])

    def test_error_code(self):
        self.assertEqual(self.out["fail"], [400, {"error": "sai lựa chọn"}])

    def test_background_jobs_once_each(self):
        self.assertEqual(self.out["done"], [1, 2])

    def test_only_trtrade1_is_asked(self):
        self.assertEqual(self.out["hosts"], ["https://trtrade1.xyz"])


class OpenSession(unittest.TestCase):
    """Lúc phiên mở: mọi hàm và tham số của server chạy được trên trang, và trang ra đúng số của server."""
    @classmethod
    def setUpClass(cls):
        def run(mode):
            r = subprocess.run([sys.executable, "-c", OPEN, mode], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
            assert r.returncode == 0, r.stderr
            return json.loads(r.stdout)
        with ThreadPoolExecutor(2) as pool:
            cls.server, cls.page = pool.map(run, ("server", "page"))

    def test_same_numbers(self):
        self.assertEqual({u: c for u, (c, _) in self.page.items() if c != 200}, {})
        for u, want in self.server.items():
            self.assertTrue(self.page[u] == want, u)

    def test_estimate_adds_only_where_it_says(self):
        got = {u.split("greek=")[1]: b["estimated"] for u, (_, b) in self.page.items() if "est=1" in u}
        self.assertEqual(got, {"gex&exp=all&est=1": True, "gex&exp=2026-12-22&est=1": True, "gex&exp=2027-01-08&est=1": False,
                               "dex&exp=all&est=1": False, "gex&exp=all&session=2026-12-21&est=1": False, "gex&exp=all&session=2026-12-22&replay=1&est=1": False})
        rows = lambda x: next(b["rows"] for u, (_, b) in self.page.items() if u.endswith(x))
        self.assertNotEqual(rows("greek=gex&exp=all&est=1"), rows("greek=gex&exp=all"))


# Phần <script> của bản chụp, chạy với trang và file giả. argv[1] là mã đó, argv[2] là {file: nội dung}.
SHIM = """
const files = JSON.parse(process.argv[2]), say = { hidden: true, textContent: "" }, out = {};
globalThis.window = globalThis; globalThis.document = { getElementById: () => say }; globalThis.setTimeout = () => 0;
globalThis.fetch = async (f) => ({ ok: f in files, status: f in files ? 200 : 404, json: async () => files[f] });
await new (Object.getPrototypeOf(async () => {}).constructor)("mount", process.argv[1])(() => {});
for (const [k, u] of Object.entries(JSON.parse(process.argv[3]))) {
  say.hidden = true;
  const r = await fetch(u), b = await r.json();
  out[k] = [r.status, b.error || b.v, say.hidden ? null : say.textContent];
}
console.log(JSON.stringify(out));
"""


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = snapshot_page.panel("2026-12-24")
        cls.urls = [u for _, u in snapshot_page.urls("QQQ", ["2026-12-28"])]

    def test_every_option_of_the_panel(self):
        """Giao diện thêm tham số mới vào địa chỉ /api/ thì phải chụp thêm. Riêng tham số của phiên cũ và Replay (luôn đi kèm session) thì trang nói lý do."""
        used = set()
        for name, js in self.files.items():
            if name.endswith(".js"):
                used |= {k for url in re.findall(r"`(?:/api/|\$\{[VE]\})[^\n]*", js) for k in re.findall(r"[?&](\w+)=", url)}
        self.assertEqual(used - {k for u in self.urls for k, _ in parse_qsl(urlsplit(u).query)}, {"replay", "oi"})

    def test_estimate_button(self):
        """Mỗi địa chỉ Exposure có cặp của nó khi bật nút ước lượng."""
        plain = {u for u in self.urls if "/exposure?" in u and "est=1" not in u}
        self.assertEqual(len(plain), 8)
        self.assertLessEqual({u + "&est=1" for u in plain}, set(self.urls))

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_says_why(self):
        js = re.search(r'<script type="module">\nimport[^\n]*\n(.*)</script>', self.files["index.html"], re.S).group(1)
        a, flow = "/api/gex/exposure?ticker=QQQ&greek=gex", "/api/gex/flow?ticker=QQQ&exp=0"
        saved = {"data/index.json": {a + "&exp=all": "x", a + "&exp=far": "x", flow: "x", "/api/bars?ticker=GLD": "gone"},
                 "data/x.json": {a + "&exp=all": [200, {"v": 1}], a + "&exp=far": [502, {"error": "chưa có số"}], flow: [502, {"error": "không có khối lượng"}]}}
        asks = {"saved": a + "&exp=all", "today": a + "&exp=all&session=2026-12-24", "old": a + "&exp=all&session=2026-12-21", "new": a + "&exp=all&moi=1",
                "error_over_numbers": a + "&exp=far", "error_alone": flow, "file_lost": "/api/bars?ticker=GLD"}
        r = subprocess.run(["node", "--input-type=module", "-e", SHIM, js, json.dumps(saved), json.dumps(asks)], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        got = json.loads(r.stdout)
        self.assertEqual((got["saved"], got["today"]), ([200, 1, None], [200, 1, None]))
        for k, why in (("old", "not 2026-12-21"), ("new", "not in the snapshot"), ("error_over_numbers", "chưa có số")):
            self.assertIn(why, got[k][1])
            self.assertEqual(got[k][1], got[k][2])  # vừa trả cho thẻ, vừa hiện ở câu báo của trang
        self.assertEqual(got["error_alone"], [502, "không có khối lượng", None])  # thẻ chưa có số thì tự nó đã ghi lý do
        self.assertIn("could not be loaded", got["file_lost"][1])


if __name__ == "__main__":
    unittest.main()
