# Quan sát mẫu: đổi cài đặt Heat Tracker và Exposure thì hình vẽ đổi thế nào

Đọc ngày 2026-12-21, khoảng 18:45 giờ New York (sau giờ, biểu đồ đứng ở phiên 21/12). QQQ, khung 5 phút, ETH bật. Khung Browser của phiên ghi số rộng 825 px.

## Giới hạn của lần đọc này

- Khi hộp cài đặt mở, trang **làm mờ toàn bộ nền**, và hộp không kéo đi được. Thay đổi hiện ngay sau lớp mờ, chưa cần Ok, nhưng chỉ thấy được ở mức có/không và màu sắc, không đọc được chi tiết từng dải.
- Mọi thử nghiệm đều kết thúc bằng Cancel, trừ một lần Ok ghi ở cuối file.
- Heat Tracker trong khung Browser này **do tôi tự thêm** từ menu Indicators, vì biểu đồ ở đây chưa có. Bản mới thêm có mặc định khác biểu đồ của người dùng ở một chỗ: **GWAP tắt**.

## Dòng trạng thái (legend) của Heat Tracker

- Dạng chữ đọc được: `Heat Tracker | grid 120×78 | live 6.985 (75%) | CR 677 | PS 674 | flip 676.08`.
- Không có Wall 2, Wall 3 hay GWAP trong dòng này. Wall 2/3 chỉ có ở nhãn trên trục giá (vẽ trên canvas). GWAP không có số ở đâu cả, chỉ có đường trắng nét đứt và chữ "GWAP" ở mép trái.
- Rê chuột lên một ô thì có tooltip: strike, giá trị Greek của ô, giờ và O/C của nến, ví dụ `$676 | GEX −$761.6M | 14:25 EST · O 675.96 C 676.13`. CR/PS/flip trong dòng trạng thái **không đổi theo con trỏ**: vẫn là số hiện tại.

## Inputs

| Đổi | Thấy |
|---|---|
| Tắt Flip | Nhãn tím GAMMA FLIP trên trục giá biến mất ngay. Dòng trạng thái vẫn ghi `flip 676.08` (chỉ cập nhật sau Ok) |
| Bật GWAP | Sau lớp mờ không thấy khác trên trục giá (GWAP không có nhãn giá). Sau Ok: đường trắng nét đứt, chữ GWAP ở mép trái, chạy tới 16:00 |
| None | Tất cả nhãn mức trên trục giá biến mất, chỉ còn nhãn giá. Dải nhiệt vẫn còn |
| All | Nhãn mức hiện lại. All bật cả GWAP |
| Greek = DEX | Dải và nhãn đổi hẳn: một dải xanh đậm ở khoảng 680, nhãn CR lên trên cùng, nhãn flip xuống thấp hơn |
| Greek = VEX | Rất ít dải hiện, nhãn mờ; nhãn flip tím còn |
| Greek = CHEX | Dải chủ yếu màu cam (âm), nhãn cam lên trên cùng |

## Style

| Đổi | Thấy |
|---|---|
| Type = Dots | Dải ngang biến mất, thay bằng chấm. Hộp hiện thêm: Number of strikes (5/10/All, mặc định 5), Labels show (Value/% of peak), Labels at (Right edge/Last candle/Left edge), Hold a row against a near-equal strike (bật), Labels (bật). Mất Intensity và Strength |
| Type = Surface (Universal) | Hộp chỉ còn Colours, Positive, Negative, Opacity. Thanh Opacity có giá trị bên trong 0 đến 0,94, bước 0,02; ở 0 thì ghi 100% |
| Type = Line | Về như cũ: Intensity, Strength |
| Colours = Green / red | Positive thành xanh lá, Negative thành đỏ; Call walls xanh lá, Put walls đỏ, Flip path xanh nhạt; nhãn trên trục giá đổi theo |
| Intensity về tối thiểu | Ô số ghi `all` thay cho phần trăm. Thanh có giá trị bên trong 0 đến 0,97, bước 0,002; mặc định 0,684 hiện là 68.4% |
| Strength về tối thiểu | Ghi 10%. Giá trị bên trong 0,1 đến 1, bước 0,05. Dải mờ đi rõ |
| Tắt Labels on price scale | Mọi nhãn mức trên trục giá biến mất |
| Tắt Values in status line | Dòng trạng thái chỉ còn chữ "Heat Tracker", mất grid/live/CR/PS/flip, **ngay lập tức** (khác với Flip ở trên) |

## Visibility

