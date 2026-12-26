"""Chạy: python -m unittest discover -s tests -t ."""
import datetime as dt
import json
import math
import shutil
import subprocess
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import mock

import numpy as np

from server import app, gex, pricing as px, triggers as trg, volatility as vol
from server.base import ET

QD = json.loads((Path(__file__).parent.parent / "data/quantdecay/exposure-2026-12-21.json").read_text(encoding="utf-8"))


class Pricing(unittest.TestCase):
    def test_iv_round_trip(self):
        k = np.array([640.0, 675.0, 710.0])
        for sigma in (0.05, 0.2, 0.8):
            for call in (True, False):
                p = px.black_price(675.0, k, 0.08, np.full(3, sigma), call, 0.997)
                ok = p > 0.005
                got = px.implied_vol(p, 675.0, k, 0.08, call, 0.997)
                np.testing.assert_allclose(got[ok], sigma, atol=1e-3)

    def test_constant_maturity_and_rank(self):
        self.assertAlmostEqual(vol.constant_maturity([0.05, 0.1], [0.2, 0.2], 0.08), 0.2)
        self.assertTrue(math.isnan(vol.constant_maturity([0.05], [0.2], 0.08)))
        self.assertAlmostEqual(vol.rank([10, 30, 20], 3), 50)


class Exposure(unittest.TestCase):
    def _net(self, exp):
        rows = sorted((r[1], r[2] + r[3]) for r in QD["GEX"][exp])
        return np.array([r[0] for r in rows], float), np.array([r[1] for r in rows])

    def test_flip_matches_quantdecay(self):
        # GEX ròng từng strike Quantdecay hiển thị -> mức flip họ hiển thị cùng lúc
        for exp, spot, shown in (("2026-12-21", 675.6, 675.69), ("2026-12-31", 675.49, 674.07), ("all", 675.47, 674.83)):
            k, net = self._net(exp)
            self.assertAlmostEqual(gex.flip(k, net, spot), shown, delta=0.02, msg=exp)

    def test_flip_missing_or_far(self):
        k = np.array([600.0, 601, 700])
        self.assertTrue(math.isnan(gex.flip(k, np.array([1.0, 2, 3]), 675)))
        self.assertTrue(math.isnan(gex.flip(k, np.array([-1.0, 2, 3]), 675)))
        self.assertIn("không đổi dấu", gex.flip_note(k, np.array([1.0, 2, 3]), 675))
        self.assertIn("gần nhất ở 600.50", gex.flip_note(k, np.array([-1.0, 1, 3]), 675))
        self.assertIsNone(gex.flip_note(np.array([674.0, 676]), np.array([-1.0, 1]), 675))

    def test_live_contracts(self):
        d = dt.date(2026, 12, 21)
        b = {"k": np.array([670.0, 670, 680, 680, 680]), "sign": np.array([1.0, -1, 1, -1, 1]),
             "oi": np.full(5, 100.0), "exp": np.array([d.toordinal()] * 4 + [d.toordinal() + 1])}
        n = gex.contracts(b, 675, np.full(5, 1000.0), "live", d)
        add = 1000 * gex.FLOW_SHARE
        np.testing.assert_allclose(n, [100, 100 + add, 100 + add, 100, 100])  # chỉ 0DTE ngoài tiền
        b["same_day"] = np.zeros(5)  # sau giờ đóng cửa, kỳ gần nhất là kỳ ngày mai: không cộng khối lượng
        np.testing.assert_allclose(gex.contracts(b, 675, np.full(5, 1000.0), "live", d), b["oi"])

    def test_walls_and_gwap(self):
        up, dn = gex.walls(np.array([670.0, 674, 680, 685]), np.array([-1.0, -5, 9, 3]), 675)
        self.assertEqual((up, dn), ([680, 685], [674, 670]))
        got = gex.gwap(np.array([670.0, 680]), np.ones((2, 2)), np.array([[1.0, 0], [1, 2]]))
        np.testing.assert_allclose(got, [675, 677.5])

    def test_gwap_est(self):
        got = gex.gwap_est([(0, 100.0), (60, 200.0)])
        w = 2 ** 1.5
        np.testing.assert_allclose(got, [100, (100 + 200 * w) / (1 + w)])  # phút sau nặng hơn, không dùng số của phút sau
        self.assertEqual(len(gex.gwap_est([])), 0)

    def test_volume_est(self):
        ks = np.arange(640.0, 701.0)
        call, put = gex.volume_est(ks, [668.0, 669.0, 672.0])
        self.assertEqual(call.shape, (3, 61))
        self.assertTrue((np.diff(call, axis=0) > 0).all())  # luỹ kế
        np.testing.assert_allclose(gex.volume_est(ks, [668.0, 669.0])[0], call[:2])  # không dùng giá của phút sau
        at = lambda k: call[0][ks == k][0]
        self.assertGreater(at(670), at(669))  # strike tròn nhiều hơn strike kề
        self.assertGreater(at(669), at(679))  # xa giá thì ít hơn
        self.assertTrue((put > call).all())
        self.assertEqual(gex.volume_est(ks, [])[0].shape, (0, 61))

    def test_frame_unit(self):
        """Suy lại đúng GEX một hợp đồng từ GEX và DEX của khung, không cần biết IV hay số hợp đồng."""
        k, s, sd = np.arange(655.0, 681.0), 668.0, 0.006
        one, d1 = 100 * gex.gamma(s, k, 1.0, sd) * s * s * .01, np.log(s / k) / sd + sd / 2
        n, up = 1000 + 10 * k, gex.norm_cdf(d1)
        frame = (0, s, k, {"gex": (n * one, -n * one), "dex": (n * 100 * s * up, n * 100 * s * (up - 1))}, {})
        near = np.abs(k - s) < 8
        np.testing.assert_allclose(gex.frame_unit(frame, k, s)[near], one[near], rtol=0.01)
        self.assertEqual(gex.frame_unit(frame, np.array([600.0]), s)[0], 0)  # ngoài dải strike của khung
        self.assertEqual(gex.frame_unit(None, k, s).sum(), 0)


class Triggers(unittest.TestCase):
    RULE = {"id": "X", "condition": "v >= hi", "rearm": "v <= lo", "params": {"hi": 10, "lo": 5}, "init": "armed",
            "reset_on_session": True, "confirm": 2, "confirm_rearm": 1, "cooldown_min": 60, "once_per_session": False,
            "data_quality": [{"expr": "age <= 5", "why_vi": "cũ"}]}

    def run_rule(self, values, gap=300, **over):
        r, out = {**self.RULE, **over}, []
        st = trg.fresh(r)
        for i, v in enumerate(values):
            age = 99 if v == "cũ" else 1
            out.append(trg.step(r, st, {"v": None if v == "cũ" else v, "age": age, "ticker": "QQQ"}, i * gap)[0])
        return out

    def test_confirm_rearm_cooldown(self):
        self.assertEqual(self.run_rule([11, 9, 11, 12, 13]), [False, False, False, True, False])
        self.assertEqual(self.run_rule([11, 11, 4, 11, 11], gap=3600).count(True), 2)
        self.assertEqual(self.run_rule([11, 11, 4, 11, 11], gap=300).count(True), 1)

    def test_bad_data_is_silent(self):
        self.assertEqual(self.run_rule([11, "cũ", 11, 11]), [False, False, False, True])

    def test_disarmed_start_does_not_fire(self):
        self.assertNotIn(True, self.run_rule([11, 11, 11], init="disarmed"))

    def test_every_rule_parses_and_rejects_code(self):
        self.assertEqual(len(trg.RULES), 22)
        for r in trg.RULES:
            for e in [r["condition"], *(q["expr"] for q in r["data_quality"])] + ([r["rearm"]] if r["rearm"] != "new_session" else []):
                trg.check(e, {})
        with self.assertRaises(ValueError):
            trg.check("__import__('os')", {})
        with self.assertRaises(ValueError):
            trg.check("v.__class__", {"v": 1})


