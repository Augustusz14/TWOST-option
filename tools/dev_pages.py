"""Thử trang GitHub trên máy ở http://127.0.0.1:8772, nhập chữ gì vào ô key cũng được.

Trang ở đây hỏi trtrade1 qua chính máy chủ thử này; key lấy từ .env và không đi vào trình duyệt.
Chạy: python -m tools.dev_pages
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial

import requests

from server import trtrade
from tools.build_pages import build

PORT = 8772


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{PORT}":
            return self.send_error(403)
        if not self.path.startswith("/trt/"):
            return super().do_GET()
        try:
            r = requests.get(trtrade.BASE + self.path[5:], headers={"X-API-Key": trtrade._key()}, timeout=(5, 25), allow_redirects=False)
        except requests.RequestException:
            return self.send_error(502)
        self.send_response(r.status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(r.content)))
        self.end_headers()
        self.wfile.write(r.content)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        if "/trt/" in str(args[0]):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    out = build()
    f = out / "files.json"
    f.write_text(f.read_text(encoding="utf-8").replace(trtrade.BASE, f"http://127.0.0.1:{PORT}/trt/"), encoding="utf-8", newline="\n")
    ThreadingHTTPServer(("127.0.0.1", PORT), partial(Handler, directory=str(out))).serve_forever()