| Đổi | Dòng trạng thái trong hộp |
|---|---|
| Mặc định (All intervals) | From 1m, To M: "Currently drawn on every interval." |
| Current interval only (đang ở 5m) | "Currently drawn on 5 to 5." From = To = 5m |
| Current interval and above | "Currently drawn on 5 to M." |
| Current interval and below | "Currently drawn on 1 to 5." |

## Kiểm tra sau Cancel

Mở lại hộp: Greek GEX; Wall 1, 2, 3, Flip bật; GWAP tắt (như lúc mới thêm); Type Line; Colours Dashboard theme; Intensity 68.4%; Strength 100%; cả hai ô Output values bật. Cancel trả về đúng mọi mục.

## Lần bấm Ok duy nhất

Bật GWAP rồi Ok, để Heat Tracker trong khung này khớp biểu đồ của người dùng (Wall 1–3, Flip, GWAP đều bật) trước khi Replay. Không đổi mục nào khác.

## Hộp cài đặt Exposure (bảng Exposure ở dưới biểu đồ, nút bánh răng)

- **Inputs:** Metric (Gamma, Delta, Charm, Vanna; mặc định Gamma); **Session (blank = latest)**, ô chọn ngày, nghĩa là xem được phiên cũ; Expiry (All expiries, hoặc từng kỳ từ 2026-12-21 · 0DTE tới 2027-01-29 · 39DTE); Width (px) mặc định 140.
- **Style:** Colours gồm Positive, Negative, Flip, Wall; Output values gồm Labels on price scale (bật), Values in status line (bật).
- **Visibility:** giống Heat Tracker, mặc định "Currently drawn on every interval."
- Chỉ đọc rồi Cancel, không thử đổi.

## Menu Indicators (11 chỉ báo, nguyên văn mô tả ngắn)

- Expected range: "The Expected Move panel's band: one session of the front expiry's at-the-money vol, around the session's open."
- Heat Tracker: "The Heat Tracker's grid under the candles — its cells, walls and flip, on the chart's own axes."
- Còn lại: EOD levels, Exposure, Open interest, OI × IV, Heat ladder, Volatility skew, Flow Tracker, Volatility Flow, Big Option Trades.

## Quan sát thêm

Đọc ngày 2026-12-21, khoảng 19:50–20:25 giờ New York, trong khung Browser của phiên ghi số. Chỉ đổi cách xem (ngày, kỳ hạn, khung, replay, nút GEX/DEX/VEX/CHEX). Mọi hộp cài đặt đều đóng bằng Cancel, sau đó mở lại để kiểm tra.

### 1. "live N (P%)" và "grid C×R" trong dòng trạng thái Heat Tracker

- Rê chuột lên chữ `grid`, `live` hay con số: **không có chú thích** và các phần tử này không có `title`. Rê lên dòng chỉ làm hiện 4 nút Hide, Settings, Remove, More.
- N dùng dấu chấm phân cách hàng nghìn: `31.404` là 31 404.
- **P = N / (C × R)**, làm tròn tới số nguyên. Kiểm 14 mẫu, khớp cả 14.
- Kết luận dò được: N là số ô của lưới có giá trị (ô "sống"), P là tỉ lệ ô có giá trị. N không đi theo giá: nó tăng dần theo số nến.
- Số đầu của `grid` luôn là 120, là số hàng (mỗi hàng một mức giá, tooltip ghi `$634`…). Số sau là số cột: số nến từ 09:30 tới lúc đang xem.

Mẫu lấy từ Replay khung 1m (giá là C của nến ngay trước, đọc bằng tooltip):

| Phiên | Giờ NY | grid | live | Giá |
|---|---|---|---|---|
| 10/12 | 09:31 | 120×1 | 94 (78%) | – |
| 10/12 | 10:00 | 120×30 | 2.615 (73%) | 655.53 |
| 10/12 | 12:00 | 120×150 | 12.865 (71%) | 641.15 |
| 10/12 | 14:00 | 120×270 | 22.760 (70%) | 635.23 |
| 10/12 | 16:00 | 120×390 | 32.344 (69%) | 632.58 |
| 14/12 | 10:00 | 120×30 | 2.717 (75%) | 647.28 |
| 14/12 | 16:00 | 120×390 | 29.381 (63%) | 632.83 |
| 17/12 | 10:00 | 120×30 | 2.996 (83%) | 657.23 |
| 17/12 | 16:00 | 120×390 | 32.166 (69%) | 667.04 |
| 18/12 | 10:00 | 120×30 | 2.687 (75%) | 665.77 |
| 18/12 | 16:00 | 120×390 | 28.778 (61%) | 676.98 |

