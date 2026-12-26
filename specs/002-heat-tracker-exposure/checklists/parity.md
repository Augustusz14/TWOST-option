# Bảng kiểm từng nút, từng chức năng

Cột Mẫu: đã thấy tác động trên mẫu hay chưa. Cột Chuột, Phím: kết quả thử trên bản của mình. "đạt" nghĩa là nút chạy đúng việc của nó trên bản của mình. Chỉ coi là **giống mẫu** khi cột Mẫu cũng ghi đã thấy.

**Lần thử 26/12/2026** (ô ghi "đạt 26/12"): QQQ, SPY, GLD, số phiên 24/12, thị trường đóng cửa. Chạy trên trình duyệt Edge thật bằng công cụ điều khiển, chuột và phím là sự kiện
thật của trình duyệt; mỗi mục so ảnh chart từng điểm ảnh trước và sau khi bấm, và so lại sau khi bấm về cũ. "(*)": bảng chọn màu là của hệ điều hành, công cụ không bấm được, nên màu
được đặt thẳng vào ô màu rồi phát sự kiện như trình duyệt làm; ô màu và nút hoàn tác đều tới được bằng Tab. Bước bấm trong bảng màu của Windows thì chưa ai thử.

## Inputs

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 1 | Greek → DEX, VEX, CHEX | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | Hình, CR, PS, wall, flip và tên nhãn flip đổi theo greek, chỉ đổi sau Ok, như mẫu. Quy tắc mức đúng 455/456 số trên 38 phiên của mẫu; số của tool **chưa đạt 90%** (`docs/heat-tracker-cai-dat.md`, cuối mục 6); GWAP của mẫu cũng đổi, tool để trống vì trtrade1 không có khối lượng |
| 2 | Wall 1 tắt / bật | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | tắt thì mất nhãn, đường, ô giá của CR, PS; chú giải vẫn ghi CR, PS kể cả sau Ok, như mẫu. Quy tắc tính khớp 234/234 cột 5m |
| 3 | Wall 2 tắt / bật | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | mất nhãn và đường CW2, PW2, như mẫu |
| 4 | Wall 3 tắt / bật | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | mất nhãn và đường CW3, PW3, như mẫu |
| 5 | Flip tắt / bật | đã thấy | đạt 26/12 | đạt 26/12 | nhãn, đường và ô giá mất ngay; chú giải vẫn ghi flip kể cả sau Ok, như mẫu 26/12 |
| 6 | GWAP tắt / bật | đã thấy | đạt 26/12 | đạt 26/12 | mới thêm hoặc Reset settings thì GWAP tắt, như mẫu. 26/12: bật thì vẽ GWAP est., tắt thì hình về cũ |
| 7 | All | đã thấy | đạt 26/12 | đạt 26/12 | All bật cả GWAP, như mẫu |
| 8 | None | đã thấy | đạt 26/12 | đạt 26/12 | mẫu: mọi nhãn mức trên trục mất, dải nhiệt còn |

## Style, Type

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 9 | Line | đã thấy | đạt 26/12 | đạt 26/12 | mặc định; Cancel trả về Line |
| 10 | Dots | đã thấy | đạt 26/12 | đạt 26/12 | cùng bộ mục với mẫu: Number of strikes, Labels show, Labels at, Hold, Labels; Intensity và Strength của Line ẩn. Tool có thêm Intensity và Strength riêng cho Dots, xem bảng dưới |
| 11 | Surface (Universal) | đã thấy | đạt 26/12 | đạt 26/12 | Opacity 0–0,94, bước 0,02, ở 0 ghi 100%, như mẫu |

## Style, Line

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 12 | Intensity kéo thấp, cao | đã thấy | đạt 26/12 | đạt 26/12 | thang 0–0,97, bước 0,002, Home về 0 ghi "all", như mẫu. Mức lọc nay là số đo, không còn ước lượng: 7 mức ở 16/12 khớp 99,0–100% ô, 18/12 98,0–99,4% (5m). M1 ngày 22/12, ô sáng lệch màu ≤ 15%: Intensity 0 là 95,1%, 0,684 là 94,9%, 0,90 là 97,5% |
| 13 | Strength kéo thấp, cao | đã thấy | đạt 26/12 | đạt 26/12 | thang 0,1–1, bước 0,05; ← từ 100% xuống 95%, Home ghi 10%, như mẫu. Ở 50%, 16/12 khớp 99,8% ô (5m) |

