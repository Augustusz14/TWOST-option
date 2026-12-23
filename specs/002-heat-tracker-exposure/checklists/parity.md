# Bảng kiểm từng nút, từng chức năng

Cột Mẫu: đã thấy tác động trên mẫu hay chưa. Cột Chuột, Phím: kết quả thử trên bản của mình. "đạt" nghĩa là nút chạy đúng việc của nó trên bản của mình. Chỉ coi là **giống mẫu** khi cột Mẫu cũng ghi đã thấy.

## Inputs

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 1 | Greek → DEX, VEX, CHEX | đã thấy | đạt | đạt | mẫu: dải và nhãn đổi hẳn theo greek. Mình: DEX gọi greek=dex; VEX, CHEX chưa bấm |
| 2 | Wall 1 tắt / bật | chưa quan sát | đạt | chưa thử | CR, PS biến khỏi dòng chú giải và hình. Quy tắc tính khớp 234/234 cột 5m |
| 3 | Wall 2 tắt / bật | chưa quan sát | đạt | chưa thử | hình đổi |
| 4 | Wall 3 tắt / bật | chưa quan sát | đạt | chưa thử | hình đổi |
| 5 | Flip tắt / bật | đã thấy | đạt | chưa thử | thử lại 22/12: nhãn GAMMA FLIP trên trục mất ngay, chú giải giữ số tới khi Ok, như mẫu |
| 6 | GWAP tắt / bật | đã thấy | đạt | chưa thử | mới thêm hoặc Reset settings thì GWAP tắt, như mẫu |
| 7 | All | đã thấy | đạt | chưa thử | All bật cả GWAP, như mẫu |
| 8 | None | đã thấy | đạt | chưa thử | mẫu: mọi nhãn mức trên trục mất, dải nhiệt còn |

## Style, Type

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 9 | Line | đã thấy | đạt | đạt | mặc định; Cancel trả về Line |
| 10 | Dots | đã thấy | đạt | đạt | cùng bộ mục với mẫu: Number of strikes, Labels show, Labels at, Hold, Labels; Intensity và Strength ẩn |
| 11 | Surface (Universal) | đã thấy | đạt | đạt | Opacity 0–0,94, bước 0,02, ở 0 ghi 100%, như mẫu |

## Style, Line

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 12 | Intensity kéo thấp, cao | đã thấy | đạt | đạt | thang 0–0,97, bước 0,002, Home về 0 ghi "all", như mẫu. Mức lọc nay là số đo, không còn ước lượng: 7 mức ở 16/12 khớp 99,0–100% ô, 18/12 98,0–99,4% (5m). M1 ngày 22/12, ô sáng lệch màu ≤ 15%: Intensity 0 là 95,1%, 0,684 là 94,9%, 0,90 là 97,5% |
| 13 | Strength kéo thấp, cao | đã thấy | đạt | đạt | thang 0,1–1, bước 0,05; ← từ 100% xuống 95%, Home ghi 10%, như mẫu. Ở 50%, 16/12 khớp 99,8% ô (5m) |

## Style, Dots

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 14 | Number of strikes 5 / 10 / All | đã thấy | đạt | đạt | khớp mẫu 5m, 16/12: 905/905, 907/909, 911/912; 18/12: 5 là 1015/1019, All là 1015/1020. M1 ngày 22/12, ô có chấm đúng có/không: 5 là 92,9% (chưa đạt), 10 là 99,0%, All là 99,6% |
| 15 | Labels show Value / % of peak | đã thấy | chưa thử | đạt | nội dung nhãn như mẫu: "677 +$1.07B", "677 55%" |
| 16 | Labels at Right edge / Last candle / Left edge | đã thấy | chưa thử | đạt | ba vị trí như mẫu |
| 17 | Hold a row against a near-equal strike | đã thấy | đạt | chưa thử | tắt Hold khớp mẫu 5m, 16/12: 904/904 (5 strike), 908/909 (10 strike) |
| 18 | Labels tắt / bật | đã đọc mục | đạt | chưa thử |  |

## Style, Surface

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 19 | Opacity kéo thấp, cao | đã thấy | đạt | chưa thử | 0 hiện 100%, kéo tới 0,66 hiện 34%: đúng như mẫu ghi |

## Style, màu

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 20 | Colours: 5 bộ có sẵn | đã thấy | chưa thử | đạt | mẫu: Green / red đổi Positive, Negative và màu wall, nhãn trục. 4 bộ ngoài Dashboard theme là tự chọn |
| 21 | Colours: Custom colour | chưa quan sát | chưa thử | chưa thử | ô màu mở bảng màu của hệ điều hành, công cụ không bấm được |
| 22 | Positive, Negative đổi màu | chưa quan sát | chưa thử | chưa thử | như trên |
| 23 | Hoàn tác từng màu | chưa quan sát | đạt | chưa thử | trả về màu của bộ đang chọn |
| 24 | Call walls, Put walls | chưa quan sát | chưa thử | chưa thử | bảng màu hệ điều hành |
| 25 | Flip path, GWAP path | chưa quan sát | chưa thử | chưa thử | bảng màu hệ điều hành |