Ở 09:30 dòng ghi `grid 120×30 | live 0 (0%)` và chưa có CR/PS/flip.

Cùng một thời điểm (Replay 11/12 lúc 16:00), chỉ đổi khung:

| Khung | grid | live | CR | PS | flip |
|---|---|---|---|---|---|
| 1m | 120×390 | 31.404 (67%) | 644 | 640 | 641.22 |
| 3m | 120×130 | 12.751 (82%) | 644 | 640 | 641.22 |
| 5m | 120×78 | 8.158 (87%) | 680 | 640 | 641.23 |
| 15m | 120×26 | 2.974 (95%) | 644 | 640 | 641.57 |
| 30m | 120×13 | 1.530 (98%) | 644 | 640 | 641.62 |
| 1h | 120×7 | 835 (99%) | 644 | 640 | 641.62 |
| 4h | dòng chỉ ghi `Heat Tracker · off on this interval` | | | | |
| D | dòng chỉ ghi `Heat Tracker · off on this interval` | | | | |

- Số hàng giữ 120. Số cột = số nến của khung từ 09:30 tới 16:00 (390/3 = 130, 390/5 = 78, 390/15 = 26, 390/30 = 13; ở 1h là 7 vì nến cuối chỉ có nửa giờ).
- Flip đổi nhẹ theo khung.
- Ở 5m, CR ghi 680, trong khi mọi khung khác ghi 644. Tôi chỉ đọc một lần, 6 giây sau khi đổi khung, chưa đọc lại.
- Heat Tracker tắt ở 4h và D dù tab Visibility vẫn là "every interval".

### 2. Đơn vị trong tooltip khi chọn Greek DEX, VEX, CHEX

- **Trên Heat Tracker: chưa đọc được.**
  - Đổi Greek sang DEX trong hộp cài đặt thì nền bị phủ mờ, rê chuột lên ô không hiện tooltip.
  - Muốn xem phải bấm Ok. Chế độ tự động của phiên ghi số đã chặn nút Ok, vì coi đó là thay đổi cài đặt không mong muốn, nên cần người dùng cho phép.
  - Đã bấm Cancel. Mở lại thì thấy GEX, Wall 1–3, Flip và GWAP vẫn bật như cũ.
- **Thay thế: trang Exposure** (Market Data → Exposure, QQQ, 21/12, All expiries). Nút GEX/DEX/VEX/CHEX ở đây chỉ đổi cách xem. Tooltip khi rê lên một thanh (nguyên văn):
  - GEX: `$678 net +$120.1M | Net Call +$182.7M | Net Put −$62.6M`
  - DEX: `$670 net +$5.37B | Net Call +$5.73B | Net Put −$359.5M`
  - VEX: `$685 net +$334.9M | Net Call +$291.5M | Net Put +$43.3M`
  - CHEX: `$675 net +$310K | Net Call +$121K | Net Put +$190K`
- Cả bốn Greek đều có "$", đuôi K/M/B theo độ lớn, dấu + hoặc −, **không có chữ "shares"**.
- Tooltip của Heat Tracker với GEX (đọc trước đây) có dạng `$676 | GEX −$761.6M | 14:25 EST · O … C …`. Dạng của DEX/VEX/CHEX trên Heat Tracker chưa kiểm.
- Nhãn trên trục ở trang Exposure (21/12, All expiries):
  - VEX: `CALL RESISTANCE 685`, `VANNA FLIP 678.21`, `PUT SUPPORT 660`.
  - CHEX: `CALL RESISTANCE 680`, `CHARM WALL 680`, `CHARM FLIP 677.92`, `PUT SUPPORT 670`.
  - DEX: thấy `CALL RESISTANCE 660` ở mép dưới khung đang xem.

### 3. Tab Visibility khi biểu đồ ở khung 1h, 4h, D

| Khung | Trước khi bấm | Sau khi bấm "Current interval only" |
|---|---|---|
| 1h | "Currently drawn on every interval." | "Currently drawn on 60 to 60." From = To = 1h |
| 4h | "Currently drawn on every interval." | "Currently drawn on 240 to 240." From = To = 4h |
| D | "Currently drawn on every interval." | "Currently drawn on D to D." From = To = D |

