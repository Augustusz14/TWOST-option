"""Chạy server/ ngay trong trình duyệt (Pyodide). Công thức giữ nguyên; ở đây chỉ thay phần mạng và phần nhiều luồng.

Trình duyệt chỉ có một luồng, nên mỗi yêu cầu chạy theo nhịp ngắn: quá SLICE giây mà còn phải gọi mạng thì dừng (Pause), nhường cho
yêu cầu khác, rồi chạy lại từ đầu. Phần đã tải nằm sẵn trong cache của server/trtrade.py nên lần chạy lại đi tiếp từ chỗ dừng.
"""
import datetime as dt
import gzip
import json
import sys
import time
import traceback
from types import SimpleNamespace
from urllib.parse import parse_qs, urlencode, urlsplit

SLICE = 1.5


class Pause(BaseException):
    """Hết nhịp. Không phải Exception, để các chỗ bắt lỗi tính toán trong server/ không nuốt mất."""


class NetError(Exception):
    pass


class Pool:
    """Thay ThreadPoolExecutor: làm lần lượt."""
    def __init__(self, *_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def map(self, fn, items):
        return [fn(x) for x in items]


class Later:
    """Thay threading.Thread: xếp vào hàng việc nền, việc trùng nhau chỉ xếp một lần."""
    def __init__(self, target, args=(), daemon=None):
        self.job = (target, args)

    def start(self):
        name = lambda job: (job[0].__code__, job[1], [str(c.cell_contents) for c in job[0].__closure__ or ()])
        if name(self.job) not in [name(j) for j in _later]:
            _later.append(self.job)


_later, _slice, _checked = [], SimpleNamespace(used=False, end=0.0), {}
_send = None  # (địa chỉ, key) -> [mã trả lời, chữ]; worker.js đưa vào


def _may():
    return not _slice.used or time.time() < _slice.end


def _begin():
    _slice.used, _slice.end = False, time.time() + SLICE


def _get(url, params=None, headers=None, **_):
    if not _may():
        raise Pause
    _slice.used = True
    try:
        code, text = _send(f"{url}?{urlencode(params or {})}", headers["X-API-Key"])
    except Exception as e:
        raise NetError(str(e)) from None
    return SimpleNamespace(status_code=code, json=lambda: json.loads(text))


sys.modules.setdefault("requests", SimpleNamespace(get=_get, RequestException=NetError))
from server import app, eod, exposure, gex, triggers, trtrade  # noqa: E402
from server.base import ET, SourceError  # noqa: E402


def _sleep(seconds):
    if not _may():
        trtrade._next[0] -= trtrade.PAST_GAP  # trả lại lượt vừa giữ vì chưa gọi
        raise Pause
    time.sleep(seconds)


def _lack(ticker):
    """Các phiên cũ chưa có trong trình duyệt, trừ hai phiên gần nhất."""
    return [d for d in _sessions(ticker)[:-2] if not trtrade._file(ticker, d).exists()]


def _fill(ticker):
    for d in reversed(_lack(ticker)):
        try:
            trtrade._replay(ticker, d)
        except SourceError:
            pass


def _ready(ticker):
    """Phiên có thể hiện ngay. Mỗi phiên cũ tải mất vài giây, nên lần mở đầu chỉ chờ hai phiên gần nhất, còn lại tải ở nền."""
    lack = _lack(ticker)
    if lack:
        Later(_fill, (ticker,)).start()
    return [d for d in _sessions(ticker) if d not in lack]


_sessions = trtrade.sessions


def install(send):
    global _send
    _send = send
    trtrade.sessions = _ready
    trtrade.gzip = SimpleNamespace(compress=lambda b: gzip.compress(b, 1), decompress=gzip.decompress)
    trtrade.requests = SimpleNamespace(get=_get, RequestException=NetError)
    trtrade.time = SimpleNamespace(time=time.time, sleep=_sleep)
    trtrade.PAST_GAP = 0.7  # khoảng 85 lượt mỗi phút, dưới mức 120 của trtrade1
    gex.ThreadPoolExecutor = eod.ThreadPoolExecutor = exposure.ThreadPoolExecutor = Pool
    gex.threading = SimpleNamespace(Thread=Later)


def login(key):
    """Đặt key và hỏi thử một lượt. Trả chuỗi rỗng nếu dùng được, không thì trả lý do."""
    trtrade._key = lambda: key
    trtrade._cache.clear()
    app._cache.clear()
    _begin()
    try:
        trtrade._get("history", 300, ticker="QQQ")
    except SourceError as e:
        return str(e)
    return ""


def call(url):
    """Một nhịp của yêu cầu. Trả chuỗi JSON [mã, nội dung], hoặc None khi chưa xong. Mã lỗi giống server/app.py."""
    _begin()
    u = urlsplit(url)
    try:
        body, code = app.api(u.path, parse_qs(u.query)), 200
        if body is None:
            body, code = {"error": "Không có API này"}, 404
        elif u.path == "/api/triggers":
            _beat(body["ticker"])
    except Pause:
        return None
    except ValueError as e:
        body, code = {"error": str(e)}, 400
    except SourceError as e:
        body, code = {"error": str(e)}, 502
    except Exception:
        traceback.print_exc()
        body, code = {"error": "Lỗi tính toán, xem console của trình duyệt"}, 500
    return json.dumps([code, body], ensure_ascii=False, allow_nan=False)


def idle():
    """Một nhịp việc nền. Trả True khi còn việc."""
    if not _later:
        return False
    fn, args = _later[0]
    _begin()
    try:
        fn(*args)
    except Pause:
        return True
    except Exception:
        traceback.print_exc()
    _later.pop(0)
    return bool(_later)


def _rules(ticker):
    now = dt.datetime.now(ET)
    if now.weekday() < 5 and dt.time(9, 35) <= now.time() <= dt.time(16, 30):
        _fill(ticker)  # luật ARV cần đủ các phiên cũ
        triggers.tick(ticker)


def _beat(ticker):
    """Xếp một lượt kiểm luật trigger của mã đang xem, cách nhau ít nhất 5 phút."""
    if time.time() - _checked.get(ticker, 0) >= 300:
        _checked[ticker] = time.time()
        Later(_rules, (ticker,)).start()
