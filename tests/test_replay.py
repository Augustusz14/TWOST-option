"""Replay chạy như Quantdecay (specs/008-replay-nhu-mau): bảng Exposure đầu phiên, chọn phiên, không lộ số của tương lai."""
import datetime as dt
import json
import shutil
import subprocess
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

from server import exposure, gex, model, trtrade
from server.base import ET, SourceError

DAYS = [dt.date(2026, 12, 21), dt.date(2026, 12, 22), dt.date(2026, 12, 23)]
D1, D2, D3 = DAYS
NEXT, FAR = dt.date(2026, 12, 28), dt.date(2027, 2, 19)


def book(call_at=680.0, put_at=650.0):
    """Hợp đồng của phiên D2: kỳ D2 (đã đáo hạn khi sang D3), kỳ D3, kỳ NEXT. OI dồn vào một strike call và một strike put."""
    rows = []
    for e, size in ((D2, 9e6), (D3, 1e3), (NEXT, 5e4)):
        for k in np.arange(640.0, 701.0, 5.0):
            for sign, at in ((1.0, call_at), (-1.0, put_at)):
                rows.append((k, sign, size if k == at else 10.0, 0.2, e.toordinal(), 1.0))
    b = dict(zip(("k", "sign", "oi", "iv", "exp", "ratio"), (np.array(c, float) for c in zip(*rows))))
    b["vol"], b["round"], b["same_day"] = np.zeros(len(b["k"])), np.zeros(len(b["k"])), (b["exp"] == D2.toordinal()).astype(float)
    return b


def at(day, h, m):
    return dt.datetime.combine(day, dt.time(h, m), ET).timestamp()


