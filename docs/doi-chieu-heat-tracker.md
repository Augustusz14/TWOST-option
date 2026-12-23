# Bảng test Heat Tracker: bản của mình và Quantdecay, QQQ

Do `python -m tools.parity.report` tạo ra. Số của mình chỉ lấy từ trtrade1; số Quantdecay đọc từ Replay.

Cách chấm: wall phải trùng đúng strike; flip lệch không quá 0,25 điểm, hoặc cả hai bên cùng trống. Đạt khi trên 95% số phút khớp. Trong ngoặc là số phút so được.

## Kết quả từng mức

| Mức | Khớp, chỉ OI | Khớp khi thêm khối lượng ước lượng (phiên để riêng) | Phiên thấp nhất | Kết luận |
|---|---|---|---|---|
| CR | 69.7% (3890) | 76.6% | 0.0% (2026-12-16) | chưa đạt |
| PS | 71.7% (3890) | 76.7% | 0.0% (2026-12-09) | chưa đạt |
| Call wall 2 | 43.9% (148) | – | 6.7% (2026-12-15) | chưa đạt |
| Call wall 3 | 33.6% (146) | – | 0.0% (2026-12-11) | chưa đạt |
| Put wall 2 | 49.4% (154) | – | 0.0% (2026-12-21) | chưa đạt |
| Put wall 3 | 27.2% (147) | – | 0.0% (2026-12-10) | chưa đạt |
| Flip | 50.0% (3890) | 64.2% | 13.1% (2026-12-08) | chưa đạt |

## Từng phiên

| Phiên | CR | PS | Call wall 2 | Call wall 3 | Put wall 2 | Put wall 3 | Flip |
|---|---|---|---|---|---|---|---|
| 2026-12-08 | 71.7% (389) | 4.9% (389) | 46.7% (15) | 33.3% (15) | 66.7% (15) | 13.3% (15) | 13.1% (389) |
| 2026-12-09 | 100.0% (389) | 0.0% (389) | 60.0% (15) | 46.7% (15) | 46.7% (15) | 46.2% (13) | 59.9% (389) |
| 2026-12-10 | 100.0% (389) | 100.0% (389) | 30.8% (13) | 21.4% (14) | 86.7% (15) | 0.0% (13) | 93.1% (389) |
| 2026-12-11 | 81.0% (389) | 100.0% (389) | 64.3% (14) | 0.0% (13) | 50.0% (14) | 21.4% (14) | 17.2% (389) |
| 2026-12-14 | 100.0% (389) | 99.2% (389) | 53.8% (13) | 0.0% (14) | 38.5% (13) | 41.7% (12) | 46.0% (389) |
| 2026-12-15 | 18.0% (389) | 100.0% (389) | 6.7% (15) | 0.0% (13) | 13.3% (15) | 78.6% (14) | 68.1% (389) |
| 2026-12-16 | 0.0% (389) | 100.0% (389) | 21.4% (14) | 21.4% (14) | 86.7% (15) | 86.7% (15) | 28.3% (389) |
| 2026-12-17 | 72.2% (389) | 39.1% (389) | 84.6% (13) | 42.9% (14) | 46.7% (15) | 0.0% (15) | 45.5% (389) |
| 2026-12-18 | 81.7% (389) | 73.5% (389) | 57.1% (21) | 81.8% (22) | 54.5% (22) | 0.0% (23) | 53.7% (389) |
| 2026-12-21 | 72.5% (389) | 100.0% (389) | 13.3% (15) | 58.3% (12) | 0.0% (15) | 0.0% (13) | 75.3% (389) |

Mức tính trên GEX mọi kỳ hạn cộng dồn từ 09:30. trtrade1 không có khối lượng 0DTE; cột ước lượng suy khối lượng từ đường giá,
là ước lượng chứ không phải số đo. Phần đã chứng minh và phần mới suy ra: `specs/003-heat-parity/research.md`.

## Từng cài đặt

52 mục: 21 giống mẫu, 27 chạy được nhưng chưa quan sát trên mẫu, 4 chưa thử. Kết quả bấm thử lấy từ `specs/002-heat-tracker-exposure/checklists/parity.md`.

