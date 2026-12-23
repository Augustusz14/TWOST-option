"""Dùng chung: giờ New York và lỗi nguồn dữ liệu."""
import datetime as dt
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


class SourceError(RuntimeError):
    """Nguồn dữ liệu không trả kết quả dùng được. gone=True: nguồn trả lời rõ là không có số này; False: lỗi tạm thời."""

    def __init__(self, message, gone=False):
        super().__init__(message)
        self.gone = gone


def et(epoch):
    return dt.datetime.fromtimestamp(epoch, ET)


EARLY = {"2026-12-24", "2027-11-26"}  # ngày NYSE đóng cửa 13:00