class OpeningTable(unittest.TestCase):
    """Từ 09:31 mẫu giữ một bảng tới hết phiên: OI, IV cuối phiên trước với giá mở cửa."""

    def run_it(self, exp="all", greek="gex", day=D3, far=None, oi=None, close=660.0):
        self.books = mock.Mock(side_effect=lambda *a, **k: (book(), [D2, D3, NEXT], None, {}))
        smile = {FAR: (np.array([500.0, 900.0]), np.array([.2, .2]))}
        with mock.patch.multiple(trtrade, sessions=lambda t: DAYS, spots=lambda t, d: [(at(d, 9, 30), 670.0), (at(d, 15, 59), 999.0 if d == day else close)], session_surface=lambda *a: {"points": smile}), \
                mock.patch.object(gex, "_book", self.books), mock.patch.object(gex, "far_whole", lambda *a: far), mock.patch.object(exposure, "_solved", {}):
            return exposure.at_open("QQQ", greek, exp, day, oi)

    def test_uses_the_session_before(self):
        d = self.run_it()
        self.assertEqual(self.books.call_args.kwargs["session"], D2)
        self.assertEqual((d["session"], d["oi_session"], d["gex_time"][:16], d["spot"]), ("2026-12-23", "2026-12-22", "2026-12-23T09:31", 670.0))
        self.assertEqual((d["greek_levels"]["call_resistance"], d["greek_levels"]["put_support"]), (680.0, 650.0))
        self.assertIn("OI và IV cuối phiên 2026-12-22, giá mở cửa ngày 2026-12-23", d["source_note"])
        self.assertTrue(self.books.call_args.kwargs["exact"])  # OI, IV riêng từng hợp đồng, không dùng mặt IV chung

    def test_time_runs_from_the_close_before(self):
        """T từ 16:00 phiên trước tới 17:00 ngày đáo hạn, lãi suất 4,5%: 0DTE còn 25 giờ chứ không phải 7 giờ rưỡi."""
        d = self.run_it(exp="2026-12-23")
        one = model.greeks(670.0, np.array([680.0]), np.array([1.0]), 25 / 24 / 365, np.array([.2]))[0][0]
        self.assertAlmostEqual(next(r for r in d["rows"] if r[0] == 680.0)[1] / (one * 1e3), 1, places=2)

    def test_session_box_picks_the_oi_day(self):
        """Ô Session trong Replay: giá vẫn của ngày đang xem, OI của ngày đã chọn; ngày nghỉ lùi về phiên trước; từ phiên trước trở đi thì như để trống."""
        for oi, want in ((D1, D1), (D2, D2), (D3, D2), (dt.date(2026, 12, 27), D2)):
            d = self.run_it(oi=oi)
            self.assertEqual((self.books.call_args.kwargs["session"], d["session"], d["oi_session"], d["spot"]), (want, "2026-12-23", want.isoformat(), 670.0))
        with self.assertRaisesRegex(SourceError, "từ 2026-12-20 trở về trước"):
            self.run_it(oi=dt.date(2026, 12, 20))

    def test_expired_contracts_are_gone(self):
        d = self.run_it()
        self.assertEqual(d["expiries"], [{"exp": "2026-12-23", "dte": 0}, {"exp": "2026-12-28", "dte": 5}])
        top = max(abs(r[1] + r[2]) for r in d["rows"])
        with_dead = 9e6 * 100 * 670 ** 2 * .01 * 1e-3  # riêng kỳ đã đáo hạn, dù gamma chỉ 0,001, đã lớn hơn mức này
        self.assertLess(top, with_dead)
        with self.assertRaisesRegex(ValueError, "exp phải là"):
            self.run_it(exp="2026-12-22")

    def test_one_expiry_and_other_greeks(self):
        one, all_ = self.run_it(exp="2026-12-28"), self.run_it()
        self.assertLess(one["balance"][0], all_["balance"][0])
        for greek in ("dex", "vex", "chex"):
            d = self.run_it(greek=greek)
            self.assertEqual((d["greek"], len(d["rows"]) > 5, d["greek_levels_0dte"] is None), (greek, True, False))

    def test_far_part_joins_all_only(self):
        ks, no = np.array([600.0, 680.0]), np.zeros(2)
        far = (670.0, ks, {"gex": (no, np.array([-9e12, 0.0])), "dex": (no, np.array([-9e12, 0.0]))}, at(D2, 9, 40))
        self.assertEqual(self.run_it(far=far)["greek_levels"]["put_support"], 600.0)
        self.assertEqual(self.run_it(exp="2026-12-28", far=far)["greek_levels"]["put_support"], 650.0)
        self.assertIn("thiếu các kỳ đó", self.run_it()["source_note"])
        self.assertNotIn("thiếu các kỳ đó", self.run_it(far=far)["source_note"])

    def test_rows_as_the_reference(self):
        """Cột: strike cách giá ĐÓNG CỬA phiên trước tới 20%, không có strike lẻ của hợp đồng điều chỉnh cổ tức (18 strike đó từng làm mọi thanh còn 2 px)."""
        ks = np.array([520.0, 524.78, 540.0, 654.78, 790.0, 795.0])
        far = (670.0, ks, {g: (np.full(6, 9e9), np.zeros(6)) for g in ("gex", "dex")}, at(D2, 9, 40))
        d = self.run_it(far=far)
        self.assertEqual(sorted(r[0] for r in d["rows"] if r[0] in ks), [540.0, 790.0])
        self.assertNotIn(654.78, [r[0] for r in d["rows"]])
        self.assertEqual(max(r[0] for r in self.run_it(close=560.0)["rows"]), 670.0)
        self.assertEqual(sorted(r[0] for r in self.run_it(far=far, close=640.0)["rows"] if r[0] in ks), [520.0, 540.0])
        self.assertEqual(exposure._plain(np.array([522.0, 522.5, 524.78])).tolist(), [True, True, False])  # nấc 2,5 của mã khác vẫn giữ

    def test_no_session_before(self):
        with self.assertRaisesRegex(SourceError, "phiên đầu tiên"):
            self.run_it(day=D1)
        with self.assertRaisesRegex(ValueError, "không có số của QQQ phiên 2026-12-25"):
            self.run_it(day=dt.date(2026, 12, 25))

    def test_route(self):
        got = exposure.route("/api/gex/exposure", "QQQ", {"session": ["2026-12-23"], "replay": ["1"]})
        plain = exposure.route("/api/gex/exposure", "QQQ", {"session": ["2026-12-23"]})
        self.assertNotEqual(got[0], plain[0])  # hai bảng khác nhau của cùng một ngày, không được chung cache
        with self.assertRaisesRegex(ValueError, "kèm session"):
            exposure.route("/api/gex/exposure", "QQQ", {"replay": ["1"]})
        oi = exposure.route("/api/gex/exposure", "QQQ", {"session": ["2026-12-23"], "replay": ["1"], "oi": ["2026-12-15"]})
        self.assertNotEqual(got[0], oi[0])
        with self.assertRaisesRegex(ValueError, "oi phải có dạng"):
            exposure.route("/api/gex/exposure", "QQQ", {"session": ["2026-12-23"], "replay": ["1"], "oi": ["hôm qua"]})


