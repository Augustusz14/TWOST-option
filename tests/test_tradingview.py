"""Chuỗi xuất cho TradingView: mã hoá đọc ngược lại đúng, và hằng số trong file Pine khớp với xuat.py. Không gọi mạng."""
import math
import re
import unittest
from pathlib import Path

import numpy as np

from server import gex, volatility as vol
from tradingview import xuat as X

PINE = (Path(X.__file__).parent / "heat_tracker.pine").read_text(encoding="utf-8")


def read(s, width):
    return np.array([sum(X.ABC.index(c) << 6 * (width - 1 - i) for i, c in enumerate(s[j:j + width])) for j in range(0, len(s), width)], float)


class Codec(unittest.TestCase):
    def test_signed_and_log_round_trip(self):
        v = np.array([-250000.0, -1234.0, -3.0, 0.0, 7.0, 98765.0])
        q = (read(X._signed(v, 250000), 3) - 131072) / 131071
        np.testing.assert_allclose(np.sign(q) * q * q * 250000, v, rtol=0.005, atol=0.05)
        w = np.array([1e-4, 0.004, 0.2, 1.5])
        got = X.SD_LO * np.exp(read(X._logs(w, X.SD_LO, X.SD_HI), 2) / 4095 * math.log(X.SD_HI / X.SD_LO))
        np.testing.assert_allclose(got, w, rtol=0.002)

    def test_gamma_matches_server(self):
        k, sd = np.array([660.0, 670.0, 690.0]), 0.02
        np.testing.assert_allclose(X._gamma_usd(670.0, k, sd), 100 * gex.gamma(670.0, k, 1.0, sd) * 670.0**2 * 0.01, rtol=1e-12)


class PineConstants(unittest.TestCase):
    def test_same_as_exporter_and_server(self):
        nums = lambda name: tuple(float(x) for x in re.search(name + r" = array\.from\(([^)]*)\)", PINE)[1].split(","))
        self.assertEqual(nums("FAR_X"), tuple(map(float, X.FAR_X)))
        self.assertEqual(nums("ZERO_X"), tuple(map(float, X.ZERO_X)))
        self.assertIn(f'ABC = "{X.ABC}"', PINE)
        self.assertIn(f"RATE = {vol.RATE}\n", PINE)
        self.assertIn(f"FLIP_WINDOW = {gex.HEAT_FLIP_WINDOW} ", PINE)
        self.assertIn(f"ROWS = {gex.HEAT_ROWS} ", PINE)
        self.assertIn(f"{X.SD_LO:.4f}, {X.SD_HI})", PINE)
        self.assertEqual((vol.EXPIRY_HOUR - 9.5) * 60, 450)  # số 450 trong công thức thời gian của Pine


if __name__ == "__main__":
    unittest.main()
