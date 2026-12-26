"""Công cụ vẽ trên chart (panel/drawings.js): danh sách, mức Fib, lệnh mẫu, tìm hình dưới con trỏ."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

JS = """
const { GROUPS, TOOLS, fibOf, planOf, hitShape, drawShape } = await import(process.argv[1]), out = {};
const q = { x: (t) => t, y: (p) => 700 - p, bars: (a, b) => Math.round((b - a) / 10), right: 500, bottom: 400 };
out.order = GROUPS.map((g) => g[1][0][1]);
out.fib = fibOf({ p: [[0, 600], [100, 700]] }).map(([, p]) => Math.round(p * 10) / 10);
out.long = planOf({ k: "long", p: [[0, 600], [50, 610]] }); out.under = planOf({ k: "long", p: [[0, 600], [50, 590]] }); out.short = planOf({ k: "short", p: [[0, 600], [50, 590]] });
const marks = [{ k: "line", p: [[100, 600], [200, 500]] }, { k: "rect", p: [[300, 600], [400, 500]] }, { k: "hline", p: [[0, 650]] }, { k: "vline", p: [[250, 0]] }, { k: "ray", p: [[10, 390], [20, 390]] }];
out.hit = [[150, 150], [150, 180], [350, 150], [450, 50], [250, 300], [480, 310], [5, 200]].map((c) => hitShape(marks, c, q));
const said = [], g = new Proxy({}, { get: (_, k) => (k === "fillText" ? (t) => said.push(t) : k === "measureText" ? () => ({ width: 30 }) : () => {}), set: () => true });
for (const k in TOOLS) drawShape(g, { k, text: "abc", p: [[100, 600], [200, 610]].slice(0, TOOLS[k].points) }, q, true);
out.said = said;
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class Drawings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f = Path(__file__).resolve().parent.parent / "panel" / "drawings.js"
        r = subprocess.run(["node", "--input-type=module", "-e", JS, f.as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_order_follows_the_sample_rail(self):
        self.assertEqual(self.out["order"], ["Trend line", "Fib retracement", "Long position", "Rectangle", "Text", "Measure"])

    def test_fib_runs_from_the_second_point(self):
        self.assertEqual(self.out["fib"], [700, 676.4, 661.8, 650, 638.2, 621.4, 600])

    def test_position_keeps_its_side(self):
        """Long luôn có chốt lời phía trên giá vào, short luôn phía dưới, dù kéo lên hay xuống; cắt lỗ bằng nửa quãng chốt lời."""
        up = {"entry": 600, "target": 610, "stop": 595}
        self.assertEqual((self.out["long"], self.out["under"], self.out["short"]), (up, up, {"entry": 600, "target": 590, "stop": 605}))

    def test_hit(self):
        """Trúng đường chéo, trượt đường chéo, trong hình chữ nhật, đường ngang, đường dọc, phần kéo dài của tia, chỗ trống."""
        self.assertEqual(self.out["hit"], [0, -1, 1, 2, 3, 4, -1])

    def test_every_tool_paints(self):
        for word in ("0.618 (603.82)", "Target 610.00 (+1.67%)", "Stop 595.00 (−0.83%)", "abc", "+10.00 (+1.67%) · 10 bars"):
            self.assertIn(word, self.out["said"])


if __name__ == "__main__":
    unittest.main()