class DroppedSession(unittest.TestCase):
    def test_saved_tables_answer_at_once(self):
        """08 và 09/12/2026: nguồn đã bỏ. Lấy ảnh đã lưu, không hỏi nguồn từng kỳ; greek không có trong ảnh thì kỳ đó không được kể là có."""
        ks = np.array([640.0, 650.0, 660.0])
        table = lambda names: (at(D2, 15, 40), 651.0, ks, {n: (np.array([1.0, 2.0, 9.0]), np.array([-8.0, -2.0, -1.0])) for n in names})
        asked = []
        def one(ticker, e, *a):
            asked.append(e)
            raise SourceError("không có", gone=True)
        with mock.patch.multiple(trtrade, surface=lambda *a: {"points": {NEXT: (ks, ks * 0 + .2)}}, one_expiry=one), \
                mock.patch.multiple(gex, _dropped=lambda *a: True, _on_disk=lambda *a: False, _saved=lambda *a: table(["gex", "dex"]), _own_frame=lambda *a: table(exposure.GREEKS)):
            d, v = exposure._past("QQQ", "gex", "all", D2), exposure._past("QQQ", "vex", "all", D2)
        self.assertEqual(asked, [D2, D2])  # chỉ kỳ của chính phiên, một lần mỗi lượt
        self.assertEqual([len(d["expiries"]), len(v["expiries"])], [2, 1])
        self.assertEqual((d["greek_levels"]["call_resistance"], d["greek_levels"]["put_support"]), (660.0, 640.0))
        self.assertIn("nguồn đã bỏ phiên này", d["source_note"])


JS = """
const m = await import(process.argv[1]), out = {}, T = (s) => Date.parse(s + ":00-05:00") / 1000;
const days = ["2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22"];
out.pick = ["2026-12-18", "2026-12-19", "2026-12-20", "2026-12-16", "2026-12-23"].map((d) => m.pickDay(days, d)); out.none = m.pickDay([], "2026-12-18");
out.part = [["2026-12-21", 30], ["2026-12-21", 31], ["2026-12-21", 240], ["2026-12-17", 60]].map(([d, min]) => m.expoPart(days, d, min * 60)); out.empty = m.expoPart([], "2026-12-21", 3600);
const snap = { option_time: "2026-12-22T15:59:00-05:00" }, noon = T("2026-12-22T12:00");
out.known = [m.known(snap, null), m.known(snap, noon), m.known(snap, T("2026-12-22T15:59")), m.known(null, noon)];
const t0 = T("2026-12-22T09:30"), g = { minutes: 5, times: [t0, t0 + 300, t0 + 600], flips: [[t0, 670], [t0 + 300, null], [t0 + 600, 672]], gwaps: [[t0, 1], [t0 + 300, 2], [t0 + 600, 3]] };
out.gamma = [0, 299, 300, 600, 899, 900].map((s) => { const r = m.gammaAt(g, t0 + s); return [r.flip, r.gwap, r.at && r.at - t0]; });
const e = (time) => ({ time }), book = { last_tick: "x", events: [e("2026-12-22T14:00:00-05:00"), e("2026-12-22T11:00:00-05:00")], older: [e("2026-12-21T10:00:00-05:00")] };
out.fired = [m.firedBy(book, "2026-12-22", noon).events.length, m.firedBy(book, "2026-12-21", T("2026-12-21T15:00")).events.length, m.firedBy(book, "2026-12-22", noon).older.length, book.events.length];
const x = await import(process.argv[1].replace("replay.js", "indicators/exposure.js")), c = await import(process.argv[1].replace("replay.js", "settings.js"));
const rows = Array.from({ length: 200 }, (_, i) => [550 + i, i === 80 ? -9 : 1, 0]), d = { rows, spot: 650.4, peak: 630 }, tone = { pos: "xanh", neg: "cam" };
out.near = [x.nearRows(d)[0][0], x.nearRows(d).at(-1)[0], x.nearRows({ rows: rows.slice(0, 9), spot: 650 }).length, x.nearRows({ rows, spot: 552 })[0][0]];
out.peak = [x.peakColor(d, tone), x.peakColor({ ...d, peak: 631 }, tone), x.peakColor({ ...d, peak: 900 }, tone)];
out.width = [140, 9000, 3, "", 0].map((width) => x.dockWidth({ width }, { left: 0, right: 1000 }));
const s = c.change("expo", { ...x.EXPO, to: "3m" }, "from", "15m"); out.span = [s.from, s.to, ["1m", "3m", "5m", "15m", "D"].some((iv) => c.drawnOn(s, iv))];
const lv = { call_resistance: 680, put_support: 640, flip: 650, wall: 680 }, gl = (greek, f) => { const M = f({ greek, levels: {}, greek_levels: lv }); return [M.cr, M.ps, M.flip, M.wall]; };
out.marks = [gl("gex", x.chartMarks), gl("chex", x.chartMarks), gl("chex", x.greekMarks)];
const S0 = { from: "1m", to: "M", every: true };
out.lit = [[S0, "1m"], [{ ...S0, every: false }, "1m"], [{ from: "1m", to: "1m", every: false }, "1m"], [{ from: "1m", to: "5m", every: false }, "5m"], [{ from: "5m", to: "M", every: false }, "5m"], [{ from: "3m", to: "1h", every: false }, "5m"]].map(([q, iv]) => c.spanOn(q, iv));
console.log(JSON.stringify(out));
"""


