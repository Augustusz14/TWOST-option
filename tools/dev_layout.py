"""Máy chủ thử giao diện ở cổng 8766, chạy song song được với bản chính ở 8765.

Không chạy bộ trigger ở đây, để hai máy chủ không cùng ghi vào data/triggers.
Chạy: python -m tools.dev_layout
"""
from server import app, exposure

app.PORT = 8766
app.triggers.loop = lambda stop: None
_main_api = app.api


def api(path, q):
    ticker = q.get("ticker", ["QQQ"])[0].upper()
    if ticker in app.vol.TICKERS:
        hit = exposure.route(path, ticker, q)
        if hit:
            return app.cached(*hit)
    return _main_api(path, q)


if not hasattr(app, "exposure"):  # bản chính chưa nối các lệnh mới
    app.api = api

if __name__ == "__main__":
    app.main()