## Style, số

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 26 | Labels on price scale | đã thấy | đạt | chưa thử | tắt thì nhãn mức trên trục mất ngay, Cancel hiện lại, như mẫu |
| 27 | Values in status line | đã thấy | đạt | chưa thử | tắt thì chú giải chỉ còn "Heat Tracker" ngay lập tức, như mẫu |

## Visibility

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 28 | From / To | đã đọc mục | đạt | đạt | From = M thì dòng chú giải ghi "not drawn on 5m" |
| 29 | Current interval and above | đã thấy | đạt | chưa thử | "Currently drawn on 5 to M.", như mẫu |
| 30 | Current interval and below | đã thấy | đạt | chưa thử | "Currently drawn on 1 to 5.", như mẫu |
| 31 | Current interval only | đã thấy | đạt | chưa thử | "Currently drawn on 5 to 5.", như mẫu |
| 32 | All intervals | đã thấy | đạt | chưa thử | "Currently drawn on every interval.", như mẫu |
| 33 | Dòng trạng thái | đã thấy | đạt | không áp dụng | khớp mẫu ở 5m, 1h ("60 to 60."), 4h ("240 to 240."), D ("D to D."); From/To ghi 1h, 4h, D |

## Chân hộp

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 34 | Ok lưu | chưa quan sát | đạt | chưa thử | còn sau khi tải lại trang |
| 35 | Cancel trả về cũ | đã thấy | đạt | đạt | Greek, Type, bộ màu, Intensity, Strength, Visibility đều về cũ |
| 36 | Esc trả về cũ | chưa quan sát | không áp dụng | đạt | Esc trong danh sách chỉ đóng danh sách; Esc lần nữa đóng hộp |
| 37 | Nút đóng | chưa quan sát | đạt | chưa thử | focus về bánh răng |
| 38 | Templates: lưu, áp dụng, xoá | chưa quan sát | đạt | đạt | lưu bằng Enter, xoá bằng chuột; Esc chỉ đóng Templates; áp dụng chưa thử |

## Dòng chú giải

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 39 | Ẩn / hiện | chưa quan sát | đạt | chưa thử | bấm tên hoặc Hide/Show; chart vẽ lại ngay |
| 40 | Bánh răng | chưa quan sát | đạt | đạt | Enter trên bánh răng mở hộp; ←/→ đổi tab |
| 41 | Xoá, thêm lại | chưa quan sát | đạt | đạt | gỡ thì cài đặt đã lưu về mặc định (tự chọn, chưa biết mẫu làm gì) |
| 42 | More | chưa quan sát | đạt | đạt | Settings…, Visibility…, Hide, Reset settings, Remove; ↓ Enter mở tab Visibility |
| 43 | Số đổi theo con trỏ | đã thấy | đạt | chưa thử | CR/PS/flip không đổi theo con trỏ, như mẫu. Rê lên ô có tooltip "$677 | GEX $56.2M | 15:10 EST · O 676.74 C 677.11", cùng dạng mẫu; đơn vị DEX/VEX/CHEX chưa thấy trên mẫu |

## Exposure

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 44 | Thanh đúng strike khi kéo, zoom | chưa quan sát | đạt | đạt | QQQ, SPY |
| 45 | Greek | chưa quan sát | đạt | đạt | Exposure |
| 46 | Kỳ hạn | chưa quan sát | chưa thử | đạt | gọi exp=2026-12-23; Esc trả về All expiries |
| 47 | Hộp cài đặt | đã đọc mục | đạt | đạt | Metric Gamma/Delta/Charm/Vanna; Session gõ sai thì viền đỏ; Expiry "2026-12-22 · 1DTE"; Width 300 đổi ngay, 9000 kẹp về 600; Esc trả về cũ. Session 2026-12-17 + Enter: chú giải ghi "session 2026-12-17 … peak 670 flip –", rê lên "–" hiện lý do (flip_note); Esc về phiên mới nhất. Mẫu làm gì với flip ngoài ±1,5% thì chưa quan sát |

## Chart

| # | Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|---|
| 48 | Đổi mã | chưa quan sát | đạt | đạt | gõ SPY rồi Enter; GLD chưa thử |
| 49 | Đổi khung thời gian | chưa quan sát | đạt | đạt | đã thử lại: Week rồi 5m, thanh công cụ về đúng, dòng dưới ghi "QQQ · 5m ACTIVE" |
| 50 | Kéo ngang, kéo dọc | chưa quan sát | đạt | đạt | dọc: sau khi kéo trục giá; phím chỉ cuộn ngang |
| 51 | Zoom | chưa quan sát | đạt | đạt | lăn chuột, kéo trục giá; phím = và Home |
| 52 | Con trỏ và nhãn trục | chưa quan sát | đạt | không áp dụng |  |

## Thêm: nút không có trong hộp cài đặt

Thử 22/12/2026, trang http://127.0.0.1:8765, QQQ và SPY.

