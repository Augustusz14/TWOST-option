# Số đo layout mẫu (Quantdecay, đo ngày 21/12/2026)

Đo bằng trình duyệt ở khung 1440 px (vùng trang 1425 px). Chỉ ghi kích thước, font, màu và vị trí nhìn thấy được.
Mã nguồn, logo và tên thương hiệu của họ không được chép. Đơn vị là px nếu không ghi khác.

## Font (đều có trên Google Fonts, giấy phép OFL)

| Dùng cho | Font | Cỡ / đậm / giãn chữ |
|---|---|---|
| Tiêu đề trang | Cormorant Garamond | 49.6 / 500 / -0.248 |
| Tiêu đề thẻ | Cormorant Garamond | 23.2 / 500 / 0.07 |
| Chữ thường, nút | Hanken Grotesk | 14.4 mô tả, 12 nút, 11 (600) nút GEX/DEX |
| Số, trục, nhãn | Fragment Mono | 9 đến 9.5 trục, 11 dòng phụ, 17 (700) Key Levels |

## Màu

| Vai trò | Giá trị |
|---|---|
| Nền trang | #000 phía trên lớp #0b0d12 |
| Thẻ | gradient dọc #0e1015 → #0a0b0f tại 180 px, viền sáng 1 px rgba(255,255,255,.08), bo 18 |
| Call, dương, IV | #00d4ff |
| Put, âm, RV | #ffb347 |
| Gamma flip | #a78bfa |
| Gamma wall | #7c6bc4 |
| Chữ chính / phụ / trục | #e8ecf4 / #c0c7d4 / #5d6577 |
| Lưới | rgba(232,236,244,.06), hoặc #262e3f nét 0.6 ở thẻ nhỏ |
| Nến | tăng #26a69a, giảm #ef5350 |

## Khung trang

- Thanh trên cao 56, nền đen 80%. Nội dung cách trên 88, trái phải 32, dưới 112.
- Mô tả cách tiêu đề 12. Thẻ đầu tiên cách mô tả 26. Khoảng cách thẻ 18 (Exposure: 16 ở hàng trên).
- Thẻ: viền 1, đệm 18 / 20. Đầu thẻ cao 32, cách nội dung 14. Hàng nút cách nhau 6, khi xuống dòng cách 10.
- Dòng phụ cao 17.6, cách đầu thẻ 8, cách biểu đồ 10.
- Thanh menu nổi ở giữa dưới: bo 16, nút đang chọn nền trắng.

## Volatility: 2 thẻ rộng 1361, rồi lưới 2 cột 671.5

| Thẻ | SVG | Vùng vẽ (trái, phải, trên, dưới) | Ghi chú |
|---|---|---|---|
| Volatility Flow | 1319×510 | 66, 1257, 10, 358 và ngăn dưới 370, 486 | trục trái IV/ARV, trục phải giá, nhãn giá cuối 52×14 |
| Flow Tracker | 1319×480 | 66, 1257, 10, 456 | cột call và put rộng 4.4, hai đường luỹ kế, "P/C" góc dưới trái |
| IV Rank | 630×450 | 44, 617.5, 14.2, 427.9 | dải 80–100 cam và 0–20 xanh mờ 7%; giá và HRV co vào 10–90% |
| Skew | 630×450 | 46, 615.5, 14.2, 419.9 | call nét liền, put nét đứt 6-3, kỳ đang chọn dày 2.4 |
| Smile | 630×450 | 46, 613.5, 16.2, 421.9 | trục delta 5 đến 95, nét đứt khi khớp kém |
| RR / BF | 630×450 | 48, 613.6, 16.2, 421.8 | cột rộng 18, mờ 18% khi khớp kém |
| Term Structure | 630×450 | 46, 615.5, 21.1, 412.8 | trục ngang theo căn bậc hai số ngày |
| Expected Move | 630×450 | 56, 615.6, mốc giữa 219 | biên trên, dưới cách mốc 89 |
| VRP | 630×450 | 44, 615.5, 16.1, 423.8 | vùng giữa IV và RV cam 10% |
| Surface | canvas 590×340 | | thanh màu 10×290 bên phải |

## Exposure

