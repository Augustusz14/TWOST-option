# Hộp Settings của Heat Tracker: từng nút làm gì và phép tính bên dưới

Đọc trên Quantdecay ngày 21 và 22/12/2026, chỉ xem và đo ảnh, không lấy mã của họ. Mã của mình tự viết, nằm ở
`panel/indicators/heat-tracker.js` (phần vẽ) và `server/gex.py` (phần số). Số liệu chỉ lấy từ trtrade1.

Cách đọc cột "Khớp": đạt là **trên 95%**. "Quy tắc" nghĩa là chấm trên chính ô số của Quantdecay, tức chỉ kiểm phép tính sau ô.
Số cuối cùng trên màn hình của mình còn phụ thuộc ô số tính từ trtrade1, xem mục 6.

## 1. Tab Inputs

| Nút | Tác động | Phép tính bên dưới | Khớp |
|---|---|---|---|
| Greek: GEX, DEX, VEX, CHEX | Đổi lưới màu | Mỗi ô là tổng theo strike của mọi kỳ hạn. GEX = gamma × số hợp đồng × 100 × giá² × 1%, put mang dấu âm. DEX theo delta, VEX theo vanna, CHEX theo charm. CR, PS, wall 2, 3 và flip cũng tính từ chính greek đang chọn, cùng quy tắc cộng dồn; nhãn flip đổi tên DELTA FLIP, VANNA FLIP, CHARM FLIP. CHEX không đảo dấu, nên CR có thể nằm dưới giá. Bản ước lượng của ba greek kia dùng công thức riêng (cuối mục 6); GWAP est. chỉ có cho GEX. Hình chỉ đổi sau Ok, như mẫu | GEX: xem mục 6. Đúng màu (dương hay âm) trên 23/12, 24 strike × 390 phút: GEX 77,5% (bật ước lượng 95,5%), DEX 81,4%, VEX 100%, CHEX 99,7%. Độ sáng chưa đạt: 59 đến 79%. Mức của DEX, VEX, CHEX: đã chấm 26/12, **chưa đạt 90%**, bảng ở cuối mục 6 |
| Wall 1 · CR/PS | Hiện hoặc ẩn hai mức chính | Cộng dồn GEX từng strike từ 09:30 tới cột đang xem, theo cột của khung đang mở. CR là strike dương nhất, PS là strike âm nhất | Quy tắc 5m: 234/234 cột. 1m: xem mục 5 |
| Wall 2, Wall 3 | Hiện hoặc ẩn mức hạng 2, 3 | Các hạng kế tiếp của cùng bảng cộng dồn, bỏ strike nằm sát (±1) một mức đã chọn | Quy tắc 1m, so với nhãn đọc từ Replay, 153 đến 164 lượt mỗi loại: call 2 là 95,6%, call 3 là 97,4%, put 2 là 98,2%, put 3 là 98,7%. 5m chưa chấm |
| Flip | Hiện hoặc ẩn đường tím và nhãn GAMMA FLIP | Chỗ GEX cộng dồn đổi dấu, gần giá đóng của cột nhất, xét cả hai chiều. Số hiện ra = (3 × cột này + 2 × cột trước + 1 × cột trước nữa) / 6. Để trống khi chỗ đổi dấu cách giá quá 0,684%. Khung 1m còn một quy tắc giữ, xem mục 5 | Quy tắc 5m: 198/200 cột có số. 1m: xem mục 5 |
| GWAP | Đường trắng, mặc định tắt | Giá trung bình theo gamma × khối lượng từng hợp đồng | GWAP thật không vẽ được: trtrade1 không có khối lượng từng hợp đồng. Khi bật, tool vẽ "GWAP est." ước lượng từ giá, trên QQQ lệch trung bình khoảng 2 điểm |
| Ước lượng khối lượng | Nút ở Settings, mục Estimate, bật sẵn từ 26/12/2026 (người dùng chọn). Khi bật, tên mức có thêm "est." | CR, PS, wall 2, 3, flip tính thêm khối lượng 0DTE suy từ đường giá (`volume_est`) | **Chưa đạt 90%.** Chỉ QQQ. Khung 1m, 13 phiên 08 tới 24/12: CR 76, PS 77, flip 77% (tắt: 68, 71, 49%), đo bằng `python tools/nghiem_thu.py heat`. Put wall chỉ dùng ước lượng khi trtrade1 không có phần kỳ xa (mục 6). Lưới của cả bốn greek đổi theo nút, thẻ Gamma regime thì không. DEX, VEX, CHEX: xem cuối mục 6. Nhân thêm phần ước lượng 1,5 đến 3 lần đều kém hơn (24/12) |
| All, None | Bật hoặc tắt cả năm nút trên | Không có phép tính | Đạt |

