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

## Vòng 5 và 6 (23/12/2026, tối): vẫn chưa đạt, và có trần

| QQQ 1m, 10 phiên 08–21/12 | CR | PS | Flip |
|---|---|---|---|
| Bản trong tool (`tim3.py`), phiên để riêng | 76,8 | 73,9 | 71,5 |
| Vòng 5 (`tim5.py`, tiến hoá 8 tham số), phiên để riêng | 73,1 | 74,2 | 71,8 |
| Vòng 6 (`tim6.py`, 15 tham số, bù kỳ hạn thiếu tới 22/01), phiên để riêng | 73,3 | 78,5 | 71,1 |
| Trần (`tran6.py`): 15 tham số chỉnh riêng từng phiên, ĐÃ BIẾT đáp án | 92,1 | 97,7 | 86,9 |

- Sai số chuẩn theo phiên của vòng 6: CR 9, PS 8,5, flip 4 điểm. Các bản trên không phân biệt được với nhau, nên không thay bản trong tool.
- Điểm trên chính phiên dùng để học: vòng 5 khoảng 80, vòng 6 khoảng 83.
- `tran.py`: trên lưới mẫu 5m (16, 18, 21/12), cộng đúng phần thiếu phía ngoài tiền thì CR 95/97/100, PS 100/99/100, flip 73/92/99. Phần thiếu đúng là chỗ cần, nhưng
  `hopdong.py` hồi quy thẳng số hợp đồng thiếu chỉ được R² −0,10 / 0,14 / 0,38 ở lưới để riêng; tổng đoán bằng 0,56 đến 1,30 lần tổng thật.
- **Đính chính vòng 3:** cột 3 của `hau` không thêm thông tin. Cùng ảnh 10:51 ngày 22/12, 31 strike (`cot3b.py`): gamma một hợp đồng một mình R² 0,64; thêm
0DTE ngoài tiền
  là 0,57; thêm tiếp |cột 3| vẫn 0,57. Mức tăng lên 0,55 trước đây có lẽ do cột 3 đi theo gamma. Mới một ảnh.
- Cột 3 không phải khối lượng cộng dồn: tổng |cột 3| giữa các ảnh lúc tăng lúc giảm (`cot3.py`). `hau` đổi khoảng 10 phút một lần, không phải mỗi phút.

## Chấm trên lưới mẫu 1 phút (22/12/2026, 09:30–10:49, 80 cột)

Lưới 1 phút duy nhất đang có; phiên này không dùng để chọn tham số. Mức mẫu tính từ chính lưới đó bằng quy tắc đã khớp (`mau1m.py`, `mau1m6.py`).

| | CR | PS | Flip |
|---|---|---|---|
| Tool, tắt ước lượng | 100 | 0 | 100 |
| Tool, bật ước lượng | 100 | 5 | 100 |
| Vòng 6 (6 lần học khác nhau) | 100 | 5, 5, 5, 5, 20, 5 | 100 |
| Cộng đúng phần thiếu ngoài tiền | 100 | 46 | 100 |
| Thay ô thật ở strike cách giá tối đa 10 điểm | 100 | 97,5 | 100 |
| Trần: 15 tham số chỉnh thẳng trên 80 phút này | 100 | 97,5 | 100 |

- PS sai vì hai strike gần hoà: cộng dồn tới 10:49, triệu USD, mẫu 660 = −33.631 và 665 = −34.028; tool −25.890 và −30.473; bật ước lượng −28.014 và −39.295.
- Ước lượng khối lượng so với phần thiếu thật, từng ô cách giá tối đa 12 điểm: R² 0,12, tương quan 0,49, tổng bằng 0,51 lần.
- CR và flip 100% nhưng trong 80 phút này CR mẫu không đổi (680), nên chưa nói được gì nhiều.

## Vòng 7 đến 13 (23/12/2026, đêm): 11 phiên lưới mẫu 1 phút từ Replay, vẫn chưa đạt 95%

Lưới: Quantdecay, Replay, khung 1m, All gamma, đọc từng ô, 08 đến 22/12/2026 (11 phiên, 390 phút x 119–120 strike, không ô nào trống). Nhập bằng `nhap1m.py`,
nằm ở `data/quantdecay/grid/QQQ-<ngày>-1m-gex.json` (git bỏ qua). Lưới 22/12 so với lưới đọc trực tiếp hôm đó: 99,3% ô trùng.