## Style, Dots

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 14 | Number of strikes 5 / 10 / All | đã thấy | đạt 26/12 | đạt 26/12 | khớp mẫu 5m, 16/12: 905/905, 907/909, 911/912; 18/12: 5 là 1015/1019, All là 1015/1020. M1 ngày 22/12, ô có chấm đúng có/không: 5 là 92,9% (chưa đạt), 10 là 99,0%, All là 99,6%. 26/12: số ngày 24/12 không cột nào có quá 10 strike từ 25% trở lên nên 10 và All ra cùng hình; thử bằng lưới giả 14 strike thì 5, 10, All ra ba hình |
| 15 | Labels show Value / % of peak | đã thấy | đạt 26/12 | đạt 26/12 | nội dung nhãn như mẫu: "677 +$1.07B", "677 55%" |
| 16 | Labels at Right edge / Last candle / Left edge | đã thấy | đạt 26/12 | đạt 26/12 | ba vị trí như mẫu |
| 17 | Hold a row against a near-equal strike | đã thấy | đạt 26/12 | đạt 26/12 | tắt Hold khớp mẫu 5m, 16/12: 904/904 (5 strike), 908/909 (10 strike) |
| 18 | Labels tắt / bật | đã đọc mục | đạt 26/12 | đạt 26/12 |  |

## Style, Surface

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 19 | Opacity kéo thấp, cao | đã thấy | đạt 26/12 | đạt 26/12 | 0 hiện 100%, kéo tới 0,66 hiện 34%: đúng như mẫu ghi |

## Style, màu

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 20 | Colours: 5 bộ có sẵn | đã thấy | đạt 26/12 | đạt 26/12 | mẫu: Green / red đổi Positive, Negative và màu wall, nhãn trục. Đọc trên mẫu 24/12 đủ năm bộ, xem docs/heat-tracker-cai-dat.md mục 4 |
| 21 | Colours: Custom colour | đã thấy 26/12 | đạt 26/12 (*) | đạt 26/12 (*) | Đổi Positive hoặc Negative thì Colours tự sang Custom colour; đổi Call walls, Put walls, Flip, GWAP thì giữ nguyên, như mẫu |
| 22 | Positive, Negative đổi màu | đã thấy 26/12 | đạt 26/12 (*) | đạt 26/12 (*) | Hình đổi khi hộp còn mở; Call walls theo Positive, Put walls theo Negative trừ khi đã chỉnh riêng, như mẫu |
| 23 | Hoàn tác từng màu | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | nút chỉ hiện khi màu đã khác, ở Custom trả về #26a69a và #ef5350, như mẫu. Còn khác: mẫu mở bảng màu riêng 152 ô, tool dùng bảng màu của hệ điều hành |
| 24 | Call walls, Put walls | đã thấy 26/12 | đạt 26/12 (*) | đạt 26/12 (*) | Đường và nhãn đổi màu, hoàn tác về cũ |
| 25 | Flip path, GWAP path | đã thấy 26/12 | đạt 26/12 (*) | đạt 26/12 (*) | Như trên, thử khi GWAP bật; GWAP luôn mặc định #e8ecf4, như mẫu |

## Style, số

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 26 | Labels on price scale | đã thấy | đạt 26/12 | đạt 26/12 | tắt thì nhãn mức trên trục mất ngay, Cancel hiện lại, như mẫu. Ô chồng nhau thì giữ theo thứ tự giá, CR, flip, PS, như mẫu 26/12. Mức trùng giá với Exposure hay EOD levels thì ô của indicator kia hiện thế chỗ |
| 27 | Values in status line | đã thấy | đạt 26/12 | đạt 26/12 | tắt thì chú giải chỉ còn "Heat Tracker" ngay lập tức, như mẫu |

