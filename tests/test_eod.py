"""EOD levels (server/eod.py): quy tắc chọn mức, cộng kỳ, và cách báo khi nguồn thiếu số. Không gọi mạng."""
import datetime as dt
import json
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from server import app, eod
from server.base import ET, SourceError

DAY, NEXT = dt.date(2026, 12, 18), dt.date(2026, 12, 21)
A = lambda *v: np.array(v, float)


def table(ks, net):
    """Bảng một kỳ: GEX ròng cho sẵn, tách call dương và put âm; greek khác để bằng 0."""
    net = np.array(net, float)
    zero = np.zeros(len(net))
    return A(*ks), {g: (np.maximum(net, 0), np.minimum(net, 0)) if g == "gex" else (zero, zero) for g in eod.GREEKS}


def stamp(h, m, day=DAY):
    return dt.datetime.combine(day, dt.time(h, m), ET).timestamp()


class Marks(unittest.TestCase):
    def test_levels_ignore_the_side_of_price(self):
        """CR nằm dưới giá và PS nằm trên giá vẫn được nhận, như mẫu phiên 11/12."""
        m = eod.marks(A(639, 640, 641), A(5, -9, 2), 640.2)
        self.assertEqual((m["call_resistance"], m["put_support"], m["gamma_wall"]), (639.0, 640.0, 640.0))

    def test_flip_takes_both_directions_inside_the_window(self):
        self.assertEqual(eod.flip(A(670, 671), A(-1, 1), 670.6), 670.5)
        self.assertEqual(eod.flip(A(670, 671), A(1, -1), 670.6), 670.5)
        self.assertIsNone(eod.flip(A(660, 661), A(-1, 1), 670.0))  # cách giá hơn 0,684%
        self.assertIsNone(eod.flip(A(670, 671), A(1, 1), 670.6))

    def test_flip_skips_empty_strikes(self):
        """Strike không có hợp đồng (bằng 0) không phải là chỗ đổi dấu."""
        self.assertEqual(eod.flip(A(669, 670, 671), A(-2, 0, 2), 670.0), 670.0)

    def test_one_sided_or_empty(self):
        self.assertIsNone(eod.marks(A(1, 2), A(3, 4), 2)["put_support"])
        # Delta như Gamma, không giới hạn phía giá (mẫu, đóng cửa 22/12: CR 650 dưới giá, PS 715 trên giá)
        m = eod.marks(A(650, 670, 715), A(9, 2, -20), 675, "dex")
        self.assertEqual((m["call_resistance"], m["put_support"], m["gamma_wall"]), (650, 715, 715))
        self.assertEqual(set(eod.marks(A(), A(), 2).values()), {None})
        self.assertEqual(set(eod.marks(A(1, 2), A(0, 0), 2).values()), {None})

    def test_ranks_by_size_without_zeros(self):
        self.assertEqual(eod.ranks(A(1, 2, 3, 4), A(1, -5, 0, 3)), [2.0, 4.0, 1.0])
        self.assertEqual(eod.ranks(A(1, 2, 3, 4), A(1, -5, 0, 3), most=2), [2.0, 4.0])

    def test_ranks_skip_named_levels_and_stop_at_ten(self):
        """Mẫu: Γ-1 là strike lớn nhất SAU khi bỏ CR và PS mọi kỳ, và chỉ có mười hạng."""
        self.assertEqual(eod.ranks(A(1, 2, 3, 4), A(1, -5, 2, 3), {2.0, 4.0}), [3.0, 1.0])
        self.assertEqual(len(eod.ranks(np.arange(30.0), np.arange(1.0, 31), {29.0})), 10)
        self.assertEqual(eod.ranks(np.arange(30.0), np.arange(1.0, 31), {29.0})[0], 28.0)

    def test_total_adds_by_strike(self):
        ks, net = eod.total([(A(1, 2), A(10, 20)), (A(2, 3), A(-5, 7))])
        self.assertEqual((ks.tolist(), net.tolist()), ([1, 2, 3], [10, 15, 7]))


