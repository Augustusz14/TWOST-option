"""Trade plan (tools/trade_plan): định nghĩa trigger, cách chấm, chia phiên và nội dung plan. Không gọi mạng, không cần số đã lưu."""
import random
import unittest
from unittest import mock

from tools.trade_plan import data as D, loop, plan, score as S, triggers as T


def clock(n, start=570):
    return [f"{(start + i) // 60:02d}:{(start + i) % 60:02d}" for i in range(n)]


def made(price, levels, net=1., close="16:00", day="2026-12-22", chex=None):
    n = len(price)
    full = {k: v if isinstance(v, list) else [v] * n for k, v in levels.items()}
    return dict(ticker="QQQ", day=day, set="tr-chot", close=close, minutes=clock(n), price=price, levels=full, net=[net] * n, chex=chex)


def walk(seed, n=390, step=.0004, at=100.):
    rnd, out = random.Random(seed), [at]
    for _ in range(n - 1):
        out.append(out[-1] * (1 + rnd.gauss(0, step)))
    return out


def event(code="PS-giu", day="2026-12-22", result=1, minute="10:30", **k):
    return {"ticker": "QQQ", "day": day, "set": "tr-chot", "code": code, "kind": code.split("-", 1)[1], "level": code.split("-")[0], "at": 100., "minute": minute,
            "price": 100., "way": 1, "result": result, "end": minute, "nth": 1, "regime": True, "middle": True, "pair": False, **k}


class Outcomes(unittest.TestCase):
    def test_first_side_reached_decides(self):
        self.assertEqual(T.outcomes([100, 100.1, 100.16, 99])[0], (1, -1, 2))
        self.assertEqual(T.outcomes([100, 99.9, 99.84, 101])[0], (-1, 1, 2))

    def test_timeout_and_end_of_session(self):
        self.assertEqual(T.outcomes([100] * 200)[0], (0, 0, 60))
        self.assertEqual(T.outcomes([100] * 10)[4], (0, 0, 9))
        self.assertEqual(T.outcomes([100] * 61 + [101])[0], (0, 0, 60))  # phút 61 mới tới thì đã hết giờ

    def test_locked_numbers(self):
        """Cách chấm đã khoá ở specs/007-trade-plan/spec.md. Đổi số ở đây là đổi định nghĩa "đúng"."""
        self.assertEqual((T.MOVE, T.WAIT, S.GOAL, S.ENOUGH, S.TUNE), (.0015, 60, .70, 10, ("2026-12-07", "2026-12-21")))