Hộp này **không có** nút chọn kỳ hạn. Mọi thay đổi trừ Greek hiện ngay trên chart khi hộp còn mở; Greek đổi sau Ok. Cancel hoặc Esc trả về cũ, nút × giữ thay đổi như Ok (đọc trên mẫu 26/12/2026).

## 2. Tab Style, kiểu Line

Kiểu Line vẽ mỗi strike thành một dải ngang mảnh. Màu là hướng (dương hoặc âm), độ sáng là độ lớn.

**Intensity** (0 đến 0,97, bước 0,002, mặc định 0,684) là ngưỡng ẩn theo thứ hạng, không phải độ đậm:

1. Lấy mọi ô khác 0 từ 09:30 tới cột đó, trên đủ 120 strike.
2. Hạng `r` của một ô = số ô có trị tuyệt đối nhỏ hơn hẳn nó / tổng số ô khác 0.
3. `r` không vượt Intensity thì ẩn. Vượt thì độ sáng = (r − Intensity) / (1 − Intensity).

Vì vậy 0,684 nghĩa là chỉ khoảng một phần ba số ô mạnh nhất còn hiện; 0 là hiện tất cả; 0,97 là chỉ còn vài hàng mạnh nhất. Không dùng ô của
cột sau, nên cột đã vẽ không đổi màu khi phiên chạy tiếp. Đoạn ẩn ngắn nằm giữa hai ô sáng cùng dấu được vẽ nối, độ sáng đi thẳng từ đầu này
sang đầu kia. Giới hạn tính theo phút, khoảng 8 phút: khung 1m nối đoạn 7 cột và ngắt đoạn 9 cột, khung 5m nối 1 cột và ngắt 2 cột.

**Strength** (0,1 đến 1, bước 0,05, mặc định 1) là độ trong suốt của cả lớp dải. Nó không đổi ô nào ẩn hay hiện, và không ảnh hưởng
hàng sáng của các mức, đường flip hay nhãn.

| Cài đặt, khung 5m | 16/12 (phiên để riêng) | 18/12 |
|---|---|---|
| Intensity 0 | 99,6% | 98,0% |
| Intensity 0,30 | 99,6% | 98,3% |
| Intensity 0,50 | 99,0% | chưa đo |
| Intensity 0,684 (mặc định) | 99,9% | 98,6% |
| Intensity 0,80 | 99,8% | chưa đo |
| Intensity 0,90 | 99,8% | 98,7% |
| Intensity 0,97 | 100% | 99,4% |
| Strength 50% | 99,8% | chưa đo |

Khung 1m, đọc trên mẫu 23/12 (Replay, 6 strike × 239 cột): Intensity 0,3 đến 0,97 đúng ẩn hay hiện 96,5 đến 99,9% số ô; Strength 10, 25, 50, 65, 80%
pha màu đúng tới 3/255 ở 96,2% số ô ngoài đường lưới dọc, phần còn lại chủ yếu là ô bị nến che.

Tỉ lệ ô có màu lệch không quá 5%, chấm bằng đúng hàm `litOf` đang chạy, trên ô số của Quantdecay. Chỉ tính ô sáng thì 16/12 từ 99,0%, 18/12 từ 95,8%.

Chi tiết vẽ, đo trên ảnh:

- Dải dày 10% khoảng cách hai strike, cộng 0,2 px. Đo từ khoảng cách 9 tới 109 px.
- Hàng của mỗi mức được cộng thêm ánh sáng, kéo tới mép phải: 0,572 lần màu gốc cho CR và PS, 0,286 cho wall 2 và 3; ít nhất 2 px.
- So hình vẽ hoàn chỉnh với ảnh mẫu, sai lệch màu tới 20%: 96,9% (16/12), 99,1% (18/12), 96,7% (18/12 thu nhỏ). Mức chặt hơn, tới 10%,
  chỉ đạt 87,3%, 89,4% và 74,3%, tức còn khác nhỏ ở độ mềm của mép dải. Ảnh 21/12 lệch nhiều hơn vì ảnh đó có một phần khác lưới đã lưu.

## 3. Tab Style, kiểu Dots

Dots của mẫu không có Intensity và Strength; tool thêm riêng hai thanh này (người dùng yêu cầu 23/12/2026), mặc định "all" và 100% nên chấm vẫn vẽ như mẫu.
Từ 25/12/2026, Intensity của Dots là ngưỡng so với ô lớn nhất cùng cột: chấm có tỉ số dưới mức này bị ẩn, dưới 25% ghi "all". Chấm còn lại giữ nguyên bậc,
cỡ và độ đậm. Cách cũ cắt theo hạng như kiểu Line không có tác dụng: chấm được chọn hầu như luôn có hạng cao, N = 5 ở 50,4% hay 68,4% vẫn đủ 175/175 chấm
(lưới 1m 22/12). Cách mới trên cùng lưới, N = 5: 175, 131, 67, 40 chấm ở all, 50,4%, 68,4%, 90%. Strength là độ đậm của cả lớp chấm, kể cả quầng sáng.
So từng ô với ô lớn nhất **của chính cột đó**:

