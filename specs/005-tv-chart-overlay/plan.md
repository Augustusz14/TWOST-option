# Implementation Plan: Vẽ indicator của tool lên nến có bấc thật

**Branch**: `indicator-exposure` (chưa tách nhánh riêng) | **Date**: 2026-12-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/005-tv-chart-overlay/spec.md`

## Summary

Người dùng cần một chart trong Option Desk có nến cao/thấp thật (có bấc như TradingView) và ba indicator Heat Tracker, Exposure, EOD levels nằm đúng giá, đúng giờ trên đó. Cách làm được chọn ở Phase 0 bằng tranh luận hai bên, hai vòng ([research.md](research.md)). Hai bên cùng chốt:

- Không có cách chính thức nào để TradingView vẽ indicator của tool trong chart nhúng (widget không nạp Pine, không có API toạ độ; Advanced Charts không cấp cho cá nhân; Pine Seeds đã đóng).
- Giữ chart canvas của tool, chỉ đổi nguồn nến sau `/api/bars`: Alpaca Market Data, nến cũ hơn 15 phút lấy SIP (bấc đủ), 15 phút gần nhất lấy IEX (thời gian thực, một sàn, có nhãn); quay về trtrade1 khi lỗi. Gói 99 USD/tháng thì toàn bộ là SIP thời gian thực.
- Kiểu "TradingView candles" giữ lại, đã đổi sang giá CFD Vantage (không chậm 15 phút).

Phần làm được ngay đã làm (đổi mã Vantage, đồng hồ đếm ngược). Ngày 2026-12-25 người dùng chọn **giữ chỉ trtrade1**: phần nến Alpaca (D2–D4) không làm, kế hoạch dừng ở đây và không sang `/speckit-tasks`. Data model, contract và quickstart giữ lại làm hồ sơ cho lần sau nếu người dùng đổi ý.

## Technical Context

**Language/Version**: Python 3.13 (server, pages/desk.py chạy bằng Pyodide); JavaScript thuần ES module (panel/), không bước build

**Primary Dependencies**: numpy, requests (server); trình duyệt (canvas 2D, shadow DOM). Thư viện hay dịch vụ nến mới: NEEDS CLARIFICATION (Phase 0)

**Storage**: file JSON trong data/ (cache trtrade1, daily); nến mới có cần cache không: NEEDS CLARIFICATION

**Testing**: unittest (`python -m unittest`), tests/test_*.py; kiểm trên trình duyệt bằng preview "layout" (cổng 8766)

**Target Platform**: trình duyệt máy bàn; server chỉ nghe 127.0.0.1; trang GitHub (pages/) có CSP chặt

**Project Type**: web app cục bộ (server Python + giao diện JS) kèm bản tĩnh trên GitHub Pages

**Performance Goals**: cuộn, phóng mượt 60 khung/giây; nến và lớp vẽ đổi trong cùng một khung hình (FR-003, SC-004)

**Constraints**: số option chỉ từ trtrade1; không dùng đường lấy dữ liệu không chính thức; key theo Hiến chương III; nguồn nến, độ trễ và cách đưa indicator lên nến: NEEDS CLARIFICATION

**Scale/Scope**: một người dùng; QQQ, SPY, GLD; khung 1m tới W; mỗi lần hiện tối đa khoảng 1500 nến

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc | Trước Phase 0 | Ghi chú |
|---|---|---|
| I. Số liệu trung thực | Đạt | FR-005 bắt ghi nguồn, độ trễ nến và giờ số option |
| II. Tự tính, tự thiết kế | Đạt | Indicator vẫn tự tính; nến của bên thứ ba chỉ để hiển thị |
| III. Key ở lại trên máy | Cần xem lại sau Phase 0 | Nếu nguồn nến cần key, trang GitHub hiện chỉ được gửi key tới trtrade1: phải sửa hiến chương, có lý do và tăng phiên bản |
| IV. Kiểm được bằng số | Đạt | SC-001..SC-003 đo được bằng số |
| V. Đơn giản | Cần xem lại sau Phase 0 | Thêm thư viện hay dịch vụ phải chứng minh là cần |
| Giới hạn | Đạt | Không đặt lệnh, không khuyến nghị |

Không có vi phạm chặn Phase 0.

### Kiểm lại sau Phase 1

| Nguyên tắc | Kết quả | Ghi chú |
|---|---|---|
| I | Đạt | mỗi nến mang `src`; dòng trạng thái ghi đoạn SIP, IEX và giờ số option; widget Vantage tự ghi "Indicative data" |
| II | Đạt | không thêm thư viện vẽ; Lightweight Charts bị loại |
| III | Đạt ở bản server (key trong `.env`); trang GitHub chặn tới khi người dùng duyệt sửa lên 1.2.0 | điều khoản Alpaca cấm chia sẻ key và phân phối lại: trang chỉ là mã, mỗi người tự nhập key |
| IV | Đạt | kiểm thử bằng dữ liệu Alpaca mẫu ghi sẵn; SC-001 đo trên nến SIP |
| V | Đạt | gọi REST bằng `requests` có sẵn, không thêm thư viện |

Luật dự án "server chỉ lấy số từ trtrade1" (bộ nhớ dự án) bị nới cho riêng nến: phải được người dùng đồng ý trước khi làm.

**Technical Context đã chốt**: nguồn nến Alpaca Market Data REST (`requests`); cache nến SIP đã đóng trong bộ nhớ server; độ trễ: phút mới nhất ~1 giây (IEX), bấc đủ sau 15 phút (SIP).

## Project Structure

### Documentation (this feature)

```text
specs/005-tv-chart-overlay/
├── plan.md              # File này
├── research.md          # Phase 0: tranh luận hai bên và quyết định
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/           # Phase 1
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
server/          # app.py (API), exposure.py (bars), trtrade.py (nguồn trtrade1)
panel/           # terminal.js (chart, candles(), kiểu TradingView), indicators/*.js, theme.css
pages/           # bản GitHub: index.html (CSP), desk.py, worker.js
tradingview/     # heat_tracker.pine, xuat.py
tests/           # unittest
```

**Structure Decision**: giữ cấu trúc hiện có; phần mới đặt vào các thư mục trên, chốt sau Phase 0.