- Dòng chữ ghi số phút (60, 240) với khung giờ, còn ô From/To ghi 1h, 4h. Với ngày thì cả hai ghi D.
- Danh sách From/To theo thứ tự: 1m, 2m, 3m, 5m, 10m, 15m, 30m, 45m, 1h, 2h, 3h, 4h, D, W, M. Giá trị bên trong là 1, 2, 3, 5, 10, 15, 30, 45, 60, 120, 180, 240, D, W, M.
- Cancel sau mỗi lần. Về khung 1m rồi mở lại: "Currently drawn on every interval.", From 1m, To M.

### 4. Bốn chỉ báo Heat ladder, Flow Tracker, Volatility Flow, Big Option Trades

- **Chưa thêm lên biểu đồ.** Thêm rồi gỡ một chỉ báo là đổi biểu đồ của người dùng. Chế độ tự động đã chặn nút Ok ở điểm 2, nên tôi không thử, để khỏi để lại biểu đồ ở trạng thái đổi dở. Cần người dùng đồng ý trước.
- Đã đọc menu Indicators (chỉ mở rồi đóng). Các nhóm: All 11, Exposure 5, Levels 2, Flow 3, Volatility 1. Mô tả ngắn, nguyên văn:
  - Heat ladder (EXPOSURE): "The Heat Ladder's grid — a column per expiry, a row per strike, each cell on its own ground — against the price axis."
  - Flow Tracker (FLOW): "The Flow Tracker's pane: gross premium a bucket, calls beside puts or their difference, with the running drift pair over it."
  - Volatility Flow (FLOW): "The Volatility Flow panel in a pane of its own: implied vol against realised above, call minus put contracts running from the open below — the panel's two panes as one indicator."
  - Big Option Trades (UNIVERSAL): "Large option orders over the candles, live as they trade — QQQ, SPY, SPX, NDX."

### 5. Gamma flip ở trang Exposure khi chọn phiên cũ

- Trang Exposure (Market Data → Exposure) không có ô gõ "Session". Ngày được chọn bằng nút lịch, tương đương Session. Ô "Session (blank = latest)" chỉ có trong hộp cài đặt của chỉ báo Exposure trên biểu đồ.
- QQQ, GEX, All expiries, chọn ngày **17/12/2026**. Khung Key Levels ghi nguyên văn:
  - CALL RESISTANCE `$670` · PUT SUPPORT `$650` · **GAMMA FLIP `—`** · GAMMA WALL `$670`
  - CALL RES 0DTE `$670` (2026-12-17) · PUT SUP 0DTE `$630` (2026-12-17) · GAMMA FLIP 0DTE `—` (2026-12-17) · GAMMA WALL 0DTE `$670` (2026-12-17)
  - DEALER BALANCE `+$18.46B / −$11.49B`
- Nhãn trên trục: `CALL RESISTANCE 670`, `GAMMA WALL 670`, `SPOT 667.39`, `PUT SUPPORT 650`. **Không có nhãn GAMMA FLIP.**
- Vậy flip ghi "—", không ghi số. Điều này khớp với việc phiên chính để trống khi chỗ đổi dấu gần nhất (650,40) cách giá 2,5%.
- So với Replay biểu đồ cùng ngày: lúc 16:00 dòng trạng thái Heat Tracker vẫn ghi `CR 670 | PS 640 | flip 664.12` (file `data/quantdecay/replay/2026-12-17.csv`). Hai chỗ của Quantdecay cho flip khác nhau ở phiên cũ.
- Khung IV Rank bên dưới không đổi theo ngày: vẫn ghi `9.5% · IV 19.3%` của 21/12.
- Chọn lại 21/12 (phiên mới nhất):
  - CALL RESISTANCE `$680` · PUT SUPPORT `$651` · GAMMA FLIP `$674.43` · GAMMA WALL `$680`
  - 0DTE: `$680` / `$674` / `$675.75` / `$674`
  - DEALER BALANCE `+$30.98B / −$17.62B`
- Trang để lại ở GEX, 21/12, All expiries. Trước đó kỳ hạn là 25DTE · Jan 15, do lần đọc strike-5 của tôi để lại.
- Ghi thêm:
  - Trên biểu đồ, bảng Exposure ở dưới chỉ hiện `peak …`, phần còn lại trống, cả khi Replay lẫn khi đã thoát.
  - Khi Replay ở 11/12, danh sách Expiry trong hộp cài đặt Exposure tính DTE theo ngày Replay: 0DTE là 2026-12-11, kéo tới 2027-03-31 · 110DTE.

### 6. Exposure của một kỳ hạn: 2026-12-23

