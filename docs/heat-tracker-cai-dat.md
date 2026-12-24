# Hộp Settings của Heat Tracker: từng nút làm gì và phép tính bên dưới

Đọc trên Quantdecay ngày 21 và 22/12/2026, chỉ xem và đo ảnh, không lấy mã của họ. Mã của mình tự viết, nằm ở
`panel/indicators/heat-tracker.js` (phần vẽ) và `server/gex.py` (phần số). Số liệu chỉ lấy từ trtrade1.

Cách đọc cột "Khớp": đạt là **trên 95%**. "Quy tắc" nghĩa là chấm trên chính ô số của Quantdecay, tức chỉ kiểm phép tính sau ô.
Số cuối cùng trên màn hình của mình còn phụ thuộc ô số tính từ trtrade1, xem mục 6.

## 1. Tab Inputs

| Nút | Tác động | Phép tính bên dưới | Khớp |
|---|---|---|---|
| Greek: GEX, DEX, VEX, CHEX | Đổi lưới màu | Mỗi ô là tổng theo strike của mọi kỳ hạn. GEX = gamma × số hợp đồng × 100 × giá² × 1%, put mang dấu âm. DEX theo delta, VEX theo vanna, CHEX theo charm. Các mức vẫn tính từ GEX | GEX: xem mục 6. DEX, VEX, CHEX chưa chấm |
| Wall 1 · CR/PS | Hiện hoặc ẩn hai mức chính | Cộng dồn GEX từng strike từ 09:30 tới cột đang xem, theo cột của khung đang mở. CR là strike dương nhất, PS là strike âm nhất | Quy tắc 5m: 234/234 cột. 1m: xem mục 5 |
| Wall 2, Wall 3 | Hiện hoặc ẩn mức hạng 2, 3 | Các hạng kế tiếp của cùng bảng cộng dồn, bỏ strike nằm sát (±1) một mức đã chọn | Mới đối chiếu bằng mắt trên ảnh, chưa chấm |
| Flip | Hiện hoặc ẩn đường tím và nhãn GAMMA FLIP | Chỗ GEX cộng dồn đổi dấu, gần giá đóng của cột nhất, xét cả hai chiều. Số hiện ra = (3 × cột này + 2 × cột trước + 1 × cột trước nữa) / 6. Để trống khi chỗ đổi dấu cách giá quá 0,684% | Quy tắc 5m: 198/200 cột có số |
| GWAP | Đường trắng, mặc định tắt | Giá trung bình theo gamma × khối lượng từng hợp đồng | GWAP thật không vẽ được: trtrade1 không có khối lượng từng hợp đồng. Khi bật, tool vẽ "GWAP est." ước lượng từ giá, trên QQQ lệch trung bình khoảng 2 điểm |
| Ước lượng khối lượng | Nút ở Settings, mục Estimate, mặc định tắt. Bật thì tên mức có thêm "est." | CR, PS, wall 2, 3, flip tính thêm khối lượng 0DTE suy từ đường giá (`volume_est`) | **Chưa đạt 95%.** Chỉ QQQ. Khung 1m, 10 phiên để riêng: CR 76,8, PS 73,9, flip 71,5% (tắt: 69,7, 71,7, 49,7%). Có phiên kém hơn khi tắt: 14/12 PS từ 99 xuống 70%. Lưới và thẻ Gamma regime không đổi theo nút |
| All, None | Bật hoặc tắt cả năm nút trên | Không có phép tính | Đạt |

Hộp này **không có** nút chọn kỳ hạn. Mọi thay đổi hiện ngay trên chart khi hộp còn mở; Cancel hoặc Esc trả về cũ.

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

Tỉ lệ ô có màu lệch không quá 5%, chấm bằng đúng hàm `litOf` đang chạy, trên ô số của Quantdecay. Chỉ tính ô sáng thì 16/12 từ 99,0%, 18/12 từ 95,8%.

Chi tiết vẽ, đo trên ảnh:

- Dải dày 10% khoảng cách hai strike, cộng 0,2 px. Đo từ khoảng cách 9 tới 109 px.
- Hàng của mỗi mức được cộng thêm ánh sáng, kéo tới mép phải: 0,572 lần màu gốc cho CR và PS, 0,286 cho wall 2 và 3; ít nhất 2 px.
- So hình vẽ hoàn chỉnh với ảnh mẫu, sai lệch màu tới 20%: 96,9% (16/12), 99,1% (18/12), 96,7% (18/12 thu nhỏ). Mức chặt hơn, tới 10%,
  chỉ đạt 87,3%, 89,4% và 74,3%, tức còn khác nhỏ ở độ mềm của mép dải. Ảnh 21/12 lệch nhiều hơn vì ảnh đó có một phần khác lưới đã lưu.