class Levels(unittest.TestCase):
    """Phiên 21/12 lấy ảnh cuối của 18/12: 0DTE là kỳ 18/12 đã đáo hạn, không phải kỳ 21/12."""

    def run_levels(self, expiries, last=(15, 59), ticker="QQQ", bad=None, newest=NEXT, shut=False):
        k0, t0 = table((664, 670, 680), (-40, 10, 50))
        frames = [(stamp(10, 0), 1.0, A(1), {}, {}), (stamp(*last), 677.45, k0, t0, {})]

        def one(_ticker, e, day, when):
            self.assertEqual((day, when.time()), (DAY, dt.time(15, 59)))
            if bad and e in bad:
                raise bad[e]
            return stamp(15, 59), 677.0, *expiries[e]

        every = [DAY, *expiries, *(bad or {}), DAY + dt.timedelta(200)]
        zero = lambda t, d: (k0, t0["gex"][0] + t0["gex"][1])
        with mock.patch.multiple(eod, expired=zero, shut=lambda d: shut), mock.patch.multiple(eod.trtrade, session_day=lambda t: newest, sessions=lambda t: [dt.date(2026, 12, 17), DAY, NEXT],
                                 frames=lambda t, d: frames, one_expiry=one, surface=lambda t, d: {"points": dict.fromkeys(sorted(every))}):
            return eod.levels(ticker)

    def test_uses_previous_close(self):
        r = self.run_levels({NEXT: table((630, 670, 680), (-90, 70, 5))})
        self.assertEqual((r["session"], r["date"], r["close"]), ("2026-12-21", "2026-12-18", 677.45))
        self.assertEqual((r["call_resistance"], r["put_support"], r["gamma_wall"]), (670.0, 630.0, 630.0))
        self.assertEqual((r["zero"]["call_resistance"], r["zero"]["put_support"], r["zero"]["gamma_wall"]), (680.0, 664.0, 680.0))
        self.assertEqual(r["ranks"], [680.0, 664.0])  # 670 và 630 là CR, PS mọi kỳ nên không xếp hạng; 680 và 664 là mức 0DTE thì vẫn xếp
        self.assertIsNone(r["lack"])
        self.assertIn("Chưa khớp Quantdecay trên 95%", r["source_note"])

    def test_after_the_bell_uses_its_own_close(self):
        """Đóng cửa rồi thì chart của chính phiên đó dùng mức vừa chốt, như mẫu tối 24/12/2026."""
        far = {NEXT: table((630, 670), (-90, 70))}
        r = self.run_levels(far, newest=DAY, shut=True)
        self.assertEqual((r["session"], r["date"], r["put_support"]), ("2026-12-18", "2026-12-18", 630.0))
        with mock.patch.object(eod, "closing", side_effect=lambda t, d: self.fail(d) if d == DAY else (_ for _ in ()).throw(SourceError("dừng ở đây"))), self.assertRaises(SourceError):
            self.run_levels(far, newest=DAY, shut=True, last=(15, 40))  # nguồn chưa có khung cuối: còn dùng phiên trước

    def test_closing_bell(self):
        for now, day, want in (((2026, 12, 24, 12, 59), (2026, 12, 24), False), ((2026, 12, 24, 13, 0), (2026, 12, 24), True), ((2026, 12, 23, 13, 0), (2026, 12, 23), False),
                               ((2026, 12, 23, 16, 0), (2026, 12, 23), True), ((2026, 12, 28, 8, 0), (2026, 12, 24), True)):
            clock = mock.Mock(wraps=dt, time=dt.time, datetime=mock.Mock(now=lambda tz=None, n=now: dt.datetime(*n, tzinfo=ET)))
            with mock.patch.object(eod, "dt", clock):
                self.assertEqual(eod.shut(dt.date(*day)), want, (now, day))

    def test_missing_expiry_is_listed(self):
        gone = dt.date(2027, 1, 15)
        r = self.run_levels({NEXT: table((670,), (70,))}, bad={gone: SourceError("404", gone=True)})
        self.assertEqual((r["missing"], r["expiries"]), (["2027-01-15"], ["2026-12-18", "2026-12-21"]))

    def test_temporary_error_is_not_hidden(self):
        """Mất mạng giữa chừng thì báo lỗi, không vẽ mức từ một tổng thiếu kỳ."""
        with self.assertRaises(SourceError):
            self.run_levels({NEXT: table((670,), (70,))}, bad={dt.date(2027, 1, 8): SourceError("429")})

    def test_only_0dte_leaves_all_expiry_levels_blank(self):
        r = self.run_levels({}, ticker="GLD")
        self.assertEqual({r[k] for k in ("call_resistance", "put_support", "gamma_flip", "gamma_wall")}, {None})
        self.assertIn("0DTE", r["lack"])
        self.assertIn("Hầu như không khớp Quantdecay", r["source_note"])
        self.assertEqual((r["zero"]["call_resistance"], r["ranks"]), (680.0, [670.0]))

    def test_cut_session_is_refused(self):
        with self.assertRaises(SourceError):
            self.run_levels({}, last=(14, 10))