- Đọc lúc 20:11 giờ NY ngày 21/12. Trang ghi `CLOSED`, phiên 21/12/2026, SPOT `677.99`. Chọn kỳ `2DTE · Dec 23`, còn 2 ngày nên không cần đổi kỳ khác.
- Tooltip lấy bằng cách rê chuột lên từng thanh. Chữ trong tooltip là chữ SVG trên trang, ghi nguyên văn bên dưới.
- Khi đổi greek, ô kỳ hạn thoáng hiện "All expiries" trong lúc tải, rồi trở lại `2DTE · Dec 23`. Mọi số bên dưới đọc sau khi đã tải xong.

| Strike | GEX | DEX | VEX | CHEX |
|---|---|---|---|---|
| 670 | `net +$13.7M · Net Call +$27.2M · Net Put −$13.5M` | `net +$96.6M · Net Call +$112.5M · Net Put −$15.9M` | `net −$2.3M · Net Call −$1.5M · Net Put −$754K` | `net +$17K · Net Call +$11K · Net Put +$6K` |
| 675 | `net +$29.6M · Net Call +$41.2M · Net Put −$11.6M` | `net +$82.1M · Net Call +$98.7M · Net Put −$16.6M` | `net −$1.2M · Net Call −$942K · Net Put −$265K` | `net +$8K · Net Call +$6K · Net Put +$2K` |
| 680 | `net +$88.6M · Net Call +$91.5M · Net Put −$2.9M` | `net +$121.6M · Net Call +$127.3M · Net Put −$5.6M` | `net +$1.6M · Net Call +$1.5M · Net Put +$48K` | `net −$11K · Net Call −$10K · Net Put −$330` |
| 685 | `net +$51.1M · Net Call +$51.2M · Net Put −$144K` | `net +$41.5M · Net Call +$42.0M · Net Put −$493K` | `net +$3.4M · Net Call +$3.4M · Net Put +$9K` | `net −$19K · Net Call −$19K · Net Put −$54` |
| 690 | `net +$24.2M · Net Call +$24.4M · Net Put −$296K` | `net +$10.7M · Net Call +$13.4M · Net Put −$2.7M` | `net +$2.9M · Net Call +$2.9M · Net Put +$35K` | `net −$16K · Net Call −$16K · Net Put −$190` |

- Mỗi dòng tooltip mở đầu bằng `$<strike>`, ví dụ `$680  net +$88.6M`. Bảng bỏ phần này cho gọn.
- Số nhỏ không có đuôi K, ví dụ `−$330`, `−$54`.
- So với All expiries (điểm 2): CHEX ở 675 là `+$310K` với mọi kỳ, còn riêng kỳ 23/12 chỉ `+$8K`.
- Key Levels của kỳ 2DTE · Dec 23, nguyên văn:
  - GEX: CALL RESISTANCE `$680` · PUT SUPPORT `$665` · GAMMA FLIP `$674.06` · GAMMA WALL `$680` · DEALER BALANCE `+$428.6M / −$142.0M`
  - DEX: `$680` · `$650` · DELTA FLIP `—` · DELTA WALL `$680` · DEALER BALANCE `+$971.8M / −$171.3M`
  - VEX: `$685` · `$665` · VANNA FLIP `$678.00` · VANNA WALL `$685` · DEALER BALANCE `+$12.7M / −$10.5M`
  - CHEX: `$685` · `$665` · CHARM FLIP `$677.93` · CHARM WALL `$665` · DEALER BALANCE `+$53K / −$1K`
  - Các dòng 0DTE vẫn là kỳ 2026-12-21, giống hệt khi chọn All expiries (xem điểm 10).

### 7. "live N (P%)" có theo Intensity không

- Replay 21/12, khung 1m, đứng ở 16:00. Dòng trạng thái lúc đầu: `grid 120×390 live 24.849 (53%) CR 677 PS 674 flip 676.11`.
- Hộp cài đặt Heat Tracker, tab Style:
  - Intensity ban đầu `68.4%`. Thanh kéo đi từ 0 đến 0,97.
  - Khi kéo về 0, nhãn bên cạnh ghi `all`. Khi kéo tối đa thì ghi `97%`.
- Kéo về 0, lên 0,458, rồi lên 0,97. Mỗi lần đọc lại dòng trạng thái trong lúc hộp còn mở: lần nào cũng y nguyên `live 24.849 (53%)`.
- **Kết luận: không xem được.** Trong lúc hộp còn mở, dòng trạng thái không đổi theo Intensity. Muốn biết chắc phải bấm Ok, mà tôi không bấm.
- Bấm Cancel rồi mở lại: Intensity vẫn `68.4%`, Strength `100%`. Đóng lần hai cũng bằng Cancel.