## 3. Tab Style, kiểu Dots

Dots của mẫu không có Intensity và Strength; tool thêm riêng hai thanh này (người dùng yêu cầu 23/12/2026), mặc định "all" và 100% nên chấm vẫn vẽ như mẫu.
Intensity ẩn chấm theo cùng thang hạng với kiểu Line, Strength là độ đậm của cả lớp chấm. So từng ô với ô lớn nhất **của chính cột đó**:

1. Tỉ số = trị tuyệt đối của ô / ô lớn nhất trong cột. Dưới 25% thì ẩn.
2. Từ 25% đến 100% chia thành tám nấc bằng nhau. Ba nấc thấp nhất vẽ giống nhau, nên còn sáu cỡ chấm: mốc tỉ số 25%; 53,1%; 62,5%; 71,9%;
   81,3%; 90,6%. Đường kính 3,0; 3,5; 4,1; 4,7; 5,9; 7,0 px, độ đậm 0,22; 0,28; 0,345; 0,46; 0,655; 0,94.
3. Cỡ chấm cố định theo px: cột rộng 7 hay 16 px, strike cách 3 hay 15 px đều như nhau. Cột hẹp hơn 7 px chưa đo.

| Nút | Phép tính bên dưới | Khớp, khung 5m |
|---|---|---|
| Number of strikes 5, 10, all | Mỗi cột chỉ giữ N strike lớn nhất trong số ô được hiện | 16/12: 905/905, 907/909, 911/912. 18/12: 5 là 1015/1019, all là 1015/1020 |
| Hold | Hàng đang được giữ ở cột trước nhân 1/0,7 khi xếp hạng, nên ít nhảy hàng | Tắt Hold, 16/12: 904/904 (5), 908/909 (10) |
| Labels | Ghi nhãn các hàng của cột cuối | Đúng nội dung |
| Labels show: value, share | Số tiền ("677 +$1.07B") hoặc phần trăm so với ô lớn nhất ("677 55%") | Đúng nội dung |
| Labels at: right, newest, left | Nhãn ở mép phải (chân chữ trên tâm hàng 6 px, cao hơn nhãn mức 2 px), cạnh cột mới nhất, hoặc mép trái | Mép phải đo trên ảnh 1m; mép trái suy ra cùng độ cao |

Tính riêng các ô có chấm: 16/12 từ 98,8% trở lên, 18/12 từ 97,5% trở lên. Bảng này chấm trước khi tách ra cỡ chấm thứ
hai (53,1% đến 62,5%, tìm thấy ngày 22/12 ở khung 1m); khung 5m chưa chấm lại với sáu cỡ.

## 4. Tab Style, kiểu Surface, màu và phần chung

- **Surface**: Quantdecay khoá kiểu này theo gói Universal, nên **không đối chiếu được**. Bản của mình là tự làm: mỗi ô tô kín tới nửa khoảng
  với strike kề. Thanh Opacity của họ chạy 0 đến 0,94, bước 0,02; mặc định 0 hiện là 100%.
- **Colours**: bộ màu có sẵn hoặc Custom. Mặc định dương #00d4ff, âm #ffb347, flip #a78bfa, GWAP #e8ecf4. Màu của bốn bộ Cyan / amber,
  Green / red, Green / violet và màu nến là tự chọn, chưa đối chiếu.
- **Labels on price scale**: ghi giá các mức lên trục giá. **Values in status line**: ghi số của cột cuối lên dòng chú giải.
- **Tab Visibility**: From và To là khung nhỏ nhất và lớn nhất còn vẽ indicator (1m đến M).
- **Templates**: lưu bộ cài đặt có tên, đặt làm mặc định, hoặc về mặc định gốc. **Ok** giữ, **Cancel** bỏ.

Nhãn các mức, đo trên ảnh: chữ nằm trên đường 4 px, cách mép phải 6 px. Hai nhãn gần hơn 11 px thì nhãn dưới bị đẩy xuống. Mức ngoài khung gom
ở mép trên hoặc mép dưới, mức gần giá nhất nằm sát mép, và mờ hơn mức trong khung. Nhãn trong khung không tránh nhóm này:
mẫu để nó đúng trên đường của mình và đè lên nhãn mờ.

## 5. Khung 1 phút (M1)