1. Tỉ số = trị tuyệt đối của ô / ô lớn nhất trong cột. Dưới 25% thì ẩn.
2. Từ 25% đến 100% chia thành tám nấc bằng nhau. Ba nấc thấp nhất vẽ giống nhau, nên còn sáu cỡ chấm: mốc tỉ số 25%; 53,1%; 62,5%; 71,9%;
   81,3%; 90,6%. Đường kính 3,0; 3,5; 4,1; 4,7; 5,9; 7,0 px, độ đậm 0,22; 0,28; 0,345; 0,46; 0,655; 0,94.
3. Khi strike sát nhau, cỡ chấm cố định theo px: cột rộng 7 hay 16 px, strike cách 3 hay 15 px đều như nhau. Cột hẹp hơn 7 px chưa đo.
4. Khi strike cách xa (đo trên mẫu 25/12, QQQ 1m, đổi chiều cao khung xem), chấm to theo khoảng cách: bậc 6 là 0,16 lần khoảng cách (110 px → 17,
   214 → 34, 455 → 73 px, đã cộng phần điểm ảnh nửa sáng ở mép), bậc 1 là một phần tư số đó (214 → 8, 455 → 18 px). Cỡ dùng là số lớn hơn giữa cỡ ở mục 2
   và cỡ theo khoảng cách. Bốn bậc giữa khi strike cách xa là **suy ra** (nội suy theo mốc tỉ số), chưa đo.
5. Chấm to có quầng sáng cùng màu: 8 px quanh chấm 17 px, 15 px quanh chấm 34 px. Tool vẽ bóng mờ 0,9 bán kính, độ đậm 0,4, hiện dần khi chấm lớn hơn cỡ ở mục 2.
   So cột điểm ảnh ngoài lõi một vệt bậc 6 với mẫu: 110 px là 66, 56, 43, 33 (mẫu 66, 56, 47, 40), 214 px là 119, 108, 97, 89 (mẫu 108, 96, 92, 82), kênh xanh dương trên nền 17.
6. Hàng của mức (Wall 1, 2, 3) **vẫn vẽ ở kiểu Dots** như mẫu: dày 10% khoảng cách (mẫu 11, 21, 46 px ở 110, 214, 455), cộng sáng lên trên chấm, kéo tới
   mép phải. Khi trục giá phóng to (strike cách 445 px như ảnh người dùng 25/12), vệt chấm 71 px trùm lên hàng 45 px; trước khi sửa chấm chỉ 7 px nên trông như
   kiểu Line. Muốn không có dải ngang thì tắt Wall ở tab Inputs.

| Nút | Phép tính bên dưới | Khớp, khung 5m |
|---|---|---|
| Number of strikes 5, 10, all | Mỗi cột chỉ giữ N strike lớn nhất trong số ô được hiện | 16/12: 905/905, 907/909, 911/912. 18/12: 5 là 1015/1019, all là 1015/1020 |
| Hold | Hàng đang được giữ ở cột trước nhân 1/0,7 khi xếp hạng, nên ít nhảy hàng | Tắt Hold, 16/12: 904/904 (5), 908/909 (10) |
| Labels | Ghi nhãn các hàng của cột cuối. Ô lớn nhất cột (Peak) nằm ngoài khung nhìn thì ghim ở mép, kèm ▲ hoặc ▼; hàng khác ngoài khung thì bỏ | Cách ghi như mẫu. Số thì chưa: 23/12, 1m, Peak đúng strike 21% số phút, bật ước lượng 54% |
| Labels show: value, share | Số tiền ("677 +$1.07B") hoặc phần trăm so với ô lớn nhất ("677 55%"); Peak luôn ghi số tiền | Đúng nội dung |
| Labels at: right, newest, left | Nhãn ở mép phải (chân chữ trên tâm hàng 6 px, cao hơn nhãn mức 2 px), cạnh cột mới nhất, hoặc mép trái | Mép phải đo trên ảnh 1m; mép trái suy ra cùng độ cao |

Tính riêng các ô có chấm: 16/12 từ 98,8% trở lên, 18/12 từ 97,5% trở lên. Bảng này chấm trước khi tách ra cỡ chấm thứ
hai (53,1% đến 62,5%, tìm thấy ngày 22/12 ở khung 1m); khung 5m chưa chấm lại với sáu cỡ.