## Visibility

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 28 | From / To | đã đọc mục | đạt 26/12 | đạt 26/12 | From = M thì dòng chú giải ghi "off on this interval". To nhỏ hơn From thì From theo To |
| 29 | Current interval and above | đã thấy | đạt 26/12 | đạt 26/12 | "Currently drawn on 5 to M.", như mẫu |
| 30 | Current interval and below | đã thấy | đạt 26/12 | đạt 26/12 | "Currently drawn on 1 to 5.", như mẫu |
| 31 | Current interval only | đã thấy | đạt 26/12 | đạt 26/12 | "Currently drawn on 5 to 5.", như mẫu |
| 32 | All intervals | đã thấy | đạt 26/12 | đạt 26/12 | "Currently drawn on every interval.", như mẫu |
| 33 | Dòng trạng thái | đã thấy | đạt | không áp dụng | khớp mẫu ở 5m, 1h ("60 to 60."), 4h ("240 to 240."), D ("D to D."); From/To ghi 1h, 4h, D |

## Chân hộp

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 34 | Ok lưu | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | còn sau khi tải lại trang |
| 35 | Cancel trả về cũ | đã thấy | đạt 26/12 | đạt 26/12 | Greek, Type, bộ màu, Intensity, Strength, Visibility đều về cũ |
| 36 | Esc trả về cũ | đã thấy 26/12 | không áp dụng | đạt 26/12 | Esc trong danh sách chỉ đóng danh sách; Esc lần nữa đóng hộp |
| 37 | Nút đóng | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | × giữ thay đổi như Ok, như mẫu (sửa 26/12, trước đó bỏ như Cancel); focus về bánh răng |
| 38 | Templates: lưu, áp dụng, xoá | đã thấy danh sách | đạt 26/12 | đạt 26/12 | Reset settings, Save as default, danh sách, ô "Save these settings as…" như mẫu; Reset settings về mặc định, hộp vẫn mở, Cancel huỷ được. Mẫu chưa thử lưu, áp dụng và Save as default: ở tool, Save as default là bộ dùng khi thêm lại indicator |

## Dòng chú giải

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 39 | Ẩn / hiện | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | bấm tên hoặc Hide/Show; chart vẽ lại ngay. 26/12: Enter và phím cách đều được, tiêu điểm giữ ở nút |
| 40 | Bánh răng | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | luôn mở ở tab Inputs, như mẫu; ←/→ đổi tab |
| 41 | Xoá, thêm lại | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | gỡ ngay, thêm lại thì về mặc định, như mẫu |
| 42 | More | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | đủ bảy mục như mẫu. Visual order và Visibility on intervals chạy; **chưa dựng**: New pane above, New pane below, No scale (fullscreen), vì mẫu mới đọc được tên, chưa ghi được hình. Mẫu không nói nến có nằm trong thứ tự lớp hay không; ở tool thì có |
| 43 | Số đổi theo con trỏ | đã thấy | đạt 26/12 | đạt 26/12 | CR/PS/flip không đổi theo con trỏ, như mẫu. Rê lên ô có tooltip "$677 | GEX $56.2M | 15:10 EST · O 676.74 C 677.11", cùng dạng mẫu; đơn vị DEX/VEX/CHEX chưa thấy trên mẫu. 26/12: bàn phím dời con trỏ bằng Shift + mũi tên, ô nhãn và O H L C theo cùng |

## Exposure

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 44 | Thanh đúng strike khi kéo, zoom | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | thanh cao tối đa 18 px, như mẫu. QQQ, SPY |
| 45 | Greek | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | chỉ đổi sau Ok, như mẫu |
| 46 | Kỳ hạn | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | gọi exp=2026-12-23; Esc trả về All expiries |
| 47 | Hộp cài đặt | đã đọc mục | đạt 26/12 | đạt 26/12 | Metric Gamma/Delta/Charm/Vanna; Session gõ sai thì viền đỏ; Expiry "2026-12-22 · 1DTE"; Width 300 đổi ngay, 9000 kẹp về 320; Esc trả về cũ. Session 2026-12-17 + Enter: chú giải ghi "session 2026-12-17 … peak 670 flip –", rê lên "–" hiện lý do (flip_note); Esc về phiên mới nhất. Mẫu 26/12: mọi flip đọc được cách SPOT không quá 0,65%, 17/12 chỗ đổi dấu cách 2,5% thì ghi "—"; tool để trống khi cách quá 1,5%, khoảng ở giữa chưa có số để so. Từng mục ở bảng "Hộp Exposure" bên dưới |