- **Quy tắc mức đúng cả ở M1.** Áp lên lưới M1 thật của Quantdecay (22/12, 09:30 đến 10:04) thì cột cuối ra CR 680, PS 660, flip 669,77, đúng
  số họ hiện. Mới kiểm một đoạn 35 cột, nên chưa ghi thành tỉ lệ.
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
- N = 5 lệch gốc ở một phút, 09:36: mẫu bỏ hàng 660 và giữ 700, quy tắc Hold của mình thì ngược lại, rồi kéo sang 09:37. Chưa rõ vì sao.
- Strength khác 1 ở M1: chưa đo. Dots tắt Hold ở M1: chưa đo.

## 6. Vì sao số trên màn hình chưa đạt 95%

Phép tính sau ô đã khớp. Chỗ lệch là **giá trị từng ô**. 10 phiên QQQ, từng phút, khung 1m, tính từ trtrade1:

| | CR | PS | Flip | Wall 2, 3 |
|---|---|---|---|---|
| Khớp với Quantdecay | 69,7% | 71,7% | 49,7% | 27 đến 49% |
| Kết luận | chưa đạt | chưa đạt | chưa đạt | chưa đạt |

Đã biết:

- Ô của Quantdecay có vẻ chỉ cộng hợp đồng có khớp lệnh trong cột đó. Ví dụ strike 661 ngày 16/12, ô nhảy giữa khoảng 30 và khoảng 5 triệu, đúng
  bằng một hợp đồng call 27 triệu có mặt hay vắng. Đây là **dấu hiệu, chưa phải công thức đã chứng minh**.
- 0DTE ngoài tiền của họ lớn hơn số tính từ OI, hợp với việc cộng thêm khối lượng trong ngày.
- trtrade1 không có khối lượng hay lệnh khớp của từng hợp đồng, nên hai phần trên không tính được từ nguồn này. Mình không đưa số đoán vào server.
- trtrade1 có greek theo strike của 12 trên 16 kỳ hạn QQQ (22/12). GLD chỉ có 0DTE. Phiên cũ thiếu kỳ, nên `python -m tools.save_gex` lưu lại
  GEX từng kỳ của ngày đang mở vào `data/ours/gex-ky-han/`.
- Hiệu chỉnh strike bội số 5 đã bỏ khỏi Heat Tracker ngày 22/12: bật thì chỉ còn 65,8 / 54,7 / 39,6%. Bảng Exposure vẫn dùng vì ở đó nó làm lệch ít hơn.

## 7. Chín indicator còn lại: đã đọc nút, chưa đối chiếu từng phút

Mười hộp Settings có chung ba tab, chân hộp (Templates, Cancel, Ok), hai công tắc nhãn và bảng chọn màu như mục 4.

| Indicator | Nút riêng | Bên dưới (phần ghi "suy ra" là chưa chứng minh) |
|---|---|---|
| EOD levels | Metric; Most lines 20; Box height 0,04% giá; 0DTE levels, Ranked strikes, Lines, Boxes | Suy ra: các mức Exposure của phiên trước, đứng yên cả ngày |
| Expected range | Width 1σ; Middle line; Shading | Giá 09:30 × IV ATM kỳ gần nhất lúc đóng cửa hôm trước / √252 (kiểm ở phiên 21/12), không đổi trong ngày |
| Exposure | Metric; Session; Expiry; Width 140; Levels (riêng của tool, mặc định bật: kẻ và ghi nhãn CR, PS, flip, wall) | Greek theo strike của phiên và kỳ đã chọn |
| Open interest | Expiry gần nhất, 0DTE hoặc kỳ hai; Width 120 | OI call và put theo strike, đứng yên trong phiên |
| OI × IV | Như trên, Width 140 | Thêm đường IV theo strike |
| Heat ladder | Measure (net, call hoặc put của từng greek, OI, Premium, Volume, IV, giá); Expiries 0DTE đến 60 ngày; Width 30 đến 320 | Bảng strike × kỳ hạn. Premium, Volume, Trade Count cần khối lượng: trtrade1 không có |
| Volatility skew | Số kỳ 1 đến 8; ngày cắt; Sides; Width | IV theo strike của từng kỳ |
| Flow Tracker | Moneyness; Expiries; Bar style; Zero line | Khối lượng call và put: trtrade1 không có |
| Volatility Flow | Moneyness; Expiries | IV và số hợp đồng khớp: phần hợp đồng trtrade1 không có |

Ngoài ra Big Option Trades bị khoá theo gói Universal nên chưa đọc được bên trong.
