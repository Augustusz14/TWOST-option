"""Quy ước greek của mẫu và của trtrade1 (server/model.py), và phần kỳ xa của bảng Replay (gex.far_whole)."""
import datetime as dt
import unittest
from unittest import mock

import numpy as np

from server import gex, model
from server.base import ET, SourceError
from server.pricing import norm_cdf

S, K = 670.0, np.array([600.0, 650.0, 670.0, 690.0, 740.0])
DAY, A, B = dt.date(2026, 12, 17), dt.date(2026, 12, 18), dt.date(2026, 12, 24)


def delta(s, k, sign, t, iv, r):
    return norm_cdf((np.log(s / k) + r * t) / (iv * np.sqrt(t)) + iv * np.sqrt(t) / 2) - (sign < 0)


class Greeks(unittest.TestCase):
    def test_against_finite_differences(self):
        """Bốn greek đều là đạo hàm của delta: theo giá, chính nó, theo vol, theo thời gian."""
        for sign in (1.0, -1.0):
            for t, iv in ((25 / 24 / 365, .25), (38 / 365, .2)):
                g, d, v, c = model.greeks(S, K, np.full(5, sign), t, iv)
                f = lambda s=S, t=t, iv=iv: delta(s, K, sign, t, iv, model.RATE)
                np.testing.assert_allclose(d, 100 * S * f(), rtol=1e-9)
                np.testing.assert_allclose(g, sign * S * S * (f(S + .001) - f(S - .001)) / .002, rtol=1e-4, atol=1e-3)
                np.testing.assert_allclose(v, S * (f(iv=iv + 1e-5) - f(iv=iv - 1e-5)) / 2e-5, rtol=1e-4, atol=1e-3)
                np.testing.assert_allclose(c, 100 * (f(t=t - 1e-7) - f(t=t + 1e-7)) / 2e-7 / 365, rtol=1e-3, atol=1e-3)

    def test_solve_gives_back_oi_and_iv(self):
        t, iv, oi = 8 / 365, np.array([.34, .24, .2, .18, .22]), np.array([900.0, 4e3, 7e3, 5e3, 3e3])
        for sign in (1.0, -1.0):
            g, d = model.greeks(S, K, np.full(5, sign), t, iv, 0.0)[:2] * oi
            n, got = model.solve(np.full(5, sign), K, S, t, g, d, iv * 1.05)
            ok = np.isfinite(n)
            self.assertGreaterEqual(ok.sum(), 4)
            np.testing.assert_allclose(n[ok], oi[ok], rtol=.01)
            np.testing.assert_allclose(got[ok], iv[ok], rtol=.02)  # nội suy trên lưới IV: trong tiền lệch tới 1%, mà bên trong tiền không được dùng làm IV
        self.assertTrue(np.isnan(model.solve(np.ones(5), K, S, t, np.zeros(5), np.zeros(5), iv)[0]).all())  # nguồn không có số thì không bịa

    def test_one_iv_per_strike_from_the_out_of_the_money_side(self):
        call, put = np.full(5, .2), np.full(5, .3)
        got = model.table_iv(K, S, 30 / 365, call, put)
        self.assertTrue((got[K > S] < .25).all() and (got[K <= S] > .25).all())


class NearPart(unittest.TestCase):
    """Bản gộp kỳ xa trộn kỳ 60 ngày và kỳ 270 ngày; mẫu chỉ cộng kỳ tới 120 ngày."""
    ks, prior = np.arange(560.0, 781.0, 5.0), dt.date(2026, 12, 21)
    near, far = dt.date(2027, 2, 19), dt.date(2027, 9, 17)

    def run_it(self, a, b, smiles=None):
        at, flat = dt.datetime(2026, 12, 21, 9, 40, tzinfo=ET), (np.array([400.0, 900.0]), np.array([.2, .2]))
        def side(e, sign, n):
            t = (dt.datetime.combine(e, dt.time(16), ET) - at).total_seconds() / model.YEAR_S
            return model.greeks(S, self.ks, np.full(len(self.ks), sign), t, .2, 0.0)[:2] * n
        parts = [side(self.near, x, a) + side(self.far, x, b) for x in (1.0, -1.0)]
        sides = {g: (parts[0][i], parts[1][i]) for i, g in enumerate(("gex", "dex"))}
        return model.near_part(self.ks, S, at, sides, {self.near: flat, self.far: flat} if smiles is None else smiles, self.prior, S)

    def test_keeps_only_the_near_expiries(self):
        t = (dt.datetime.combine(self.near, dt.time(17), ET) - dt.datetime.combine(self.prior, dt.time(16), ET)).total_seconds() / model.YEAR_S
        mid = np.abs(self.ks / S - 1) < model.DEEP
        want = model.greeks(S, self.ks, np.ones(len(self.ks)), t, .2)[0][mid].sum() * 1000
        share = [self.run_it(a, b)["gex"][0][mid].sum() / want for a, b in ((1000, 0), (1000, 1000), (0, 1000))]
        self.assertGreater(share[0], .85)
        self.assertTrue(.7 < share[1] < 1.45, share)
        self.assertLess(share[2], .45)

    def test_shape(self):
        got = self.run_it(1000, 500)
        self.assertEqual(set(got), set(model.GREEKS))
        self.assertTrue((got["gex"][0] >= 0).all() and (got["gex"][1] <= 0).all())
        self.assertIsNone(self.run_it(1000, 500, smiles={self.far: (self.ks, self.ks * 0 + .2)}))  # không có mặt IV kỳ gần thì không đoán