## Chart

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 48 | Đổi mã | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | gõ mã rồi Enter; GLD để trống CR, PS mọi kỳ vì trtrade1 không có; mã lạ thì ô trả về mã cũ. Còn khác: lúc tải, mẫu giữ lưới của mã cũ và giữ giờ Replay, tool xoá lưới cũ và thoát Replay |
| 49 | Đổi khung thời gian | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | đủ 9 nút và menu All intervals. Còn khác: mẫu có thêm 2m, 10m, 45m, 2h, 3h, M và nút Add, Unpin |
| 50 | Kéo ngang, kéo dọc | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | dọc: sau khi kéo trục giá; ← → cuộn ngang, ↑ ↓ dời khung giá. Còn khác: mẫu kéo thân chart dời cả hai trục ngay và hiện nút A |
| 51 | Zoom | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | lăn chuột co giãn trục giờ, kéo trục giá, như mẫu; phím = , Home, Ctrl + ↑ ↓ |
| 52 | Con trỏ và nhãn trục | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | đường nét 3 hở 3, ô giá `#2a3140`, ô giờ cùng dạng, O H L C theo con trỏ, như mẫu. Phím: Shift + mũi tên, Esc thì mất |

## Thêm: nút không có trong hộp cài đặt

Thử 22/12/2026, trang http://127.0.0.1:8765, QQQ và SPY; các ô "đạt 26/12" thử lại ngày 26/12/2026.

| Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| ETH | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | với số thật nút bị khoá và ghi lý do, vì trtrade1 chỉ có nến trong giờ chính; thử chính cái nút bằng nến ngoài giờ giả |
| Kiểu nến: Candles, Bars, Line | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | ba hình khác nhau, về Candles đúng hình cũ. Còn khác: mẫu có thêm Area; Line của mẫu `#2f7bff` 1,6 px |
| Kiểu nến: TradingView candles | không áp dụng | đạt 26/12 | đạt 26/12 | phần thêm của tool: khung nhúng hiện, Replay và cột vẽ tắt |
| Trend line, Fib retracement, Long position, Rectangle, Text | đã thấy Trend line, Rectangle | đạt 26/12 | đạt 26/12 | phím: chọn công cụ, mũi tên dời con trỏ, Enter đặt điểm, Esc bỏ. Đã sửa: trước đây chọn được công cụ nhưng không đặt được điểm bằng phím. Còn khác: mẫu có thanh nổi (màu, bề dày, kiểu nét, khoá, xoá), nét `#2f7bff`, ô tô trên hai trục |
| Measure | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | như trên; chuột còn có Shift + kéo. Còn khác: mẫu có thêm dòng Vol |
| Ray, Horizontal line, Vertical line, Short position | đã đọc tên | đạt 26/12 | đạt 26/12 | như trên. Còn khác: mẫu có thêm Extended line, Horizontal ray, Price range, Date range |
| Phím tắt Alt+T, Alt+F, Alt+Shift+R, Ctrl+Alt+H, Delete | đã đọc | không áp dụng | đạt 26/12 | |
| Dời hình, sửa đầu mút | đã thấy 26/12 | đạt 26/12 | chỉ có chuột | không phải nút. Bằng phím thì xoá rồi vẽ lại. Như mẫu |
| Undo, Redo, Lock, Hide, Remove | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | khoá thì kéo hình không dời. Còn khác: nút xoá hết hình của mẫu có hỏi lại |
| Magnet (hút về O, H, L, C) | đã đọc tên | đạt 26/12 | đạt 26/12 | mẫu có Off, Weak magnet, Strong magnet; tool chỉ bật hoặc tắt |
| Reset view, nút L (thang log) | đã thấy nút L | đạt 26/12 | đạt 26/12 | tắt thì về đúng hình cũ |
| Replay: về đầu, lùi, chạy, dừng, tới, tốc độ, ô giờ, thanh trượt, Exit | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | đã thử lại: QQQ 09:35 ghi CR 680, PS 640, flip 674.22, GWAP 677.02, khác số hiện tại (PS 600). 26/12: gõ 99:99 thì trả về giờ cũ; ô tốc độ là danh sách của trình duyệt, bằng chuột thì đặt giá trị rồi phát sự kiện. Còn khác: mẫu có tốc độ 30×, 60×; "Back to the start" của mẫu về giờ bắt đầu xem |
| Replay: Previous day, Next day | đã thấy 26/12 | không áp dụng | không áp dụng | tool khoá và ghi lý do: server chỉ giữ lưới của phiên mới nhất. Mẫu đổi ngày được |
| Single, Side panel, Layouts, 1 / 2 / 3 frames | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | Còn khác: mẫu có bố cục 1 tới 6 khung (28 kiểu), 4 chỗ lưu, Sync crosshair, mã riêng cho từng khung |
| Frame content (Exposure, Triggers, Key Levels) | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | đã sửa: đổi bằng phím làm mất tiêu điểm. Còn khác: mẫu có thêm Open interest by strike, OI × IV by strike, Heat Ladder, Volatility skew, Trade plan |
| Thu gọn chú giải | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | còn mũi tên và số chỉ báo, nhãn "Show 3 indicators", như mẫu |
| Ô trạng thái: bảng nguồn và giờ | không áp dụng | đạt 26/12 | đạt 26/12 | mới 26/12 (T012): một dòng cho mỗi loại số; Esc đóng và trả tiêu điểm về nút, bấm ra ngoài cũng đóng |
| Menu dưới: Terminal, Market Data, Triggers | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | Market Data mở bằng Enter, mũi tên đổi mục, Esc về nút. Mẫu có 7 mục trong Market Data |
| Chú giải Heat Tracker | đã thấy | đạt | không áp dụng | không có "\|"; nhãn nghiêng nhạt, số đậm; ô số tối đa 207px nên ở 1m cắt thành "… C…" như mẫu. Replay 09:01–09:30 ghi 120×1…120×30 live 0 (phiên giao diện thử). Còn khác: tỉ lệ live (mình 90%, mẫu 53–87%); 09:31 ngày 21/12 mẫu không có flip, mình 674.18 (do số liệu) |
| Cột lưới theo khung biểu đồ | đã thấy | đạt | không áp dụng | bấm 1m, 3m, 15m, 1h: 120×390, 120×130, 120×26, 120×7, như mẫu; mỗi lần gọi đúng minutes |
| Tắt ở 4h, D | đã thấy | đạt | không áp dụng | "Heat Tracker · off on this interval", không gọi lưới, như mẫu |
| Tooltip Exposure DEX, VEX, CHEX | đã thấy | đạt | không áp dụng | như mẫu; CHEX nay có $: "$670 net +$174K \| Net Call +$107K \| Net Put +$67K" |
| Nhãn trục Exposure theo greek | đã thấy | đạt | không áp dụng | trang Exposure: VANNA FLIP, CHARM FLIP, CALL RESISTANCE, CHARM WALL; nhãn sát nhau được đẩy xuống, có nền lót, đọc rõ (thử lại 22/12). Mức kỳ 23/12 khớp mẫu 14/16 số |
| Exposure phiên 17/12 | đã thấy | đạt | đạt | flip "—" và không có nhãn flip trên trục, như mẫu; CR 670 và GW 670 khớp; PS mình 640, mẫu 650 |
| Key Levels theo greek | đã thấy | đạt | không áp dụng | thử 22/12: CHEX "CALL RESISTANCE $700 · PUT SUPPORT $670 · CHARM FLIP $678.55 · CHARM WALL $670 · CALL RES 0DTE $685 … · DEALER BALANCE +$500K / −$64K"; DEX ghi DELTA FLIP/WALL. Kỳ 23/12 khớp mẫu 14/16 số; balance khớp mẫu khi cộng trên cùng dải trục |
| Chỉ báo Exposure trên chart | đã thấy 26/12 | đạt | không áp dụng | thanh dưới nến, CR và flip nét đứt kèm ô giá, GAMMA WALL nét đứt và khung viền, không ô giá, không chữ tên mức, tooltip theo strike ở mọi chỗ, như mẫu. Còn khác có chủ ý: trong Replay mẫu vẽ cùng một bộ thanh ở mọi giờ, tức số chụp sau giờ đó; tool chỉ vẽ từ phút có ảnh |
| Nhãn mức Heat Tracker gần nhau | đã thấy | đạt | không áp dụng | sửa 22/12: mẫu đẩy nhãn dưới xuống cho cách 11 px (đo ở ảnh 18 và 21/12), không để chữ đè như ghi trước đây |
| Ô giá PS trên trục | đã thấy 26/12 | đạt | không áp dụng | PS trong khung thì có ô `#ffb347` chữ đen, wall 2 và 3 không có, như mẫu |
| Nhãn wall trùng PS trên trục Exposure | đã thấy 26/12 | đạt | không áp dụng | sửa 26/12 theo phiên 10/12 của mẫu: vẽ cả hai nhãn bên trái, GAMMA WALL thấp hơn 12; trùng CR cũng vẽ cả hai. Thử bằng số giả có wall và PS cùng 675 |
| Surface CHEX có $ | đã thấy 26/12 | đạt | không áp dụng | thang màu phiên 24/12 ghi `+$33K / −$33K`, cùng dạng `+$12K / −$12K` của mẫu; greek một hợp đồng ghi số thường |
| Menu Indicators 11 mục | đã đọc danh sách | đạt 26/12 | đạt 26/12 | thứ tự như mẫu, mục đang có có dấu ✓, con trỏ ở lại nút Indicators. 4 mục chưa dựng (Heat ladder, Flow Tracker, Volatility Flow, Big Option Trades) bị làm mờ |
| Trang Exposure, Volatility, Triggers | đã thấy | đạt 26/12 | đạt 26/12 | từng nút ở bảng "Nút trong thẻ" bên dưới |

