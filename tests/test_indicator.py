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
const { litOf, dotsOf, dotTier, drawLevels, drawIndicator, withEst, levelsOf, HEAT } = await import(process.argv[1]);
const { grid, strikes } = JSON.parse(require("fs").readFileSync(0, "utf8")), out = {};
const row = (cut, minutes, k) => litOf(grid, cut, minutes).map((c) => c[strikes.indexOf(k)]);
out.r715 = row(0.684, 1, 715); out.r715at5 = row(0.684, 5, 715); out.r695 = row(0.9, 1, 695);
out.tiers = [0.2, 0.25, 0.52, 0.54, 0.62, 0.63, 0.71, 0.73, 0.82, 0.9, 0.91, 1].map((s) => (s < 0.25 ? 0 : dotTier(s)));
out.dots = dotsOf(grid, 5, true).map((c) => c.map((p) => strikes[p.i]));
out.cuts = [0, 0.9, 0.97].map((q) => dotsOf(grid, "all", true, q).map((c) => c.map((p) => strikes[p.i])));
out.dotBase = [HEAT.dotCut, HEAT.dotStrength, JSON.stringify(dotsOf(grid, 5, true)) === JSON.stringify(dotsOf(grid, 5, true, 0))];
// nhãn: chỉ ghi lại chữ và vị trí
const said = {}, ctx = new Proxy({}, { get: (_, k) => (k === "fillText" ? (t, x, y) => (said[t] = y) : () => {}), set: () => true });
const lv = (name, value, y, visible) => ({ name, value, y, visible, digits: 2, color: "#fff", main: false });
const levels = [lv("CALL WALL 3", 685, -57, false), lv("CALL WALL 2", 700, -285, false), lv("CALL RESISTANCE", 680, 19, true), lv("PUT WALL 2", 665, 247, true), lv("PUT SUPPORT", 664, 250, true)];
levels.dots = [{ price: 663, text: "-$334.2M", y: 277, at: "right", color: "#fff" }, { price: 662, text: "-$1M", y: 300, at: "left", color: "#fff" }];
drawLevels(ctx, levels, { left: 0, right: 567, top: 0, bottom: 390, barWidth: 7 });
out.said = said;
// vẽ thật kiểu Dots: đếm chấm và độ đậm lớn nhất
const paint = (more) => {
  let n = 0, alpha = 0, now = 1;
  const g = new Proxy({}, { get: (_, k) => (k === "arc" ? () => { n++; alpha = Math.max(alpha, now); } : k === "measureText" ? () => ({ width: 10 }) : /^create/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (_, k, v) => { if (k === "globalAlpha") now = v; return true; } });
  const times = grid.map((_, j) => j * 60), data = { times, strikes, grid, minutes: 1, flips: [], walls: [], gwaps: [], levels: { call_walls: [], put_walls: [] } };
  drawIndicator(g, data, { left: 0, right: 900, top: 0, bottom: 5000, barWidth: 7, xOf: (x) => x / 6, yOf: (k) => (900 - k) * 10 }, { style: { ...HEAT, type: "dots", n: "all", ...more } });
  return [n, Math.round(alpha * 1000) / 1000];
};
out.paint = [paint({}), paint({ dotCut: 0.9 }), paint({ dotStrength: 0.5 }), paint({ intensity: 0.97, strength: 0.1 })];
const plain = { flips: [[1, 666]], walls: [[1, [680], [669]]], levels: { call_walls: [680], put_walls: [669], flip: 666, net_gex: 5 }, est: { flips: [[1, 667.25]], walls: [[1, [670], [660]]] } };
const names = (d) => levelsOf(d).map((l) => `${l.name} ${l.price}`);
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

    def test_dots_sliders_paint(self):
        """Vẽ thật: Intensity bớt chấm, Strength làm mờ; hai thanh của kiểu Line không ảnh hưởng tới Dots."""
        base, cut, faint, line = self.out["paint"]
        self.assertEqual(base[1], 0.94)
        self.assertTrue(0 < cut[0] < base[0], self.out["paint"])
        self.assertEqual(faint, [base[0], 0.47])
        self.assertEqual(line, base)

    def test_level_labels(self):
        """Nhãn trong khung nằm trên đường 4 px dù nhóm ngoài khung ở ngay đó; hai nhãn trong khung thì cách nhau ít nhất 11 px."""
        self.assertEqual(self.out["said"], {"▲ CALL WALL 3 685": 10, "▲ CALL WALL 2 700": 21, "CALL RESISTANCE 680": 15, "PUT WALL 2 665": 243, "PUT SUPPORT 664": 254, "663 -$334.2M": 271, "662 -$1M": 294})


    def test_estimated_volume_toggle(self):
        off, plain, est, same, missing, kept = self.out["est"]
        self.assertFalse(off)  # mặc định tắt
        self.assertEqual(plain, ["CALL RESISTANCE 680", "PUT SUPPORT 669", "GAMMA FLIP 666"])
        self.assertEqual(est, ["CALL RESISTANCE est. 670", "PUT SUPPORT est. 660", "GAMMA FLIP est. 667.25"])
        self.assertTrue(same)
        self.assertIsNone(missing)  # mã không có ước lượng: giữ số thường
        self.assertEqual(kept, 666)


EXPO_JS = """
const { expoLevels, drawExposure, drawOi, EXPO } = await import(process.argv[1]);
const d = { greek: "gex", exp: "all", spot: 671, rows: [[660, 1, -5], [670, 4, -1], [680, 9, -1]], expiries: [{ exp: "2026-12-23", dte: 0 }],
  levels: { call_resistance: 680, put_support: 660, gamma_flip: 667.46, gamma_wall: 680 }, greek_levels: { call_resistance: 680, put_support: 660, flip: 667.46, wall: 680 } };
const names = (x, s = { levels: true }) => expoLevels(x, s).map((l) => `${l.name} ${l.price}`), full = [], said = [];
let dash = [], from = 0, dockLines = [], bars = [];
const g = new Proxy({}, { get: (_, k) => (k === "createLinearGradient" ? () => ({ addColorStop() {} }) : k === "setLineDash" ? (v) => (dash = v) : k === "moveTo" ? (x) => (from = x) : k === "fillRect" ? (x, y, w) => bars.push([x, x + w]) : k === "lineTo" ? (x, y) => { if (dash[0] === 7) full.push(y); if (dash[0] === 5 && x > from) dockLines.push([from, x, Math.round(y)]); } : k === "fillText" ? (t, x, y) => said.push([t, x, Math.round(y)]) : () => {}), set: () => true });
const view = { left: 0, right: 900, top: 0, bottom: 150, barWidth: 7, xOf: (x) => x, yOf: (p) => (680 - p) * 10 + 5 };
const on = drawExposure(g, d, view, { style: { levels: true } }), lines = [...full], left = said.splice(0); full.length = 0;
drawExposure(g, d, view, { style: { levels: true }, avoid: { right: 200, bottom: 60 } });
const moved = said.splice(0); full.length = 0;
dockLines = []; bars = [];
const off = drawExposure(g, d, { ...view, right: 1514 }), marks = dockLines, cols = bars.filter(([a, b]) => b - a < 100);
// OI: mép trái và mép phải xa nhất của các thanh
const dock = (gap, right = 900) => {
  const xs = [], c = new Proxy({}, { get: (_, k) => (k === "fillRect" ? (x, y, w) => xs.push(x, x + w) : () => {}), set: () => true });
  drawOi(c, { rows: [[660, 10, 5, 0.2], [670, 4, 8, 0.3]] }, { ...view, right }, { gap });
  return [Math.min(...xs), Math.max(...xs)].map(Math.round);
};
console.log(JSON.stringify({ dock: [dock(0), dock(150), dock(600, 300)], base: EXPO.levels, all: names(d), zero: names({ ...d, greek: "dex", exp: "2026-12-23", greek_levels: { call_resistance: 675, put_support: null, flip: null, wall: 670 } }),
  hidden: names(d, { levels: false }), seen: on.map((l) => [l.name, l.y, l.visible]), lines, left, moved, off, marks, cols, offLines: full, offSaid: said }));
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
        self.assertEqual([(x["price"], x["tag"], "name" in x) for x in self.out["off"]], [(680, True, False), (660, True, False), (667.46, True, False)])

    def test_dock(self):
        """Số đo trên mẫu, mép phải 1514, Width 140: dải 1376–1504, trục 1442; CR nửa dương, PS nửa âm, flip và wall cả dải; cột dài 2–60 px."""
        self.assertEqual(sorted(self.out["marks"]), sorted([[1376, 1504, 5], [1442, 1504, 5], [1376, 1442, 205], [1376, 1504, 130]]))
        self.assertEqual((min(a for a, _ in self.out["cols"]), max(b for _, b in self.out["cols"])), (1442 - 30, 1442 + 60))



class TestModules(unittest.TestCase):
    def test_indicators_do_not_import_each_other(self):
        """Heat Tracker, Exposure, EOD levels là ba file riêng: chỉ được dùng chung shared.js, và shared.js không gọi lại file nào."""
        got = {f.name: re.findall(r'from "([^"]+)"', f.read_text(encoding="utf-8")) for f in (ROOT / "panel" / "indicators").glob("*.js")}
        self.assertEqual(got, {"shared.js": [], **{f"{n}.js": ["./shared.js"] for n in ("heat-tracker", "exposure", "eod-levels")}})


if __name__ == "__main__":
    unittest.main()
