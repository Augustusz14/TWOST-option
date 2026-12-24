"""Máy chủ cục bộ: phục vụ giao diện và API JSON tại http://127.0.0.1:8765 (chỉ máy này truy cập được)."""
import json
import mimetypes
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from . import eod, exposure, gex, triggers, volatility as vol
from .base import SourceError

HOST, PORT = "127.0.0.1", 8765
PANEL = (Path(__file__).resolve().parent.parent / "panel").resolve()
_cache, _locks, _guard = {}, {}, threading.Lock()


def cached(key, ttl, fn):
    """Cache kết quả tính; hai yêu cầu trùng nhau chỉ tính một lần."""
    with _guard:
        lock = _locks.setdefault(key, threading.Lock())
    with lock:
        hit = _cache.get(key)
        if hit and time.time() - hit[0] < ttl:
            return hit[1]
        val = fn()
        _cache[key] = (time.time(), val)
        return val


def _int(q, name, default, allowed):
    v = int(q.get(name, [default])[0])
    if v not in allowed:
        raise ValueError(f"{name} phải là một trong {list(allowed)}")
    return v


def api(path, q):
    t = q.get("ticker", ["QQQ"])[0].upper()
    if t not in vol.TICKERS:
        raise ValueError(f"ticker phải là một trong {list(vol.TICKERS)}")
    hit = exposure.route(path, t, q)
    if hit:
        return cached(*hit)
    if path == "/api/vol/snapshot":
        return cached(("snap", t), 60, lambda: vol.snapshot(t))
    if path == "/api/vol/intraday":
        w, m = _int(q, "exp", 0, (0, 1, 2)), _int(q, "minutes", 5, (1, 5, 15))
        return cached(("intra", t, w, m), 150, lambda: vol.intraday(t, w, m))
    if path == "/api/vol/history":
        lb, hv = _int(q, "lookback", 60, (20, 60, 120)), _int(q, "window", 20, vol.HV_WINDOWS)
        return cached(("hist", t, lb, hv), 300, lambda: vol.history(t, lb, hv))
    if path == "/api/gex/heat":
        scope, mode = q.get("scope", ["0dte"])[0], q.get("mode", ["live"])[0]
        if scope not in gex.SCOPES or mode not in gex.MODES:
            raise ValueError(f"scope thuộc {list(gex.SCOPES)}, mode thuộc {list(gex.MODES)}")
        greek = q.get("greek", ["gex"])[0]
        if greek not in exposure.GREEKS:
            raise ValueError(f"greek thuộc {list(exposure.GREEKS)}")
        m = _int(q, "minutes", 5, gex.HEAT_MINUTES)
        return cached(("heat", t, scope, mode, greek, m), 25, lambda: gex.heat(t, scope, mode, m, greek))
    if path == "/api/gex/eod":
        greek = q.get("greek", ["gex"])[0]
        if greek not in eod.GREEKS:
            raise ValueError(f"greek thuộc {list(eod.GREEKS)}")
        return cached(("eod", t, greek), 300, lambda: eod.levels(t, greek))
    if path == "/api/triggers":
        return triggers.view(t)
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "VolPanel"

    def do_GET(self):
        # Chặn trang web lạ trỏ tên miền của họ về máy này (DNS rebinding)
        if self.headers.get("Host", "").split(":")[0] not in ("127.0.0.1", "localhost"):
            return self._send(403, b"forbidden", "text/plain")
        u = urlsplit(self.path)
        if u.path.startswith("/api/"):
            return self._api(u)
        f = (PANEL / (u.path.lstrip("/") or "index.html")).resolve()
        if not f.is_relative_to(PANEL) or not f.is_file():
            return self._send(404, b"not found", "text/plain")
        kind = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if f.suffix == ".js":
            kind = "text/javascript"
        self._send(200, f.read_bytes(), kind + ("; charset=utf-8" if kind.startswith("text/") else ""))

    def _api(self, u):
        try:
            data, code = api(u.path, parse_qs(u.query)), 200
            if data is None:
                data, code = {"error": "Không có API này"}, 404
        except ValueError as e:
            data, code = {"error": str(e)}, 400
        except SourceError as e:
            data, code = {"error": str(e)}, 502
        except Exception:
            traceback.print_exc()
            data, code = {"error": "Lỗi tính toán, xem cửa sổ máy chủ"}, 500
        self._send(code, json.dumps(data, ensure_ascii=False, allow_nan=False).encode(), "application/json; charset=utf-8")

    def _send(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        origin = self.headers.get("Origin", "")
        if origin.startswith("chrome-extension://"):
            self.send_header("Access-Control-Allow-Origin", origin)
        self.end_headers()
        try:
            self.wfile.write(body)
        except ConnectionError:
            pass

    def log_message(self, fmt, *args):
        if args and str(args[1] if len(args) > 1 else "").startswith(("4", "5")):
            sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))


def warm():
    """Nạp sẵn khi khởi động: lần gọi đầu của mỗi mã phải hỏi trtrade1 tới 18 kỳ hạn, mất khoảng 10 đến 30 giây."""
    for t in vol.TICKERS:
        for path, q in (("/api/gex/heat", {"scope": ["all"]}), ("/api/gex/heat", {}), ("/api/gex/exposure", {})):
            try:
                api(path, {"ticker": [t], **q})
            except SourceError as e:
                print(f"Nạp sẵn {t} {path}: {e}", flush=True)
            except Exception:
                traceback.print_exc()


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Bộ Volatility đang chạy: http://{HOST}:{PORT}  (Ctrl+C để dừng)", flush=True)
    stop = threading.Event()
    threading.Thread(target=triggers.loop, args=(stop,), daemon=True).start()
    threading.Thread(target=warm, daemon=True).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        stop.set()


if __name__ == "__main__":
    main()