## Heat Tracker: nút riêng của tool

| Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| Ước lượng khối lượng (chỉ QQQ) | không có ở mẫu | đạt 26/12 | đạt 26/12 | CR 680 thành 685, có flip 677.11, chú giải thêm "est. volume"; tắt thì về đúng hình cũ. Độ khớp: chưa đạt 95%, xem docs/heat-tracker-cai-dat.md |
| Dots: Intensity | không có ở mẫu | đạt 26/12 | đạt 26/12 | ẩn chấm nhỏ; dưới 25% ghi "all" |
| Dots: Strength | không có ở mẫu | đạt 26/12 | đạt 26/12 | 10% đến 100% |

## Hộp Exposure

| Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| Metric: Gamma, Delta, Charm, Vanna | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | chỉ đổi sau Ok, như mẫu; về Gamma đúng hình cũ. Số của mẫu lúc thử: DEX peak 650, CHEX peak 715 flip 679.02, VEX peak 650 CR 700 flip 680.92; tool ngày 24/12: 670; 670 và 680.97; 700, CR 700 và 680.98. Không rõ mẫu đang ở phiên nào nên chưa chấm |
| Session | đã đọc mục | đạt 26/12 | đạt 26/12 | 23/12: chú giải ghi "session 2026-12-23 peak 680.00"; để trống thì về phiên mới nhất; ngày nguồn không có số thì báo lỗi và nói đang hiện phiên nào |
| Expiry | đã đọc mục | đạt 26/12 | đạt 26/12 | "expiry 2026-12-29 · 5DTE peak 670.00" |
| Width (px) | đã đọc mục | đạt 26/12 | đạt 26/12 | đổi ngay khi gõ, ↑ thêm 10, quá 320 thì kẹp về 320 |
| Levels: CR, PS, flip, wall | không có ở mẫu | đạt 26/12 | đạt 26/12 | |
| Ước lượng khối lượng (chỉ QQQ) | không có ở mẫu | đạt 26/12 | đạt 26/12 | thị trường đóng cửa nên chỉ thấy câu "est. volume: market hours only"; **số lúc phiên mở chưa thử lần này** |
| Màu Positive, Negative, Wall và hoàn tác | đã đọc mục | đạt 26/12 (*) | đạt 26/12 (*) | |
| Màu Flip và hoàn tác | đã đọc mục | đạt 26/12 (*) | đạt 26/12 (*) | ô màu và hoàn tác chạy đúng; phiên 24/12 không có flip nên chưa thấy màu trên hình |
| Labels on price scale, Values in status line | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| Visibility: From, To, bốn nút nhanh | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| Ok, Cancel, Esc, ×, Templates | đã thấy Ok | đạt 26/12 | đạt 26/12 | Ok còn sau khi tải lại trang; × giữ như Ok, theo hộp Heat Tracker và EOD levels |

