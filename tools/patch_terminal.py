"""Ghép bảng Volatility vào một BẢN SAO của file Option Terminal tải từ trtrade1. File gốc không bị sửa.

Chạy:  python tools/patch_terminal.py "đường dẫn\\file.html"
Mở:    start.bat, rồi vào http://127.0.0.1:8765/terminal.html
"""
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "panel" / "terminal.html"
TAG = '<script type="module" src="./terminal-addon.js" data-vol-addon></script>'
LIBS = {"Lightweight Charts": r"lightweight-?charts|LightweightCharts", "TradingView Charting Library": r"charting_library|TradingView\.widget",
        "ECharts": r"\becharts\b", "Plotly": r"\bPlotly\b", "Highcharts": r"\bHighcharts\b", "uPlot": r"\buPlot\b"}


def patch(html):
    """Chèn thẻ script ngay trước </body> cuối cùng. Chèn hai lần vẫn chỉ có một thẻ."""
    if "data-vol-addon" in html:
        return html
    ends = list(re.finditer(r"</body\s*>", html, re.I))
    if not ends:
        raise ValueError("File không có thẻ </body>, có thể không phải file Option Terminal hoàn chỉnh")
    i = ends[-1].start()
    return html[:i] + TAG + "\n" + html[i:]


def inspect(html):
    return {"libs": [n for n, p in LIBS.items() if re.search(p, html)], "canvas": bool(re.search(r"<canvas|getContext\(", html)),
            "csp": bool(re.search(r"http-equiv=[\"']?Content-Security-Policy", html, re.I))}


def main(src):
    src = Path(src).resolve()
    if src == OUT:
        raise SystemExit("Hãy chọn file gốc, không phải bản đã ghép")
    html = src.read_bytes().decode("utf-8-sig")
    out, info = patch(html), inspect(html)
    OUT.write_bytes(out.encode("utf-8"))
    print(f"Đã tạo {OUT}\nMở start.bat rồi vào http://127.0.0.1:8765/terminal.html")
    print("Thư viện chart nhận ra:", ", ".join(info["libs"]) or ("tự vẽ bằng canvas" if info["canvas"] else "không rõ"))
    if info["csp"]:
        print("Lưu ý: file có Content-Security-Policy, nếu không thấy nút Volatility thì chính sách này đang chặn script.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
