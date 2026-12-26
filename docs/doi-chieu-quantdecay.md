# Đối chiếu từng phiên với Quantdecay, QQQ

Bảng do `tools/compare_month.py` ghi ngày 26/12/2026. Số của mình tính bằng chính hàm của server trên dữ liệu trtrade1 đã lưu; số của mẫu đọc trên màn hình Quantdecay.

- Có 24 phiên mẫu, từ 20/11 tới 24/12/2026. So được 13 phiên, không so được 11 phiên.
- Công thức của bộ Volatility chọn trên 10 phiên (08/12 tới 21/12). 3 phiên 22/12, 23/12, 24/12 để riêng: số mẫu chỉ ghi sau khi đã chốt công thức.
- trtrade1 thay số của cả phiên sau giờ đóng cửa. Mọi số của mình ở đây là bản SAU đóng cửa, kể cả các mốc trong phiên, nên có thể khác số từng hiện lúc phiên đang mở.
- Mẫu chụp mặt IV sau khi quyền chọn ngừng khớp. trtrade1 chỉ còn bản 16:45 của 6 phiên (17/12, 18/12, 21/12, 22/12, 23/12, 24/12); các phiên khác phải dùng bản sớm hơn. Từ nay server hỏi đúng bản đó mỗi phiên.
- Đạt là từ 95% số trở lên nằm trong mức lệch cho phép.

## Từng thẻ

| Thẻ | Số | Lệch cho phép | Mọi phiên | Phiên chọn công thức | Phiên để riêng | 6 phiên có mặt IV 16:45 | Lệch trung bình | Kết quả |
|---|---|---|---|---|---|---|---|---|
| IV Rank | IV 30 ngày | 0,3 điểm vol | 12/13 (92%) | 9/10 (90%) | 3/3 (100%) | 6/6 (100%) | 0,13 điểm vol | **đạt** khi có mặt IV 16:45 |
| IV Rank | HRV 30 phiên | 0,5 điểm vol | – | – | – | – | – | không so được |
| IV Rank | Rank | 1 % | – | – | – | – | – | không so được |
| VRP | Implied | 0,3 điểm vol | 12/13 (92%) | 9/10 (90%) | 3/3 (100%) | 6/6 (100%) | 0,13 điểm vol | **đạt** khi có mặt IV 16:45 |
| VRP | Realised 20 phiên | 0,5 điểm vol | – | – | – | – | – | không so được |
| Term Structure | IV ATM kỳ từ 4 ngày | 0,5 điểm vol | 173/193 (90%) | 126/146 (86%) | 47/47 (100%) | 85/85 (100%) | 0,20 điểm vol | **đạt** khi có mặt IV 16:45 |
| Term Structure | IV ATM kỳ 1–3 ngày | 0,5 điểm vol | 5/23 (22%) | 5/20 (25%) | 0/3 (0%) | 2/8 (25%) | 1,62 điểm vol | chưa đạt |
| Expected Move | Biên độ | 0,1 USD | 2/13 (15%) | 1/10 (10%) | 1/3 (33%) | 2/6 (33%) | 0,91 USD | chưa đạt |
| Expected Move | Giá mốc | 0,25 USD | 4/13 (31%) | 2/10 (20%) | 2/3 (67%) | 2/6 (33%) | 0,61 USD | chưa đạt |
| Volatility Skew | Call gần giá nhất | 0,5 điểm vol | 3/13 (23%) | 1/10 (10%) | 2/3 (67%) | 3/6 (50%) | 2,48 điểm vol | chưa đạt |
| Volatility Skew | Put gần giá nhất | 0,5 điểm vol | 4/13 (31%) | 3/10 (30%) | 1/3 (33%) | 3/6 (50%) | 2,50 điểm vol | chưa đạt |
| Volatility Smile | ATM kỳ gần nhất | 0,5 điểm vol | 2/13 (15%) | 1/10 (10%) | 1/3 (33%) | 2/6 (33%) | 1,61 điểm vol | chưa đạt |
| Volatility Smile | Độ khớp đường cong | 0,5 điểm vol | 0/13 (0%) | 0/10 (0%) | 0/3 (0%) | 0/6 (0%) | 7,27 điểm vol | chưa đạt |
| RR/BF | RR25 kỳ từ 4 ngày | 0,5 điểm vol | 53/79 (67%) | 36/59 (61%) | 17/20 (85%) | 31/38 (82%) | 0,60 điểm vol | chưa đạt |
| RR/BF | BF25 kỳ từ 4 ngày | 0,25 điểm vol | 57/79 (72%) | 40/59 (68%) | 17/20 (85%) | 34/38 (89%) | 0,27 điểm vol | chưa đạt |
| RR/BF | RR25 kỳ 1–3 ngày | 0,5 điểm vol | 7/23 (30%) | 7/20 (35%) | 0/3 (0%) | 1/8 (12%) | 2,96 điểm vol | chưa đạt |
| RR/BF | BF25 kỳ 1–3 ngày | 0,25 điểm vol | 6/23 (26%) | 5/20 (25%) | 1/3 (33%) | 2/8 (25%) | 1,81 điểm vol | chưa đạt |
| RR/BF | Đánh dấu fit quá lỏng | – | 33/102 (32%) | 32/79 (41%) | 1/23 (4%) | 8/46 (17%) | – | chưa đạt |
| Volatility Surface | Lưới IV | – | – | – | – | – | – | không so được |
| Volatility Flow | Giá | 0,25 USD | 50/51 (98%) | 40/40 (100%) | 10/11 (91%) | – | 0,03 USD | **đạt**, riêng phiên để riêng 91% |
| Volatility Flow | IV 0DTE | 0,5 điểm vol | 42/50 (84%) | 35/40 (88%) | 7/10 (70%) | – | 0,53 điểm vol | chưa đạt |
| Volatility Flow | ARV | 0,5 điểm vol | 28/51 (55%) | 21/40 (52%) | 7/11 (64%) | – | 0,75 điểm vol | chưa đạt |
| Volatility Flow | Hợp đồng call, put | – | – | – | – | – | – | không so được |
| Flow Tracker | Mọi số | – | – | – | – | – | – | không so được |