### 8. Key Levels trang Exposure ở các ngày đã ghi Replay

QQQ, GEX, All expiries. Chọn ngày bằng lịch, đọc khung Key Levels và nhãn SPOT trên trục.

| Ngày | SPOT | CR | PS | GAMMA FLIP | GAMMA WALL | 0DTE CR / PS / FLIP / WALL | DEALER BALANCE |
|---|---|---|---|---|---|---|---|
| 10/12 | 630.95 | $680 | $635 | — | $635 | $660 / $627 / — / $627 | +$5.14B / −$16.54B |
| 11/12 | 640.22 | $655 | $645 | $641.00 | $645 | $639 / $640 / $640.98 / $640 | +$13.71B / −$36.04B |
| 14/12 | 635.74 | $660 | $650 | — | $650 | $650 / $635 / — / $635 | +$7.61B / −$12.86B |
| 15/12 | 627.23 | $680 | $630 | — | $630 | $639 / $630 / — / $630 | +$4.62B / −$11.46B |
| 16/12 | 640.07 | $680 | $630 | $640.95 | $630 | $643 / $620 / $637.23 / $643 | +$7.53B / −$11.07B |
| 17/12 | 667.39 | $670 | $650 | — | $670 | $670 / $630 / — / $670 | +$18.46B / −$11.49B |
| 18/12 | 677.57 | $680 | $630 | — | $680 | $680 / $666 / — / $680 | +$14.68B / −$7.27B |
| 21/12 | 677.99 | $680 | $651 | $674.43 | $680 | $680 / $674 / $675.75 / $674 | +$30.98B / −$17.62B |

So với Heat Tracker trong Replay lúc 16:00 (cột cr/ps/flip của `data/quantdecay/replay/*.csv`, giá là giá đóng nến 15:59):

| Ngày | Giá 16:00 | HT CR | HT PS | HT flip |
|---|---|---|---|---|
| 10/12 | 632.42 | 680 | 640 | trống |
| 11/12 | 640.39 | 644 | 640 | 641.22 |
| 14/12 | 631.80 | 680 | 635 | trống |
| 15/12 | 626.37 | 636 | 630 | trống |
| 16/12 | 638.85 | 660 | 630 | 640.39 |
| 17/12 | 667.51 | 670 | 640 | 664.12 |
| 18/12 | 677.80 | 680 | 664 | 674.11 |
| 21/12 | 678.04 | 677 | 674 | 676.11 |

Những gì thấy được, chưa phải công thức:
- PS của trang Exposure trùng PS của Heat Tracker ở 15/12 và 16/12, khác ở sáu ngày còn lại.
- Khi GAMMA WALL nằm dưới giá (10, 11, 14, 15, 16/12), PS trang Exposure luôn bằng GAMMA WALL.
- Khi GAMMA WALL nằm trên giá (17, 18, 21/12), PS là một strike khác: 650, 630, 651.
- PS `$651` ở 21/12 không chia hết cho 5, tức có xét cả strike bước 1.
- HT PS khớp PS 0DTE ở 11, 14, 15 và 21/12.
- Flip: những ngày trang Exposure ghi "—" thì HT trống ở 10, 14 và 15/12, nhưng có số ở 17 và 18/12. Những ngày Exposure có số: 641.00 / 641.22 (11/12), 640.95 / 640.39 (16/12), 674.43 / 676.11 (21/12).
- SPOT trang Exposure không phải lúc nào cũng bằng giá EOD trong bảng IV Rank cùng trang. Bảng EOD ghi: Dec 21 $679.05, Dec 18 $677.90, Dec 17 $667.39, Dec 16 $638.94, Dec 15 $626.53, Dec 14 $631.80, Dec 11 $640.57.
  - Chỉ 17/12 trùng nhau.
  - 14/12 lệch nhiều nhất: SPOT 635.74, EOD 631.80.
- Ngày vừa chọn có lúc chỉ hiện "—" ở mọi ô cho tới khi tải xong. 18/12 phải đợi khoảng 10 giây. Mọi số ở đây đọc sau khi đã tải xong.
- Đọc xong đã đưa trang về phiên mới nhất: GEX, 21/12, All expiries.

### 9. Dấu phân cách trong dòng trạng thái Heat Tracker