## 4. Tab Style, kiểu Surface, màu và phần chung

- **Surface**: Quantdecay khoá kiểu này theo gói Universal, nên **không đối chiếu được**. Bản của mình là tự làm: mỗi ô tô kín tới nửa khoảng
  với strike kề. Thanh Opacity của họ chạy 0 đến 0,94, bước 0,02; mặc định 0 hiện là 100%.
- **Colours**: bộ màu có sẵn hoặc Custom. Mặc định dương #00d4ff, âm #ffb347, flip #a78bfa, GWAP #e8ecf4. Chọn bộ khác thì
  màu ô, Call walls, Put walls và Flip path cùng đổi (đọc trên mẫu 24/12/2026): Cyan / amber như mặc định; Green / red #00ff9c, #ff4d6d, flip #6ec8ff;
  Green / violet #3ecf3e, #5f2fd8, flip #ffb84d; màu nến #26a69a, #ef5350, flip #a78bfa. GWAP giữ nguyên.
- **Labels on price scale**: ghi giá các mức lên trục giá. **Values in status line**: ghi số của cột cuối lên dòng chú giải.
- **Tab Visibility**: From và To là khung nhỏ nhất và lớn nhất còn vẽ indicator (1m đến M). Ngoài khoảng đó dòng chú giải ghi "off on this interval".
- **Templates**: lưu bộ cài đặt có tên, đặt làm mặc định, hoặc về mặc định gốc. **Ok** giữ, **Cancel** bỏ.

Nhãn các mức, đo trên ảnh: chữ nằm trên đường 4 px, cách mép phải 6 px. Hai nhãn gần hơn 11 px thì nhãn dưới bị đẩy xuống. Mức ngoài khung gom
ở mép trên hoặc mép dưới, mức gần giá nhất nằm sát mép, và mờ hơn mức trong khung. Nhãn trong khung không tránh nhóm này:
mẫu để nó đúng trên đường của mình và đè lên nhãn mờ.

## 5. Khung 1 phút (M1)

- **Quy tắc mức đúng cả ở M1.** Áp lên lưới M1 của Quantdecay, 10 phiên QQQ 08 đến 21/12, 3.900 phút, so với số đọc từ Replay của họ:
  CR 97,7%, PS 99,4%.
- **Flip ở M1 có thêm quy tắc giữ.** Flip chỉ nhảy sang chỗ đổi dấu khác khi chỗ đó gần giá đóng hơn đủ 3 cột liền; chỗ đang theo biến mất, hoặc ra ngoài 0,684% quanh giá (thêm 26/12/2026), thì
  nhảy ngay. Khớp 98,6% số phút (sai số 0,25), từng phiên từ 96,2%. Quy tắc tìm ra khi nhìn phiên 11 và 16/12; 8 phiên còn lại đạt 98,5%. Cách cũ,
  luôn lấy chỗ gần nhất, chỉ đạt 91,8%. Khung 5m thì chờ 1 cột, tức như cách cũ (16, 18, 21/12: 234/234 cột). Khung 2m, 3m và mã khác QQQ: **chưa đo**.
  Trên ô tính từ trtrade1, flip M1 mới từ 49,5% lên 52,8%, **chưa đạt 95%**. Quy tắc này vào server và
  file TradingView ngày 24/12/2026. File TradingView so với server: 12 bộ số trọn phiên khung 1m, flip khớp từ 95,6% (trước khi thêm: từ 77,7%).
- **Cột thiếu.** trtrade1 chụp khoảng 70 giây một lần, nên trong phiên có phút không có ảnh (22/12: 7 trên 35 phút). Hỏi đúng phút đó thì nguồn
  trả ảnh của phút liền trước. Bản của mình làm như vậy và ghi các phút đó ở `held_minutes`. Phiên đã đóng thì đủ 390 phút.
- **M1 và 5m cho mức khác nhau.** Mức cộng theo cột, mà ô của cột ngắn thưa hơn, nên chỉ so hai bên khi cùng một khung.

**Line và Dots ở M1**, vẽ bằng đúng `panel/indicator.js` trên lưới 120 strike đọc từ Quantdecay, so từng ô với ảnh của họ. Chỉ một đoạn: QQQ 22/12,
09:30 đến 10:04, 35 cột. Bỏ ô bị nến, đường flip hoặc chữ che. Ảnh mẫu đã bị nén JPEG, nên hình của mình được nén y như vậy trước khi so.