## Từng phiên

Mỗi ô: số đạt / số so được. Dấu – là không so được, lý do ở cuối trang.

| Phiên | IV Rank: IV 30 ngày | VRP: Implied | Term Structure: IV ATM kỳ từ 4 ngày | Term Structure: IV ATM kỳ 1–3 ngày | Expected Move: Biên độ | Expected Move: Giá mốc | Volatility Skew: Call gần giá nhất | Volatility Skew: Put gần giá nhất | Volatility Smile: ATM kỳ gần nhất | Volatility Smile: Độ khớp đường cong | RR/BF: RR25 kỳ từ 4 ngày | RR/BF: BF25 kỳ từ 4 ngày | RR/BF: RR25 kỳ 1–3 ngày | RR/BF: BF25 kỳ 1–3 ngày | RR/BF: Đánh dấu fit quá lỏng | Volatility Flow: Giá | Volatility Flow: IV 0DTE | Volatility Flow: ARV |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 23/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 24/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 25/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 27/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 30/11 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 01/12 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 02/12 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 03/12 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 04/12 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 07/12 | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – | – |
| 08/12 | 1/1 | 1/1 | 12/14 | 0/3 | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 | 5/5 | 0/5 | 2/3 | 0/3 | 4/8 | 4/4 | 4/4 | 2/4 |
| 09/12 | 1/1 | 1/1 | 8/16 | 0/2 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/6 | 2/6 | 0/2 | 0/2 | 0/8 | 4/4 | 2/4 | 2/4 |
| 10/12 | 1/1 | 1/1 | 17/17 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 6/7 | 4/7 | 0/1 | 0/1 | 3/8 | 4/4 | 2/4 | 1/4 |
| 11/12 | 1/1 | 1/1 | 14/17 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 2/7 | 5/7 | 1/1 | 1/1 | 3/8 | 4/4 | 3/4 | 1/4 |
| 14/12 | 1/1 | 1/1 | 11/15 | 2/3 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 1/5 | 2/5 | 0/3 | 0/3 | 4/8 | 4/4 | 4/4 | 3/4 |
| 15/12 | 0/1 | 0/1 | 14/14 | 1/3 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 3/5 | 4/5 | 2/3 | 2/3 | 5/8 | 4/4 | 4/4 | 2/4 |
| 16/12 | 1/1 | 1/1 | 12/15 | 0/2 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 5/6 | 6/6 | 1/2 | 1/2 | 6/8 | 4/4 | 4/4 | 2/4 |
| 17/12 | 1/1 | 1/1 | 15/15 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 0/1 | 7/7 | 6/7 | 0/1 | 0/1 | 3/8 | 4/4 | 4/4 | 2/4 |
| 18/12 | 1/1 | 1/1 | 15/15 | 1/1 | 1/1 | 0/1 | 1/1 | 1/1 | 1/1 | 0/1 | 4/7 | 7/7 | 0/1 | 1/1 | 0/8 | 4/4 | 4/4 | 4/4 |
| 21/12 | 1/1 | 1/1 | 8/8 | 1/3 | 0/1 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 | 3/4 | 4/4 | 1/3 | 0/3 | 4/7 | 4/4 | 4/4 | 2/4 |
| 22/12 | 1/1 | 1/1 | 14/14 | 0/2 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 6/6 | 5/6 | 0/2 | 1/2 | 1/8 | 4/4 | 3/4 | 3/4 |
| 23/12 | 1/1 | 1/1 | 15/15 | 0/1 | 0/1 | 1/1 | 0/1 | 0/1 | 0/1 | 0/1 | 3/6 | 4/6 | 0/1 | 0/1 | 0/7 | 4/4 | 4/4 | 3/4 |
| 24/12 | 1/1 | 1/1 | 18/18 | – | 1/1 | 1/1 | 1/1 | 1/1 | 1/1 | 0/1 | 8/8 | 8/8 | – | – | 0/8 | 2/3 | 0/2 | 1/3 |

