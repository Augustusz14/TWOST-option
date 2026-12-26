# Option Desk: chart, Exposure, Volatility, Triggers (chạy trên máy)

Bộ Volatility 10 phần, Heat Tracker (lưới GEX, wall, gamma flip, GWAP) và 22 trigger cho QQQ, SPY, GLD. Dùng cá nhân; bản trên máy chỉ máy này mở được.

- **Chạy:** bấm đúp `start.bat`, trang mở tại http://127.0.0.1:8765. Cần Python 3 với `numpy` và `requests`. Để cửa sổ đen mở thì trigger mới chạy (mỗi 5 phút trong giờ giao dịch).
- **Link GitHub:** https://augustusz14.github.io/TWOST-option/, nhập key trtrade1 là xem được số theo phút, không cần bật `start.bat`. Key chỉ nằm trong trình duyệt và chỉ gửi tới trtrade1. Sửa `panel/` hoặc `server/` xong thì chạy `python -m tools.build_pages --push` để link đổi theo. Thử trên máy: `python -m tools.dev_pages`.
- **Dữ liệu:** chỉ lấy từ trtrade1 (key trong `.env`). Không có khối lượng từng hợp đồng nên GWAP và Flow Tracker để trống; OI là số suy ra. Lịch sử chỉ khoảng 10 phiên, server tự lưu thêm mỗi ngày.
- **Giao diện:** `panel/main.js`, layout theo số đo ở [docs/layout-mau.md](docs/layout-mau.md). Bốn trang: Terminal (chart), Exposure, Volatility, Triggers.
- **Công thức:** [docs/suy-nguoc-cong-thuc.md](docs/suy-nguoc-cong-thuc.md) ghi phần đã khớp và chưa khớp với Quantdecay.
- **Trigger:** [docs/trigger-volatility.md](docs/trigger-volatility.md). Luật do mình thiết kế, không phải luật của Quantdecay. Luật RR25, BF25 cần 15 phiên lịch sử mới bắt đầu báo.
- **Indicator, mỗi cái một file trong `panel/indicators/`:** `heat-tracker.js`, `exposure.js`, `eod-levels.js`; ba file không gọi nhau, chỉ dùng chung `shared.js`. Không phụ thuộc thư viện chart, chart chủ chỉ cần đưa hai hàm đổi toạ độ. `panel/indicator.js` là cửa vào gom cả ba, kèm OI × IV và Expected range.
- **TradingView:** `tradingview/heat_tracker.pine` là bản Pine Script của Heat Tracker (kiểu Line, GEX). Pine không gọi được API, nên bấm đúp `tradingview/xuat.bat` (QQQ; mã khác: `python -m tradingview.xuat SPY`) rồi dán chuỗi vào ô "Dữ liệu option" của indicator. Dán lại ít nhất mỗi phiên một lần. Chuỗi `HT2` cần file Pine từ 25/12/2026 trở đi.
- **Ghép vào Option Terminal:** tự tải file `.html` từ trtrade1, chạy `python tools/patch_terminal.py "đường dẫn file"`, rồi mở http://127.0.0.1:8765/terminal.html. File gốc không bị sửa.
- **Đối chiếu với Quantdecay:** `python tools/compare_month.py`, kết quả ở [docs/doi-chieu-quantdecay.md](docs/doi-chieu-quantdecay.md). Cần `data/quantdecay/replay/*.csv`.
- **Key trtrade1:** để trong `.env` theo mẫu `.env.example`. Máy chủ (`server/trtrade.py`) và `tools/fetch_trtrade.py` đọc key này và chỉ gửi nó tới trtrade1.xyz. Không có key thì không có số, vì server không dùng nguồn khác.
- **Ước lượng khối lượng:** nút trong cài đặt Heat Tracker, bật sẵn, chỉ QQQ. Suy từ đường giá nên tên mức kèm "est.", **chưa đạt 90%** (CR 77, PS 84, flip 78% ở 13 phiên QQQ, khung 1m). Cách chọn: `data/ours/vol-thu/README.md`.
- **Tải từ GitHub về:** repo không có `.env` và không có dữ liệu trong `data/`. Tạo `.env` theo `.env.example` rồi mới chạy được; một số bài kiểm thử cần `data/quantdecay/` nên chỉ chạy trên máy có dữ liệu.
- **Kiểm thử:** `python -m unittest discover -s tests -t .`

GEX giả định dealer long call và short put, không phải vị thế thật. Đây không phải lời khuyên giao dịch.
