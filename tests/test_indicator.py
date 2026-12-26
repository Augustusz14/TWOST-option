"""Quy tắc vẽ của panel/indicators/, gọi qua cửa vào panel/indicator.js, chạy bằng node. Lưới và kết quả lấy từ ô và ảnh khung 1m của mẫu ngày 22/12/2026."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRID = ROOT / "data" / "ours" / "live" / "QD-QQQ-2026-12-22-1m-grid120.json"

JS = """
const { litOf, dotsOf, dotTier, dotSize, drawLevels, drawIndicator, withEst, levelsOf, tradedGrid, HEAT } = await import(process.argv[1]);
const { grid, strikes } = JSON.parse(require("fs").readFileSync(0, "utf8")), out = {};
const row = (cut, minutes, k) => litOf(grid, cut, minutes).map((c) => c[strikes.indexOf(k)]);
out.r715 = row(0.684, 1, 715); out.r715at5 = row(0.684, 5, 715); out.r695 = row(0.9, 1, 695);
out.tiers = [0.2, 0.25, 0.52, 0.54, 0.62, 0.63, 0.71, 0.73, 0.82, 0.9, 0.91, 1].map((s) => (s < 0.25 ? 0 : dotTier(s)));
out.dots = dotsOf(grid, 5, true).map((c) => c.map((p) => strikes[p.i]));
out.cuts = [0, 0.9, 0.97].map((q) => dotsOf(grid, "all", true, q).map((c) => c.map((p) => strikes[p.i])));
// Intensity mới: ngưỡng so với ô lớn nhất cùng cột, N = 5 như ảnh của người dùng; giữ cả bậc và tỉ số để kiểm chấm còn lại không đổi
out.cut5 = [0, 0.2, 0.504, 0.9].map((q) => dotsOf(grid, 5, true, q).map((c) => c.map((p) => [strikes[p.i], p.tier, p.share])));
// cỡ chấm (đường kính) theo bậc và khoảng cách strike, cột 7 px
out.sizes = [15, 110, 214, 455].map((gap) => [1, 2, 3, 4, 5, 6].map((t) => Math.round(dotSize(t, 7, gap) * 100) / 100));
out.dotBase = [HEAT.dotCut, HEAT.dotStrength, JSON.stringify(dotsOf(grid, 5, true)) === JSON.stringify(dotsOf(grid, 5, true, 0))];
// nhãn: chỉ ghi lại chữ và vị trí
const said = {}, tone = {}, back = []; let alpha = 1;
const ctx = new Proxy({}, { get: (_, k) => (k === "fillText" ? (t, x, y) => { said[t] = y; tone[t] = alpha; } : k === "fillRect" ? (...q) => back.push(q) : k === "measureText" ? (t) => ({ width: t.length * 6 }) : () => {}), set: (_, k, v) => { if (k === "globalAlpha") alpha = v; return true; } });
const lv = (name, value, y, visible) => ({ name, value, y, visible, digits: 2, color: "#fff", main: false });
const levels = [lv("CALL WALL 3", 685, -57, false), lv("CALL WALL 2", 700, -285, false), lv("CALL RESISTANCE", 680, 19, true), lv("PUT WALL 2", 665, 247, true), lv("PUT SUPPORT", 664, 250, true)];
const pinned = Object.assign([], { paths: [], dots: [{ price: 680, peak: true, text: "+$1.83B", y: -40, at: "right", color: "#fff" }, { price: 681, text: "+$1.2B", y: -60, at: "right", color: "#fff" }, { price: 640, peak: true, text: "−$2B", y: 9000, at: "left", color: "#fff" }] });
levels.dots = [{ price: 663, text: "-$334.2M", y: 277, at: "right", color: "#fff" }, { price: 662, text: "-$1M", y: 300, at: "left", color: "#fff" }];
drawLevels(ctx, levels, { left: 0, right: 567, top: 0, bottom: 390, barWidth: 7 });
out.said = { ...said }; out.back = [...back];
drawLevels(ctx, [{ ...lv("CALL RESISTANCE", 680, 19, true), main: true }, lv("CALL WALL 2", 700, 60, true), { ...lv("DELTA FLIP", 676.5, 90, true), main: true, flip: true }, { ...lv("PUT SUPPORT", 640, 500, false), main: true }, lv("PUT WALL 2", 630, 600, false)], { left: 0, right: 567, top: 0, bottom: 390, barWidth: 7 });
out.tone = Object.fromEntries(["CALL RESISTANCE 680", "CALL WALL 2 700", "DELTA FLIP 676.50", "▼ PUT SUPPORT 640", "▼ PUT WALL 2 630"].map((k) => [k, tone[k]]));
for (const k in said) delete said[k];
drawLevels(ctx, pinned, { left: 0, right: 567, top: 0, bottom: 390, barWidth: 7 }); out.pinned = { ...said };
// vẽ thật kiểu Dots: đếm chấm và độ đậm lớn nhất
const paint = (more, gap = 10) => {
  let n = 0, alpha = 0, now = 1, big = 0;
  const g = new Proxy({}, { get: (_, k) => (k === "arc" ? (x, y, r) => { n++; alpha = Math.max(alpha, now); big = Math.max(big, r); } : k === "measureText" ? () => ({ width: 10 }) : /^create/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (_, k, v) => { if (k === "globalAlpha") now = v; return true; } });
  const times = grid.map((_, j) => j * 60), data = { times, strikes, grid, minutes: 1, flips: [], walls: [], gwaps: [], levels: { call_walls: [], put_walls: [] } };
  drawIndicator(g, data, { left: 0, right: 900, top: 0, bottom: 1e6, barWidth: 7, xOf: (x) => x / 6, yOf: (k) => (900 - k) * gap }, { style: { ...HEAT, type: "dots", n: "all", ...more } });
  return [n, Math.round(alpha * 1000) / 1000, Math.round(big * 100) / 100];
};
out.paint = [paint({}), paint({ dotCut: 0.9 }), paint({ dotStrength: 0.5 }), paint({ intensity: 0.97, strength: 0.1 }), paint({}, 455)];
const plain = { flips: [[1, 666]], walls: [[1, [680], [669]]], levels: { call_walls: [680], put_walls: [669], flip: 666, net_gex: 5 }, est: { flips: [[1, 667.25]], walls: [[1, [670], [660]]] } };
const names = (d) => levelsOf(d).map((l) => `${l.name} ${l.price}`);
out.flips = ["gex", "dex", "vex", "chex"].map((greek) => names({ ...plain, greek })[2]);
const { change, homeColour } = await import(process.argv[1].replace("indicator.js", "settings.js"));
// Đổi Positive: Colours sang Custom, Call walls đi theo; Call walls đã chỉnh riêng thì đứng yên. Hoàn tác trả về màu nào.
const one = change("heat", { ...HEAT }, "pos", "#112233"), two = change("heat", change("heat", { ...HEAT }, "cCall", "#ffffff"), "pos", "#112233");
out.follow = [one.colours, one.cCall, one.cPut, two.colours, two.cCall, change("heat", { ...HEAT }, "cCall", "#ffffff").colours];
out.home = [["pos", "neg", "cCall", "cPut", "cFlip", "cGwap"].map((k) => homeColour("heat", one, k)), ["pos", "neg", "cFlip"].map((k) => homeColour("heat", change("heat", { ...HEAT }, "colours", "gv"), k)), homeColour("eod", {}, "cWall")];
out.themes = ["cyan", "gr", "gv", "candle", "theme"].map((k) => { const n = change("heat", { ...HEAT }, "colours", k); return [n.pos, n.neg, n.cCall, n.cPut, n.cFlip, n.cGwap === HEAT.cGwap]; });
for (const k in said) delete said[k];
globalThis.Path2D ??= class { moveTo() {} lineTo() {} };
const say = new Proxy({}, { get: (_, k) => (k === "fillText" ? (t) => (said[t] = 1) : k === "measureText" ? () => ({ width: 10 }) : /^create/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: () => true });
const box = { left: 0, right: 900, top: 0, bottom: 500, barWidth: 7, xOf: (x) => x / 6, yOf: (k) => (690 - k) * 10 };
drawLevels(say, drawIndicator(say, { times: [0], strikes: [670, 680], grid: [[5e8, 1e9]], minutes: 1, flips: [], walls: [], gwaps: [], levels: { call_walls: [], put_walls: [] } }, box, { style: { ...HEAT, type: "dots", show: "peak" } }), box); out.share = Object.keys(said);
const far = { minutes: 1, strikes: [600, 629, 631, 670, 709, 711, 730, 735], candles: [[0, 0, 0, 0, 670]], grid: [[1, 2, 3, 4, 5, 6, 7, 8]] };
out.traded = [tradedGrid(far), tradedGrid(far) === tradedGrid(far), tradedGrid({ ...far, minutes: 5 }) === far.grid, tradedGrid({ ...far, candles: undefined }) === far.grid, far.grid[0][0]];
const moved = withEst({ ...plain, grid: [[1]], est: { ...plain.est, grid: [[2]] } }, true);
out.estGrid = [moved.grid[0][0], withEst({ ...plain, grid: [[1]] }, true).grid[0][0]];
out.est = [HEAT.estVol, names(withEst(plain, false)), names(withEst(plain, true)), withEst(plain, true) === withEst(plain, true), withEst({ ...plain, est: null }, true).estOn ?? null, plain.levels.flip];
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node") and GRID.exists(), "cần node và lưới 1m của mẫu")
class TestIndicator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        q = json.loads(GRID.read_text(encoding="utf-8"))
        cells = q["grid_theo_strike"]
        cls.grid = [[r[j] for r in cells] for j in range(len(q["times"]))]
        body = json.dumps(dict(grid=cls.grid, strikes=q["strikes"]))
        js = JS.replace('require("fs")', '(await import("fs"))')
        r = subprocess.run(["node", "--input-type=module", "-e", js, (ROOT / "panel" / "indicator.js").as_uri()], input=body, capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_rank_only_likely_traded_strikes(self):
        """Khung 1m: bỏ strike lẻ cách giá quá 40/670 và strike chia hết 5 cách quá 60/670 khỏi hạng độ sáng; khung khác giữ nguyên, lưới gốc không đổi."""
        self.assertEqual(self.out["traded"], [[[0, 0, 3, 4, 5, 0, 7, 0]], True, True, True, 1])

    def test_colour_set_moves_walls_and_flip(self):
        """Đổi bộ màu thì ô, wall và flip cùng đổi, GWAP giữ nguyên; mã màu đọc trên mẫu 24/12/2026."""
        sets = [("#00d4ff", "#ffb347", "#a78bfa"), ("#00ff9c", "#ff4d6d", "#6ec8ff"), ("#3ecf3e", "#5f2fd8", "#ffb84d"), ("#26a69a", "#ef5350", "#a78bfa"), ("#00d4ff", "#ffb347", "#a78bfa")]
        self.assertEqual(self.out["themes"], [[p, n, p, n, f, True] for p, n, f in sets])

    def test_flip_label_follows_greek(self):
        """Tên nhãn flip đọc trên mẫu 26/12/2026."""
        self.assertEqual(self.out["flips"], ["GAMMA FLIP 666", "DELTA FLIP 666", "VANNA FLIP 666", "CHARM FLIP 666"])

    def test_walls_follow_positive_and_negative(self):
        """Mẫu 26/12/2026: Call walls theo Positive trừ khi đã chỉnh riêng; đổi Positive thì Colours sang Custom, đổi Call walls thì không."""
        self.assertEqual(self.out["follow"], ["custom", "#112233", "#ffb347", "custom", "#ffffff", "theme"])

    def test_undo_colour(self):
        """Hoàn tác ở Custom trả về #26a69a và #ef5350 như mẫu, walls theo hai màu đang có, GWAP luôn #e8ecf4; ở bộ có sẵn thì trả về màu của bộ."""
        custom, gv, eod = self.out["home"]
        self.assertEqual(custom, ["#26a69a", "#ef5350", "#112233", "#ffb347", "#a78bfa", "#e8ecf4"])
        self.assertEqual((gv, eod), (["#3ecf3e", "#5f2fd8", "#ffb84d"], "#ff6b6b"))

    def test_label_strength_and_background(self):
        """Đọc trên mẫu 26/12/2026: CR, PS 0,95, wall 0,8, flip 1; ngoài khung 0,81 và 0,42. Nền cao 11, rộng hơn chữ 3 mỗi bên, chỉ có ở nhãn trong khung."""
        self.assertEqual(list(self.out["tone"].values()), [0.95, 0.8, 1, 0.81, 0.42])
        self.assertEqual(len(self.out["back"]), 3)
        x, y, w, h = self.out["back"][0]
        self.assertEqual((x + w, y, w, h), (567 - 6 + 3, 15 - 9, 6 * len("CALL RESISTANCE 680") + 6, 11))

    def test_peak_label_stays_on_screen(self):
        """Dots: ô lớn nhất cột ngoài khung thì ghim ở mép kèm ▲ ▼, hàng khác ngoài khung thì bỏ (mẫu, Replay 23/12)."""
        self.assertEqual(self.out["pinned"], {"▲ Peak 680 +$1.83B": 12, "▼ Peak 640 −$2B": 385})

    def test_peak_label_keeps_its_value(self):
        """Labels show = % of peak: hàng khác ghi phần trăm, Peak vẫn ghi giá trị."""
        self.assertEqual(sorted(self.out["share"]), ["670 50%", "Peak 680 +$1.00B"])

    def test_estimate_moves_the_grid(self):
        """Bật ước lượng thì lưới đổi theo khi server có gửi; server chưa gửi thì giữ lưới thường."""
        self.assertEqual(self.out["estGrid"], [2, 1])

    def test_line_joins_by_minutes(self):
        """Khung 1m: đoạn ẩn 7 cột (715, 09:54 đến 10:00) được nối, đoạn 9 cột (695 ở Intensity 0,9) thì không."""
        a = self.out["r715"]
        self.assertTrue(all(0.3 < v < 0.36 for v in a[23:32]), a[23:32])
        self.assertEqual(self.out["r715at5"][24:31], [0] * 7)
        b = self.out["r695"]
        self.assertTrue(b[1] > 0.2 and b[11] > 0.3 and b[21] > 0.3)
        self.assertEqual(b[2:11] + b[12:21], [0] * 18)

    def test_dot_tiers(self):
        """Tám nấc bằng nhau từ 25% đến 100%, ba nấc đầu vẽ như nhau."""
        self.assertEqual(self.out["tiers"], [0, 1, 1, 2, 2, 3, 3, 4, 5, 5, 6, 6])

    def test_dots_hold(self):
        """Năm chấm mỗi phút, đọc trên ảnh mẫu N = 5; Hold giữ 700 ở 09:35, và 700 rời đi ở 09:38."""
        d = [set(c) for c in self.out["dots"]]
        self.assertEqual(d[0], {680, 700, 685, 640, 630})
        self.assertEqual(d[2], {680, 700, 685, 660, 640})
        self.assertEqual(d[3], {680, 700, 685, 660, 669})
        self.assertNotIn(700, d[8])

    def test_dots_intensity(self):
        """Intensity của Dots: mặc định không đổi chấm nào; kéo lên thì chỉ bớt chấm, không thêm và không đổi chỗ."""
        self.assertEqual(self.out["dotBase"], [0, 1, True])
        a, b, c = [[set(x) for x in cut] for cut in self.out["cuts"]]
        self.assertTrue(all(z <= y <= x for x, y, z in zip(a, b, c)))
        n = [sum(map(len, v)) for v in (a, b, c)]
        self.assertTrue(n[0] > n[1] > n[2] > 0, n)

    def test_dots_intensity_share(self):
        """Intensity của Dots là ngưỡng so với ô lớn nhất cùng phút: dưới 25% như mẫu; 50,4% (ảnh người dùng, N = 5) bớt ít nhất 20% số chấm;
        chấm còn lại giữ nguyên strike, bậc và tỉ số. Cách cũ cắt theo hạng không bớt chấm nào ở 0,504 (research.md mục 4)."""
        base, low, half, high = self.out["cut5"]
        self.assertEqual(low, base)
        keep = lambda cut: [[p for p in c if p[2] >= cut] for c in base]
        self.assertEqual(half, keep(0.504))
        self.assertEqual(high, keep(0.9))
        n = [sum(map(len, v)) for v in (base, half, high)]
        self.assertLessEqual(n[1], 0.8 * n[0], n)
        self.assertTrue(n[1] > n[2] >= len(base), n)

    def test_dot_size_follows_strike_gap(self):
        """Cỡ chấm đo trên mẫu 25/12: strike sát nhau thì như cũ (bậc 6 là 7 px, bậc 1 là 3,05 px); cách xa thì bậc 6 là 0,16 khoảng cách
        (mẫu 110 → 16-17, 214 → 33-34, 455 → 72-73), bậc 1 một phần tư số đó (mẫu 214 → 8, 455 → 18); các bậc tăng dần.
        Số mẫu dưới đây đã cộng phần điểm ảnh nửa sáng ở hai mép lõi (110: 16 + 0,6 + 0,4; 214: 33 + 0,8 + 0,4; 455: 72 + khoảng 1)."""
        near, g110, g214, g455 = self.out["sizes"]
        self.assertEqual(near, [3.05, 3.54, 4.1, 4.69, 5.88, 7])
        for got, want in ((g110[5], 17.0), (g214[5], 34.2), (g455[5], 73)):
            self.assertLessEqual(abs(got - want) / want, 0.06, (got, want))
        self.assertLessEqual(abs(g214[0] - 8), 2)
        self.assertLessEqual(abs(g455[0] - 18), 2)
        for row in (near, g110, g214, g455):
            self.assertEqual(row, sorted(row))

    def test_dots_sliders_paint(self):
        """Vẽ thật: Intensity bớt chấm, Strength làm mờ; hai thanh của kiểu Line không ảnh hưởng tới Dots; strike cách xa thì chấm to ra, số chấm không đổi."""
        base, cut, faint, line, wide = self.out["paint"]
        self.assertEqual(base[1:], [0.94, 3.5])
        self.assertTrue(0 < cut[0] < base[0], self.out["paint"])
        self.assertEqual(faint, [base[0], 0.47, 3.5])
        self.assertEqual(line, base)
        self.assertEqual(wide[:2], base[:2])
        self.assertAlmostEqual(wide[2], 0.16 * 455 / 2, places=1)

    def test_level_labels(self):
        """Nhãn trong khung nằm trên đường 4 px dù nhóm ngoài khung ở ngay đó; hai nhãn trong khung thì cách nhau ít nhất 11 px."""
        self.assertEqual(self.out["said"], {"▲ CALL WALL 3 685": 10, "▲ CALL WALL 2 700": 21, "CALL RESISTANCE 680": 15, "PUT WALL 2 665": 243, "PUT SUPPORT 664": 254, "663 -$334.2M": 271, "662 -$1M": 294})


    def test_estimated_volume_toggle(self):
        on, plain, est, same, missing, kept = self.out["est"]
        self.assertTrue(on)  # bật sẵn
        self.assertEqual(plain, ["CALL RESISTANCE 680", "PUT SUPPORT 669", "GAMMA FLIP 666"])
        self.assertEqual(est, ["CALL RESISTANCE est. 670", "PUT SUPPORT est. 660", "GAMMA FLIP est. 667.25"])
        self.assertTrue(same)
        self.assertIsNone(missing)  # mã không có ước lượng: giữ số thường
        self.assertEqual(kept, 666)


EXPO_JS = """
const { expoLevels, drawExposure, drawOi, EXPO } = await import(process.argv[1]), { rowAt } = await import(process.argv[1].replace("indicator.js", "indicators/exposure.js"));
const d = { greek: "gex", exp: "all", spot: 671, rows: [[660, 1, -5], [670, 4, -1], [680, 9, -1]], expiries: [{ exp: "2026-12-23", dte: 0 }],
  levels: { call_resistance: 680, put_support: 660, gamma_flip: 667.46, gamma_wall: 680 }, greek_levels: { call_resistance: 680, put_support: 660, flip: 667.46, wall: 680 } };
const names = (x, s = { levels: true }) => expoLevels(x, s).map((l) => `${l.name} ${l.price}`), full = [], said = [];
let dash = [], from = 0, dockLines = [], bars = [];
const g = new Proxy({}, { get: (_, k) => (k === "createLinearGradient" ? () => ({ addColorStop() {} }) : k === "setLineDash" ? (v) => (dash = v) : k === "moveTo" ? (x) => (from = x) : k === "fillRect" ? (x, y, w, t) => bars.push([x, x + w, y + t / 2]) : k === "lineTo" ? (x, y) => { if (dash[0] === 7) full.push(y); if (dash[0] === 5 && x > from) dockLines.push([from, x, Math.round(y)]); } : k === "fillText" ? (t, x, y) => said.push([t, x, Math.round(y)]) : () => {}), set: () => true });
const view = { left: 0, right: 900, top: 0, bottom: 150, barWidth: 7, xOf: (x) => x, yOf: (p) => (680 - p) * 10 + 5 };
const on = drawExposure(g, d, view, { style: { levels: true } }), lines = [...full], left = said.splice(0); full.length = 0;
drawExposure(g, d, view, { style: { levels: true }, avoid: { right: 200, bottom: 60 } });
const moved = said.splice(0); full.length = 0;
dockLines = []; bars = [];
const off = drawExposure(g, d, { ...view, right: 1514 }), marks = dockLines, cols = bars.filter(([a, b]) => b - a < 100).map((q) => q.slice(0, 2));
// Vẽ hai lần: thanh nằm dưới nến, nhãn nằm trên; vạch SPOT đi theo giá được đưa vào.
const apart = {}, offLines = [...full], offSaid = [...said]; dockLines = [];
for (const part of ["bars", "labels"]) { full.length = said.length = 0; bars = []; drawExposure(g, d, view, { style: { levels: true }, part, spot: 675 }); apart[part] = [full.length, said.length, bars.length > 0, bars.length ? bars[0][2] : null]; }
const rows = [205, 10, 105, -400].map((at) => rowAt(d, view.yOf, at)?.strike ?? null);
// OI: mép trái và mép phải xa nhất của các thanh
const dock = (gap, right = 900) => {
  const xs = [], c = new Proxy({}, { get: (_, k) => (k === "fillRect" ? (x, y, w) => xs.push(x, x + w) : () => {}), set: () => true });
  drawOi(c, { rows: [[660, 10, 5, 0.2], [670, 4, 8, 0.3]] }, { ...view, right }, { gap });
  return [Math.min(...xs), Math.max(...xs)].map(Math.round);
};
console.log(JSON.stringify({ dock: [dock(0), dock(150), dock(600, 300)], base: EXPO.levels, all: names(d), zero: names({ ...d, greek: "dex", exp: "2026-12-23", greek_levels: { call_resistance: 675, put_support: null, flip: null, wall: 670 } }),
  hidden: names(d, { levels: false }), seen: on.map((l) => [l.name, l.y, l.visible]), lines, left, moved, off, marks, cols, offLines, offSaid, apart, rows }));
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestExposureLevels(unittest.TestCase):
    """Mức của lớp Exposure trên chart: phần thêm riêng của tool."""

    @classmethod
    def setUpClass(cls):
        r = subprocess.run(["node", "--input-type=module", "-e", EXPO_JS, (ROOT / "panel" / "indicator.js").as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_names(self):
        """Mức trùng giá gộp một nhãn; tên kèm greek và kỳ hạn; mức trống thì không có nhãn."""
        self.assertFalse(self.out["base"])  # mẫu không kẻ ngang chart, nên mặc định tắt
        self.assertEqual(self.out["all"], ["CR + WALL · GEX 680", "PS · GEX 660", "FLIP · GEX 667.46"])
        self.assertEqual(self.out["zero"], ["CR · DEX 0DTE 675", "WALL · DEX 0DTE 670"])

    def test_lines(self):
        """Mức trong khung được kẻ ngang chart, mức ngoài khung (660) chỉ còn nhãn ở mép."""
        self.assertEqual([v for _, _, v in self.out["seen"]], [True, False, True])
        self.assertEqual([round(y, 1) for y in self.out["lines"]], [5, 130.4])

    def test_labels_left(self):
        """Nhãn nằm mép trái, trên đường 4 px; ngang khung chú giải thì lùi qua bên phải khung đó."""
        self.assertEqual(self.out["left"], [["CR + WALL · GEX 680", 6, 1], ["FLIP · GEX 667.46", 6, 126]])
        self.assertEqual(self.out["moved"], [["CR + WALL · GEX 680", 208, 1], ["FLIP · GEX 667.46", 6, 126]])

    def test_oi_beside(self):
        """Bật cả Exposure và OI: thanh OI lùi trái đúng bằng phần chừa, chart hẹp thì không tràn ra ngoài mép trái."""
        (a0, a1), (b0, b1), (c0, _) = self.out["dock"]
        self.assertEqual((a0 - b0, a1 - b1), (150, 150))
        self.assertLessEqual(b1, 900 - 150)
        self.assertEqual(c0, 0)

    def test_off(self):
        """Mặc định (Levels tắt): không nhãn, không vạch ngang cả chart, trục giá có CR, PS, flip."""
        self.assertEqual((self.out["hidden"], self.out["offLines"], self.out["offSaid"]), ([], [], []))
        self.assertEqual([(x["price"], x["tag"], "name" in x) for x in self.out["off"]], [(680, True, False), (667.46, True, False), (660, True, False)])  # thứ tự nhường ô trên trục của mẫu: CR, flip, PS

    def test_bars_and_labels_apart(self):
        """Mẫu vẽ thanh dưới nến; vạch SPOT đặt ở giá được đưa vào (Replay). Nhãn của tool vẽ riêng ở lượt sau."""
        self.assertEqual(self.out["apart"], {"bars": [0, 0, True, 55], "labels": [2, 2, False, None]})

    def test_row_under_pointer(self):
        """Con trỏ ngang strike nào thì đọc strike đó; xa mọi thanh thì không."""
        self.assertEqual(self.out["rows"], [660, 680, 670, None])

    def test_dock(self):
        """Số đo trên mẫu, mép phải 1514, Width 140: dải 1376–1504, trục 1442; CR nửa dương, PS nửa âm, flip và wall cả dải; cột dài 2–60 px."""
        self.assertEqual(sorted(self.out["marks"]), sorted([[1376, 1504, 5], [1442, 1504, 5], [1376, 1442, 205], [1376, 1504, 130]]))
        self.assertEqual((min(a for a, _ in self.out["cols"]), max(b for _, b in self.out["cols"])), (1442 - 30, 1442 + 60))



SOURCES_JS = """
const { timeOf, stamp } = await import(process.argv[1]), bar = Date.UTC(2026, 11, 24, 17, 55) / 1000;
const list = [
  { source: "trtrade1", gex_time: "2026-12-24T12:53:00-05:00", option_time: "2026-12-24T12:59:00-05:00" }, { option_time: "2026-12-24T12:59:00-05:00" }, { last_tick: "2026-12-24T13:05:00-05:00" },
  { source: "trtrade1", date: "2026-12-24" }, { rows: [["2026-12-23", 1], ["2026-12-24", 2]] }, { source: "trtrade1", step: 300, rows: [[bar, 1, 1, 1, 1]] }, { step: 86400, rows: [[bar, 1, 1, 1, 1]] },
  { source: "TradingView", at: "live, set by the embedded chart" }, { rows: [] }];
console.log(JSON.stringify([list.map(timeOf), list.map(stamp)]));
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class TestSources(unittest.TestCase):
    def test_every_number_names_source_and_time(self):
        """Mỗi loại câu trả lời của máy chủ đều ra được nguồn và giờ New York của chính bộ số đó; không có giờ thì nói không có, không để trống."""
        r = subprocess.run(["node", "--input-type=module", "-e", SOURCES_JS, (ROOT / "panel" / "sources.js").as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        time, stamp = json.loads(r.stdout)
        self.assertEqual(time, ["Dec 24 12:53 ET", "Dec 24 12:59 ET", "Dec 24 13:05 ET", "close of Dec 24", "session Dec 24", "last bar Dec 24 12:55 ET", "session Dec 24", "live, set by the embedded chart", None])
        self.assertEqual((stamp[0], stamp[1], stamp[7], stamp[8]), ("trtrade1 · Dec 24 12:53 ET", "trtrade1 · Dec 24 12:59 ET", "TradingView · live, set by the embedded chart", "trtrade1 · no time given"))


class TestModules(unittest.TestCase):
    def test_indicators_do_not_import_each_other(self):
        """Heat Tracker, Exposure, EOD levels là ba file riêng: chỉ được dùng chung shared.js, và shared.js không gọi lại file nào."""
        got = {f.name: re.findall(r'from "([^"]+)"', f.read_text(encoding="utf-8")) for f in (ROOT / "panel" / "indicators").glob("*.js")}
        self.assertEqual(got, {"shared.js": [], **{f"{n}.js": ["./shared.js"] for n in ("heat-tracker", "exposure", "eod-levels")}})


if __name__ == "__main__":
    unittest.main()