class Expired(unittest.TestCase):
    """0DTE lúc đóng cửa: số hợp đồng suy từ GEX và DEX trong ngày, gamma tính bằng IV của kỳ kế tiếp với T = 1 ngày."""
    KS, CALL, PUT = A(*range(660, 681)), A(*(1000 + 100 * i for i in range(21))), A(*(5000 - 200 * i for i in range(21)))

    def frame(self, s, w, h=12, m=0):
        """Khung của trtrade1 khi biết trước số hợp đồng: giá phân phối chuẩn, độ rộng w USD."""
        d = (s - self.KS) / w
        up, g = eod._cdf(d), np.exp(-d * d / 2) / np.sqrt(2 * np.pi) / w * 100 * s * s * .01
        return stamp(h, m), s, self.KS, {"gex": (self.CALL * g, -self.PUT * g), "dex": (self.CALL * up * 100 * s, -self.PUT * (1 - up) * 100 * s)}, {}

    def test_contracts_recovered_on_both_sides(self):
        """Cả bên trong tiền, nơi tỉ số DEX / GEX có hai nghiệm: 660 call và 680 put phải ra đúng số."""
        ks, call, put = eod.contracts([self.frame(670 + .3 * i, 6 - .1 * i) for i in range(10)])
        self.assertEqual(ks.tolist(), self.KS.tolist())
        np.testing.assert_allclose(call, self.CALL, rtol=.02)
        np.testing.assert_allclose(put, self.PUT, rtol=.02)

    def test_uses_next_expiry_iv_and_one_day(self):
        fs = [self.frame(670, 5, 12, i) for i in range(9)] + [self.frame(671.5, .4, 15, 59)]  # khung cuối GEX dồn hết vào giá
        pts = {DAY: (A(660, 680), A(9, 9)), NEXT: (A(660, 680), A(.3, .2)), NEXT + dt.timedelta(1): (A(660, 680), A(5, 5))}
        with mock.patch.multiple(eod.trtrade, frames=lambda t, d: fs, surface=lambda t, d: {"points": pts}):
            ks, net = eod.expired("QQQ", DAY)
        sd = (.3 - .005 * (ks - 660)) * np.sqrt(1 / 365)
        g = np.exp(-(np.log(671.5 / ks) / sd + sd / 2) ** 2 / 2) / np.sqrt(2 * np.pi) / (671.5 * sd)
        np.testing.assert_allclose(net, (self.CALL - self.PUT) * g * 671.5 ** 2, rtol=.05, atol=np.abs(net).max() * .02)

    def test_missing_numbers_are_an_error(self):
        dead = (stamp(12, 0), 670., self.KS, {g: (0 * self.KS, 0 * self.KS) for g in ("gex", "dex")}, {})
        for fs, pts in (([self.frame(670, 5)], {DAY: (A(1), A(1))}), ([dead], {NEXT: (A(660, 680), A(.3, .2))})):
            with mock.patch.multiple(eod.trtrade, frames=lambda t, d: fs, surface=lambda t, d: {"points": pts}), self.assertRaises(SourceError):
                eod.expired("QQQ", DAY)