| # | Mục | Mẫu | Chuột | Phím | Kết luận |
|---|---|---|---|---|---|
| 1 | Greek → DEX, VEX, CHEX | đã thấy | đạt | đạt | giống mẫu |
| 2 | Wall 1 tắt / bật | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 3 | Wall 2 tắt / bật | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 4 | Wall 3 tắt / bật | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 5 | Flip tắt / bật | đã thấy | đạt | chưa thử | giống mẫu |
| 6 | GWAP tắt / bật | đã thấy | đạt | chưa thử | giống mẫu |
| 7 | All | đã thấy | đạt | chưa thử | giống mẫu |
| 8 | None | đã thấy | đạt | chưa thử | giống mẫu |
| 9 | Line | đã thấy | đạt | đạt | giống mẫu |
| 10 | Dots | đã thấy | đạt | đạt | giống mẫu |
| 11 | Surface (Universal) | đã thấy | đạt | đạt | giống mẫu |
| 12 | Intensity kéo thấp, cao | đã thấy | đạt | đạt | giống mẫu |
| 13 | Strength kéo thấp, cao | đã thấy | đạt | đạt | giống mẫu |
| 14 | Number of strikes 5 / 10 / All | đã đọc mục | đạt | đạt | nút chạy, chưa có số mẫu |
| 15 | Labels show Value / % of peak | đã đọc mục | chưa thử | đạt | nút chạy, chưa có số mẫu |
| 16 | Labels at Right edge / Last candle / Left edge | đã đọc mục | chưa thử | đạt | nút chạy, chưa có số mẫu |
| 17 | Hold a row against a near-equal strike | đã đọc mục | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 18 | Labels tắt / bật | đã đọc mục | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 19 | Opacity kéo thấp, cao | đã thấy | đạt | chưa thử | giống mẫu |
| 20 | Colours: 5 bộ có sẵn | đã thấy | chưa thử | đạt | giống mẫu |
| 21 | Colours: Custom colour | chưa quan sát | chưa thử | chưa thử | chưa thử |
| 22 | Positive, Negative đổi màu | chưa quan sát | chưa thử | chưa thử | chưa thử |
| 23 | Hoàn tác từng màu | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 24 | Call walls, Put walls | chưa quan sát | chưa thử | chưa thử | chưa thử |
| 25 | Flip path, GWAP path | chưa quan sát | chưa thử | chưa thử | chưa thử |
| 26 | Labels on price scale | đã thấy | đạt | chưa thử | giống mẫu |
| 27 | Values in status line | đã thấy | đạt | chưa thử | giống mẫu |
| 28 | From / To | đã đọc mục | đạt | đạt | nút chạy, chưa có số mẫu |
| 29 | Current interval and above | đã thấy | đạt | chưa thử | giống mẫu |
| 30 | Current interval and below | đã thấy | đạt | chưa thử | giống mẫu |
| 31 | Current interval only | đã thấy | đạt | chưa thử | giống mẫu |
| 32 | All intervals | đã thấy | đạt | chưa thử | giống mẫu |
| 33 | Dòng trạng thái | đã thấy | đạt | không áp dụng | giống mẫu |
| 34 | Ok lưu | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 35 | Cancel trả về cũ | đã thấy | đạt | đạt | giống mẫu |
| 36 | Esc trả về cũ | chưa quan sát | không áp dụng | đạt | nút chạy, chưa có số mẫu |
| 37 | Nút đóng | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 38 | Templates: lưu, áp dụng, xoá | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 39 | Ẩn / hiện | chưa quan sát | đạt | chưa thử | nút chạy, chưa có số mẫu |
| 40 | Bánh răng | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 41 | Xoá, thêm lại | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 42 | More | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 43 | Số đổi theo con trỏ | đã thấy | đạt | chưa thử | giống mẫu |
| 44 | Thanh đúng strike khi kéo, zoom | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 45 | Greek | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 46 | Kỳ hạn | chưa quan sát | chưa thử | đạt | nút chạy, chưa có số mẫu |
| 47 | Hộp cài đặt | đã đọc mục | đạt | đạt | nút chạy, chưa có số mẫu |
| 48 | Đổi mã | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 49 | Đổi khung thời gian | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 50 | Kéo ngang, kéo dọc | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 51 | Zoom | chưa quan sát | đạt | đạt | nút chạy, chưa có số mẫu |
| 52 | Con trỏ và nhãn trục | chưa quan sát | đạt | không áp dụng | nút chạy, chưa có số mẫu |
