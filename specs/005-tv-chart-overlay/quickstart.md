# Quickstart: kiểm nến có bấc thật dưới indicator

## Chuẩn bị

1. Người dùng mở tài khoản Alpaca (Paper Only là đủ) và tạo key dữ liệu.
2. Thêm vào `.env`: `ALPACA_API_KEY_ID=...` và `ALPACA_API_SECRET_KEY=...` (không đưa vào git).
3. Chạy server thử: preview "layout" trong `.claude/launch.json` (cổng 8766), hoặc `python -m tools.dev_layout`.

## Kịch bản

| # | Làm | Kết quả đúng | Ứng với |
|---|---|---|---|
| 1 | Mở chart QQQ, khung 1m, trong giờ giao dịch | nến có bấc ở mọi phút có cao/thấp khác thân; dòng trạng thái ghi "SIP tới HH:MM · IEX (một sàn) … · số option trtrade1 HH:MM" | FR-001, FR-005 |
| 2 | Chọn 20 nến `sip` ngẫu nhiên, gọi thẳng Alpaca cùng phút, so cao và thấp | 20/20 trùng | SC-001 |
| 3 | Bật EOD levels, Exposure; rê chuột tới CR, PS, wall ở 3 mức phóng | giá ở trục bằng giá của mức, lệch ≤ 1 điểm ảnh | FR-002, SC-002 |
| 4 | Rê chuột vào 20 ô Heat Tracker | giờ của ô và nến dưới con trỏ trùng 20/20 | SC-003 |
| 5 | Cuộn và phóng liên tục 10 giây | không lúc nào mức hay lưới tụt sau nến | FR-003, SC-004 |
| 6 | Chờ qua mốc 15 phút của một nến `iex` | nến đó thành `sip`, có thể dài bấc ra; nhãn IEX dời theo | D2 |
| 7 | Đổi key sai trong `.env`, tải lại | chart hiện nến trtrade1, ghi lý do lỗi của Alpaca | FR-008 |
| 8 | Xoá key khỏi `.env` | chart như hiện nay, không báo lỗi | contract |
| 9 | Mở cài đặt Heat Tracker, đổi Intensity, Ok; tắt Exposure trong chú giải; dùng Replay và công cụ vẽ | mọi thứ chạy như chart cũ | FR-007 |
| 10 | Chọn kiểu "TradingView candles" | chart Vantage, nhãn "Indicative data", không chậm 15 phút | FR-010, D5 |

## Kiểm tự động

`python -m unittest tests.test_indicator tests.test_pages tests.test_drawings` và kiểm thử mới cho nguồn nến (dữ liệu Alpaca mẫu ghi sẵn, không gọi mạng): gộp SIP + IEX, thay IEX bằng SIP, quay về trtrade1, số indicator không đổi khi đổi nguồn nến.