- Cột trái 1005, cột phải 340, cách 16. Dưới là 2 mặt 3D, canvas cao 645.
- Thanh theo strike: SVG 963×743, 51 strike, mỗi hàng 14.25, thanh cao 9.3, trục 0 tại x = 442, thanh dài nhất 378.
- Key Levels: lưới 2 cột ô 144, cách 10, vạch màu 2 px bên trái, đệm 10 / 12, bo 12.
- Dealer balance: thanh cao 8, chia theo tỉ lệ dương / âm.
- Bảng IV Rank: 7 phiên, hàng cao 34. Màu thanh theo chiều so với phiên trước: tăng xanh, giảm cam, phiên cuối bảng tím.

## Chart

- Khung 1376×700, bo 18. Trái 683.8 là chart, phải 691.2 là panel, cách 1.
- Hàng công cụ trên 48, hàng khung giờ 38, cột vẽ 47, trục giá 73, trục giờ 24.
- Chú giải indicator bắt đầu cách mép trên chart 30, mỗi dòng 18.
- Các lớp: lưới Heat Tracker theo strike và thời gian, nét gamma flip tím, GWAP trắng đứt, thanh Exposure và OI × IV
  theo strike, đường EOD levels chạy hết chiều ngang, nhãn mức ngoài khung dồn về mép trên hoặc dưới.
- Hộp cài đặt Exposure (đọc 24/12/2026): Metric, Session (ô chọn ngày, trống là mới nhất), Expiry, Width 40 đến 320 bước 10, mặc định 140; Style có bốn màu và Output values.
  Chú giải: "Exposure peak 680.00", chọn một kỳ thì "Exposure expiry 2026-12-23 · 0DTE peak 660.00"; không ghi tên Metric. Mục "Levels" là phần thêm của tool, mặc định tắt.
- Hộp cài đặt EOD levels: Metric, Most lines 4 đến 24 (mặc định 20), Box height 0,01 đến 0,5 (mặc định 0,04), bốn nút 0DTE levels, Ranked strikes, Lines, Boxes; Style có năm màu.
  Chú giải cũng không ghi tên Metric.

### Trang chart của tool: cố ý khác mẫu (người dùng yêu cầu 26/12/2026)

Số đo ở mục trên là của mẫu. Tool phóng chart hết màn hình và cho chữ to hơn, nên các số sau thay cho 1376×700:

- Khung chart cao bằng màn hình trừ thanh trên, chừa 6 px phía trên và 8 px ba phía kia; trang chart không cuộn khi màn rộng từ 1081 px.
- Từ 1081 px, thanh trên cao 40 (nhân cỡ chữ) và menu Terminal, Market Data, Triggers nằm ngay trên đó. Hẹp hơn thì menu nổi ở đáy như mẫu.
- Cỡ chữ `--t` trong `theme.css`: 1; 1,1 khi màn rộng từ 1400 px; 1,2 từ 1800 px. Chữ và nút dùng `zoom`, chữ trên canvas nhân `K` (nhãn indicator nhận qua `view.k`). Cỡ 1 vẫn đúng số đo của mẫu.
- Khung bên phải chiếm 50% khi mở 3 khung; từ 1400 px thì 42% cho 2 khung, 26% cho 1 khung.
- Dòng giá và chú giải có nền tối 78% sau chữ. Nút L nằm ở góc giữa trục giá và trục giờ. Nhãn mức sát mép trên lùi xuống để không bị xén.

### Chart, đo thêm trên ảnh chụp 21 đến 24/12/2026 (pane rộng 746 px, tỉ lệ 1:1)

