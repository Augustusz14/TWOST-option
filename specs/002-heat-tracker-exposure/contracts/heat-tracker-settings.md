# Hộp cài đặt Heat Tracker

Đọc trực tiếp trên mẫu ngày 21/12/2026 lúc 11:03 New York, và từ ảnh người dùng gửi. "Mặc định" là giá trị đang đặt trên chart của người dùng lúc đọc.

## Inputs

| Mục | Loại | Lựa chọn | Mặc định |
|---|---|---|---|
| Greek | ô chọn | GEX, DEX, VEX, CHEX | GEX |
| Wall 1 · CR / PS | bật tắt | Call Resistance / Put Support | bật |
| Wall 2 | bật tắt | Call Wall 2 / Put Wall 2 | bật |
| Wall 3 | bật tắt | Call Wall 3 / Put Wall 3 | bật |
| Flip | bật tắt | đường gamma flip | bật |
| GWAP | bật tắt | đường GWAP | bật |
| All / None | nút | bật hoặc tắt cả nhóm | |

## Style

| Mục | Hiện khi Type là | Lựa chọn | Mặc định |
|---|---|---|---|
| Type | luôn | Line, Dots, Surface (Universal) | Line |
| Number of strikes | Dots | 5, 10, All | 5 |
| Labels show | Dots | Value, % of peak | Value |
| Labels at | Dots | Right edge, Last candle, Left edge | Right edge |
| Colours | luôn | Dashboard theme (Settings), Cyan / amber, Green / red, Green / violet, The chart's candle colours, Custom colour | Dashboard theme |
| Positive, Negative | luôn | ô màu, nút hoàn tác "Follow the chart" | #00d4ff, #ffb347 |
| Intensity | Line | thanh trượt | 68,4% |
| Strength | Line | thanh trượt | 100% |
| Intensity (riêng của tool) | Dots | thanh trượt 0 đến 97%, dưới 25% ghi all; ẩn chấm nhỏ hơn mức này so với ô lớn nhất cùng phút (sửa 25/12, specs/006) | all |
| Strength (riêng của tool) | Dots | thanh trượt, độ đậm chấm và quầng sáng | 100% |
| Opacity | Surface | thanh trượt, giá trị bên trong 0 đến 0,94, bước 0,02 | 100% khi giá trị trong là 0 |
| Hold a row against a near-equal strike | Dots | bật tắt | bật |
| Labels | Dots | bật tắt | bật |
| Call walls, Put walls, Flip path, GWAP path | luôn | ô màu, nút hoàn tác | #00d4ff, #ffb347, #a78bfa, #e8ecf4 |
| Labels on price scale | luôn | ghi giá của các mức lên trục giá | bật |
| Values in status line | luôn | ghi số trong dòng chú giải tại con trỏ | bật |

## Visibility

- From, To: 1m, 2m, 3m, 5m, 10m, 15m, 30m, 45m, 1h, 2h, 3h, 4h, D, W, M. Mặc định 1m đến M.
- Nút nhanh: Current interval and above, Current interval and below, Current interval only, All intervals.
- Dòng trạng thái, ví dụ "Currently drawn on every interval."

## Chân hộp

Templates, Cancel, Ok. Nút đóng ở góc phải trên.

## Tác động đã thấy trên mẫu

- Đổi Type thì các mục phụ thuộc đổi ngay trong hộp, chưa cần Ok.
- Cancel trả Type, Colours, Intensity, Strength về giá trị cũ (đã mở lại hộp để kiểm).
- Type = Line: mỗi strike là một dải ngang mảnh theo thời gian, đậm nhạt theo độ lớn, dải hết ở nến cuối.

Tác động của mọi mục còn lại lên hình vẽ: **chưa quan sát**, vì phiên đăng nhập trên mẫu bị ngắt lúc đang đọc.