| Line, Strength 1 | Ô sáng lệch màu ≤ 15% | ≤ 10% | Mọi ô ≤ 15% |
|---|---|---|---|
| Intensity 0 | 95,1% | 85,2% | 95,3% |
| Intensity 0, ảnh phóng to | 94,2% | 73,4% | 94,2% |
| Intensity 0,684 (mặc định) | 94,9% | 81,5% | 98,5% |
| Intensity 0,684, ảnh phóng to | 96,8% | 81,3% | 97,4% |
| Intensity 0,90 | 97,5% | 79,6% | 99,8% |

| Dots, Hold bật | Ô có chấm: đúng có hay không | Đúng cả cỡ chấm |
|---|---|---|
| N = 5 | 92,9% (113 ô) | 83,2% |
| N = 10 | 99,0% (199 ô) | 93,5% |
| N = 10, ảnh phóng to | 98,6% (74 ô) | 91,9% |
| N = 10, cột 16 px | 98,4% (64 ô) | 98,4% |
| N = all | 99,6% (258 ô) | 95,3% |

- Cỡ và độ đậm của chấm được chỉnh trên chính các ảnh N = 10 và all, nên hai cột "đúng cả cỡ chấm" đó chưa phải phép thử độc lập.
- N = 5 lệch gốc ở một phút, 09:36: mẫu bỏ hàng 660 và giữ 700, quy tắc Hold của mình thì ngược lại, rồi kéo sang 09:37. Chưa rõ vì sao. Ngày 24/12
  đã thử chín thứ tự xếp hàng giữ khác trên cùng ảnh, không cách nào hơn (N = 5 tối đa 342/352, N = 10 tối đa 347/352, bằng quy tắc đang chạy).
- Dots tắt Hold ở M1: chưa đo.

## 6. Vì sao số trên màn hình chưa đạt 95%

**Công thức của Heat Tracker và Exposure đã qua 95%, số đưa vào thì chưa.** Đo riêng hai thứ (25/12/2026).

Công thức: đưa ô (hoặc số từng strike) của chính mẫu vào đúng hàm server đang chạy, rồi so với mức mẫu hiện. Không dùng số trtrade1 nào ngoài giá. Flip tính là trùng khi lệch không quá 0,06.

| Công thức, chạy trên số của mẫu | n | CR | PS | Flip | Wall |
|---|---|---|---|---|---|
| Heat Tracker, QQQ khung 1m, 10 phiên 08 đến 21/12 | 3.890 phút | 97,6% | 99,4% | 97,0% | chưa đo |
| Exposure, QQQ và SPY | 602 lượt đọc | 98,9% | 98,5% | 98,5% | 99,0% |
| EOD levels 0DTE, QQQ cuối phiên | 10 phiên | 9/9 | 9/9 | 10/10 | 8/8 |
| EOD levels mọi kỳ, QQQ cuối phiên | 10 phiên | 6/7 | 5/6 | 10/10 | 2/3 |

- Exposure và EOD: bảng đọc chỉ có strike quanh giá, nên mức nào của mẫu nằm ngoài bảng thì không chấm được và không tính vào phần trăm (Exposure: CR 58, PS 143,
  wall 193 lượt). Riêng Exposure QQQ mọi kỳ còn 28/30, 19/20, 33/33, 16/17. EOD mọi kỳ còn quá ít lượt để kết luận; chỗ trượt là 14/12, hai strike bằng nhau. Phần lớn chỗ trượt là hai strike gần bằng nhau sau khi mẫu làm tròn.
- Heat Tracker từng phiên: thấp nhất là 17/12 CR 83,5%, 11/12 flip 92,8%, 16/12 flip 94,3%. Lưới đọc từ mẫu bị trống cột 09:30; riêng 17/12, bù một hằng số cho cột đó
  thì số phút sai từ 64 còn 11. Hằng số chọn khi đã biết đáp án, nên đây là lời giải thích hợp lý chứ chưa phải bằng chứng.

Số từ trtrade1, QQQ khung 1m, bật ước lượng, đúng quy tắc đang chạy:

| Phiên | CR | PS | Flip | | Phiên | CR | PS | Flip |
|---|---|---|---|---|---|---|---|---|
| 08/12 | 82 | 67 | 71 | | 17/12 | 28 | 39 | 82 |
| 09/12 | 100 | 12 | 79 | | 18/12 | 97 | 29 | 86 |
| 10/12 | 100 | 100 | 95 | | 21/12 | 72 | 100 | 93 |
| 11/12 | 81 | 100 | 58 | | 22/12 | 92 | 61 | 61 |
| 14/12 | 100 | 99 | 91 | | 23/12 | 81 | 100 | 73 |
| 15/12 | 47 | 100 | 81 | | 24/12 | 51 | 100 | 63 |
| 16/12 | 41 | 100 | 57 | | **Mọi phút** | **76** | **77** | **77** |