class Triggers(unittest.TestCase):
    def test_touch_needs_distance_first(self):
        self.assertEqual(T.touches([100.05, 100.02, 100], [100] * 3, 1), [])
        self.assertEqual(T.touches([100.2, 100.1, 100.02, 100, 100.2, 100], [100] * 6, 1), [2, 5])
        self.assertEqual(T.touches([99.8, 99.98], [100] * 2, -1), [1])

    def test_touch_restarts_when_level_jumps(self):
        self.assertEqual(T.touches([100.2, 101.02, 101], [100, 101, 101], 1), [])

    def test_turn_after_touch(self):
        self.assertEqual(T.turns([100.2, 100, 100.02, 100.06], [100] * 4, 1), [3])
        self.assertEqual(T.turns([100.2, 100, 99.8, 100.06], [100] * 4, 1), [])  # đã thủng rồi mới quay lại

    def test_break_then_reclaim(self):
        price = [100.2] + [99.8] * 5 + [100.2] * 5
        self.assertEqual(T.breaks(price, [100] * 11, 1), ([5], [10]))
        self.assertEqual(T.breaks([100.2] + [99.8] * 4 + [100.2], [100] * 6, 1), ([], []))

    def test_break_needs_right_side_first(self):
        self.assertEqual(T.breaks([99.8] * 20, [100] * 20, 1), ([], []))

    def test_failed_retest(self):
        price = [100.2] + [99.8] * 5 + [99.98, 99.99, 99.94]
        self.assertEqual(T.retests(price, [100] * 9, 1, [5]), [8])
        self.assertEqual(T.retests([100.2] + [99.8] * 5 + [99.98, 100.2, 99.9], [100] * 9, 1, [5]), [])  # đã lấy lại được

    def test_flip_cross(self):
        self.assertEqual(T.crossings([99.9] * 4 + [100.1] * 4, [100] * 8), ([6], []))
        self.assertEqual(T.crossings([100.1] * 4 + [99.9] * 4, [100] * 8), ([], [6]))

    def test_level_rolls_with_price(self):
        self.assertEqual(T.rolls([102] * 10, [100] * 3 + [101] * 7, 1), [7])
        self.assertEqual(T.rolls([102] * 10, [101] * 3 + [100] * 7, 1), [])

    def test_pull_only_at_set_times(self):
        s = made([100.] * 390, {"GW": 100.4})
        self.assertEqual([(e[0], e[3], s["minutes"][e[4]]) for e in T.find(s)], [("GW-hut", 1, "10:30"), ("GW-hut", 1, "12:00"), ("GW-hut", 1, "14:00")])
        s = made([100.] * 210, {"GW": 99.6}, close="13:00")
        self.assertEqual([(e[3], s["minutes"][e[4]]) for e in T.find(s)], [(-1, "11:00")])
        self.assertEqual(T.find(made([100.] * 390, {"GW": 102.})), [])

    def test_no_look_ahead(self):
        """Cắt cụt phiên ở bất kỳ phút nào thì các lần báo trước phút đó vẫn y nguyên."""
        for seed in range(6):
            price = walk(seed)
            s = made(price, {"PS": 99.6, "CR": [100.4] * 150 + [100.2] * 240, "FLIP": [100 + i / 4000 for i in range(390)], "GW": 100.5},
                     chex=[1.] * 390)
            whole = T.find(s)
            for cut in (40, 151, 233, 300):
                part = {**s, "minutes": s["minutes"][:cut], "price": price[:cut], "levels": {k: v[:cut] for k, v in s["levels"].items()},
                        "net": s["net"][:cut], "chex": s["chex"][:cut]}
                self.assertEqual(sorted(T.find(part)), sorted(e for e in whole if e[4] < cut))

    def test_same_trigger_never_overlaps(self):
        for seed in range(6):
            busy = {}
            for e in T.events(made(walk(seed), {"PS": 99.8, "CR": 100.2, "FLIP": 100.})):
                self.assertGreater(e["minute"], busy.get(e["code"], ""))
                busy[e["code"]] = e["end"]

    def test_regime_follows_gex_sign(self):
        price = [100.3, 100.2, 100.] + [100.3] * 20
        for net, want in ((1., True), (-1., False), (None, None)):
            e = next(e for e in T.events(made(price, {"PS": 100.}, net)) if e["code"] == "PS-giu")
            self.assertEqual(e["regime"], want)