## Hộp EOD levels

| Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| Metric: Gamma, Delta, Charm, Vanna | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| Most lines | đã đọc mục | đạt 26/12 | đạt 26/12 | 4 và 24 ra hai hình, 99 kẹp về 24 |
| Box height | đã đọc mục | đạt 26/12 | đạt 26/12 | thử khi Boxes bật: 0,3 đổi ngay, 3 kẹp về 0,5 |
| 0DTE levels, Ranked strikes, Lines, Boxes | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| All, None | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | None thì mất hết đường, hộp, nhãn và ô giá ngay khi hộp còn mở, như mẫu (sửa 26/12) |
| Năm màu và hoàn tác | đã đọc mục | đạt 26/12 (*) | đạt 26/12 (*) | |
| Labels on price scale, Values in status line | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| Visibility | đã đọc mục | đạt 26/12 | đạt 26/12 | |
| Ok, Cancel, Esc, ×, Templates | đã thấy 26/12 | đạt 26/12 | đạt 26/12 | × giữ như Ok, Cancel và Esc trả về cũ, như mẫu |

## Nút trong thẻ, trang Exposure, Volatility, Triggers

| Thẻ | Nút | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| Exposure by strike | GEX, DEX, VEX, CHEX; Expiry; ô mã; Refresh; đọc từng strike | đạt 26/12 | đạt 26/12 | Key Levels đổi theo greek. Phím: ↑ ↓ đọc từng strike, số mới về thì tiêu điểm vẫn ở hình (đã sửa) |
| Exposure by strike | Ước lượng khối lượng (chỉ QQQ) | đạt 26/12 | đạt 26/12 | cạnh nút ghi "est. volume: market hours only"; số lúc phiên mở chưa thử lần này |
| Exposure Surface | GEX, DEX, VEX, CHEX; xoay, phóng | đạt 26/12 | đạt 26/12 | chuột: kéo, lăn, bấm đúp về cũ. Phím: mũi tên, + −, Home |
| Greek Surface | Gamma, Delta, Vega, Vanna, Charm, IV; xoay, phóng | đạt 26/12 | đạt 26/12 | |
| Volatility Flow | Interval, Time range, Expiry | đạt 26/12 | đạt 26/12 | |
| Flow Tracker | Side, Interval, Time range, Expiry | đạt 26/12 | đạt 26/12 | nút nhận lựa chọn và hỏi lại server, nhưng thẻ trống vì trtrade1 không có khối lượng từng hợp đồng, nên **chưa thấy tác động lên hình** |
| IV Rank | Lookback | đạt 26/12 | đạt 26/12 | |
| Volatility Skew | Expiry, Side | đạt 26/12 | đạt 26/12 | "Nearest" và 0DTE là cùng một kỳ nên cùng hình |
| Volatility Smile, Risk Reversal / Butterfly | Expiry | đạt 26/12 | đạt 26/12 | |
| Volatility Risk Premium | Realised window | đạt 26/12 | đạt 26/12 | |
| Volatility Surface | xoay, phóng, reset view | đạt 26/12 | đạt 26/12 | |
| Date (mọi thẻ), Compare (Term Structure) | một mục | đạt 26/12 | đạt 26/12 | chỉ có phiên mới nhất, nên mở ra xem được mà không đổi gì |
| Triggers: Fired | ô mã | đạt 26/12 | đạt 26/12 | |

## Ba indicator: chỗ còn khác mẫu (26/12/2026)