Cả ba mức cùng trên 80% chỉ có ở 2 trên 13 phiên: 10 và 14/12. Bảng này chép từ `docs/nghiem-thu-charts.md` (26/12/2026), chạy đúng hàm `gex.heat` mà trang web gọi. Bản trước ghi 77, 84, 78% là số của
`tools/compare_month.py`: file đó không có phần kỳ xa, hoặc có nhưng sai giờ, ở 18/12 (PS 86 thay vì 29%) và 22/12 (PS 81 thay vì 61%).

Đã biết:

- Ô của Quantdecay có vẻ chỉ cộng hợp đồng có khớp lệnh trong cột đó. Ví dụ strike 661 ngày 16/12, ô nhảy giữa khoảng 30 và khoảng 5 triệu, đúng
  bằng một hợp đồng call 27 triệu có mặt hay vắng. Đây là **dấu hiệu, chưa phải công thức đã chứng minh**.
- 0DTE ngoài tiền của họ lớn hơn số tính từ OI, hợp với việc cộng thêm khối lượng trong ngày.
- trtrade1 không có khối lượng hay lệnh khớp của từng hợp đồng, nên hai phần trên không tính được từ nguồn này. Mình không đưa số đoán vào server.
- trtrade1 có greek theo strike của 12 trên 16 kỳ hạn QQQ (22/12). GLD chỉ có 0DTE. Phiên cũ thiếu kỳ, nên `python -m tools.save_gex` lưu lại
  GEX từng kỳ của ngày đang mở vào `data/ours/gex-ky-han/`.
- **Kỳ xa (25/12):** trtrade1 trả riêng 12 tới 13 kỳ, nhưng bản gộp mọi kỳ của nó còn các kỳ xa hơn. Phần đó lấy bằng bản gộp trừ các kỳ trả riêng cùng giờ
  (`far_part`), cộng 0,5 lần vào CR, PS, wall 2, 3; không vào ô lưới và flip. Tắt ước lượng, 10 phiên: PS từ 67 lên 89%, không phiên nào kém đi, phần tăng nằm ở
  22, 23 và 24/12; CR từ 56 lên 59%, riêng 17/12 CR từ 72 xuống 28%. Hệ số 0,5 chọn trên chính 10 phiên này; để riêng từng phiên thì PS 81 tới 88%. Chỉ QQQ.
  Vì ô lưới không cộng phần này, cộng dồn các ô trên màn hình không còn ra đúng CR, PS nữa.
- **Phần kỳ xa của 11, 14 và 15/12 lẫn cả kỳ gần (đo 26/12):** lúc 09:35 các ngày đó trtrade1 chỉ còn bảng riêng của 0DTE, các kỳ khác trả 404. Phép trừ vì vậy chỉ bớt được 0DTE, nên mọi kỳ sau 0DTE bị cộng
  thêm 0,5 lần. Từ 16/12 trở đi trừ đủ 11 kỳ. Chưa sửa: ngày 14/12 bỏ phần này thì CR tắt ước lượng từ 100 xuống 0%, và hệ số 0,5 được chọn trên cả ba ngày đó. Muốn sửa phải chấm lại hệ số.
- **File TradingView có phần kỳ xa (25/12):** chuỗi dán đổi sang `HT2`, mang thêm phần kỳ xa đã nhân sẵn hệ số; file Pine cũ không đọc chuỗi mới và ngược lại.
  So với tool của mình (không phải với Quantdecay), trọn phiên, khung 1m và 5m: QQQ 11, 14, 17, 18, 21, 23, 24/12 và SPY 24/12, CR từ 97,1%, PS 100%, flip từ 99,5%.
  Riêng 14/12 trên đĩa không có phần kỳ xa. Bỏ phần kỳ xa trong Pine thì CR và PS ngày 23/12 chỉ còn 6% và 10%.
- **trtrade1 thay số của cả phiên sau giờ đóng cửa.** QQQ 24/12, 191 phút, bản lấy lúc 12:44 so với bản sau đóng cửa: giá lệch trung vị 0,08 điểm (lớn nhất 1,5), ô quanh
  giá ±15 điểm lệch trung vị 22%, CR giống nhau 165/191 phút, PS 191/191. Nên số chấm lúc đang phiên không so thẳng được với số chấm sau phiên. Trong phiên, greek và giá của
  cùng một phút có khi không chụp cùng lúc, nên CR của file TradingView chỉ khớp tool 91,4% (1m) và 89,7% (5m), lệch ở các phút 680 và 685 gần bằng nhau.