class Scoring(unittest.TestCase):
    def test_tally_leaves_timeouts_out_of_rate(self):
        t = S.tally([event(result=r) for r in (1, 1, 1, -1, 0, 0)])
        self.assertEqual((t["dung"], t["sai"], t["het_gio"], t["ty_le"]), (3, 1, 2, .75))

    def test_wilson(self):
        low, high = S.wilson(7, 10)
        self.assertAlmostEqual(low, .3968, 3)
        self.assertAlmostEqual(high, .8922, 3)
        self.assertIsNone(S.wilson(0, 0))

    def test_verdict_needs_count_rate_and_margin(self):
        t = lambda k, n: S.tally([event(result=1)] * k + [event(result=-1)] * (n - k))
        self.assertEqual(S.verdict(t(9, 9), .5), "chưa đủ mẫu")
        self.assertEqual(S.verdict(t(6, 10), .3), "không đạt")
        self.assertEqual(S.verdict(t(7, 10), .5), "không đạt: chưa hơn mức giả rõ ràng")
        self.assertEqual(S.verdict(t(9, 10), .5), "đạt")

    def test_pick_uses_lower_bound_and_minimum(self):
        self.assertEqual(S.pick([event(result=1, nth=1)] * 5 + [event(result=-1, nth=2)] * 5), "moi-lan")  # lọc còn 5 lần thì không xét
        self.assertEqual(S.pick([event(result=1, nth=1)] * 8 + [event(result=-1, nth=2)] * 8), "lan-dau")

    def test_split_and_board(self):
        real = [event(day="2026-12-15", result=1)] * 3 + [event(day="2026-12-22", result=-1)] * 2
        row = next(r for r in S.board({"tr-chot": (real, [], [])}, {}) if r["ma"] == "PS-giu")
        self.assertEqual((row["chinh"]["dung"], row["chinh"]["sai"], row["rieng"]["dung"], row["rieng"]["sai"]), (3, 0, 0, 2))
        self.assertEqual([S.tuning(d) for d in ("2026-12-04", "2026-12-07", "2026-12-21", "2026-12-22")], [False, True, True, False])

    def test_ruling_out_needs_enough(self):
        rows = lambda n: next(r for r in S.board({"tr-chot": ([event(result=-1, minute=f"10:{i:02d}") for i in range(n)], [], [])}, {}) if r["ma"] == "PS-giu")
        self.assertFalse(rows(3)["loai_70"])
        self.assertTrue(rows(12)["loai_70"])

    def test_pooled_row_counts_same_strike_once(self):
        twins = [event("PS-giu"), event("PS0-giu"), event("PS0-giu", minute="11:30")]
        self.assertEqual(len(S.once(twins)), 2)

    def test_fake_levels_repeat_exactly(self):
        s = made(walk(3), {"PS": 99.8, "CR": 100.2})
        self.assertEqual(S.fake([s], 5), S.fake([s], 5))
        far = S.moved(s, .01)
        self.assertAlmostEqual(far["levels"]["PS"][0], 100.798)
        self.assertEqual(far["price"], s["price"])

    def test_locked_rules_file(self):
        law = S.rules()
        self.assertEqual(set(law["bo"]), set(D.SETS))
        for codes in law["bo"].values():
            for x in codes.values():
                self.assertIn(x["dieu_kien"], T.FILTERS)
                self.assertTrue(x.get("nguong") is None or x["nguong"] in loop.GRID)

    def test_own_limits_apply_to_that_trigger_only(self):
        s, tight = made(walk(5), {"FLIP": 100., "PS": 99.8}), {"near": .0003, "arm": .001, "past": .0005, "hold": 3, "cross": .0005, "cross_hold": 1}
        plain, own = T.events(s), S.signals(s, law={"FLIP-cat-len": {"dieu_kien": "moi-lan", "nguong": tight}})
        bare = lambda es: [{k: v for k, v in e.items() if k not in ("chi_gop", "rieng_nguong")} for e in es]
        self.assertEqual(plain, bare(e for e in own if not e.get("rieng_nguong")))
        self.assertEqual([e for e in T.events(s, **tight) if e["code"] == "FLIP-cat-len"], bare(e for e in own if e.get("rieng_nguong")))
        self.assertTrue(all(e.get("chi_gop") for e in own if e["code"] == "FLIP-cat-len" and not e.get("rieng_nguong")))

    def test_pooled_row_uses_first_limits_only(self):
        real = [event("PS-giu", result=1, rieng_nguong=True)] * 4 + [event("PS-giu", result=-1, chi_gop=True)]
        rows = {r["ma"]: r for r in S.board({"tr-chot": (real, [], [])}, {})}
        self.assertEqual((rows["PS-giu"]["rieng"]["dung"], rows["PS-giu"]["rieng"]["sai"]), (4, 0))
        self.assertEqual([(rows[k]["tat_ca"]["dung"], rows[k]["tat_ca"]["sai"]) for k in ("PS-giu", "*-giu")], [(0, 1), (0, 1)])


class Calendar(unittest.TestCase):
    def test_previous_session_skips_holidays(self):
        for day, old in (("2026-12-28", "2026-12-24"), ("2026-12-24", "2026-12-23"), ("2026-11-27", "2026-11-25"), ("2026-12-21", "2026-12-18")):
            self.assertEqual(D.previous(day), old)

    def test_early_close(self):
        self.assertEqual((D.close_time("2026-12-24"), D.close_time("2026-12-23")), ("13:00", "16:00"))

    def test_unfinished_session_has_no_closing_levels(self):
        half = [{"minute": m, "spot": 100.} for m in clock(60)]
        with mock.patch.object(D, "frames", return_value=half), mock.patch.object(D, "OUT", D.OUT / "khong-co"):
            D.closing.cache_clear()
            self.assertIn("mới tới 10:29", D.closing("QQQ", "2026-12-23")["loi"])
        D.closing.cache_clear()


