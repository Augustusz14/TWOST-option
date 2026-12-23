# Vòng lặp ước lượng khối lượng 0DTE (23/12/2026)

Mục tiêu: CR, PS, flip khớp trên 95% số phút ở phiên để riêng. **Chưa đạt.** Chỉ dùng số trtrade1.

| QQQ, 10 phiên 08–21/12, phiên để riêng | CR | PS | Flip |
|---|---|---|---|
| Đang chạy (chỉ OI) | 69,7 | 71,7 | 49,7 |
| Vòng 1 (`tim.py`, 150 cấu hình, 10 tham số) | 69,6 | 71,4 | 63,6 |
| Vòng 2 (`tim2.py`, 500 cấu hình, 7 tham số, gộp 15 bản) | 77,6 | 73,9 | 73,0 |
| Mỗi phiên tự chọn cấu hình tốt nhất cho từng mức, sau khi biết đáp án | 88,7–89,4 | 88,0–93,2 | 87,0–87,5 |

22/12, 80 phút đầu, không dùng để chọn: CR 100, PS 5 (chỉ OI: 1,2), flip 100.
Hàng cuối nằm dưới 95%, nên dạng ước lượng từ đường giá này khó đạt dù tìm thêm.

Vòng 3: endpoint `atas` của trtrade1 có khối `hau` = [strike, GEX đo theo giao dịch (suy đoán), GEX chuẩn, cột 3 chưa rõ nghĩa]. Không có lịch sử.
Một ảnh 10:51 ngày 22/12, strike 650–690: phần Quantdecay lớn hơn GEX chuẩn được giải thích (R² bỏ từng strike) 0,30 bởi ước lượng từ giá,
0,55 khi thêm |cột 3| theo phía. Mới một ảnh, ảnh hai bên lệch vài phút. Đang ghi mỗi phút vào `data/ours/atas/` bằng `ghi_atas.py`.

## Đã đưa vào tool (23/12/2026)

`tim3.py`: chỉ dùng giá tới phút đang xem, trung bình 15 cấu hình (`chon.json`). Phiên để riêng: CR 76,8, PS 73,9, flip 71,5%. Kém hơn khi tắt ở 14/12
(CR 100 → 65, PS 99 → 70) và 21/12 (PS 100 → 79). Máy chủ (`volume_est`, `frame_unit`) ra cùng mức với bản này ở 99,5 / 100 / 99,2% số phút phiên 22/12.
IV phải suy từ khung từng phút; dùng IV cuối phiên thì flip chỉ trùng 29%.

Vòng 4 chưa chạy: bản ghi `atas` phiên 22/12 dừng ở 11:24 giờ NY, chỉ có 4 ảnh.
