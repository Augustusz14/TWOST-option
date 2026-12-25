"""Nguồn trtrade1 lỗi tạm thời giữa phiên: giữ số vừa có, không lùi về phiên trước."""
import datetime as dt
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
        self.assertEqual(self.days({"frames": [1]}, SourceError("trtrade1 báo lỗi 429")), [DAY, DAY])

    def test_no_session_yet_falls_back(self):
        self.assertEqual(self.days(SourceError("trtrade1 báo lỗi 404", gone=True)), [BEFORE])
        self.assertEqual(self.days(SourceError("trtrade1 báo lỗi 429")), [BEFORE])


class LastMinute(unittest.TestCase):
    """Ngày đóng cửa sớm phải hỏi 12:59: hỏi 15:59 thì nguồn trả 404 và cả tool báo thiếu greek (lỗi gặp tối 24/12/2026)."""

    def test_early_close(self):
        early, usual = dt.date(2026, 12, 24), dt.date(2026, 12, 23)
        self.assertEqual((trtrade.last(early), trtrade.last(usual)), (dt.time(12, 59), dt.time(15, 59)))
        night = mock.Mock(wraps=dt.datetime, combine=dt.datetime.combine, now=lambda tz=None: dt.datetime(2026, 12, 24, 20, 0, tzinfo=ET))
        with mock.patch.object(trtrade, "dt", mock.Mock(wraps=dt, datetime=night, time=dt.time)):
            self.assertEqual(trtrade.ask_time(early).time(), dt.time(12, 59))
            self.assertEqual(trtrade.ask_time(usual).time(), dt.time(15, 59))


if __name__ == "__main__":
    unittest.main()