class Compare(unittest.TestCase):
    def test_only_shared_minutes_count(self):
        from tools import compare_month as cm
        row = lambda f: {"price": 675.0, "flip": f, "cr": 680.0, "ps": None}
        r, both = cm.compare({"09:30": row(675.0), "09:31": row(None), "09:32": row(676.0)},
                             {"09:30": row(675.1), "09:31": row(675.0), "09:32": row(677.0), "09:33": row(1.0)})
        self.assertEqual((both, r["flip"]["n"], r["ps"]), (["09:30", "09:31", "09:32"], 2, None))
        self.assertAlmostEqual(r["flip"]["mean"], 0.55)
        self.assertAlmostEqual(r["flip"]["near"], 0.5)

    def test_both_blank_is_a_match_one_blank_is_not(self):
        from tools import compare_month as cm
        a = {"09:31": {"flip": None}, "09:32": {"flip": None}, "09:33": {"flip": 675.0}, "09:34": {"flip": 1.0}}
        b = {"09:31": {"flip": None}, "09:32": {"flip": 675.0}, "09:33": {"flip": 675.25}}
        self.assertAlmostEqual(cm.level_rate(a, b, "flip"), 2 / 3)
        self.assertIsNone(cm.level_rate(a, {}, "flip"))

    def test_only_numbers_on_both_sides_are_counted(self):
        from tools import compare_month as cm
        point = lambda ours, theirs, why=None: cm.Point("RR/BF", "RR25", ours, theirs, .5, why)
        self.assertTrue(cm.ok(point(20.4, 20.9)))  # đúng bằng ngưỡng vẫn đạt
        self.assertFalse(cm.ok(point(20.3, 20.9)))
        self.assertEqual(cm.tally([point(20.4, 20.9), point(1.0, 2.0), point(None, 3.0, "thiếu")])[:2], (1, 2))
        self.assertIsNone(cm.tally([point(None, 3.0, "thiếu")]))

    def test_a_minute_the_sample_could_not_be_read_is_left_out(self):
        from tools import compare_month as cm
        a = {"09:31": {"cr": 740.0, "flip": 735.0}, "09:32": {"cr": None, "flip": None}, "09:33": {"cr": 740.0, "flip": 735.3}}
        b = {"09:31": {"cr": 740.0, "flip": 735.2}, "09:32": {"cr": 740.0, "flip": None}, "09:33": {"cr": None, "flip": 735.0}}
        self.assertEqual(cm.level_count(a, b, "cr"), (1, 2))
        self.assertEqual(cm.level_count(a, b, "flip"), (2, 3))

    def test_levels_file_of_either_side(self):
        from tools import compare_month as cm
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            f.write_text("time_ny,price,cr,cw2,cw3,ps,pw2,pw3,flip,gwap,how\n09:30,740.1,,,,,,,,,\n09:31,\"1,740.5\",745,,,735,,,,,text\n", encoding="utf-8-sig")
            got = cm.read_levels(f)
            self.assertEqual(list(got), ["09:31"])
            self.assertEqual((got["09:31"]["price"], got["09:31"]["cr"], got["09:31"]["flip"], got["09:31"]["cw2"]), (1740.5, 745.0, None, None))
            f.write_text("gio_ny,gia,cr,cw2,cw3,ps,pw2,pw3,flip\n09:31,740.5,745.0,750.0,,735.0,,,738.25\n", encoding="utf-8")
            self.assertEqual((cm.read_levels(f)["09:31"]["price"], cm.read_levels(f)["09:31"]["flip"]), (740.5, 738.25))
            self.assertEqual(cm.read_levels(Path(d) / "khong-co.csv"), {})

    def test_levels_from_the_samples_own_grid(self):
        """Ô của phút 09:30 cho trạng thái lúc 09:31; cộng dồn, flip chỉ nhảy khi chỗ mới đứng đủ ba phút."""
        from tools import compare_month as cm
        ks = np.arange(735.0, 746.0)
        cells = np.zeros((2, 11))
        cells[0, 2], cells[0, 8] = -5.0, 9.0
        cells[1, 1] = -7.0
        got = cm.walk(ks, np.cumsum(cells, 0), [740.0, 740.5], ["09:30", "09:59"])
        self.assertEqual(list(got), ["09:31", "10:00"])
        self.assertEqual([(got[t]["cr"], got[t]["ps"], got[t]["price"]) for t in got], [(743.0, 737.0, 740.0), (743.0, 736.0, 740.5)])
        self.assertAlmostEqual(got["09:31"]["flip"], 737 + 6 * 5 / 14, places=6)

    def test_verdict_never_hides_a_weak_group(self):
        from tools import compare_month as cm
        t = lambda a, b: (a, b, 0.0)
        self.assertEqual(cm.verdict(None, None, None), "không so được")
        self.assertEqual(cm.verdict(t(94, 100), t(3, 3), None), "chưa đạt")
        self.assertEqual(cm.verdict(t(95, 100), t(3, 3), None), "**đạt**")
        self.assertIn("90%", cm.verdict(t(98, 100), t(9, 10), None))
        self.assertIn("16:45", cm.verdict(t(90, 100), t(20, 20), t(40, 40)))
        self.assertEqual(cm.verdict(t(90, 100), t(17, 20), t(40, 40)), "chưa đạt")

    def test_sessions_before_the_source_are_not_scored(self):
        from tools import compare_month as cm
        v = lambda x: {"value": x}
        qd = {"iv_rank": {k: v(1) for k in ("iv", "hrv", "rank")}, "vrp": {k: v(1) for k in ("implied", "realised")},
              "term_structure": {"points": [{"dte": 1, "iv": v(9)}, {"dte": 4, "iv": v(9)}, {"dte": 5, "iv": v(None)}]},
              "rr_bf": {"by_expiry": []}, "expected_move": {k: v(1) for k in ("move", "reference")}, "smile": {"atm": v(1), "dte": v(1)},
              "skew_atm": {"nearest_call_atm": v(1), "nearest_put_atm": v(1)}, "vol_flow": {"at": {"10:00": {"iv": v(1), "arv": v(1), "price": v(1)}}}}
        points, when = cm.cards("THU", dt.date(2026, 11, 20), qd, dt.date(2026, 12, 8))
        self.assertIsNone(when)
        self.assertTrue(all(p.why and p.ours is None for p in points))
        self.assertEqual([p.item for p in points if p.card == "Term Structure"], ["IV ATM kỳ 1–3 ngày", "IV ATM kỳ từ 4 ngày"])


class Frames(unittest.TestCase):
    """Phần OI của trtrade1 ghép với khối lượng (công thức gốc; nguồn hiện tại có khối lượng bằng 0)."""
    def setUp(self):
        import datetime as dt
        self.day, self.when = dt.date(2026, 12, 21), dt.datetime(2026, 12, 21, 10, 37, tzinfo=gex.ET)
        o, n = self.day.toordinal(), 4
        self.b = {"k": np.array([675., 675, 677, 677]), "sign": np.array([1., -1, 1, -1]), "oi": np.array([10., 10, 10, 10]),
                  "vol": np.array([1000.] * n), "iv": np.array([.22] * n), "exp": np.array([float(o)] * n), "ratio": np.ones(n)}
        self.ks = np.array([675., 677])
        u = gex.unit("gex", self.b, 675.7, gex._years(self.b["exp"], self.when))
        self.u = u
        self.frame = (self.when.timestamp(), 675.7, self.ks, {"gex": (np.array([u[0] * 9000, u[2] * 7000]), np.array([u[1] * 22000, u[3] * 2400]))})

    def test_realtime_oi_is_used_and_volume_is_added_out_of_the_money(self):
        c, p = gex.front_sides(self.b, self.day, self.ks, 1.0, self.when, self.b["vol"], "live", self.frame)
        np.testing.assert_allclose(c / [self.u[0], self.u[2]], [9000, 7000 + 60])
        np.testing.assert_allclose(p / [self.u[1], self.u[3]], [22000 + 60, 2400])

    def test_other_greeks_use_the_same_contract_count(self):
        d = gex.unit("dex", self.b, 675.7, gex._years(self.b["exp"], self.when))
        c, p = gex.front_sides(self.b, self.day, self.ks, 1.0, self.when, self.b["vol"], "oi", self.frame, "dex")
        np.testing.assert_allclose([*c, *p], [d[0] * 9000, d[2] * 7000, d[1] * 22000, d[3] * 2400])

    def test_past_walls_count_only_volume_traded_by_then(self):
        now = gex._all_sides(self.b, self.b, self.day, 675.7, self.when, self.frame, "gex")
        early = gex._all_sides(self.b, self.b, self.day, 675.7, self.when, self.frame, "gex", self.b["vol"] * 0)
        np.testing.assert_array_equal(now[0], early[0])
        np.testing.assert_allclose(now[1] - early[1], [0, 60 * self.u[2]], atol=1e-3)
        np.testing.assert_allclose(now[2] - early[2], [60 * self.u[1], 0], atol=1e-3)

    def test_old_frame_is_not_used(self):
        f = [(100, 1), (400, 1)]
        self.assertEqual(gex._frame_at(f, 450)[0], 400)
        self.assertIsNone(gex._frame_at(f, 1100))
        self.assertIsNone(gex._frame_at(f, 50))


class Daily(unittest.TestCase):
    def test_uncentred_realised_vol_keeps_the_drift(self):
        up = np.exp(np.arange(40) * 0.01)
        self.assertAlmostEqual(vol.realised_vol(up, 30, center=False)[-1], 0.01 * 252 ** .5)
        self.assertAlmostEqual(vol.realised_vol(up, 30)[-1], 0)



class Session(unittest.TestCase):
    def test_session_text(self):
        from server import exposure
        self.assertIsNone(exposure._session("QQQ", ""))
        self.assertEqual(exposure._session("QQQ", "2026-12-18"), dt.date(2026, 12, 18))
        for bad in ("2026-13-40", "18/12/2026", "2026-12-19"):  # sai dạng, sai ngày, thứ Bảy
            with self.assertRaises(ValueError):
                exposure._session("QQQ", bad)


class Record(unittest.TestCase):
    def test_saves_only_the_sessions_0dte(self):
        import tempfile
        from server import record
        out = Path(tempfile.mkdtemp())
        heat = {"ticker": "QQQ", "option_time": "2026-12-22T16:15:00-05:00", "expiries": ["2026-12-22"],
                "flips": [[1, 675.0]], "grid": [[1.0]]}
        f = record.save("QQQ", heat, out)
        self.assertEqual(f.name, "2026-12-22.json")
        got = json.loads(f.read_text(encoding="utf-8"))
        self.assertEqual(got["flips"], [[1, 675.0]])
        self.assertNotIn("grid", got)
        self.assertIsNone(record.save("QQQ", dict(heat, expiries=["2026-12-23"]), out))


class TrTradeOnly(unittest.TestCase):
    def test_no_other_source_in_server(self):
        for f in (Path(__file__).resolve().parent.parent / "server").glob("*.py"):
            urls = [x for x in __import__("re").findall(r"https?://[^\s\"')]+", f.read_text(encoding="utf-8")) if "127.0.0.1" not in x and "{HOST}" not in x]
            self.assertTrue(all(x.startswith("https://trtrade1.xyz/") for x in urls), (f.name, urls))

    def test_bars_from_minute_prices(self):
        from server import trtrade
        a = dt.datetime(2026, 12, 21, 9, 30, tzinfo=ET).timestamp()
        b = trtrade.bars([(a, 10.0), (a + 60, 12.0), (a + 120, 9.0), (a + 180, 11.0)], 3)
        self.assertEqual(b, [(a, 10.0, 12.0, 9.0, 11.0), (a + 180, 11.0, 11.0, 11.0, 11.0)])

    def test_oi_and_iv_come_back_from_greeks(self):
        s, t, iv = 600.0, 5 / 365, 0.2
        k = np.array([570.0, 598, 600, 602, 640])
        for sign in (1.0, -1.0):
            b = {"k": k, "sign": np.full(5, sign), "iv": np.full(5, iv), "ratio": np.ones(5), "exp": np.zeros(5)}
            n = np.array([100.0, 200, 300, 400, 500])
            oi = gex.implied_oi(b["sign"], k, np.full(5, s), s, t, b["iv"], n * gex.unit("gex", b, s, t), n * gex.unit("dex", b, s, t))
            np.testing.assert_allclose(oi, n, rtol=1e-6)
        day = dt.date(2026, 12, 21)
        when = dt.datetime(2026, 12, 21, 11, tzinfo=ET)
        t = vol.years_to(day, when)
        k = np.array([598.0, 599, 600, 601, 602])
        tab = {}
        for g in ("gex", "dex"):
            tab[g] = tuple(500 * gex.unit(g, {"k": k, "sign": np.full(5, c), "iv": np.full(5, .25), "ratio": np.ones(5)}, 600.2, t) for c in (1.0, -1.0))
        self.assertAlmostEqual(vol.frame_iv((when.timestamp(), 600.2, k, tab), day), .25, places=3)


