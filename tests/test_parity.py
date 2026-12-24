"""Kiểm phép tính của bộ đối chiếu (tools/parity). Không gọi mạng."""
import json
import math
import unittest

import numpy as np

from server import gex
from tools.parity import cumulative as C
from tools.parity import model as M


class Inversion(unittest.TestCase):
    def test_recovers_contracts_and_iv_from_gex_dex(self):
        s, sd, k = 675.0, 0.02, np.arange(640.0, 711.0, 5)
        d1 = np.log(s / k) / sd + sd / 2
        g, nc, np_ = M.gamma(s, k, sd), np.arange(100.0, 100 + len(k)), np.arange(300.0, 300 + len(k))
        u = 100 * g * s * s * 0.01
        rows = np.c_[k, nc * u, -np_ * u, nc * 100 * s * M.ncdf(d1), -np_ * 100 * s * M.ncdf(-d1)]
        got = M.invert(rows, s)
        near = np.abs(k - s) <= 25
        np.testing.assert_allclose(got[3][near], sd, rtol=0.01)
        np.testing.assert_allclose(got[1][near], nc[near], rtol=0.03)
        np.testing.assert_allclose(got[2][near], np_[near], rtol=0.03)


class Scoring(unittest.TestCase):
    def test_walls_need_the_exact_strike(self):
        self.assertTrue(M.same("cr", 680.0, 680.0))
        self.assertFalse(M.same("cr", 681.0, 680.0))
        self.assertIsNone(M.same("cr", 680.0, None))

    def test_flip_tolerance_and_blanks(self):
        self.assertTrue(M.same("flip", 675.0, 675.25))
        self.assertFalse(M.same("flip", 675.0, 675.26))
        self.assertTrue(M.same("flip", None, None))
        self.assertFalse(M.same("flip", 675.0, None))
        self.assertFalse(M.same("flip", None, 675.0))

    def test_crossing_interpolates_and_respects_window(self):
        k, n = np.array([674.0, 675.0, 676.0]), np.array([-5.0, -1.0, 3.0])
        self.assertEqual(M.crossing(k, n, 675.0, None), 675.25)
        self.assertIsNone(M.crossing(k, n, 700.0, 0.015))


class Cumulative(unittest.TestCase):
    def test_flip_per_row_and_window(self):
        k, a = np.array([674.0, 675.0, 676.0]), np.array([[-5.0, -1.0, 3.0], [1.0, 2.0, 3.0]])
        best, every = C.flips(k, a, np.array([675.0, 675.0]), 0.0075)
        self.assertEqual(best[0], 675.25)
        self.assertTrue(np.isnan(best[1]) and np.isnan(every[1]).all())
        self.assertTrue(np.isnan(C.flips(k, a[:1], np.array([700.0]), 0.0075)[0][0]))

    def test_flip_both_ways_and_smoothing(self):
        k = np.array([600.0, 601.0, 602.0])
        a = np.array([[1.0, 0.0, -1.0], [-1.0, 1.0, 1.0], [1.0, 1.0, -1.0]])  # đổi dấu ở 601, 600,5, 601,5
        got, _ = C.flips(k, a, np.full(3, 601.0), 0.00684)
        self.assertAlmostEqual(got[0], 601.0)
        self.assertAlmostEqual(got[1], (600.5 * 3 + 601 * 2) / 5)
        self.assertAlmostEqual(got[2], (601.5 * 3 + 600.5 * 2 + 601) / 6)

    def test_ranked_skips_neighbours(self):
        k = np.array([672.0, 673.0, 674.0, 675.0])
        self.assertEqual(C.ranked(k, np.array([3.0, 8.0, 9.0, 7.0])), [674.0, 672.0, None])


GRIDS = sorted((M.ROOT / "data/quantdecay/grid").glob("QQQ-*-1m-gex.json"))


@unittest.skipUnless(GRIDS, "cần lưới 1m đọc từ mẫu (data/ không lên git)")
class FormulaOnSampleCells(unittest.TestCase):
    def test_levels_from_sample_cells_match_the_sample(self):
        """Ô của chính mẫu đi qua đúng các hàm Heat Tracker đang chạy thì mỗi mức phải trùng mẫu trên 95% số phút."""
        ok, n = np.zeros(3), 0
        for p in GRIDS:
            o, day = json.loads(p.read_text(encoding="utf-8")), p.name[4:14]
            if day not in M.days():
                continue
            ks, q, hold, raw = np.array(o["strikes"], float), M.theirs(day), [], []
            total = np.cumsum(np.array([[v or 0 for v in r] for r in o["gex"]], float), axis=0)
            for t, row in zip(o["times"], total):
                want = q.get(t) or {}
                if not row.any() or want.get("cr") is None or not want.get("price"):
                    continue
                s = want["price"]  # giá đầu phút, như giá tool dùng; giá đóng của nến lệch tới 1,9 USD
                up, dn, _ = gex.heat_levels(ks, row, s)
                raw.append(gex.follow_turn(gex.turns(ks, row), s, hold, gex.HEAT_FLIP_HOLD))
                f, g = gex.heat_flip(raw, s), want["flip"]
                ok += [up[0] == want["cr"], dn[0] == want["ps"], math.isnan(f) if g is None else abs(f - g) <= M.FLIP_TOL]
                n += 1
        self.assertGreater(n, 380)
        for name, share in zip(("CR", "PS", "flip"), ok / n):
            self.assertGreater(share, 0.95, name)


if __name__ == "__main__":
    unittest.main()