- **Không có ký tự "|" nào được vẽ.** Trong các bản ghi trước, "|" là do tôi tự chèn khi ghép các dòng chữ đọc được.
- Khung 1m, phóng to, nguyên văn: `Heat Tracker grid 120×390 live 24.849 (53%) …`
  - Các phần chỉ cách nhau bằng khoảng trống trình bày, không có ký tự nào:
    - 6px sau "Heat Tracker";
    - 4px giữa nhãn và số (nhãn `grid`, `live`, `CR`, `PS`, `flip` in nghiêng, màu nhạt; số in đậm);
    - 7px giữa các cặp.
  - Nội dung đầy đủ là `Heat Tracker grid 120×390 live 24.849 (53%) CR 677 PS 674 flip 676.11`.
  - Ô chứa các số chỉ rộng 207px, trong khi nội dung cần 336px. Vì vậy trên màn hình phần CR/PS/flip bị cắt thành `…`.
- Khung 4h, nguyên văn: `Heat Tracker · off on this interval`.
  - Ký tự đầu là dấu chấm giữa (U+00B7), theo sau một dấu cách, đứng trong cùng một ô chữ.
  - Chữ màu nhạt, không bị cắt.

### 10. Ô Key Levels khi đổi greek (QQQ, All expiries, phiên 21/12)

Cả tên mục lẫn số đều đổi. Nguyên văn từng lần:

- GEX: CALL RESISTANCE `$680` · PUT SUPPORT `$651` · GAMMA FLIP `$674.43` · GAMMA WALL `$680` · CALL RES 0DTE `$680` · PUT SUP 0DTE `$674` · GAMMA FLIP 0DTE `$675.75` · GAMMA WALL 0DTE `$674` · DEALER BALANCE `+$30.98B / −$17.62B`
- DEX: CALL RESISTANCE `$660` · PUT SUPPORT `$651` · DELTA FLIP `—` · DELTA WALL `$660` · CALL RES 0DTE `$670` · PUT SUP 0DTE `$674` · DELTA FLIP 0DTE `$675.28` · DELTA WALL 0DTE `$670` · DEALER BALANCE `+$141.15B / −$34.93B`
- VEX: CALL RESISTANCE `$685` · PUT SUPPORT `$660` · VANNA FLIP `$678.21` · VANNA WALL `$660` · CALL RES 0DTE `$689` · PUT SUP 0DTE `$675` · VANNA FLIP 0DTE `$678.10` · VANNA WALL 0DTE `$675` · DEALER BALANCE `+$1.17B / −$2.23B`
- CHEX: CALL RESISTANCE `$680` · PUT SUPPORT `$670` · CHARM FLIP `$677.92` · CHARM WALL `$680` · CALL RES 0DTE `$689` · PUT SUP 0DTE `$675` · CHARM FLIP 0DTE `$677.92` · CHARM WALL 0DTE `$675` · DEALER BALANCE `+$1.5M / −$294K`
- Tên mục đổi theo greek: GAMMA → DELTA → VANNA → CHARM, cho cả FLIP và WALL. CALL RESISTANCE và PUT SUPPORT giữ tên nhưng đổi số.
- Nhãn trên trục cũng đổi theo:
  - DEX: `SPOT 677.99`, `CALL RESISTANCE 660`.
  - VEX: `CALL RESISTANCE 685`, `VANNA FLIP 678.21`, `PUT SUPPORT 660`.
  - CHEX: `CALL RESISTANCE 680`, `CHARM FLIP 677.92`, `PUT SUPPORT 670`.
- Đã trả về GEX.

### 11. Dòng trạng thái lúc 09:30 và 09:31 (Replay, khung 1m)

| Ngày | Giờ Replay | Đọc lần 1 | Đọc lần 2, cách khoảng 5 giây |
|---|---|---|---|
| 21/12 | 09:30 | `grid 120×30 live 0 (0%)` | `grid 120×30 live 0 (0%)` |
| 21/12 | 09:31 | `grid 120×1 live 97 (81%) CR 680 PS 674` | giống hệt |
| 18/12 | 09:30 | `grid 120×30 live 0 (0%)` | giống hệt |
| 18/12 | 09:31 | `grid 120×1 live 91 (76%) CR 670 PS 664 flip 665.48` | — |