class Plan(unittest.TestCase):
    CLOSE = {"CR": 101., "PS": 99., "FLIP": None, "GW": 101., "CR0": 101., "PS0": 90., "FLIP0": 99.5, "GW0": 101., "spot": 100., "ky": 11, "net": 2e9, "net0": 1e9,
             "iv": .16, "iv_ky": "2026-12-24", "iv30": .18, "iv_rank": None, "gio": "15:59"}

    def make(self, close=None, after=None, rows=(), early=100.1):
        real = list(rows) or [event("PS-giu", "2026-12-15"), event("CR-thung", "2026-12-15", -1)]
        with mock.patch.object(D, "closing", return_value=close or self.CLOSE), mock.patch.object(D, "early_price", return_value=early), \
                mock.patch.object(D, "session", return_value=after), mock.patch.object(S, "collect", return_value={"tr-chot": (real, [], [])}) as c:
            p = plan.build("QQQ", "2026-12-24")
        self.assertEqual(c.call_args.kwargs["before"], "2026-12-24")  # điểm của chính phiên này không được lọt vào plan
        return p

    def test_every_edge_has_both_sides(self):
        p = self.make()
        edges = [s for s in p["kich_ban"] if s["vai"] in ("hỗ trợ", "kháng cự")]
        self.assertLessEqual({101., 99.}, {s["gia"] for s in edges})
        for s in edges:
            self.assertEqual([x["kieu"] for x in s["giu"]], ["giu", "bat", "lay-lai"])
            self.assertEqual([x["kieu"] for x in s["thung"]], ["thung", "hoi-lai"])
            self.assertNotEqual(s["giu"][0]["huong"], s["thung"][0]["huong"])

    def test_marks_are_equal_distance(self):
        for s in self.make()["kich_ban"]:
            for x in s["giu"] + s["thung"]:
                if x["gia_vao_uoc"]:
                    up = 1 if x["huong"] == "lên" else -1
                    self.assertAlmostEqual(x["moc_dung"], x["gia_vao_uoc"] * (1 + up * T.MOVE), delta=.011)
                    self.assertAlmostEqual(x["moc_sai"], x["gia_vao_uoc"] * (1 - up * T.MOVE), delta=.011)

    def test_scenario_text_matches_trigger(self):
        """Giá ghi trong plan phải đúng là giá làm trigger báo."""
        hold, lose = plan.edge(100., 1)
        self.assertEqual(hold[0]["bao_khi"], "đã ở >= 100.15, rồi xuống <= 100.03")
        self.assertEqual(T.touches([100.16, 100.02], [100.] * 2, 1), [1])
        self.assertEqual(lose[0]["bao_khi"], "nằm <= 99.90 trong 5 phút liền")
        self.assertEqual(T.breaks([100.1] + [99.89] * 5, [100.] * 6, 1)[0], [5])
        hold, lose = plan.edge(100., -1)
        self.assertEqual(hold[0]["bao_khi"], "đã ở <= 99.85, rồi lên >= 99.97")
        self.assertEqual(lose[0]["bao_khi"], "nằm >= 100.10 trong 5 phút liền")

    def test_far_level_stays_in_table_only(self):
        p = self.make()
        self.assertIn("PS0", [m["ma"] for m in p["muc"]])
        self.assertNotIn("PS0", [k for s in p["kich_ban"] for k in s["ma"]])

    def test_missing_numbers_are_named(self):
        p = self.make({**self.CLOSE, "CR": None, "PS": None, "GW": None, "net": None, "ky": 1}, early=None)
        text = " ".join(p["nguon"]["thieu"])
        for word in ("Call Resistance", "Gamma Flip", "IV Rank", "09:00"):
            self.assertIn(word, text)
        self.assertIn("không có; riêng 0DTE", plan.markdown(p))

    def test_text_gives_counts_and_no_advice(self):
        text = plan.markdown(self.make())
        for word in ("chưa trigger nào", "Phiên để riêng", "Giới hạn", "Không phải lời khuyên mua bán", "Chưa có giá của phiên này"):
            self.assertIn(word, text)
        for word in ("nên mua", "nên bán", "khuyến nghị", "vào lệnh", "chắc chắn", "lợi nhuận"):
            self.assertNotIn(word, text.lower())

    def test_review_lists_what_fired(self):
        s = made([100.6, 100.4, 100.] + [100.3] * 100, {"PS": 100., "EMU": 101., "EML": 98.})
        text = plan.markdown(self.make(after=s))
        self.assertIn("| 09:32 | `PS-giu` | 100.00 | 100.00 | lên | đúng | 09:33 |", text)

    def test_no_levels_stops_with_reason(self):
        with mock.patch.object(D, "closing", return_value=None), self.assertRaises(SystemExit) as e:
            plan.build("QQQ", "2026-12-24")
        self.assertIn("2026-12-23", str(e.exception))


if __name__ == "__main__":
    unittest.main()