class Volatility(unittest.TestCase):
    """Các quy tắc suy từ số của mẫu ngày 26/12/2026, xem docs/suy-nguoc-cong-thuc.md."""

    def test_forward_drops_the_dividend(self):
        """Nguồn giải IV với forward chưa trừ cổ tức: put cao, call thấp. Dời forward thì cả hai phía về lại IV thật."""
        s, t, div = 677.5, 10 / 365, 1.2
        ks, f0 = np.arange(640.0, 716.0), s * math.exp(vol.RATE * t)
        true, call = .16 - .5 * np.log(ks / s), ks >= s
        shown = px.implied_vol(px.black_price(f0 - div, ks, t, true, call), f0, ks, t, call)
        put_side, call_side = vol._sides(ks, shown, s)
        self.assertGreater(put_side - call_side, .02)
        f, iv = vol.level_forward(ks, shown, s, t)
        self.assertAlmostEqual(f, f0 - div, delta=.03)
        np.testing.assert_allclose(iv, true, atol=5e-4)
        day = dt.date(2026, 12, 31)
        at = dt.datetime(2026, 12, 21, 17, tzinfo=ET)
        got = vol._expiry(day, ks, shown, s, at, .3)
        self.assertAlmostEqual(got["atm_iv"], .16, delta=.001)
        self.assertAlmostEqual(got["forward"], f0 - div, delta=.04)
        self.assertLess(got["rr25"], 0)
        self.assertTrue(got["fit_ok"])

    def test_forward_is_left_alone_when_it_cannot_be_read(self):
        ks = np.array([660.0, 670, 680, 690, 700])
        f, iv = vol.level_forward(ks, ks * 0 + .2, 675.0, .05)
        self.assertAlmostEqual(f, 675 * math.exp(vol.RATE * .05))
        np.testing.assert_array_equal(iv, ks * 0 + .2)

    def test_arv_matches_the_sample(self):
        """Giá từng phút đọc trên Replay của mẫu ngày 17/12/2026 từ 12:00 tới 12:05; mẫu ghi ARV 7,9% cho nến 12:00."""
        self.assertAlmostEqual(vol.arv([663.17, 663.56, 663.47, 663.39, 663.44, 663.48]) * 100, 7.9, delta=.1)
        self.assertTrue(math.isnan(vol.arv([1.0, 2.0])))

    def test_bar_closes_on_the_next_minute(self):
        """Khung ghi lúc 10:05 là lúc nến 10:00 đóng. Ngày đóng cửa sớm thì IV 0DTE dừng ở 12:50."""
        day, t0 = dt.date(2026, 12, 24), dt.datetime(2026, 12, 24, 9, 30, tzinfo=ET).timestamp()
        pts = [(t0 + 60 * i, 600.0 + i) for i in range(210)]
        fake = {"spots": lambda t, d: pts, "frames": lambda t, d: [(a, p) for a, p in pts],
                "session_surface": lambda t, d: {"points": {day: None}}}
        keep = {k: getattr(vol.trtrade, k) for k in fake}, vol.frame_iv
        for k, f in fake.items():
            setattr(vol.trtrade, k, f)
        vol.frame_iv = lambda f, d: f[1] / 1000
        try:
            rows = {r[0]: r for r in vol.intraday("THU", day=day)["rows"]}
        finally:
            for k, f in keep[0].items():
                setattr(vol.trtrade, k, f)
            vol.frame_iv = keep[1]
        self.assertEqual(len(rows), 42)
        self.assertEqual(rows[t0][1:3], [605.0, .605])
        self.assertEqual(rows[t0 + 1800][1:3], [635.0, .635])
        self.assertEqual(rows[t0 + 60 * 195][1:3], [800.0, .8])
        self.assertEqual(rows[t0 + 60 * 200][1:3], [805.0, None])

    def test_closed_session_uses_the_surface_after_options_stop(self):
        asked = []
        def surface(ticker, day, minute):
            asked.append(minute)
            if minute != "16:14":
                raise gex.SourceError("trtrade1 báo lỗi 404", gone=True)
            return "bản 16:14"
        keep = vol.trtrade.surface
        vol.trtrade.surface = surface
        try:
            self.assertEqual(vol.close_surface("THU", dt.date(2026, 12, 16)), "bản 16:14")
            self.assertEqual(asked, ["16:45", "16:30", "16:14"])
        finally:
            vol.trtrade.surface = keep