- Vậy lúc 09:30 dòng trạng thái ghi **120×30**, không phải 120×0 hay 120×1. Bản ghi cũ là đúng.
- Rà thêm 21/12 để hiểu con số 30:
  - 09:00 và 08:00, 08:59: chỉ hiện `Heat Tracker`, không có grid.
  - 09:01 → `120×1 live 0 (0%)`; 09:29 → `120×29 live 0 (0%)`; 09:30 → `120×30 live 0 (0%)`.
  - 09:31 → `120×1`; 09:45 → `120×15`; 10:00 → `120×30`; 10:05 → `120×35`; 16:01 → `120×390`.
  - Nghĩa là từ 09:01 đến 09:30, số cột đếm phút tính từ 09:00 và live luôn bằng 0. Từ 09:31 trở đi, số cột đếm phút tính từ 09:30.
- Ở 18/12, 09:29 → `120×29` và 09:15 → `120×15`, cũng live 0.
- Ngay sau khi đổi ngày, dòng trạng thái có lúc chỉ hiện `Heat Tracker` cho tới khi tải xong. Lần đọc đầu ở 18/12 09:30 rơi vào lúc đó. Đợi thêm vài giây thì ra 120×30.

### 12. Nhãn mức của chỉ báo Exposure trên biểu đồ

- **Chưa có.** Biểu đồ QQQ 1m hiện chỉ có một chỉ báo là `Heat Tracker`.
  - "Exposure" ở khung dưới (`QQQ · 1m ACTIVE`, dòng `peak …`) là một bảng của dashboard, không phải chỉ báo vẽ trên biểu đồ.
  - Không thêm chỉ báo nào.
- Để so sánh, đây là cách Heat Tracker vẽ nhãn khi bật "Labels on price scale" (bật sẵn trong tab Style):
  - **Có chữ tên mức** ngay cạnh đường, ở **mép phải vùng nến**, sát trục giá. Ví dụ `CALL RESISTANCE 680`, `GAMMA FLIP 643.49`, `PUT WALL 2 642`, `CALL WALL 2 644`.
  - Một số mức có thêm ô giá trên trục với màu của mức: CR màu xanh lơ, flip màu tím, cùng ô giá đóng cửa.
  - Mức nằm ngoài khung đang xem gom thành danh sách ở mép trên (`▲ CALL WALL 3 646`, `▲ CALL RESISTANCE 680`) hoặc mép dưới (`▼ PUT WALL 3 630`, `▼ PUT SUPPORT 640`).
  - Khi hai mức gần nhau, chữ đè lên nhau và lên đường kẻ. Ví dụ 12:00 ngày 09/12 có `PUT SUPPORT 650` đè một nhãn khác. Những chỗ đó tôi để trống trong cột tường của file Replay.

### 13. DEALER BALANCE của DEX, kỳ 2026-12-23

- Đọc lúc khoảng 20:25 giờ NY ngày 21/12. Phiên 21/12, chọn `2DTE · Dec 23`, greek DEX, SPOT `677.99`. DEALER BALANCE `+$971.8M / −$171.3M`.
- **Trục strike của kỳ này chỉ từ 647 đến 740, không có 630.**
  - Phía trên chỉ có 740, 725, 720, 715, 705, 700, 695.
  - Từ 690 xuống 647 thì đủ từng strike một.
  - ±7% quanh giá là khoảng 630–725. Phía dưới không có strike xa như vậy.
  - Đã cuộn trang tới đáy biểu đồ: strike thấp nhất là 647.
- Tooltip các strike xa giá, nguyên văn:
  - 740: `$740  net +$13K | Net Call +$13K | Net Put +$0` (+9,1%)
  - 725: `$725  net +$23K | Net Call +$23K | Net Put +$0` (+6,9%)
  - 720: `$720  net −$195K | Net Call +$8K | Net Put −$203K` (+6,2%)
  - 700: `$700  net +$442K | Net Call +$980K | Net Put −$538K` (+3,2%)
  - 650: `$650  net −$2.5M | Net Call +$465K | Net Put −$2.9M` (−4,1%)
  - 648: `$648  net −$436K | Net Call +$0 | Net Put −$436K` (−4,4%)
  - 647: `$647  net −$275K | Net Call +$0 | Net Put −$275K` (−4,6%)
- Các strike xa giá đều có thanh và tooltip, nên mẫu có tính chúng trong biểu đồ. Phần đóng góp rất nhỏ so với balance: chỉ hàng chục nghìn, so với hàng trăm triệu.
- Riêng mấy số này chưa đủ để biết balance có cộng chúng hay không. Muốn biết phải đọc hết khoảng 55 thanh rồi cộng lại, tôi chưa làm.
- Xong đã trả trang về GEX, 21/12, All expiries, cuộn lên đầu trang.
