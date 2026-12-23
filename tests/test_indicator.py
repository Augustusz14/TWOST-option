"""Quy tắc vẽ của panel/indicator.js, chạy bằng node. Lưới và kết quả lấy từ ô và ảnh khung 1m của mẫu ngày 22/12/2026."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRID = ROOT / "data" / "ours" / "live" / "QD-QQQ-2026-12-22-1m-grid120.json"

JS = """
const { litOf, dotsOf, dotTier, drawLevels, withEst, levelsOf, HEAT } = await import(process.argv[1]);
const { grid, strikes } = JSON.parse(require("fs").readFileSync(0, "utf8")), out = {};
const row = (cut, minutes, k) => litOf(grid, cut, minutes).map((c) => c[strikes.indexOf(k)]);
out.r715 = row(0.684, 1, 715); out.r715at5 = row(0.684, 5, 715); out.r695 = row(0.9, 1, 695);
out.tiers = [0.2, 0.25, 0.52, 0.54, 0.62, 0.63, 0.71, 0.73, 0.82, 0.9, 0.91, 1].map((s) => (s < 0.25 ? 0 : dotTier(s)));
out.dots = dotsOf(grid, 5, true).map((c) => c.map((p) => strikes[p.i]));
// nhãn: chỉ ghi lại chữ và vị trí
const said = {}, ctx = new Proxy({}, { get: (_, k) => (k === "fillText" ? (t, x, y) => (said[t] = y) : () => {}), set: () => true });
const lv = (name, value, y, visible) => ({ name, value, y, visible, digits: 2, color: "#fff", main: false });
const levels = [lv("CALL WALL 3", 685, -57, false), lv("CALL WALL 2", 700, -285, false), lv("CALL RESISTANCE", 680, 19, true), lv("PUT WALL 2", 665, 247, true), lv("PUT SUPPORT", 664, 250, true)];
levels.dots = [{ price: 663, text: "-$334.2M", y: 277, at: "right", color: "#fff" }, { price: 662, text: "-$1M", y: 300, at: "left", color: "#fff" }];
drawLevels(ctx, levels, { left: 0, right: 567, top: 0, bottom: 390, barWidth: 7 });
out.said = said;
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


if __name__ == "__main__":
    unittest.main()