class ExposureLevels(unittest.TestCase):
    def test_gex_levels_ignore_the_side_of_price(self):
        from server import exposure
        ks = np.array([630.0, 635, 639, 640, 645, 650])
        lv = exposure._levels(ks, np.array([-1.0, -2, 9, -8, 3, 1]), 635.5)
        self.assertEqual((lv["call_resistance"], lv["put_support"], lv["gamma_wall"]), (639.0, 640.0, 639.0))
        self.assertIsNone(exposure._levels(ks, -np.arange(1.0, 7), 640)["call_resistance"])

    def test_live_gex_second_gamma_only_on_round_strikes_of_friday_expiries(self):
        from server import exposure as ex
        k, t, iv, s = np.arange(640.0, 706), 23 / 365, 0.2, 672.0
        frame = (0, s, k, {"gex": tuple(c * 100 * gex.gamma(s, k, t, iv) * s * s for c in (1.0, -1.0))})
        plain, extra = (ex.live_gex("QQQ", frame, (k, np.full(len(k), iv)), s, t, w) for w in (False, True))
        tens = k % 5 == 0
        for a, b, sign in zip(plain, extra, (1, -1)):
            np.testing.assert_allclose(a[~tens], b[~tens])
            self.assertTrue((sign * (b - a)[tens & (abs(k - s) < 20)] > 0).all())
            # Forward cao hơn giá, giá quyền chọn giữ nguyên: IV phía call thấp đi nên gamma gần giá tăng, phía put thì ngược lại.
            ratio = (a / frame[3]["gex"][0 if sign > 0 else 1])[abs(k - s) < 20]
            self.assertTrue((sign * (ratio - 1) > 0).all())
        # Cùng giá quyền chọn, giá nhảy từ 672 lên 675: gamma tính ở giá mới nên đỉnh dời theo.
        moved = ex.live_gex("QQQ", frame, (k, np.full(len(k), iv)), 675.0, t, False)[0]
        self.assertGreater(moved[k == 690][0] / plain[0][k == 690][0], moved[k == 650][0] / plain[0][k == 650][0])

    def test_second_width_depends_on_steps_from_the_price(self):
        from server import exposure as ex
        w = lambda tk, k, s: float(ex.second_width(tk, np.array([float(k)]), s)[0])
        # Giá trong khoảng 680-685: 680 và 685 là nấc 0. Giá đi trong cùng khoảng thì s đứng yên, qua mốc 685 thì các nấc dời theo.
        for s in (680.0, 682.3, 684.99):
            self.assertEqual([w("QQQ", k, s) for k in (680, 675, 660, 685, 690)], [3.2, 6.25, 12.7, 3.67, 6.43])
        self.assertEqual([w("QQQ", k, 685.0) for k in (685, 680, 690)], [3.2, 6.25, 3.67])
        # Xa hơn bộ số đã đo: kéo dài bằng bước cuối.
        self.assertAlmostEqual(w("QQQ", 655, 682.3), 12.7 + 1.9)
        self.assertAlmostEqual(w("SPY", 765, 738.0), 14.8 + 2 * 3.3)

    def test_all_expiries_adds_each_expiry_and_the_rest(self):
        """All của QQQ lúc phiên mở = 0DTE + từng kỳ sau theo live_gex + phần kỳ xa (bản gộp trừ các bảng đã có, trừ khung 0DTE cùng giờ)."""
        from server import exposure as ex
        day, far = dt.date(2026, 12, 24), dt.date(2026, 12, 31)
        when = dt.datetime(2026, 12, 24, 12, 40, tzinfo=ET)
        k = np.array([670.0, 675, 680, 685, 690])
        n = np.ones(5)
        front = {"k": np.r_[k, k], "sign": np.r_[n, -n], "oi": np.r_[n, n] * 0, "vol": np.r_[n, n] * 0, "iv": np.r_[n, n] * .2,
                 "exp": np.r_[n, n] * day.toordinal(), "ratio": np.r_[n, n], "round": np.r_[n, n] * 0}
        frame = when.timestamp() - 60, 680.0, k, {"gex": (n * 10, n * -4)}, {}
        table = when.timestamp() - 60, 680.0, k, {"gex": (n * 100, n * -50)}, {}
        asks = []

        def agg(path, ttl, **q):
            asks.append(q["minute"])
            if q["minute"] in gone:
                raise ex.SourceError("trtrade1 báo lỗi 404", gone=True)
            return {"gex": {"expiry": "all", "ts": "12:40", "data": [[650, 0, 0.0, -900.0]] + [[x, 0, 117.0, -60.0] for x in k]}}
        tr = ex.trtrade
        keep = tr._get, tr.frames, tr.session_surface, tr.ask_time, gex._all_tables, ex._live_table
        tr._get, tr.frames = agg, lambda *a: [frame, (when.timestamp() + 600, 680.0, k, {"gex": (n * 99, n * -99)}, {})]
        tr.session_surface, tr.ask_time = (lambda *a: {"points": {day: (k, n * .2), far: (k, n * .2)}}), (lambda d: when)
        gex._all_tables, ex._live_table = (lambda *a: [frame, table]), (lambda tk, d, e, f, s, at: (k, n * 200, n * -70))
        run = lambda: ex._live_all("THU", day, 680.0, when, front, None)
        try:
            gone = [f"12:{m:02d}" for m in range(15, 41, 5)]
            self.assertIsNone(run())  # chưa từng có bản gộp: giữ cách cũ, không cộng thiếu
            self.assertEqual(asks, ["12:40", "12:35", "12:30", "12:25", "12:20", "12:15"])
            gone = ["12:40"]
            ks, call, put = run()
            self.assertEqual(ks.tolist(), [650.0, *k])
            # Phần kỳ xa: call 117 - 100 - 10 = 7, put -60 + 50 + 4 = -6; kỳ sau 200 và -70; 0DTE ở đây không có OI nên bằng 0.
            np.testing.assert_allclose(call, [0, 207, 207, 207, 207, 207])
            np.testing.assert_allclose(put, [-900, -76, -76, -76, -76, -76])
            asks.clear()
            np.testing.assert_allclose(run()[2], put)  # đã có thì giữ phần lấy được gần nhất, chỉ hỏi một mốc
            self.assertEqual(asks, ["12:40"])
        finally:
            tr._get, tr.frames, tr.session_surface, tr.ask_time, gex._all_tables, ex._live_table = keep
            ex._rest.pop("THU", None)

    def test_all_expiries_note_says_it_is_below_95(self):
        """Chỉ All của QQQ lúc phiên mở mới cộng theo cách mới; ghi chú nói chưa đạt 95% ở mọi nhóm, trừ kỳ từ 8 ngày lúc phiên mở."""
        from server import exposure as ex
        day, when = dt.date(2026, 12, 24), dt.datetime(2026, 12, 24, 11, 0, tzinfo=ET)
        k, n = np.array([675.0, 680, 685]), np.ones(3)
        b = {"k": np.r_[k, k], "sign": np.r_[n, -n], "oi": np.r_[n, n] * 100, "vol": np.r_[n, n] * 0, "iv": np.r_[n, n] * .2,
             "exp": np.r_[n, n] * day.toordinal(), "ratio": np.r_[n, n], "round": np.r_[n, n] * 0}
        q = {"spot": 681.0, "day": day, "at": when, "ticker": "QQQ", "want": 1}
        keep = gex._book, ex._realtime, ex._open, ex._live_all
        gex._book = lambda tk, scope, dead=True: (b, [day], when, dict(q))
        ex._realtime, ex._live_all = (lambda *a: (None, None)), (lambda *a: got)
        try:
            for ticker, opened, part, new in (("QQQ", True, True, True), ("QQQ", True, None, False), ("QQQ", False, True, False), ("SPY", True, True, False)):
                got, ex._open = (k, n * 9, n * -5) if part else None, lambda d, now=None: opened
                d = ex.exposure(ticker)
                self.assertIn("chưa đạt 95%", d["source_note"], (ticker, opened, part))
                self.assertEqual(d["match_note"].startswith("Số lúc phiên đã đóng cửa"), not opened)
                self.assertEqual(d["balance"] == [27, -15], new)
            self.assertEqual(ex.exposure("QQQ", "dex")["match_note"], ex.GREEK_NOTE)
            self.assertIsNone(ex.exposure("GLD")["match_note"])
        finally:
            gex._book, ex._realtime, ex._open, ex._live_all = keep

    def test_every_group_has_a_note_and_only_far_ones_pass(self):
        from server import exposure as ex
        day = dt.date(2026, 12, 24)
        self.assertEqual([ex._group(e, day) for e in (None, day, dt.date(2026, 12, 25), dt.date(2026, 12, 31), dt.date(2027, 1, 1))], ["all", "0dte", "near", "near", "far"])
        self.assertEqual(set(ex.NOTES), {(tk, g) for tk in ("QQQ", "SPY") for g in ("all", "0dte", "near", "far")})
        for (_, g), text in ex.NOTES.items():
            self.assertEqual("chưa đạt 95%" in text, g != "far", text)

    def test_estimated_volume_is_off_unless_asked(self):
        """Mặc định không cộng ước lượng khối lượng 0DTE. est=1 mới cộng: call ở trên giá, put ở dưới giá, chỉ QQQ, chỉ khi phiên mở, chỉ GEX."""
        from server import exposure as ex
        day, when = dt.date(2026, 12, 24), dt.datetime(2026, 12, 24, 11, 0, tzinfo=ET)
        k, n = np.arange(676.0, 687), np.ones(11)
        b = {"k": np.r_[k, k], "sign": np.r_[n, -n], "oi": np.r_[n, n] * 100, "vol": np.r_[n, n] * 0, "iv": np.r_[n, n] * .2,
             "exp": np.r_[n, n] * day.toordinal(), "ratio": np.r_[n, n], "round": np.r_[n, n] * 0}
        frame = when.timestamp(), 681.0, k, {g: (n * 50, n * -50) for g in ex.GREEKS}, {"gamma": n * .05}
        keep = gex._book, ex._realtime, ex._open, ex._live_all, ex.trtrade.spots, gex.volume_est, gex.frame_unit
        gex._book = lambda tk, scope, dead=True: (b, [day], when, {"spot": 681.0, "day": day, "at": when, "ticker": tk, "want": 1})
        ex._realtime, ex._live_all, ex.trtrade.spots = (lambda *a: (frame, None)), (lambda *a: None), (lambda *a: [(when.timestamp(), 681.0)])
        gex.volume_est, gex.frame_unit = (lambda ks, p: (np.full((1, len(ks)), 7.0), np.full((1, len(ks)), 3.0))), (lambda fr, ks, s: np.ones(len(ks)))
        try:
            def got(tk, opened, exp="all", greek="gex", **q):
                ex._open = lambda d, now=None: opened
                d = ex.exposure(tk, greek, exp, **q)
                return d, np.array([r[1:] for r in d["rows"]])
            for exp, off, on in (("all", ("15/16", "15/16", "6/16", "15/16"), ("15/16", "15/16", "11/16", "15/16")),
                                 (day.isoformat(), ("4/16", "1/16", "4/16", "4/16"), ("6/16", "4/16", "10/16", "6/16"))):
                (plain, z), (d, a) = got("QQQ", True, exp), got("QQQ", True, exp, est=True)
                self.assertEqual([plain[x] for x in ("est", "estimated", "estimated_0dte")], [False] * 3)
                self.assertEqual([d[x] for x in ("est", "estimated", "estimated_0dte")], [True] * 3)
                np.testing.assert_allclose((a - z)[:, 0], np.where(k > 681, 7, 0))
                np.testing.assert_allclose((a - z)[:, 1], np.where(k > 681, 0, -3))
                # Ghi chú là điểm của đúng cách đang hiện.
                for text, score, est in ((plain["match_note"], off, False), (d["match_note"], on, True)):
                    self.assertIn("Call Resistance {}, Put Support {}, Gamma Flip {}, Gamma Wall và peak {}".format(*score), text)
                    self.assertEqual("ước lượng" in text, est)
            self.assertIn("giảm từ 6 xuống 4 trên 9", ex.EST_NOTES["all"])
            for tk, opened, greek in (("SPY", True, "gex"), ("QQQ", True, "dex"), ("QQQ", False, "gex")):
                (_, z), (d, a) = got(tk, opened, "all", greek), got(tk, opened, "all", greek, est=True)
                self.assertEqual((d["est"], d["estimated"], d["estimated_0dte"]), (True, False, False), (tk, opened, greek))
                self.assertNotIn("ước lượng", d["match_note"])
                np.testing.assert_allclose(a, z)
            gex.volume_est = lambda ks, p: (np.zeros((1, len(ks))),) * 2  # không có gì để cộng thì không ghi là ước lượng
            self.assertFalse(got("QQQ", True, est=True)[0]["estimated"])
        finally:
            gex._book, ex._realtime, ex._open, ex._live_all, ex.trtrade.spots, gex.volume_est, gex.frame_unit = keep

    def test_route_keeps_the_estimate_apart(self):
        from server import exposure as ex
        keep, asked = ex.exposure_at, []
        ex.exposure_at = lambda *a: asked.append(a)
        try:
            keys = []
            for q in ({}, {"est": ["0"]}, {"est": ["1"]}):
                key, _, fn = ex.route("/api/gex/exposure", "QQQ", q)
                keys.append(key)
                fn()
            self.assertEqual([a[-1] for a in asked], [False, False, True])
            self.assertEqual(keys[0], keys[1])
            self.assertNotEqual(keys[0], keys[2])  # khoá cache riêng
            with self.assertRaises(ValueError):
                ex.route("/api/gex/exposure", "QQQ", {"est": ["2"]})
        finally:
            ex.exposure_at = keep

    @unittest.skipUnless(shutil.which("node"), "cần node")
    def test_chart_says_when_volume_is_estimated(self):
        """Nút tắt sẵn; số có phần ước lượng thì luôn ghi, bật mà không cộng thì nói vì sao."""
        js = """
        const { EXPO, expoEst, expoLevels } = await import(process.argv[1]);
        const d = { ticker: "QQQ", greek: "gex", exp: "all", front: "2026-12-24", est: true, estimated: true, expiries: [{ exp: "2026-12-24", dte: 0 }], greek_levels: { call_resistance: 680, put_support: 650, flip: null, wall: 680 }, levels: {} }, no = { ...d, estimated: false };
        console.log(JSON.stringify([EXPO.estVol, expoEst({ ...no, est: false }, false), expoEst(d, true), expoEst(d, false), expoEst({ ...no, est: false }, true), expoEst({ ...no, ticker: "SPY" }, true), expoEst({ ...no, greek: "dex" }, true),
          expoEst({ ...no, exp: "2026-12-28" }, true), expoEst({ ...no, exp: "2026-12-24" }, true), expoLevels(d, { levels: true })[0].name, expoLevels(no, { levels: true })[0].name]));"""
        r = subprocess.run(["node", "--input-type=module", "-e", js, (Path(__file__).parents[1] / "panel/indicators/exposure.js").as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        v = "· est. volume"
        self.assertEqual(json.loads(r.stdout), [False, "", v, v, v + ": loading", v + ": QQQ only", v + ": GEX only", v + ": 0DTE and All only", v + ": market hours only", "CR + WALL · GEX est.", "CR + WALL · GEX"])

    def test_live_gex_only_while_the_session_is_open(self):
        from server import exposure as ex
        at = lambda d, h, m: dt.datetime(2026, 12, d, h, m, tzinfo=ET)
        self.assertTrue(ex._open(dt.date(2026, 12, 23), at(23, 11, 0)))
        self.assertFalse(ex._open(dt.date(2026, 12, 23), at(23, 16, 0)))
        self.assertFalse(ex._open(dt.date(2026, 12, 23), at(24, 11, 0)))
        self.assertFalse(ex._open(dt.date(2026, 12, 24), at(24, 13, 5)))  # đóng cửa sớm
        on = lambda tk, e, h=11: ex._live_on(tk, dt.date(2026, 12, 23), e, at(23, h, 0))
        self.assertTrue(on("QQQ", dt.date(2026, 12, 31)))
        self.assertTrue(on("SPY", dt.date(2026, 12, 31)))
        # QQQ kỳ 1-7 ngày cũng dùng (chưa qua 95% nhưng không mức nào kém cách cũ); SPY kỳ đó thì PS kém đi nên giữ cách cũ.
        self.assertTrue(on("QQQ", dt.date(2026, 12, 24)) and on("QQQ", dt.date(2026, 12, 30)))
        self.assertFalse(on("SPY", dt.date(2026, 12, 30)) or on("QQQ", dt.date(2026, 12, 23)))
        self.assertFalse(on("QQQ", None) or on("GLD", dt.date(2026, 12, 31)) or on("QQQ", dt.date(2026, 12, 31), 17))
        listed = [dt.date(2026, 12, d) for d in (23, 24, 28, 29, 30, 31)] + [dt.date(2027, 1, 7), dt.date(2027, 1, 8)]
        self.assertEqual([d.day for d in listed if ex._weekly(d, listed)], [24, 31, 8])


class Patch(unittest.TestCase):
    def test_inserts_once_before_last_body_end(self):
        from tools import patch_terminal as pt
        src = "<html><body><script>var s='</body>';</script><p>x</p></BODY></html>"
        out = pt.patch(src)
        self.assertEqual(out.replace(pt.TAG + "\n", ""), src)
        self.assertGreater(out.index(pt.TAG), out.index("<p>x</p>"))
        self.assertEqual(pt.patch(out), out)
        with self.assertRaises(ValueError):
            pt.patch("<div>không phải trang</div>")


class RoundStrike(unittest.TestCase):
    """Phần hiệu chỉnh theo mẫu ở strike bội số 5 (gex.round_gamma)."""

    def test_only_measured_scope(self):
        k, d = np.array([675., 676., 675., 675.]), np.array([10., 10., 0., 100.])
        self.assertEqual(gex._round("QQQ", k, d).tolist(), [0, 0, 0, 0])  # bỏ 23/12: chấm 123 lượt thì các mức kém đi
        self.assertEqual(gex._round("SPY", k, d).tolist(), [1, 0, 0, 0])  # SPY, GLD đo thêm tối 21/12
        self.assertEqual(gex._round("IWM", k, d).tolist(), [0, 0, 0, 0])  # mã chưa đo

    def test_shape(self):
        self.assertAlmostEqual(float(gex.round_gamma(675., 675., 1)), gex.ROUND_PEAK)
        self.assertAlmostEqual(float(gex.round_gamma(675., 680., 1)), gex.ROUND_PEAK / 4)
        self.assertEqual(float(gex.round_gamma(675., 675., 0)), 0)


class GreekLevels(unittest.TestCase):
    def test_flip_either_direction(self):
        from server import exposure as ex
        k = np.array([670.0, 675, 680, 685])
        net = np.array([2.0, 1, -1, -3])
        lv = ex.greek_levels(k, net, 678, "chex")
        self.assertEqual(lv["flip"], 677.5)
        self.assertEqual((lv["call_resistance"], lv["put_support"], lv["wall"]), (685.0, 670.0, 685.0))
        vx = ex.greek_levels(k, -net, 678, "vex")
        self.assertEqual((vx["call_resistance"], vx["put_support"], vx["wall"]), (685.0, 670.0, 685.0))
        self.assertEqual(ex.greek_levels(k, net, 678, "gex")["flip"], 677.5)  # gex cũng nhận chiều dương sang âm
        for g in ex.GREEKS:
            self.assertIsNone(ex.greek_levels(k, net, 683, g)["flip"])       # cách giá 0,8%: quá cửa sổ 0,684%

    def test_levels_ignore_the_side_of_price_for_every_greek(self):
        """Mẫu 23/12, DEX kỳ 31/12, giá khoảng 670: CR 660 nằm dưới giá, PS và wall 695 nằm trên giá."""
        from server import exposure as ex
        k, net = np.array([650.0, 660, 670, 680, 695]), np.array([2.0, 6, 1, -3, -8])
        for g, sign in (("gex", 1), ("dex", 1), ("vex", 1), ("chex", -1)):
            lv = ex.greek_levels(k, sign * net, 670, g)
            self.assertEqual((lv["call_resistance"], lv["put_support"], lv["wall"]), (660.0, 695.0, 695.0), g)


class Balance(unittest.TestCase):
    def test_call_plus_put_minus(self):
        from server import exposure as ex
        c, p = np.array([5.0, -2, 3]), np.array([1.0, -4, -6])
        self.assertEqual(ex._balance(c, p), [8.0, -10.0])


class HeatGrid(unittest.TestCase):
    def test_nearest_rows(self):
        ks = np.arange(500.0, 800.0, 1)
        r = gex.nearest_rows(ks, 677.4)
        self.assertEqual(len(r), 120)
        self.assertTrue((np.diff(r) > 0).all())
        self.assertEqual((r[0], r[-1]), (618.0, 737.0))
        self.assertEqual(len(gex.nearest_rows(ks[:50], 677.4)), 50)


class HeatRules(unittest.TestCase):
    """Quy tắc mức của Heat Tracker, tính trên lưới Quantdecay đã lưu và so với chính số họ hiện (chỉ để đối chiếu)."""
    ROOT = Path(__file__).resolve().parents[1] / "data/quantdecay/grid"

    def test_ranked_skips_neighbours(self):
        ks = np.array([670.0, 671, 672, 680])
        self.assertEqual(gex.ranked(ks, np.array([9.0, 8, 7, 1])), [670.0, 672.0, 680.0])
        self.assertEqual(gex.ranked(ks, np.array([-1.0, 0, 0, 0])), [])

    def test_turns_both_ways(self):
        got = gex.turns(np.array([1.0, 2, 3, 4]), np.array([-1.0, 1, 0, -1]))
        self.assertEqual(got.tolist(), [1.5, 3.0])

    def test_flip_smoothing_and_blank(self):
        self.assertAlmostEqual(gex.heat_flip([600.0, 603.0, 606.0], 605), 604.0)  # (606x3 + 603x2 + 600) / 6
        self.assertEqual(gex.heat_flip([600.0], 600), 600.0)
        self.assertTrue(math.isnan(gex.heat_flip([600.0, 590.0], 600)))
        self.assertTrue(math.isnan(gex.heat_flip([math.nan], 600)))

    def test_move_rules_use_chart_band(self):
        """Luật EM_ phải dùng đúng dải Expected range trên chart, kể cả khi trong ngày đã chốt theo cách cũ."""
        day, prev = dt.date(2026, 12, 22), dt.date(2026, 12, 21)
        t0 = dt.datetime(2026, 12, 22, 9, 30, tzinfo=ET).timestamp()
        pts = [(t0 + 60 * i, 669.19 + .1 * i) for i in range(12)]
        ks = np.arange(670.0, 687.0)
        surf = {"spot": 678.0, "time": dt.datetime(2026, 12, 21, 16, 49, tzinfo=ET).timestamp(), "atm": {day: .3},
                "points": {prev: (ks, ks * 0 + .5), day: (ks, ks * 0 + .1818)}}
        fake = {"session_day": lambda t: day, "spots": lambda t, d: pts, "sessions": lambda t: [prev, day],
                "surface": lambda t, d=None, m=None: surf, "daily": lambda t: {"2026-12-21": {"iv30": .3}}, "fill_daily": lambda t: None}
        keep = {k: getattr(trg.trtrade, k) for k in fake}
        for k, f in fake.items():
            setattr(trg.trtrade, k, f)
        try:
            book = {"frozen": {"date": "2026-12-22", "ref": 669.19, "move": 8.1359}}
            _, sides = trg.move_inputs("QQQ", book, "2026-12-22", t0 + 700)
            band = vol._moves("QQQ", day, day, .4, "2026-12-22")["expected_range"]
        finally:
            for k, f in keep.items():
                setattr(trg.trtrade, k, f)
        self.assertEqual((sides["up"]["ref"], sides["up"]["move"]), (band["ref"], band["move"]))
        self.assertAlmostEqual(band["move"], 669.19 * .1818 / math.sqrt(252), places=2)
        self.assertEqual(book["frozen"]["by"], "expected_range")

    def test_missing_or_waiting(self):
        """Nguồn không có kỳ hạn (404) khác với lỗi tạm thời (429, quá giờ): ghi chú khác nhau, và chỉ lỗi tạm thời tải lại sớm."""
        day, a, b = dt.date(2026, 12, 22), dt.date(2026, 12, 23), dt.date(2027, 2, 19)
        ask, clock, asks = dt.datetime(2026, 12, 22, 10, 5, tzinfo=ET), [1000.0], []
        answers = {day: "bảng 0", a: gex.SourceError("trtrade1 báo lỗi 429"), b: gex.SourceError("trtrade1 báo lỗi 404", gone=True)}
        def one(ticker, exp, *_):
            asks.append(exp)
            if isinstance(answers[exp], Exception):
                raise answers[exp]
            return answers[exp]
        keep = gex.trtrade.one_expiry, gex.time.time
        gex.trtrade.one_expiry, gex.time.time = one, lambda: clock[0]
        try:
            got = gex._all_tables("THU", [day, a, b], day, ask)
            self.assertEqual(got, ["bảng 0", False, None])
            q = {"ticker": "THU", "want": 3, "gone": 1, "wait": 1}
            self.assertIn("chỉ có greek theo strike của 2/3", gex.lack_note(q))
            self.assertIn("đang tải thiếu 1 kỳ", gex.lack_note(q))
            self.assertNotIn("chỉ có", gex.lack_note({**q, "gone": 0}))
            self.assertIsNone(gex.lack_note({"ticker": "THU", "want": 3}))
            self.assertEqual(gex.coverage(q), {"expiries_have": 1, "expiries_want": 3, "expiries_waiting": 1})
            answers[a] = "bảng 1"
            asks.clear()
            self.assertEqual(gex._all_tables("THU", [day, a, b], day, ask), ["bảng 0", False, None])
            self.assertEqual(asks, [])  # chưa tới 20 giây
            clock[0] += 21
            gex._all_tables("THU", [day, a, b], day, ask)
            for _ in range(200):  # chờ luồng nền
                if not gex._busy:
                    break
                gex.time.sleep(.01)
            self.assertEqual(gex._all_tables("THU", [day, a, b], day, ask), ["bảng 0", "bảng 1", None])
            self.assertNotIn(b, asks)  # 404 sau 10:00 thì 30 phút mới hỏi lại
            self.assertIsNone(gex._table("THU", b, day, ask.replace(hour=9, minute=35), 600))
            gex._missing.clear()
            gex._table("THU", b, day, ask.replace(hour=9, minute=35), 600)
            self.assertEqual(gex._missing, {})  # trước 10:00 không nhớ
        finally:
            gex.trtrade.one_expiry, gex.time.time = keep
            gex._missing.clear()
            for k in [k for k in gex._tables if k[0] == "THU"]:
                del gex._tables[k]

    def test_grid_gives_levels(self):
        """Lưới mọi kỳ hạn phải gồm cả 0DTE của khung: cộng dồn chính các ô trả về thì ra đúng các mức trả về."""
        when = dt.datetime(2026, 12, 21, 10, 0, tzinfo=ET)
        day, far = when.date(), dt.date(2026, 12, 28)
        k = np.arange(660.0, 700.0)
        def book(e, oi):
            n = np.ones(len(k))
            return {"k": np.r_[k, k], "sign": np.r_[n, -n], "oi": np.r_[oi * n, oi * 1.1 * n], "vol": np.r_[n, n] * 0,
                    "iv": np.r_[n, n] * .2, "exp": np.r_[n, n] * e.toordinal(), "ratio": np.r_[n, n], "round": mark * np.r_[k % 5 == 0, k % 5 == 0]}
        mark = 1.0
        front, rest = book(day, 100.0), book(far, 50.0)
        full = {c: np.r_[front[c], rest[c]] for c in front}
        bars = [(when.timestamp() + 300 * j, 680.0, 680.5, 679.5, 680.0 + j) for j in range(3)]
        call = np.where(k == 685, 9e8, 1e6)
        frames = [(b[0] + 60, b[4], k, {"gex": (call, -np.where(k == 672, 8e8, 1e6))}, {}) for b in bars]
        q = {"spot": 682.0, "day": day, "at": when, "ticker": "QQQ", "want": 2}
        keep = gex._book, gex._frames, gex.trtrade.spots, gex.trtrade.bars, gex.far_ready
        gex.far_ready = lambda *a: rest_far
        rest_far = None
        gex._book = lambda t, scope, dead=True, session=None: (front, [day], when, dict(q)) if scope == "0dte" else (full, [day, far], when, dict(q))
        gex._frames = lambda *a: (frames, None)
        gex.trtrade.spots, gex.trtrade.bars = (lambda *a: []), (lambda *a: bars)
        try:
            d = gex.heat("QQQ", "all")
            for x in (front, full):
                x["round"] = x["round"] * 0
            plain = gex.heat("QQQ", "all")
            gex.trtrade.spots = lambda *a: [(b[0] + 60 * m, 680.0 + j) for j, b in enumerate(bars) for m in range(5)]
            priced, other = gex.heat("QQQ", "all"), gex.heat("SPY", "all")
            rest_far = 680.0, np.array([664.0, 690.0]), np.array([-4e9, 1e6])
            more, spy = gex.heat("QQQ", "all"), gex.heat("SPY", "all")
        finally:
            gex._book, gex._frames, gex.trtrade.spots, gex.trtrade.bars, gex.far_ready = keep
        total = np.cumsum(np.nan_to_num(np.array(d["grid"], float)), 0)
        for row, (_, up, dn), bar in zip(total, d["walls"], bars):
            a, b, _ = gex.heat_levels(np.array(d["strikes"]), row, bar[4])
            self.assertEqual((a, b), (up, dn))
        self.assertEqual((d["levels"]["call_walls"][0], d["levels"]["put_walls"][0]), (685.0, 672.0))
        for part in ("grid", "levels", "flips", "walls", "profile"):  # hiệu chỉnh strike tròn không được lọt vào Heat Tracker
            self.assertEqual(d[part], plain[part], part)
            self.assertEqual(priced[part], plain[part], part)  # bản ước lượng khối lượng không được đụng vào số chính
        self.assertEqual((plain["est"], other["est"]), (None, None))  # chưa có giá từng phút, hoặc mã chưa đo: không ước lượng
        self.assertEqual((len(priced["est"]["walls"]), len(priced["est"]["flips"])), (3, 3))
        for part in ("grid", "flips"):  # kỳ xa chỉ vào các wall
            self.assertEqual(more[part], plain[part], part)
        self.assertEqual([w[2][0] for w in more["walls"]], [664.0] * 3)
        self.assertEqual([w[2] for w in more["est"]["walls"]], [w[2] for w in more["walls"]])  # có kỳ xa: put wall không dùng ước lượng
        self.assertEqual(spy["walls"], other["walls"])  # mã chưa đo thì không cộng
        self.assertEqual([gex.NO_FAR in x["source_note"] for x in (priced, more, spy)], [True, False, False])

    def test_flip_leaves_a_turn_outside_the_window_at_once(self):
        """Chỗ đang theo còn gần giá thì chỗ mới phải đứng đủ 3 cột; đã ra ngoài 0,684% quanh giá thì nhảy ngay (34 phút sửa đúng, 0 phút sai, 20/11 tới 07/12)."""
        near, hold = np.array([678.0, 681.5]), []
        self.assertEqual([gex.follow_turn(near[:1], 680.0, hold, 3)] + [gex.follow_turn(near, 681.0, hold, 3) for _ in range(3)], [678.0, 678.0, 678.0, 681.5])
        far, hold = np.array([675.0, 681.5]), []
        self.assertEqual([gex.follow_turn(far[:1], 679.0, hold, 3), gex.follow_turn(far, 681.0, hold, 3)], [675.0, 681.5])

    def test_levels_follow_the_greek(self):
        """Mẫu đổi CR, PS, wall và flip theo greek (đọc 26/12/2026). DEX, VEX, CHEX cộng dồn chính lưới của mình, CHEX không đảo dấu,
        cả ở số chính lẫn ở bản ước lượng; GWAP est. chỉ của GEX. Số của GEX không phụ thuộc các greek kia."""
        when = dt.datetime(2026, 12, 21, 10, 0, tzinfo=ET)
        day, k = when.date(), np.arange(660.0, 700.0)
        n = np.ones(len(k))
        b = {"k": np.r_[k, k], "sign": np.r_[n, -n], "oi": np.r_[n, n] * 100, "vol": np.r_[n, n] * 0, "iv": np.r_[n, n] * .2,
             "exp": np.r_[n, n] * day.toordinal(), "ratio": np.r_[n, n], "round": np.r_[n, n] * 0}
        bars = [(when.timestamp() + 300 * j, 680.0, 680.5, 679.5, 680.0) for j in range(3)]
        frames = [(x[0] + 60, x[4], k, {"gex": (np.where(k == 685, 9e8, 1e6), -np.where(k == 672, 8e8, 1e6))}, {}) for x in bars]
        q, asked = {"spot": 680.0, "day": day, "at": when, "ticker": "QQQ", "want": 1}, []
        keep = gex._book, gex._frames, gex.trtrade.spots, gex.trtrade.bars, gex.far_ready
        gex.far_ready = lambda *a: asked.append(a)
        gex._book = lambda t, scope, dead=True, session=None: (b, [day], when, dict(q))
        gex._frames = lambda *a: (frames, None)
        gex.trtrade.spots, gex.trtrade.bars = (lambda *a: [(x[0] + 60 * m, 680.0) for x in bars for m in range(5)]), (lambda *a: bars)
        try:
            got = {g: gex.heat("QQQ", "all", greek=g) for g in ("dex", "vex", "chex")}
            self.assertEqual(len(asked), 3)  # bản ước lượng cần phần kỳ xa
            got["gex"] = gex.heat("QQQ", "all")
        finally:
            gex._book, gex._frames, gex.trtrade.spots, gex.trtrade.bars, gex.far_ready = keep
        for g, d in got.items():
            total = np.cumsum(np.nan_to_num(np.array(d["grid"], float)), 0)
            for row, (_, up, dn), bar in zip(total, d["walls"], bars):
                self.assertEqual((up, dn), gex.heat_levels(np.array(d["strikes"]), row, bar[4])[:2], g)
            self.assertEqual(d["levels"]["call_walls"][0], d["strikes"][int(np.argmax(total[-1]))], g)  # CR là strike dương nhất, cả ở CHEX
            self.assertEqual((d["gwaps_est"][-1][1] is not None, gex.GREEK_EST_NOTE.get(g, "-") in d["source_note"]), (g == "gex", g != "gex"), g)
            self.assertEqual(np.array(d["est"]["grid"]).shape, np.array(d["grid"]).shape, g)
            if g != "gex":
                for row, (_, up, dn), bar in zip(np.cumsum(np.array(d["est"]["grid"], float), 0), d["est"]["walls"], bars):
                    self.assertEqual((up, dn), gex.heat_levels(np.array(d["strikes"]), row, bar[4])[:2], g)
        self.assertEqual((got["gex"]["levels"]["call_walls"][0], got["gex"]["levels"]["put_walls"][0]), (685.0, 672.0))
        self.assertGreater(len({(d["levels"]["call_walls"][0], d["levels"]["put_walls"][0]) for d in got.values()}), 2)

    def test_far_part(self):
        """Phần kỳ xa = bản gộp trừ các kỳ trả riêng cùng mốc; mốc chưa có bản gộp thì sang mốc sau, thiếu một kỳ thì không dùng."""
        day, a = dt.date(2026, 12, 24), dt.date(2026, 12, 31)
        until, asks = dt.datetime(2026, 12, 24, 12, 0, tzinfo=ET), []
        def agg(path, ttl, **q):
            if path == "history":  # nguồn còn giữ phiên này
                return {"days": [{"date": day.isoformat(), "gex": True}]}
            asks.append(q["minute"])
            if q["minute"] < "09:45":
                raise gex.SourceError("trtrade1 báo lỗi 404", gone=True)
            return {"gex": {"expiry": "all", "ts": q["minute"], "spot": 680.0, "data": [[650, 0, 10.0, -100.0], [655, 0, 5.0, -5.0]]}}
        def one(ticker, e, d, ask, ttl):
            return (ask.timestamp(), 680.0, np.array([650.0]), {"gex": (np.array([4.0]), np.array([-30.0]))}) if e == a else lost
        keep = gex.trtrade._get, gex._table
        gex.trtrade._get, gex._table = agg, one
        try:
            lost = False
            self.assertIsNone(gex.far_part("THU", day, [day, a], until))
            self.assertEqual(asks, ["09:35", "09:40", "09:45"])
            lost = None  # nguồn không có kỳ này: vẫn nằm trong phần kỳ xa
            s, ks, net = gex.far_part("THU", day, [day, a], until)
            self.assertEqual((s, ks.tolist(), net.tolist()), (680.0, [650.0, 655.0], [-64.0, 0.0]))
            gex.far_part("THU", day, [day, a], until)
            self.assertEqual(asks[3:], ["09:45"])  # có rồi thì không hỏi nữa
            self.assertIsNone(gex.far_part("THU2", day, [day, a], until.replace(hour=9, minute=41)))  # không hỏi mốc chưa tới
        finally:
            gex.trtrade._get, gex._table = keep
            for box in (gex._far, gex._far_at):
                for k in [k for k in box if k[0].startswith("THU")]:
                    del box[k]

    def test_held_minutes(self):
        """Phút trtrade1 không chụp thì giữ số phút trước; trống lâu thì để trống; phút cuối không kéo dài thêm."""
        t = dt.datetime(2026, 12, 22, 9, 30, tzinfo=ET).timestamp()
        pts = [(t, 1.0), (t + 60, 2.0), (t + 180, 3.0), (t + 60 * 30, 4.0)]
        full, kept = gex.trtrade.held(pts)
        self.assertEqual(full, [(t, 1.0), (t + 60, 2.0), (t + 120, 2.0), (t + 180, 3.0), (t + 60 * 30, 4.0)])
        self.assertEqual(kept, [t + 120])
        got = gex.trtrade.bars(full, 1)
        self.assertEqual([b[0] for b in got], [x for x, _ in full])
        self.assertEqual(got[2][4], 3.0)  # cột giữ số vẫn đóng ở giá thật của phút kế tiếp

    def test_against_quantdecay(self):
        for day in ("16", "18", "21"):
            g = json.loads((self.ROOT / f"QQQ-2026-12-{day}-5m-gex.json").read_text(encoding="utf-8"))
            theirs = json.loads((self.ROOT / f"QQQ-2026-12-{day}-5m-levels.json").read_text(encoding="utf-8"))["rows"]
            ks, total, raw, ok = np.array(g["strikes"], float), 0.0, [], [0, 0, 0]
            for cell, (_, price, cr, ps, flip) in zip(g["gex"], theirs):
                total = total + np.nan_to_num(np.array(cell, float))
                up, dn, turn = gex.heat_levels(ks, total, price)
                raw.append(turn)
                f = gex.heat_flip(raw, price)
                ok[0] += up[0] == cr
                ok[1] += dn[0] == ps
                ok[2] += math.isnan(f) if flip is None else abs(f - flip) <= 0.05
            for name, n in zip(("CR", "PS", "flip"), ok):
                self.assertGreater(n / len(theirs), 0.95, f"{name} ngày {day}: {n}/{len(theirs)}")


class PastSessions(unittest.TestCase):
    """Replay phiên cũ: mỗi câu trả lời phải là số của đúng ngày được hỏi, ngày không có số thì báo lỗi chứ không lấy ngày khác."""
    DAYS = [dt.date(2026, 12, 16), dt.date(2026, 12, 17), dt.date(2026, 12, 18), dt.date(2026, 12, 21), dt.date(2026, 12, 22), dt.date(2026, 12, 23)]

    def source(self, **more):
        point = lambda t, d: [(dt.datetime.combine(d, dt.time(9, 30 + i), ET).timestamp(), 600.0 + d.day + i) for i in range(4)]
        return mock.patch.multiple(app.trtrade, session_day=lambda t: self.DAYS[-1], sessions=lambda t: self.DAYS, spots=point, **more)

    def test_api_passes_the_asked_day(self):
        with self.source(), mock.patch.dict(app._cache, clear=True), mock.patch.object(app.gex, "heat", side_effect=lambda *a: a) as heat, \
                mock.patch.object(app.eod, "levels", side_effect=lambda *a: a):
            ask = lambda path, day, **q: app.api(path, {"ticker": ["QQQ"], "session": [day], **{k: [v] for k, v in q.items()}})
            self.assertEqual(ask("/api/gex/heat", "2026-12-17", minutes="1")[-1], self.DAYS[1])
            self.assertEqual(ask("/api/gex/heat", "2026-12-18", minutes="1")[-1], self.DAYS[2])  # không lẫn cache giữa hai ngày
            self.assertIsNone(ask("/api/gex/heat", "2026-12-23", minutes="1")[-1])  # phiên mới nhất đi đúng đường thường
            self.assertIsNone(ask("/api/gex/heat", "", minutes="1")[-1])
            self.assertEqual(heat.call_count, 3)
            self.assertEqual(ask("/api/gex/eod", "2026-12-23")[-1], self.DAYS[-1])  # mức của lần đóng cửa trước ngày đó
            self.assertIsNone(ask("/api/gex/eod", "")[-1])
            for path in ("/api/gex/heat", "/api/gex/eod", "/api/bars"):
                with self.assertRaisesRegex(ValueError, "không có số của QQQ phiên 2026-12-07"):
                    ask(path, "2026-12-07")
            self.assertEqual(app.api("/api/sessions", {"ticker": ["QQQ"]})["days"][::5], ["2026-12-16", "2026-12-23"])

    def test_bars_stop_at_the_asked_day(self):
        with self.source(), mock.patch.dict(app._cache, clear=True):
            d = app.api("/api/bars", {"ticker": ["QQQ"], "interval": ["1m"], "session": ["2026-12-22"]})
        last = dt.datetime.fromtimestamp(d["rows"][-1][0], ET)
        self.assertEqual((len(d["rows"]), last.date(), last.hour, last.minute), (20, dt.date(2026, 12, 22), 9, 33))  # năm phiên, bốn phút mỗi phiên
        self.assertEqual((d["rows"][-1][4], d["session"], d["source"]), (625.0, "2026-12-22", "trtrade1"))

    def test_old_answers_are_dropped_from_memory(self):
        with mock.patch.dict(app._cache, clear=True):
            for i in range(app.CACHE_MOST + 5):
                app.cached(("thử", i), 60, lambda: i)
            self.assertEqual((len(app._cache), ("thử", 0) in app._cache, ("thử", app.CACHE_MOST + 4) in app._cache), (app.CACHE_MOST, False, True))

    def test_far_expiries_of_an_old_day_are_not_asked(self):
        """Nguồn không trả riêng kỳ xa của phiên đã qua; mỗi lần hỏi hụt mất hơn một giây nên bỏ qua luôn."""
        day, ask = self.DAYS[1], dt.datetime(2026, 12, 17, 15, 59, tzinfo=ET)
        with mock.patch.multiple(gex.trtrade, over=lambda d: True, one_expiry=mock.Mock(return_value="bảng")), mock.patch.dict(gex._missing, clear=True):
            self.assertIsNone(gex._table("QQQ", day + dt.timedelta(gex.ASK_DAYS + 1), day, ask, 600))
            gex.trtrade.one_expiry.assert_not_called()
            self.assertEqual(gex._table("QQQ", day + dt.timedelta(gex.ASK_DAYS), day, ask, 600), "bảng")

    def test_old_day_waits_for_the_far_part(self):
        """Khung 1m và 5m hỏi cùng lúc: chỉ tải một lần, và cả hai đều có số ngay lượt đầu, để CR, PS không đổi giữa lúc đang so."""
        asked, now = [], dt.datetime(2026, 12, 26, tzinfo=ET)
        def part(ticker, day, exps, until):
            asked.append(day); time.sleep(.05)
            gex._far[ticker, day] = ("phần kỳ xa", day)
            return gex._far[ticker, day]
        with self.source(), mock.patch.object(gex, "far_part", part), mock.patch.multiple(gex, _far={}, _far_wait={}, _far_job={}, _busy=set()), ThreadPoolExecutor(6) as ex:
            got = list(ex.map(lambda _: gex.far_ready("QQQ", self.DAYS[1], [], now), range(6)))
            self.assertEqual((got, asked), ([("phần kỳ xa", self.DAYS[1])] * 6, [self.DAYS[1]]))
            self.assertIsNone(gex.far_ready("QQQ", self.DAYS[-1], [], now))  # phiên mới nhất vẫn tải ở nền, không bắt chart chờ
            gex._far_job["QQQ", self.DAYS[-1]].join()

    def test_saved_tables_fill_a_day_the_source_dropped(self):
        """08 và 09/12/2026: nguồn đã bỏ, bảng của từng kỳ lấy từ ảnh trtrade1 muộn nhất đã lưu của chính ngày đó."""
        day, exp, other = self.DAYS[0], self.DAYS[1], self.DAYS[2]
        saved = {f"{m}|{exp}": {"ts": m, "spot": 650.0 + i, "rows": [[660, 1, -2, 3, -4], [655, 5, -6, 7, -8]]} for i, m in enumerate(("10:00", "15:50"))}
        with mock.patch.object(gex, "_saved_file", lambda t, d: saved if d == day else {}):
            at, spot, ks, got = gex._saved("QQQ", exp, day)
            self.assertEqual((dt.datetime.fromtimestamp(at, ET).strftime("%d %H:%M"), spot, ks.tolist()), ("16 15:50", 651.0, [655.0, 660.0]))
            self.assertEqual((got["gex"][0].tolist(), got["dex"][1].tolist()), ([5.0, 1.0], [-8.0, -4.0]))
            self.assertIsNone(gex._saved("QQQ", other, day))
            self.assertIsNone(gex._saved("QQQ", exp, self.DAYS[1]))


class NghiemThu(unittest.TestCase):
    """Bảng nghiệm thu trang Charts (tools/nghiem_thu.py)."""

    def point(self, day, ok, level="cr", part="heat"):
        from tools import nghiem_thu as n
        return n.Point(part, "1m", level, day, "10:00", 680.0, 680.0 if ok else 670.0, ok)

    def test_few_measurements_are_not_a_verdict(self):
        from tools import nghiem_thu as n
        days = ["2026-11-20", "2026-11-23", "2026-11-24"]
        self.assertEqual(n.verdict([self.point(d, True) for d in days for _ in range(6)]), "chưa kết luận")  # 18 lần
        self.assertEqual(n.verdict([self.point(d, True) for d in days[:2] for _ in range(50)]), "chưa kết luận")  # hai phiên
        self.assertEqual(n.verdict([self.point(d, True) for d in days for _ in range(7)]), "**đạt**")
        self.assertEqual(n.verdict([self.point(d, i > 0) for d in days for i in range(20)]), "**chưa đạt**")  # 57/60 = 95,0%, chưa trên 95%

    def test_used_sessions_never_enter_the_verdict_column(self):
        from tools import nghiem_thu as n
        points = [self.point("2026-12-15", False) for _ in range(30)] + [self.point(d, True) for d in ("2026-12-22", "2026-12-23", "2026-12-24") for _ in range(10)]
        row = n.table(points, [], [(None, "cr")])[2]
        self.assertIn("30/30 = 100,0%, 3 phiên | **đạt** | 0/30 = 0,0%, 1 phiên", row)
        self.assertTrue(n.used("eod", "2026-12-24", "rank") and not n.used("eod", "2026-12-24", "cr") and not n.used("exposure", "2026-11-20"))
        self.assertTrue(n.used("eod", "2026-12-07") and n.used("exposure", "2026-12-04"))

    def test_money_keeps_the_rounding_of_the_page(self):
        from tools import nghiem_thu as n
        self.assertEqual(n.money("−$1.29B")[0], -1290.0)
        self.assertAlmostEqual(n.money("−$1.29B")[1], 5.0)
        self.assertAlmostEqual(n.money("+$179K")[1], 0.0005)
        self.assertIsNone(n.money("—"))

    def table_file(self, folder, rows, key, name="QQQ-2026-12-24-cu.json", more=()):
        import json
        f = Path(folder) / name
        one = {"shown": "All expiries", "key": key, "labels": ["SPOT 681.00"], "rows": rows, "t0": "10:00:01", "t1": "10:00:03"}
        f.write_text(json.dumps({"lan_doc": [one, *more]}), encoding="utf-8")
        return f

    def test_level_outside_the_table_is_counted_apart_not_as_a_hit_or_miss(self):
        from tools import nghiem_thu as n
        import tempfile
        rows = [["679", "−$20.0M", "+$0", "−$20.0M"], ["680", "+$5.0M", "+$5.0M", "+$0"], ["685", "+$90.0M", "+$90.0M", "+$0"]]
        with tempfile.TemporaryDirectory() as d:
            got = {p.level: p for p in n.exposure_points(self.table_file(d, rows, "CALL RESISTANCE $685 PUT SUPPORT $600 GAMMA FLIP $679.80 GAMMA WALL $685 CALL RES 0DTE $680"))}
        self.assertEqual({k: p.ok for k, p in got.items()}, {"cr": True, "ps": None, "flip": True, "wall": True})
        self.assertEqual(n.count(list(got.values())), (3, 3, 1, 1))

    def test_a_tie_made_by_rounding_is_still_a_miss_but_says_why(self):
        from tools import nghiem_thu as n
        import tempfile
        rows = [["675", "−$1.00M", "+$0", "−$1.00M"], ["680", "+$1.29B", "+$1.29B", "+$0"], ["685", "+$1.29B", "+$1.29B", "+$0"]]
        with tempfile.TemporaryDirectory() as d:
            cr = n.exposure_points(self.table_file(d, rows, "CALL RESISTANCE $685 PUT SUPPORT $675 GAMMA FLIP — GAMMA WALL $685"))[0]
        self.assertEqual((cr.ours, cr.theirs, cr.ok, cr.note), (680.0, 685.0, False, n.TIE))

    def test_a_table_that_repeats_the_expiry_before_it_is_dropped(self):
        from tools import nghiem_thu as n
        import tempfile
        rows = [["679", "−$20.0M", "+$0", "−$20.0M"], ["685", "+$90.0M", "+$90.0M", "+$0"]]
        key = "CALL RESISTANCE $685 PUT SUPPORT $679 GAMMA FLIP — GAMMA WALL $685"
        again = {"shown": "4DTE · Dec 28", "key": "CALL RESISTANCE $690 PUT SUPPORT $670 GAMMA FLIP — GAMMA WALL $690", "labels": [], "rows": rows, "t0": "10:00:05", "t1": "10:00:06"}
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual([t["exp"] for t in n.read_tables(self.table_file(d, rows, key, more=[again]))], ["all"])
        self.assertEqual((n.expiry("8DTE · Jan 01", "2026-12-24"), n.expiry("0DTE · Dec 24", "2026-12-24")), ("2027-01-01", "2026-12-24"))

    def test_ranks_outside_the_table_are_skipped_and_the_rest_keep_their_order(self):
        from tools import nghiem_thu as n
        self.assertEqual(n.in_order([680.0, 685.0, 670.0], [600.0, 680.0, 670.0], {670.0, 680.0, 685.0}), ([(680.0, 680.0), (685.0, 670.0)], 1))
        self.assertEqual(n.in_order([680.0], [680.0, 670.0]), ([(680.0, 680.0), (None, 670.0)], 0))

    def test_random_points_are_fixed_and_only_from_minutes_the_web_has(self):
        from tools import nghiem_thu as n
        from unittest import mock
        blank = dict.fromkeys(n.cm.LEVELS)
        q = {f"10:{i:02d}": {**blank, "cr": 680.0} for i in range(60)} | {f"11:{i:02d}": blank for i in range(60)}
        with mock.patch.object(n.cm, "replay", return_value=q):
            got = n.draw("2026-12-08")
            self.assertEqual((len(got), got), (n.PER_DAY, n.draw("2026-12-08")))
            self.assertTrue(all(t.startswith("10:") for t in got))
            self.assertNotEqual(got, n.draw("2026-12-09"))

    def heat_rows(self):
        from tools import nghiem_thu as n
        lv = lambda **x: {**dict.fromkeys(n.cm.LEVELS), **x}
        return [("10:00", lv(cr=680.0, ps=650.0), lv(cr=680.0, ps=650.0), lv(cr=680.0, ps=650.0), None),
                ("10:01", lv(cr=680.0, ps=650.0, flip=670.0), lv(cr=700.0, cw2=680.0, ps=650.0, flip=670.2), lv(cr=683.0, ps=640.0, flip=671.0), None)]

    def test_share_skips_levels_the_web_did_not_show_but_counts_a_blank_flip(self):
        from tools import nghiem_thu as n
        rows = self.heat_rows()
        self.assertEqual([n.share(rows, 2, c) for c in ("cr", "ps", "flip", "cw2")], [(1, 2), (2, 2), (2, 2), (0, 0)])
        self.assertEqual(n.share(rows, 3, "flip"), (1, 2))
        self.assertEqual(n.share(rows, 4, "cr"), (0, 0))  # phiên không có lưới của web
        self.assertEqual([n.gap("cr", 680.0, 700.0), n.gap("flip", 670.0, None), n.gap("flip", 670.0, 671.0)], ["16 tới 35 điểm", "một bên trống", "tới 1 USD"])

    def test_heat_block_replaces_only_itself_in_the_document(self):
        from tools import nghiem_thu as n
        doc = "# T\n\nmở đầu\n\n## Bảng\n\nsố\n\n" + n.KEEP + "\n\ntay\n"
        once = n.place(doc, n.HEAT_FROM + "\nmột\n" + n.HEAT_TO)
        twice = n.place(once, n.HEAT_FROM + "\nhai\n" + n.HEAT_TO)
        self.assertEqual(twice, once.replace("một", "hai"))
        self.assertLess(once.index("mở đầu"), once.index("một"))
        self.assertLess(once.index("một"), once.index("## Bảng"))
        self.assertTrue(twice.endswith(n.KEEP + "\n\ntay\n"))

    def test_scores_quoted_from_the_server_notes(self):
        from tools import nghiem_thu as n
        got = n.noted()
        self.assertEqual(got["Mọi kỳ", "flip"], [6, 16])
        self.assertEqual(got["Từng kỳ sau 0DTE", "cr"], [56 + 29, 64 + 30])


if __name__ == "__main__":
    unittest.main()