## Mức của Heat Tracker, khung 1 phút

Tỉ lệ phút khớp trong phiên (CR, PS đúng strike; flip lệch không quá 0,25 điểm hoặc cùng trống). "Bật" là bật nút ước lượng khối lượng 0DTE, mặc định tắt.
GWAP cần khối lượng từng hợp đồng nên không chấm. Vì sao chưa đạt: `specs/003-heat-parity/research.md`.

| Phiên | CR tắt | PS tắt | Flip tắt | CR bật | PS bật | Flip bật |
|---|---|---|---|---|---|---|
| 08/12 | 72% | 5% | 16% | 85% | 68% | 72% |
| 09/12 | 100% | 0% | 59% | 100% | 13% | 79% |
| 10/12 | 100% | 100% | 96% | 100% | 100% | 92% |
| 11/12 | 81% | 100% | 23% | 81% | 100% | 59% |
| 14/12 | 100% | 99% | 48% | 100% | 99% | 91% |
| 15/12 | 47% | 100% | 70% | 47% | 100% | 80% |
| 16/12 | 7% | 100% | 36% | 46% | 100% | 57% |
| 17/12 | 28% | 39% | 46% | 28% | 39% | 80% |
| 18/12 | 82% | 73% | 60% | 97% | 86% | 88% |
| 21/12 | 72% | 100% | 76% | 72% | 100% | 93% |
| 22/12 | 91% | 81% | 21% | 91% | 81% | 61% |
| 23/12 | 37% | 100% | 12% | 81% | 100% | 73% |
| 24/12 | 43% | 100% | 91% | 74% | 100% | 91% |
| **Trung bình 13 phiên** | **66%** | **77%** | **50%** | **77%** | **84%** | **78%** |

## Không so được

- 11 phiên 20/11, 23/11, 24/11, 25/11, 27/11, 30/11, 01/12, 02/12, 03/12, 04/12, 07/12: trtrade1 chỉ có số từ 08/12/2026.
- cần 21 phiên liền nhau, trtrade1 mới có từ 08/12/2026: VRP: Realised 20 phiên (13 số).
- cần 31 phiên liền nhau, trtrade1 mới có từ 08/12/2026: IV Rank: HRV 30 phiên (13 số).
- cần 60 phiên liền nhau, trtrade1 mới có từ 08/12/2026: IV Rank: Rank (13 số).
- cần khối lượng từng hợp đồng, trtrade1 không có: Volatility Flow: Hợp đồng call, put (13 số); Flow Tracker: Mọi số (13 số).
- file mẫu không ghi thẻ này: mẫu chỉ có hình 3D, không có số để đọc: Volatility Surface: Lưới IV (13 số).
- nguồn không có kỳ hạn này: Term Structure: IV ATM kỳ từ 4 ngày (13 số); RR/BF: RR25 kỳ từ 4 ngày (2 số); RR/BF: BF25 kỳ từ 4 ngày (2 số); RR/BF: Đánh dấu fit quá lỏng (2 số).
- tool để trống ở mốc này: Volatility Flow: IV 0DTE.
- trtrade1 không có khung ở mốc này: Volatility Flow: Giá (3 số); Volatility Flow: IV 0DTE (3 số); Volatility Flow: ARV (3 số).