- **Ngày đóng cửa sớm:** hỏi greek mốc 15:59 thì trtrade1 trả 404, làm mọi mã báo lỗi tối 24/12. Server giờ hỏi mốc 12:59 (`trtrade.last`).
- Ngày 24/12 ô của mẫu ở strike 650 vọt lên khoảng 5 phút một lần, lúc đó gần bằng tổng mọi kỳ của trtrade1. Có vẻ mẫu chỉ hiện các kỳ xa ở những phút đó.
- Bản gộp của trtrade1 còn lẫn các kỳ sau 16/04 mà mẫu không cộng: ngày 24/12 phần put kỳ xa của trtrade1 là -1.407 triệu, của mẫu -879 triệu. Đây có thể là một
  lý do hệ số phải nhỏ hơn 1.
- **Khối lượng đoán được tới đâu (25/12):** ở strike ngoài tiền trong 12 điểm quanh giá, 11 phiên, ước lượng đang dùng sai trung bình 58%. Biết trước một hệ số đúng
  cho cả phiên thì còn 54%, biết trước một hệ số đúng cho từng strike thì vẫn sai 34%. Muốn cả ba mức qua 95% thì chỉ được sai khoảng 5%.
- Hai tín hiệu mới từ trtrade1 đã thử ngày 25/12 và bỏ: OI từng hợp đồng đổi qua đêm (tương quan với phần còn sai 0,01) và IV từng strike lệch hay rung so với
  strike bên cạnh (-0,06 và -0,08, đổi dấu theo phiên).
- Hiệu chỉnh strike bội số 5 đã bỏ khỏi Heat Tracker ngày 22/12: bật thì chỉ còn 65,8 / 54,7 / 39,6%. Bảng Exposure vẫn dùng vì ở đó nó làm lệch ít hơn.

### DEX, VEX, CHEX (26/12/2026)

Đọc Replay khung 1m của mẫu ở mọi phiên từ 02/11 tới 24/12/2026: 38 phiên, bốn greek, đủ mọi phút.

**Quy tắc mức đúng.** Chạy hàm mức của server trên lưới của mẫu, so với CR, PS, flip trong chú giải lúc 12:00: 455/456 số trùng. Sai một: flip của CHEX ngày 20/11, 627,22 so với 627,51.
Riêng GEX có thêm mức từng phút của mẫu ở 11 phiên chưa từng dùng, 20/11 tới 07/12 (4.290 phút): CR 4289/4290, PS 4290/4290, wall 2 và 3 trùng 15.607/15.608, flip 99,07%.

**Ô: mỗi hợp đồng có khớp lệnh trong cột được cộng đúng một lần.** So khung 5m với 1m ở GEX 16, 18, 21/12: ô chỉ một phút có khớp thì ô 5m bằng ô phút đó (tỉ số 1,00); ô sát giá, cả năm phút đều khớp, thì ô 5m bằng 1/5 tổng năm phút (0,20 tới 0,21).
Cách cũ của tool cộng mọi hợp đồng theo OI, nên put trong tiền lấn át DEX.

**Bản ước lượng** (`server/heat_greek.py`): ô = greek × (OI + khối lượng ước lượng) × xác suất hợp đồng có khớp trong cột. Xác suất tính từ khoảng cách tới giá, trong hay ngoài tiền, kỳ hạn, OI, strike tròn 5, 10, 50, 100 và giờ trong phiên. 30 hằng số, dò trên 7 phiên 08, 10, 15, 16, 18, 22, 24/12.
Tắt nút thì tool vẫn dùng cách cũ, chỉ từ OI.

Tool so với mẫu, mọi phút, khung 1m, 6 phiên không dùng để dò (09, 11, 14, 17, 21, 23/12; 2.340 phút):

| Greek | CR tắt → bật | PS tắt → bật | Flip tắt → bật | Wall 2, 3 khi bật |
|---|---|---|---|---|
| DEX | 6 → 49% | 28 → 47% | 51 → 84% | 14 tới 29% |
| VEX | 77 → 63% | 24 → 55% | 55 → 49% | 53 tới 72% |
| CHEX | 70 → 70% | 87 → 88% | 31 → 64% | 52 tới 57% |

Cả 13 phiên (4.890 phút, gồm phiên đã dò), khi bật: DEX 65,3 / 61,4 / 80,1%, VEX 79,6 / 63,8 / 56,6%, CHEX 74,7 / 87,4 / 70,5%.

