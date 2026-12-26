"""Ô DEX, VEX, CHEX ước lượng của Heat Tracker (server/heat_greek.py)."""
import datetime as dt
import unittest
from unittest import mock

import numpy as np

from server import gex, heat_greek as hg
from server.base import ET

KS = np.arange(660.0, 701.0)


def group(k, sg, oi, columns=3, days=0, px=680.0, sd=0.012):
    n = np.ones(len(k))
    t = np.full((columns, len(k)), (days + .3) / 365)
    return hg.features(KS, np.array(k, float), np.array(sg, float), np.array(oi, float), np.full((columns, len(k)), sd), t, np.full(columns, px), n, n * days)


class HeatGreekTest(unittest.TestCase):
    def cells(self, groups, minutes=1, columns=3, **kw):
        return hg.cells(KS, groups, hg.HS, np.full(columns, 680.0), np.zeros(columns), minutes, **kw)

    def test_units_match_the_exposure_page(self):
        t, iv = np.full(len(KS), 5 / 365), np.full(len(KS), .2)
        for sign in (1.0, -1.0):
            b = {"k": KS, "sign": np.full(len(KS), sign), "iv": iv, "ratio": np.full(len(KS), 1.001)}
            got = hg.units(KS, b["sign"], iv * np.sqrt(t), t, 680.0, 1.001)
            for i, g in enumerate(hg.GREEKS):
                want = gex.unit(g, b, 680.0, t) * (1.001 if g == "gex" else 1)  # gex.unit chia gamma cho giá forward
                np.testing.assert_allclose(got[i], want, rtol=2e-3, err_msg=g)

    def test_a_contract_counts_once_per_column(self):
        """Hợp đồng sát giá phút nào cũng khớp: ô 5 phút bằng ô 1 phút, không gấp năm. Hợp đồng ít khớp: gần gấp năm."""
        near, rare = group([681], [1], [5000]), group([700], [1], [5000], days=200, sd=.004)
        def ratio(g):
            a, b = (np.abs(self.cells([g], m, gap=1, flow=False)[1, 0]).max() for m in (1, 5))
            return b / a
        self.assertAlmostEqual(ratio(near), 1, delta=.02)
        self.assertGreater(ratio(rare), 4.5)

    def test_in_the_money_contracts_trade_less(self):
        """Cùng strike, cùng OI: put trong tiền khớp ít hơn call ngoài tiền, càng xa giá càng ít. Cộng đều như nhau thì put lấn át DEX."""
        k = [685, 690, 695, 700]
        for days, sd in ((0, .012), (2, .02), (9, .035)):
            c = group(k * 2, [1] * 4 + [-1] * 4, [3000] * 8, days=days, sd=sd)
            p = -np.expm1(-hg.chance(c, hg.HS, np.zeros(3)))[0]
            calls, puts = p[c["put"] == 0], p[c["put"] == 1]
            self.assertTrue((puts < .6 * calls).all(), (days, calls, puts))
            self.assertTrue((puts[2:] < .25 * calls[2:]).all(), (days, calls, puts))
        both = group([695, 695], [1, -1], [3000, 3000])
        plain, ours = (both["oi"] * both["u"][1]).sum(1)[0], self.cells([both], flow=False)[1, 0, list(KS).index(695)]
        self.assertLess(abs(ours), .25 * abs(plain))

    def test_open_interest_from_past_frames_only(self):
        frames = [(60.0 * j, 680.0, KS, {"gex": (n * u, -n * u), "dex": (d[0] * n, d[1] * n)}, {}) for j, n in ((0, 100.0), (1, 100.0), (2, 900.0))
                  for sd in [np.full(len(KS), .01)] for u in [hg.units(KS, 1.0, sd, 1.0, 680.0)[0]] for d in [(hg.units(KS, 1.0, sd, 1.0, 680.0)[1], hg.units(KS, -1.0, sd, 1.0, 680.0)[1])]]
        ks, m, oi = hg.zero_dte([None, *frames], gex._frame_sd, lambda k, j: (np.full(len(k), .05), np.full(len(k), 7.0), np.full(len(k), 8.0)))
        at = list(ks).index(682)
        np.testing.assert_allclose(m[1:, at], .01, rtol=1e-3)
        np.testing.assert_allclose(oi[0, :, at], [7, 100, 100, 1100 / 3], rtol=1e-3)
        self.assertEqual((m[0, at], oi[1, 0, at]), (.05, 8.0))

    def test_no_contracts(self):
        self.assertFalse(self.cells([group([], [], [])]).any())

    def test_later_minutes_do_not_change_earlier_columns(self):
        long, short = group([670, 681, 690], [-1, 1, 1], [900, 800, 700], 6), group([670, 681, 690], [-1, 1, 1], [900, 800, 700], 3)
        np.testing.assert_allclose(self.cells([long], columns=6)[:, :3], self.cells([short], columns=3))

    def test_far_part_split_by_greek(self):
        """Phần kỳ xa của bốn greek: bản gộp trừ kỳ trả riêng; put của VEX, CHEX đổi dấu và CHEX chia giá như trtrade.one_expiry."""
        row = lambda c, p: {"data": [[650, 0, c, p]], "spot": 500.0}
        b, zero = {"gex": row(10., -100.), "dex": row(20., -30.), "vex": row(4., 6.), "cex": row(1000., 2000.)}, np.zeros(1)
        part = [(0, 500.0, np.array([650.0]), {g: (zero + 1, zero - 1) for g in hg.GREEKS})]
        got = gex._sides_left(b, np.array([650.0]), part)
        self.assertEqual({g: (float(c[0]), float(p[0])) for g, (c, p) in got.items()}, {"gex": (9, -99), "dex": (19, -29), "vex": (3, -5), "chex": (1, -3)})
        self.assertEqual(list(gex._sides_left({"gex": b["gex"]}, np.array([650.0]), part)), ["gex"])


if __name__ == "__main__":
    unittest.main()