| Mục | Mẫu | Chuột | Phím | Ghi chú |
|---|---|---|---|---|
| ETH | chưa quan sát | đạt | chưa thử | |
| Kiểu nến: Candles, Bars, Line | chưa quan sát | chưa thử | đạt | Line chưa thử |
| Trend line, Horizontal line, Rectangle, Measure | chưa quan sát | đạt | chưa thử | |
| Undo, Redo, Hide drawings, Delete all | chưa quan sát | đạt | chưa thử | |
| Snap to OHLC | chưa quan sát | chưa thử | chưa thử | |
| Replay: +1, −1, Play, Pause, thoát | chưa quan sát | đạt | đạt | đã thử lại: QQQ 09:35 ghi CR 680, PS 640, flip 674.22, GWAP 677.02, khác số hiện tại (PS 600) |
| Single, Side panel, Layouts 3 khung | chưa quan sát | đạt | đạt | |
| Chú giải Heat Tracker | đã thấy | đạt | không áp dụng | không có "\|"; nhãn nghiêng nhạt, số đậm; ô số tối đa 207px nên ở 1m cắt thành "… C…" như mẫu. Replay 09:01–09:30 ghi 120×1…120×30 live 0 (phiên giao diện thử). Còn khác: tỉ lệ live (mình 90%, mẫu 53–87%); 09:31 ngày 21/12 mẫu không có flip, mình 674.18 (do số liệu) |
| Cột lưới theo khung biểu đồ | đã thấy | đạt | không áp dụng | bấm 1m, 3m, 15m, 1h: 120×390, 120×130, 120×26, 120×7, như mẫu; mỗi lần gọi đúng minutes |
| Tắt ở 4h, D | đã thấy | đạt | không áp dụng | "Heat Tracker · off on this interval", không gọi lưới, như mẫu |
| Tooltip Exposure DEX, VEX, CHEX | đã thấy | đạt | không áp dụng | như mẫu; CHEX nay có $: "$670 net +$174K \| Net Call +$107K \| Net Put +$67K" |
| Nhãn trục Exposure theo greek | đã thấy | đạt | không áp dụng | trang Exposure: VANNA FLIP, CHARM FLIP, CALL RESISTANCE, CHARM WALL; nhãn sát nhau được đẩy xuống, có nền lót, đọc rõ (thử lại 22/12). Mức kỳ 23/12 khớp mẫu 14/16 số |
| Exposure phiên 17/12 | đã thấy | đạt | đạt | flip "—" và không có nhãn flip trên trục, như mẫu; CR 670 và GW 670 khớp; PS mình 640, mẫu 650 |
| Key Levels theo greek | đã thấy | đạt | không áp dụng | thử 22/12: CHEX "CALL RESISTANCE $700 · PUT SUPPORT $670 · CHARM FLIP $678.55 · CHARM WALL $670 · CALL RES 0DTE $685 … · DEALER BALANCE +$500K / −$64K"; DEX ghi DELTA FLIP/WALL. Kỳ 23/12 khớp mẫu 14/16 số; balance khớp mẫu khi cộng trên cùng dải trục |
| Chỉ báo Exposure trên chart | không có ở mẫu | đạt | không áp dụng | tự chọn: đường nét đứt + ô giá, không chữ |
| Nhãn mức Heat Tracker gần nhau | đã thấy | đạt | không áp dụng | sửa 22/12: mẫu đẩy nhãn dưới xuống cho cách 11 px (đo ở ảnh 18 và 21/12), không để chữ đè như ghi trước đây |
| Ô giá PS trên trục | chưa quan sát | đạt | không áp dụng | giữ ô PS; chờ quan sát lúc PS nằm trong khung |
| Nhãn wall trùng PS trên trục Exposure | đã thấy 2 mẫu | đạt | không áp dụng | wall trùng PS thì không vẽ nhãn wall, trùng CR thì vẫn vẽ; giả thuyết từ VEX, CHEX, chờ thêm mẫu GEX ngày 10/12 |
| Surface CHEX có $ | chưa quan sát | đạt | không áp dụng | thử 22/12: thang màu ghi "$51.3K / −$51.3K"; greek một hợp đồng vẫn ghi số thường |
| Menu Indicators 11 mục | đã đọc danh sách | đạt | đạt | thứ tự như mẫu, mục đang có có dấu ✓, con trỏ ở lại nút Indicators. 4 mục chưa dựng (Heat ladder, Flow Tracker, Volatility Flow, Big Option Trades) bị làm mờ |
| Trang Exposure, Volatility, Triggers | đã thấy | đạt | chưa thử | mọi thẻ có hình; chưa thử nút trong từng thẻ |


Thử hộp cài đặt: 22/12/2026, sau giờ đóng cửa (số đứng ở phiên 21/12), QQQ, trang http://127.0.0.1:8765.
Thử lại 12 điểm phiên giao diện sửa: 22/12/2026, cùng trang. Cột Mẫu lấy từ specs/002-heat-tracker-exposure/quan-sat-mau.md.

22/12/2026, phiên "Clone option": các mục 2, 12 đến 17 và nhãn gần nhau chấm bằng ảnh và ô số của mẫu; cách tính ở docs/heat-tracker-cai-dat.md.