- **Trục giá:** bước là số nhỏ nhất dạng 1, 2, 2,5, 5 mà hai vạch cách nhau từ 40 px. **Trục giờ:** mốc cách nhau từ 72 px.
- **Ô màu trên trục giá:** cao 18 px, hai ô chồng nhau thì bỏ ô đứng sau theo thứ tự giá, CR, flip, PS (đọc 26/12/2026); wall 2, 3 và GAMMA WALL không có ô. Ô con trỏ nền `#2a3140`, chữ `#e8ecf4`. Chữ `#0a0d12` trên cyan và amber, trắng trên màu còn lại.
- **Nhãn mức:** chữ phải cách trục 6 px, cao hơn vạch 4 px, độ đậm 0,95 (CR, PS), 0,8 (wall 2, 3) và 1 (flip); nền đen 0,6 cao 11 px, rộng hơn chữ 3 px mỗi bên, chữ không viền. Mức ngoài khung không có nền, độ đậm 0,81 và 0,42, xếp cách nhau 11 px, mức gần giá nhất nằm sát mép.
- **Đường flip:** 2 px trên nền đen 0,7 dày 4,5 px. **GWAP:** 1,4 px, độ đậm 0,75, nét 6 hở 4. **Hàng của mức:** cộng sáng 0,32 + 0,19 (CR, PS) và 0,17 + 0,10 (wall 2, 3), từ nến 09:30 tới trục.
- **Exposure trên chart:** thanh nằm dưới nến, không có chữ tên mức; con trỏ ở đâu ngang một strike cũng đọc được strike đó: `$683 net +$39.7M | Net Call +$42.9M | Net Put −$3.1M`. Trong Replay, vạch SPOT chạy theo giá.
- **Menu More của chú giải:** Visual order, Visibility on intervals, Move to, Pin to scale, Hide, Remove, Settings…. Thu gọn chú giải thì còn mũi tên và số chỉ báo.
- **Hàng trên cùng:** Layout, Saved layouts, Side panel, Replay, Undo, Redo, ở cuối là Light chart. Pane rộng 746 px chỉ còn biểu tượng, 1433 px có chữ. Mốc đổi ở tool là 1000 px, tự chọn.
- **Hàng khung giờ:** 1m đến W, All intervals, kiểu nến, ETH, Indicators; ba vạch ngăn 1 px.
- **Dòng giá:** `QQQ · 5m  O 676.73  H 677.10  L 676.73  C 677.03  +0.33 (0.05%)`; chữ O H L C xám `#5f6672`, phần trăm dương không có dấu cộng.
- **Chú giải:** nhãn chữ xám đứng thẳng, số chữ đều nét; cả chú giải rộng tối đa 56% khung rồi "…" (con số 207 px trước đây là do đo lúc khung hẹp). Heat Tracker: CR, PS, flip chữ trắng.
- **Cột công cụ:** Cross, Trend line (nhóm Lines), Fib retracement, Long position (nhóm Forecast & measure), Rectangle, Text, Measure, vạch ngăn, Magnet, Lock, Hide, Remove; mỗi nút cách nhau 33 px. Từng nút opacity 1, màu `rgb(170,176,189)`, nút đang chọn `rgb(244,245,247)`, nút xoá 0,4 khi chưa có hình (đọc trên trang); cả cột opacity 0,5, rê chuột vào thì 1, chuyển trong 0,2 s.
- **Hàng Replay:** cao 42, nền hổ phách nhạt dần từ trái; ô ngày 103×32, ô giờ 63×32, bốn nút (về đầu, lùi, chạy, tới), tốc độ, thanh trượt 4 px, Exit. Có nến ngoài giờ thì thanh chạy 04:00 đến 20:00 (16:00 nằm ở 75%).
- **Nút L:** 20×19, cách trục giờ 4 px, bật thang log.
- **Nhãn giờ của con trỏ:** `Fri 18 Dec '26  12:50`.

### Phần thêm của tool, không có số đo trên mẫu (26/12/2026)

- **Nguồn và giờ:** góc dưới phải mỗi thẻ ghi `trtrade1 · Dec 24 12:53 ET`, chữ 9 px, nằm trong lề dưới 18 px nên chiều cao thẻ không đổi. Khung bên của chart ghi ở dòng đầu hoặc dòng cuối;
  khung Exposure hẹp quá thì nguồn xuống dòng hai. Bấm ô trạng thái trên cùng (`Last session · GEX 12:53`) thì mở bảng: mỗi loại số một dòng, có nguồn, giờ New York và lưu ý của nguồn.
- **Hàng đầu thẻ Exposure by strike:** LIVE nằm giữa thẻ khi hai bên đủ chỗ. Nhóm nút bên phải dài hơn nửa thẻ thì LIVE lùi sang trái, hết chỗ thì hàng nút xuống dòng. Đo ở 17 bề rộng
  từ 390 tới 2000 px, không nút nào đè nhau.
- **Phím trên chart:** ← → cuộn, ↑ ↓ dời giá, Ctrl + ↑ ↓ co giãn trục giá, Shift + mũi tên dời con trỏ, + − phóng, Home về như lúc mở. Đang cầm công cụ vẽ thì mũi tên dời con trỏ, Enter đặt điểm, Esc bỏ.

Tool chưa có hoặc khác mẫu: Light chart; replay ngày cũ (server chỉ giữ lưới của phiên mới nhất, nút đổi ngày bị khoá và ghi lý do); hình vẽ xong của Fib, Long position, Measure là tự thiết kế vì chưa có ảnh; các mục trong nhóm Lines, Forecast và Magnet modes của mẫu chưa đọc được.