@unittest.skipUnless(shutil.which("node"), "cần node")
class Clock(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f = Path(__file__).resolve().parent.parent / "panel" / "replay.js"
        r = subprocess.run(["node", "--input-type=module", "-e", JS, f.as_uri()], capture_output=True, text=True, encoding="utf-8", timeout=60)
        assert r.returncode == 0, r.stderr
        cls.out = json.loads(r.stdout)

    def test_a_day_off_opens_the_next_session(self):
        self.assertEqual(self.out["pick"], ["2026-12-18", "2026-12-21", "2026-12-21", None, None])
        self.assertIsNone(self.out["none"])

    def test_exposure_turns_at_0931(self):
        self.assertEqual(self.out["part"], ["&session=2026-12-18", "&session=2026-12-21&replay=1", "&session=2026-12-21&replay=1", None])
        self.assertIsNone(self.out["empty"])

    def test_a_later_snapshot_is_not_known_yet(self):
        self.assertEqual(self.out["known"], [True, False, True, True])

    def test_gamma_reads_finished_columns_only(self):
        self.assertEqual(self.out["gamma"], [[None, None, None], [None, None, None], [670, 1, 300], [None, 2, 600], [None, 2, 600], [672, 3, 900]])

    def test_triggers_up_to_the_replay_time(self):
        self.assertEqual(self.out["fired"], [1, 1, 0, 2])  # không sửa vào dữ liệu gốc

    def test_charm_levels_on_the_chart(self):
        """Trên chart, Charm của mẫu gọi strike dương nhất là CR (640 xanh, 680 cam ở Replay 17/12/2026); trang Exposure thì ngược lại."""
        self.assertEqual(self.out["marks"], [[680, 640, 650, 680], [640, 680, 650, 680], [680, 640, 650, 680]])

    def test_only_one_interval_button_is_lit(self):
        """0 above, 1 below, 2 only, 3 All; -1 là không nút nào."""
        self.assertEqual(self.out["lit"], [3, 0, 2, 1, 0, -1])

    def test_exposure_column(self):
        """Đọc trên mẫu 26/12/2026: Width tối thiểu 40, tối đa 40% bề ngang; số peak theo dấu; From lớn hơn To thì giữ nguyên và không vẽ."""
        self.assertEqual(self.out["near"], [625, 675, 9, 550])
        self.assertEqual(self.out["peak"], ["cam", "xanh", None])
        self.assertEqual(self.out["width"], [140, 400, 40, 140, 140])
        self.assertEqual(self.out["span"], ["15m", "3m", False])


if __name__ == "__main__":
    unittest.main()