**Cách mẫu tính một ô:** tổng gamma x (OI + khối lượng trong ngày) x dấu, chỉ của những hợp đồng CÓ KHỚP LỆNH trong phút đó. Bằng chứng: strike xa nhảy giữa vài mức rời rạc
theo từng phút, đúng bằng tổng của từng nhóm kỳ hạn; phần thiếu ở 0DTE lớn dần mượt như khối lượng luỹ kế và đổi dấu khi giá đi qua strike. Quy tắc từ ô ra mức thì đã đúng.

Điểm dưới đây: % số phút mức trùng mẫu, trung bình 11 phiên, mỗi phiên chấm bằng tham số học không có phiên đó (riêng "đang có trong tool" đã được chọn trên chính 10 trong 11 phiên này, nên hơi cao;
điểm để riêng của nó là 76,8 / 73,9 / 71,5).

| Bản | CR | PS | Flip | TB |
|---|---|---|---|---|
| Chỉ OI (tool khi tắt ước lượng) | 74,4 | 68,9 | 47,0 | 63,4 |
| Đang có trong tool | 83,1 | 75,6 | 72,7 | 77,2 |
| Vòng 10 (`tim10.py`: từng hợp đồng, xác suất có mặt và khối lượng riêng, 66 tham số) | 77,9 | 78,9 | 61,4 | 72,7 |
| Vòng 10, nặng ô gần giá | 75,6 | 82,6 | 68,9 | 75,7 |
| Vòng 12 (`tim12.py`: kỳ xa theo xác suất có mặt, dò lại hằng số 0DTE) | 80,1 | 74,8 | 68,6 | 74,5 |
| Vòng 13 (`gop13.py`): kỳ xa nhân xác suất có mặt | 74,3 | 86,9 | 71,4 | 77,5 |
| Vòng 13: trung bình bản trong tool và dòng trên | 83,3 | 81,0 | 72,1 | 78,8 |

- Không bản nào hơn hẳn bản trong tool. Dòng cuối hơn 5 điểm ở PS nhưng phần lớn từ một phiên (09/12: 14 → 63), và được chọn sau khi nhìn khoảng 25 biến thể. Không đưa vào tool.
- **Vì sao không tới 95%** (`nhieu.py`, `gop11.py`): lấy lưới mẫu thật rồi làm sai phần khối lượng của mỗi strike một tỉ lệ ngẫu nhiên. 8 phiên:

| Khối lượng mỗi strike sai | CR | PS | Flip |
|---|---|---|---|
| 5% | 95,1 | 99,1 | 97,2 |
| 10% | 89,9 | 98,2 | 94,8 |
| 20% | 81,8 | 95,8 | 87,7 |
| 45% | 59,8 | 84,6 | 73,8 |

  Đoán từ đường giá đang sai khoảng 42% (tính theo độ lớn từng strike). Cả ba mức trên 95% cần sai không quá khoảng 5%, tức phải là khối lượng thật.
- Biết đúng ô trong 12 điểm quanh giá mà kỳ xa vẫn theo OI: 81,4 / 82,7 / 91,8. Vậy cần cả việc hợp đồng xa có khớp trong phút hay không.
- `hau7.py`: 4 ảnh `hau` ngày 22/12. Phần (đo − chuẩn) tương quan với phần thiếu 0,27 / 0,12 / −0,08 / −0,27, cột 3 từ −0,11 đến −0,23: không phải khối lượng. Cột "chuẩn" gần như trùng GEX từ OI.
- 23/12, 10:34 NY, đọc trực tiếp: mẫu CR 680, PS 660, flip 668,46; tool tắt 670 / 660 / 667,47; bật 680 / 665 / 669,04.

## Vòng 14 (25/12/2026): OI đổi qua đêm, IV từng strike, và trần của ước lượng. Không đưa gì vào tool

Sai số = tổng |đoán - thật| / tổng |thật|, trọng số là GEX một hợp đồng; strike ngoài tiền trong 12 điểm quanh giá, trung vị từng khối 30 phút.
- `data/ours/heat-oi/doi_oi.py`: OI hôm nay trừ hôm trước của cùng hợp đồng, 10 phiên, học trên phiên khác. Đang có 59%; thêm OI đổi qua đêm 66%; mọi cách học lại đều 66-67%.
- `data/ours/heat-oi/rung_iv.py`: IV 0DTE lệch hay rung so với hai strike bên, 11 phiên: tương quan với phần còn sai 0,02 / -0,06 / -0,08, đổi dấu theo phiên.
- Trần: đang có 58%, một hệ số đúng cho cả phiên 54%, một hệ số đúng cho từng strike 34%. Vậy không phép nhân cố định nào theo strike tới được mức 5% cần có.