- **GWAP:** mẫu có đường thật và đổi theo greek. Tool chỉ có "GWAP est." cho GEX; trtrade1 không có khối lượng từng hợp đồng.
- **Mức của DEX, VEX, CHEX trên Heat Tracker:** cùng quy tắc với GEX. Mới so được CR, PS của CHEX ở một thời điểm, trùng cả hai. Chưa đủ để gọi là khớp.
- **Menu More:** New pane above, New pane below và No scale (fullscreen) để mờ, chờ ghi được hình trên mẫu.
- **Bảng chọn màu:** mẫu có bảng riêng 152 ô kèm ô nhập mã hex; tool dùng bảng của hệ điều hành.
- **Exposure trong Replay:** mẫu vẽ cùng một bộ thanh ở mọi giờ, tool chỉ vẽ từ phút có ảnh để không lộ số của tương lai.
- **Trang Exposure:** trục của mẫu lăn để thu phóng, kéo để dời, có `reset zoom` và nút xoay hai chiều. Tool đứng yên ở 51 strike.
- **Ô giá trùng nhau giữa ba indicator** (Heat Tracker trước, rồi Exposure, rồi EOD levels) và **tooltip khi cả Heat Tracker lẫn Exposure cùng bật**: tự chọn, mẫu chưa cho thấy.
- **EOD levels, đổi Metric:** tool đổi hình ngay; mẫu chưa đọc.
- Phần thêm của tool, giữ theo yêu cầu người dùng: Intensity và Strength của Dots, nút ước lượng khối lượng (Heat Tracker bật sẵn từ 26/12, Exposure mặc định tắt), Levels của Exposure (mặc định tắt).

## Chart ngoài ba indicator: khác biệt mới ghi, chưa làm (26/12/2026)

- **Kiểu nến:** thiếu Area; Line của mẫu `#2f7bff` 1,6 px.
- **Khung thời gian:** thiếu 2m, 10m, 45m, 2h, 3h, M và nút Add, Unpin.
- **Trục:** thiếu nút A (tự co theo dữ liệu); kéo thân chart của mẫu dời cả hai trục ngay.
- **Công cụ vẽ:** thiếu Extended line, Horizontal ray, Price range, Date range; thiếu thanh nổi khi chọn hình, ô tô trên hai trục, hỏi lại trước khi xoá hết, Magnet mạnh và yếu, dòng Vol của Measure.
- **Replay:** thiếu đổi ngày (server chỉ giữ lưới phiên mới nhất), tốc độ 30× và 60×; đổi mã thì tool thoát Replay, mẫu giữ giờ.
- **Bố cục:** thiếu 1 tới 6 khung (28 kiểu), 4 chỗ lưu, Sync crosshair, mã riêng cho từng khung.
- **Khung bên:** thiếu Open interest by strike, OI × IV by strike, Heat Ladder, Volatility skew, Trade plan. Market Data của mẫu có 7 mục.
- **Đổi mã:** mẫu giữ lưới của mã cũ tới khi tải xong; tool xoá ngay để không để số mã cũ dưới tên mã mới.
- **Chỉ báo chưa dựng:** Heat ladder, Flow Tracker, Volatility Flow, Big Option Trades. Ba cái đầu nay đã có mô tả hình trong quan-sat-mau.md.

## Phím trên chart

| Phím | Việc |
|---|---|
| ← → | cuộn 5 nến |
| ↑ ↓ | dời khung giá 5% |
| Ctrl + ↑ ↓ | co giãn trục giá 10% |
| Shift + mũi tên | dời con trỏ: 1 nến, hoặc một phần mười khoảng cách hai vạch giá |
| + − , Home | phóng, thu, về như lúc mở |
| Khi đang cầm công cụ vẽ: mũi tên, Enter, Esc | dời con trỏ, đặt điểm, bỏ |
| Delete | xoá hình đang chọn, không chọn thì xoá hình cuối |

Thử hộp cài đặt: 22/12/2026, sau giờ đóng cửa (số đứng ở phiên 21/12), QQQ, trang http://127.0.0.1:8765.
Thử lại 12 điểm phiên giao diện sửa: 22/12/2026, cùng trang. Cột Mẫu lấy từ specs/002-heat-tracker-exposure/quan-sat-mau.md.

22/12/2026, phiên "Clone option": các mục 2, 12 đến 17 và nhãn gần nhau chấm bằng ảnh và ô số của mẫu; cách tính ở docs/heat-tracker-cai-dat.md.