class FarWhole(unittest.TestCase):
    """Phần kỳ xa của một phiên đã đóng: chỉ nhận mốc có ĐỦ bảng riêng của mọi kỳ, 0DTE lấy khung cùng phút với bản gộp."""

    def run_it(self, table, tries=1, frames=(), get=None):
        self.asked, stamp = [], lambda d, m: dt.datetime.combine(d, dt.time.fromisoformat(m), ET).timestamp()
        def agg(path, ttl, **q):
            self.asked.append(q["minute"])
            return {n: {"expiry": "all", "ts": q["minute"], "spot": S, "data": [[650, 0, 10.0, -100.0], [655, 0, 5.0, -5.0]]} for n in ("gex", "dex")}
        with mock.patch.multiple(gex, _whole={}, _whole_at={}, _table=table, _dropped=lambda *a: False), \
                mock.patch.multiple(gex.trtrade, _get=get or agg, _stamp=stamp, frames=lambda *a: list(frames)):
            for _ in range(tries):
                got = gex.far_whole("THU", DAY, [DAY, A, B])
            return got

    @staticmethod
    def table(ask, put=-30.0):
        return ask.timestamp(), S, np.array([650.0]), {g: (np.array([1.0]), np.array([put])) for g in ("gex", "dex")}

    def test_waits_for_every_expiry(self):
        """17/12/2026 lúc 09:35 nguồn chưa trả đủ kỳ: kỳ thiếu nằm lại trong phần gộp thì bị cộng hai lần."""
        late = lambda t, e, d, ask, ttl: None if e == B and ask.time() < dt.time(9, 50) else self.table(ask)
        s, ks, sides, at = self.run_it(late)
        self.assertEqual((dt.datetime.fromtimestamp(at, ET).time(), ks.tolist(), sides["gex"][1].tolist()), (dt.time(9, 55), [650.0, 655.0], [-10.0, -5.0]))  # kỳ B có từ 09:50; đã biết còn thiếu thì 15 phút hỏi một lần
        self.assertIsNone(self.run_it(lambda t, e, d, ask, ttl: None if e == B else self.table(ask), tries=20))  # cả phiên không đủ thì không có, không lấy số thiếu
        n = len(self.asked)
        self.assertLessEqual(n, 40)

    def test_temporary_error_is_not_an_answer(self):
        self.assertIsNone(self.run_it(lambda t, e, d, ask, ttl: False if e == B else self.table(ask)))
        def down(*a, **q):
            raise SourceError("quá tải")
        self.assertIsNone(self.run_it(lambda t, e, d, ask, ttl: self.table(ask), get=down))

    def test_0dte_from_the_same_minute(self):
        """11/12/2026: bảng 0DTE 09:40 trừ vào bản gộp 09:38, giá lệch 0,55 USD, đưa Put Support từ 640 xuống 620."""
        nine = dt.datetime.combine(DAY, dt.time(9, 35), ET)
        full = lambda t, e, d, ask, ttl: self.table(ask)
        frames = [self.table(nine - dt.timedelta(minutes=5), -99.0) + ({},), self.table(nine, -20.0) + ({},)]
        self.assertEqual(self.run_it(full, frames=frames)[2]["gex"][1].tolist(), [-20.0, -5.0])
        self.assertEqual(self.run_it(full, frames=frames[:1])[2]["gex"][1].tolist(), [-10.0, -5.0])  # khung cách quá 90 giây thì giữ bảng cũ


class Book(unittest.TestCase):
    """Bảng Replay và Heat Tracker dùng chung gex._book, nhưng chỉ bảng Replay giải OI, IV theo cách của mẫu (exact=True)."""

    def run_it(self, **more):
        ks, t = np.arange(640.0, 701.0, 5.0), 7 / 365
        side = lambda sign, i: model.greeks(S, ks, np.full(len(ks), sign), t, .2, 0.0)[i] * 1e3
        frame = dt.datetime.combine(DAY, dt.time(16), ET).timestamp(), S, ks, {g: (side(1.0, i), side(-1.0, i)) for i, g in enumerate(("gex", "dex"))}
        solve = mock.Mock(side_effect=model.solve)
        with mock.patch.multiple(gex, now=lambda *a: {"day": DAY, "at": None}, _own_frame=lambda *a: frame, _all_tables=lambda t, exps, *a: [frame] * len(exps)), \
                mock.patch.object(gex.trtrade, "session_surface", lambda *a: {"points": {e: (ks, ks * 0 + .25) for e in (DAY, B)}}), mock.patch.object(model, "solve", solve):
            return gex._book("QQQ", "all", session=DAY, **more)[0], solve.call_count

    def test_only_the_replay_table_solves_each_contract(self):
        """26/12/2026: tham số trùng tên với một biến trong hàm, nên Heat Tracker của mọi phiên cũ cũng bị giải theo cách mới (22/12: PS từ 61% còn 29%)."""
        plain, asked = self.run_it()
        self.assertEqual((asked, set(plain["iv"])), (0, {.25}))  # IV của mặt IV, không giải lại
        exact, asked = self.run_it(exact=True)
        self.assertEqual(asked, 4)  # hai kỳ, call và put
        near = (exact["exp"] == B.toordinal()) & (np.abs(exact["k"] / S - 1) < .03)
        self.assertTrue((np.abs(exact["iv"][near] - .25) > .01).all())


if __name__ == "__main__":
    unittest.main()
