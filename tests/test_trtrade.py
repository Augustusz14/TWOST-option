"""Nguồn trtrade1 lỗi tạm thời giữa phiên: giữ số vừa có, không lùi về phiên trước."""
import datetime as dt
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from server import trtrade
from server.base import ET, SourceError

DAY, BEFORE = dt.date(2026, 12, 22), dt.date(2026, 12, 21)


class Clock(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return dt.datetime(2026, 12, 22, 11, 0, tzinfo=ET)


class Session(unittest.TestCase):
    def days(self, *replies):
        """Phiên mà session_day trả ra sau từng câu trả lời của nguồn."""
        n, replies = len(replies), iter(replies)

        def get(path, ttl, **q):
            if path == "history":
                return {"days": [{"date": BEFORE.isoformat(), "gex": True}]}
            r = next(replies)
            if isinstance(r, Exception):
                raise r
            return r

        fake = mock.Mock(wraps=dt, datetime=Clock, time=dt.time, date=dt.date)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(trtrade, _get=get, STORE=Path(tmp), dt=fake, _newest={}):
            return [trtrade.session_day("QQQ") for _ in range(n)]

    def test_busy_source_keeps_today(self):
        self.assertEqual(self.days({"frames": [{"minute": "10:59"}]}, SourceError("trtrade1 báo lỗi 429")), [DAY, DAY])

    def test_no_session_yet_falls_back(self):
        self.assertEqual(self.days(SourceError("trtrade1 báo lỗi 404", gone=True)), [BEFORE])
        self.assertEqual(self.days(SourceError("trtrade1 báo lỗi 429")), [BEFORE])


class LastMinute(unittest.TestCase):
    """Ngày đóng cửa sớm phải hỏi 12:59: hỏi 15:59 thì nguồn trả 404 và cả tool báo thiếu greek (lỗi gặp tối 24/12/2026)."""

    EARLY, USUAL = dt.date(2026, 12, 24), dt.date(2026, 12, 23)

    def ask(self, day, now):
        clock = mock.Mock(wraps=dt.datetime, combine=dt.datetime.combine, now=lambda tz=None: dt.datetime.combine(*now, ET))
        with mock.patch.object(trtrade, "dt", mock.Mock(wraps=dt, datetime=clock, time=dt.time)):
            return trtrade.ask_time(day).time()

    def test_early_close(self):
        self.assertEqual(self.ask(self.EARLY, (self.EARLY, dt.time(11, 20))), dt.time(11, 20))  # phiên còn mở
        for now in (dt.time(12, 59, 30), dt.time(14, 0), dt.time(20, 0)):
            self.assertEqual(self.ask(self.EARLY, (self.EARLY, now)), dt.time(12, 59))

    def test_usual_day(self):
        self.assertEqual(self.ask(self.USUAL, (self.USUAL, dt.time(14, 0))), dt.time(14, 0))
        self.assertEqual(self.ask(self.USUAL, (self.USUAL, dt.time(20, 0))), dt.time(15, 59))
        self.assertEqual(self.ask(self.USUAL, (self.EARLY, dt.time(11, 0))), dt.time(15, 59))  # hỏi lại phiên hôm trước


class AfterClose(unittest.TestCase):
    """Khung sau giờ đóng cửa không được thành khung cuối phiên: ngày 24/12/2026 nguồn trả thêm khung 13:14."""

    def minutes(self, day, sent):
        """Các phút của phiên, đọc ngay lúc tải và đọc lại từ đĩa; kèm số khung lưu trên đĩa."""
        body = {"frames": [{"minute": m, "spot": 680.0} for m in sent]}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.multiple(trtrade, _get=lambda *a, **q: body, STORE=Path(tmp), over=lambda d: True):
            got = []
            for _ in range(2):
                with mock.patch.object(trtrade, "_cache", {}):
                    got.append([f["minute"] for f in trtrade._replay("QQQ", day)["frames"]])
            kept = json.loads(gzip.decompress(trtrade._file("QQQ", day).read_bytes()))
        self.assertEqual(got[0], got[1])
        self.assertEqual(kept, body)
        return got[0]

    def test_early_close(self):
        self.assertEqual(self.minutes(dt.date(2026, 12, 24), ["12:58", "12:59", "13:00", "13:14"]), ["12:58", "12:59", "13:00"])

    def test_usual_day(self):
        self.assertEqual(self.minutes(DAY, ["13:14", "15:59", "16:00", "16:14"]), ["13:14", "15:59", "16:00"])

    def test_only_late_frames_is_no_session(self):
        with self.assertRaises(SourceError):
            self.minutes(dt.date(2026, 12, 24), ["13:14"])


if __name__ == "__main__":
    unittest.main()