- **Chưa mục nào đạt 90%. CR và flip của VEX kém hơn cách cũ** trên 6 phiên để riêng; giữ một công thức chung cho cả ba greek chứ không chọn từng mức theo kết quả chấm.
- 6 phiên để riêng đã bị xem kết quả ba lần trong lúc dựng công thức, và danh sách chỗ sai có cả các phiên đó. Lần chọn cuối làm bằng cách chừa từng phiên trong 7 phiên dò, nhưng con số trên vẫn có thể hơi cao so với phiên mới.
- **Vì sao dừng.** Làm lệch ngẫu nhiên từng strike trên lưới của chính mẫu (38 phiên, bốn greek): lệch 10% thì CR, PS còn trùng 86 tới 93%; lệch 20% còn 75 tới 83%; lệch 30% còn 64 tới 79%. Ô của tool đang lệch trung vị 6 tới 16%, một phần tư số ô lệch quá 17 tới 36%.
  Muốn qua 90% phải biết hợp đồng nào khớp lệnh và bao nhiêu, trtrade1 không có.
- trtrade1 không còn số trước 08/12/2026, nên 25 phiên 02/11 tới 07/12 chỉ kiểm được quy tắc mức, không so được tool.
- Đã thử dùng công thức này cho GEX: 68 / 70 / 69% khi chừa từng phiên, kém bản GEX đang chạy (76 / 77 / 77%), nên GEX giữ nguyên.

## 7. Chín indicator còn lại: đã đọc nút, chưa đối chiếu từng phút

Mười hộp Settings có chung ba tab, chân hộp (Templates, Cancel, Ok), hai công tắc nhãn và bảng chọn màu như mục 4.

| Indicator | Nút riêng | Bên dưới (phần ghi "suy ra" là chưa chứng minh) |
|---|---|---|
| EOD levels | Metric; Most lines 20; Box height 0,04% giá; 0DTE levels, Ranked strikes, Lines, Boxes | Các mức ở lần đóng cửa gần nhất (trong phiên là phiên trước, đóng cửa rồi là chính phiên đó, xem trên mẫu 24/12); độ khớp của từng mức ghi ở `source_note` của server. Mặc định đọc trong hộp của mẫu 22/12: Boxes tắt, còn lại bật. Hình đo trên ảnh mẫu 21/12 và Replay 23/12: đường 1 px hết chiều ngang, nằm dưới nến; nhãn 11 px trong ô tối cao 16, mép phải cách trục giá 7 px; CR cam, PS xanh lá, "EOD Flip" `#3f8cff`, GW đỏ, strike xếp hạng xám. Mức cùng loại của mọi kỳ và 0DTE trùng giá thì một nhãn "CR · 0DTE"; mức chỉ của 0DTE ghi "PS 0DTE", "EOD Flip 0DTE", đường nét đứt 5-4. Hạng Γ-1 tới Γ-10 đánh số sau khi bỏ CR, PS mọi kỳ; strike của mức 0DTE vẫn xếp hạng và mang cả hai nhãn (đọc trên mẫu 25/12). Chú giải ghi bốn mức đầu tiên có số (suy từ hai phiên). Chưa đo: độ đậm khi bật Boxes, tên flip của greek khác |
| Expected range | Width 1σ; Middle line; Shading | Giá 09:30 × IV ATM kỳ gần nhất lúc đóng cửa hôm trước / √252 (kiểm ở phiên 21/12), không đổi trong ngày |
| Exposure | Metric; Session; Expiry; Width 140; Levels (riêng của tool, mặc định tắt: kẻ ngang cả chart và ghi nhãn CR, PS, flip, wall) | Greek theo strike của phiên và kỳ đã chọn. Hình đo trên mẫu 23/12, Width 140: dải rộng 128 px cách mép phải 10 px, trục ở giữa, cột dài 2 đến 60 px, vạch nét đứt 5-4, CR ở nửa dương, PS ở nửa âm. Width khác chưa đo. Chú giải chỉ ghi "peak 680.00" như mẫu; nguồn có mấy kỳ và vì sao flip trống nằm ở chú thích của dòng. Nguồn chỉ giữ một ảnh mới nhất, nên Replay chưa tới phút của ảnh thì không vẽ |
| Open interest | Expiry gần nhất, 0DTE hoặc kỳ hai; Width 120 | OI call và put theo strike, đứng yên trong phiên |
| OI × IV | Như trên, Width 140 | Thêm đường IV theo strike |
| Heat ladder | Measure (net, call hoặc put của từng greek, OI, Premium, Volume, IV, giá); Expiries 0DTE đến 60 ngày; Width 30 đến 320 | Bảng strike × kỳ hạn. Premium, Volume, Trade Count cần khối lượng: trtrade1 không có |
| Volatility skew | Số kỳ 1 đến 8; ngày cắt; Sides; Width | IV theo strike của từng kỳ |
| Flow Tracker | Moneyness; Expiries; Bar style; Zero line | Khối lượng call và put: trtrade1 không có |
| Volatility Flow | Moneyness; Expiries | IV và số hợp đồng khớp: phần hợp đồng trtrade1 không có |

Ngoài ra Big Option Trades bị khoá theo gói Universal nên chưa đọc được bên trong.