class Route(unittest.TestCase):
    def test_route_checks_greek(self):
        with mock.patch.object(app.eod, "levels", return_value={"ok": 1}) as f, mock.patch.dict(app._cache, clear=True):
            self.assertEqual(app.api("/api/gex/eod", {"ticker": ["SPY"], "greek": ["dex"]}), {"ok": 1})
            f.assert_called_once_with("SPY", "dex", None)
            with self.assertRaises(ValueError):
                app.api("/api/gex/eod", {"greek": ["theta"]})


JS = """
const { eodLevels, drawEod, EOD } = await import(process.argv[1]), out = { base: EOD };
const zero = { call_resistance: 680, put_support: 664, gamma_flip: null, gamma_wall: 680 };
const e = { ticker: "QQQ", greek: "gex", call_resistance: 680, put_support: 630, gamma_flip: 671.5, gamma_wall: 680, zero, ranks: [670, 664, 655, 640] };
const names = (style, d = e) => eodLevels(d, style).map((l) => `${l.name} ${l.price}`);
out.all = names({}); out.noZero = names({ zero: false }); out.noRanks = names({ ranks: false }); out.most = [1, 3, 5].map((most) => names({ most }));
out.gld = names({}, { ...e, lack: "chỉ có 0DTE", call_resistance: null, put_support: null, gamma_flip: null, gamma_wall: null }); out.chex = names({ ranks: false, zero: false }, { ...e, greek: "chex" });
// vẽ thật: đếm hộp, đường và nhãn
const paint = (style, part = "") => {
  const r = { box: [], line: [], ink: {}, dash: {}, text: {}, back: [], over: false }; let from = null, ink = "", dash = [];
  const g = new Proxy({}, { get: (_, k) => k === "measureText" ? (t) => ({ width: t.length * 6 }) : k === "fillRect" ? (x, y, w, h) => { if (x === 0) { r.box.push(Math.round(h * 100) / 100); if (Object.keys(r.text).length) r.over = true; } else r.back.push([x, y, w, h]); }
    : k === "setLineDash" ? (d) => { dash = d; } : k === "moveTo" ? (x, y) => { from = [x, y]; } : k === "lineTo" ? (x, y) => { r.line.push([from[0], x, y]); r.ink[y] = ink; r.dash[y] = dash; if (Object.keys(r.text).length) r.over = true; } : k === "fillText" ? (t, x, y) => { r.text[t] = [Math.round(x), Math.round(y * 10) / 10]; } : () => {}, set: (_, k, v) => { if (k === "strokeStyle") ink = v; return true; } });
  r.tags = drawEod(g, e, { left: 0, right: 900, top: 0, bottom: 600, yOf: (p) => (690 - p) * 20 }, { style, part }).map((t) => t.price);
  return r;
};
out.paint = paint({}); out.plain = paint({ ranks: false }).dash; e.gamma_flip = 679.8; out.tight = paint({ zero: false, ranks: false }).text; e.gamma_flip = 671.5; out.bare = paint({ lines: false }); out.boxes = paint({ boxes: true }); out.high = paint({ boxes: true, boxH: 0.2 }).box; out.under = paint({}, "lines"); out.over = paint({}, "labels");
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class Panel(unittest.TestCase):
    """Phần vẽ trong panel/indicators/eod-levels.js."""

    @classmethod
    def setUpClass(cls):
        f = Path(__file__).resolve().parent.parent / "panel" / "indicators" / "eod-levels.js"
        r = subprocess.run(["node", "--input-type=module", "-e", JS, f.as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_defaults_match_the_settings_box(self):
        """Đọc trong hộp Settings của mẫu ngày 22/12/2026: Boxes tắt, còn lại bật."""
        self.assertEqual([self.out["base"][k] for k in ("greek", "most", "boxH", "zero", "ranks", "lines", "boxes", "scale", "status")], ["gex", 20, 0.04, True, True, True, False, True, True])

    def test_named_levels_come_first(self):
        self.assertEqual(self.out["all"], ["CR · 0DTE 680", "PS 630", "EOD Flip 671.5", "GW · 0DTE 680", "PS 0DTE 664", "Γ-1 670", "Γ-2 664", "Γ-3 655", "Γ-4 640"])  # CR và GW mọi kỳ trùng giá với 0DTE: một nhãn; 664 vừa là PS 0DTE vừa có hạng: hai nhãn
        self.assertEqual(self.out["noRanks"], self.out["all"][:5])
        self.assertEqual(self.out["noZero"], ["CR 680", "PS 630", "EOD Flip 671.5", "GW 680", "Γ-1 670", "Γ-2 664", "Γ-3 655", "Γ-4 640"])

    def test_most_lines_counts_prices_not_labels(self):
        one, three, five = self.out["most"]
        self.assertEqual(one, ["CR · 0DTE 680", "GW · 0DTE 680"])
        self.assertEqual(three, ["CR · 0DTE 680", "PS 630", "EOD Flip 671.5", "GW · 0DTE 680"])
        self.assertEqual(five, self.out["all"][:7])

    def test_missing_levels_and_other_greeks(self):
        self.assertEqual(self.out["gld"][:3], ["CR 0DTE 680", "PS 0DTE 664", "GW 0DTE 680"])
        self.assertIn("Γ-1 0DTE 670", self.out["gld"])
        self.assertEqual(self.out["chex"], ["CR 680", "PS 630", "EOD Flip 671.5", "CW 680"])

    def test_paint(self):
        """Một đường mỗi giá trong khung (680, 671.5, 670, 664), kẻ hết chiều ngang, vẽ trước mọi nhãn; ngoài khung thì không vẽ. Boxes mặc định tắt."""
        p = self.out["paint"]
        self.assertEqual({(a, b) for a, b, _ in p["line"]}, {(0, 900)})
        self.assertEqual({y for *_, y in p["line"]}, {200.5, 370.5, 400.5, 520.5})
        self.assertEqual(p["ink"]["200.5"], self.out["base"]["cWall"])  # CR và GW cùng 680: đường màu wall như ảnh mẫu 21/12
        self.assertEqual((p["ink"]["520.5"], p["dash"]["520.5"]), (self.out["base"]["cRank"], []))  # 664: đường xám liền của hạng nằm trên nét đứt PS 0DTE
        self.assertEqual((self.out["plain"]["520.5"], self.out["plain"]["200.5"]), ([5, 4], []))  # mức chỉ của 0DTE là nét đứt 5-4
        self.assertFalse(p["over"])
        self.assertEqual((p["box"], self.out["bare"]["line"], len(self.out["boxes"]["box"])), ([], [], len(p["line"])))
        self.assertEqual(self.out["bare"]["text"], p["text"])
        self.assertAlmostEqual(max(self.out["high"]), 680 * 0.002 * 20, places=1)
        self.assertEqual(p["tags"], [680, 671.5, 664])

    def test_lines_and_labels_can_be_painted_apart(self):
        """Đường nằm dưới nến, nhãn nằm trên các lớp khác; ghép lại phải bằng bản vẽ một lần."""
        p, under, over = (self.out[k] for k in ("paint", "under", "over"))
        self.assertEqual((under["line"], under["box"], under["text"]), (p["line"], p["box"], {}))
        self.assertEqual((over["line"], over["box"], over["text"], over["tags"]), ([], [], p["text"], p["tags"]))

    def test_labels_do_not_overlap(self):
        t = self.out["paint"]["text"]
        self.assertEqual({k for k, v in t.items() if v[1] == 200.5}, {"CR · 0DTE", "GW · 0DTE"})
        back = [q for q in self.out["paint"]["back"] if q[1] == 192.5]
        # Số đo trên mẫu: ô cao 16, mép phải cách trục giá 7 px, ô sau cách ô trước 4 px (chữ giả rộng 6 px mỗi ký tự, đệm 5)
        self.assertEqual(back, [[900 - 7 - 64, 192.5, 64, 16], [900 - 7 - 64 - 4 - 64, 192.5, 64, 16]])
        self.assertEqual(t["CR · 0DTE"][0], 900 - 7 - 64 + 5)

    def test_close_prices_sit_side_by_side(self):
        t = self.out["tight"]
        self.assertEqual({t["CR"][1], t["EOD Flip"][1]}, {200.5, 204.5})
        self.assertLess(t["EOD Flip"][0], t["CR"][0] - 10)


if __name__ == "__main__":
    unittest.main()
