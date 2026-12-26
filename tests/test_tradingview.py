"""Chuỗi xuất cho TradingView: mã hoá đọc ngược lại đúng, và hằng số trong file Pine khớp với xuat.py. Không gọi mạng."""
import datetime as dt
import math
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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


class FarPart(unittest.TestCase):
    """Phần kỳ xa: nhân sẵn FAR_SHARE, đưa về giá phút cuối, chỉ ở strike nguồn có; mã khác hoặc chưa có số thì toàn 0."""

    def rest(self, ticker, answers):
        day, calls = dt.date(2026, 12, 24), []
        def far_part(t, d, exps, until):
            calls.append(1)
            gex._far_at[t, d] = len(calls)
            return answers[len(calls) - 1]
        with mock.patch.object(gex, "far_part", far_part), mock.patch.object(gex, "_far_at", {}):
            return X._rest(ticker, day, [day], None, np.array([650.0, 651.0, 660.0]), 700.0), len(calls)

    def test_scaled_to_last_price(self):
        got, calls = self.rest("QQQ", [None, (350.0, np.array([650.0, 660.0]), np.array([-8.0, 2.0]))])
        np.testing.assert_allclose(got, gex.FAR_SHARE * 4 * np.array([-8.0, 0.0, 2.0]))
        self.assertEqual(calls, 2)  # chưa thấy thì dò tiếp

    def test_other_ticker_or_missing(self):
        self.assertEqual((self.rest("SPY", [])[0].tolist(), self.rest("SPY", [])[1]), ([0, 0, 0], 0))
        with mock.patch.object(gex, "far_part", lambda *a: None), mock.patch.object(gex, "_far_at", {}):
            self.assertEqual(X._rest("QQQ", dt.date(2026, 12, 24), [], None, np.array([650.0]), 700.0).tolist(), [0])

    def test_kept_on_disk(self):
        day = dt.date(2026, 12, 24)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(X, "OUT", Path(d)):
            with mock.patch.object(gex, "_far", {("QQQ", day): (700.0, np.array([650.0]), np.array([-8.5]))}):
                X._far_file("QQQ", save=True)
            with mock.patch.object(gex, "_far", {}):
                X._far_file("QQQ")
                s, ks, net = gex._far["QQQ", day]
                self.assertEqual((s, ks.tolist(), net.tolist()), (700.0, [650.0], [-8.5]))
            (Path(d) / "ky-xa-QQQ.json").write_text("[1", encoding="ascii")
            with mock.patch.object(gex, "_far", {}):
                X._far_file("QQQ")
                self.assertEqual(gex._far, {})


class PineConstants(unittest.TestCase):
    def test_same_as_exporter_and_server(self):
        nums = lambda name: tuple(float(x) for x in re.search(name + r" = array\.from\(([^)]*)\)", PINE)[1].split(","))
        self.assertEqual(nums("FAR_X"), tuple(map(float, X.FAR_X)))
        self.assertEqual(nums("ZERO_X"), tuple(map(float, X.ZERO_X)))
        self.assertIn(f'ABC = "{X.ABC}"', PINE)
        self.assertIn(f"RATE = {vol.RATE}\n", PINE)
        self.assertIn(f"FLIP_WINDOW = {gex.HEAT_FLIP_WINDOW} ", PINE)
        self.assertIn(f"FLIP_HOLD = {gex.HEAT_FLIP_HOLD} ", PINE)
        self.assertIn(f"ROWS = {gex.HEAT_ROWS} ", PINE)
        self.assertIn(f"{X.SD_LO:.4f}, {X.SD_HI})", PINE)
        self.assertEqual((vol.EXPIRY_HOUR - 9.5) * 60, 450)  # số 450 trong công thức thời gian của Pine


if __name__ == "__main__":
    unittest.main()
