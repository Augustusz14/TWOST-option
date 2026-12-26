# Hướng dẫn dùng trang Charts của Quantdecay

Trang: `https://quantdecay.com/dashboard/charts`

Bản này viết sau khi bấm thử các nút trên trang thật ngày 26/12/2026 (thứ Bảy, thị trường đóng), gói **Premium**, trình duyệt trên Windows. Số trong ví dụ là số thật của QQQ, phần lớn đọc bằng Replay ở phiên 23 và 24/12/2026. Chỗ nào chưa thử được ghi ở [mục 14](#14-chỗ-chưa-thử-được).

Đây là hướng dẫn dùng công cụ, không phải lời khuyên mua bán.

## Mục lục

1. [Bắt đầu trong 5 phút](#1-bắt-đầu-trong-5-phút)
2. [Bản đồ màn hình](#2-bản-đồ-màn-hình)
3. [Thanh trên cùng: bố cục, lưu, nền sáng](#3-thanh-trên-cùng-bố-cục-lưu-nền-sáng)
4. [Thanh của chart: mã, khung giờ, kiểu nến, ETH](#4-thanh-của-chart-mã-khung-giờ-kiểu-nến-eth)
5. [Di chuyển và phóng to](#5-di-chuyển-và-phóng-to)
6. [Menu chuột phải](#6-menu-chuột-phải)
7. [Chart settings](#7-chart-settings)
8. [Indicators](#8-indicators)
9. [Khung bên (Side panel)](#9-khung-bên-side-panel)
10. [Replay: xem lại phiên cũ](#10-replay-xem-lại-phiên-cũ)
11. [Công cụ vẽ](#11-công-cụ-vẽ)
12. [Phím tắt trên Windows](#12-phím-tắt-trên-windows)
13. [Bẫy hay gặp](#13-bẫy-hay-gặp)
14. [Chỗ chưa thử được](#14-chỗ-chưa-thử-được)

---

## 1. Bắt đầu trong 5 phút

1. **Chọn mã:** bấm ô mã ở góc trên trái chart, gõ `QQQ`, nhấn Enter.
2. **Chọn khung giờ:** bấm `5m`.
3. **Thêm chỉ báo:** bấm **Indicators**, bấm dòng **Heat Tracker**, rồi **EOD levels**. Dấu + đổi thành ✓ là đã thêm. Nhấn Esc để đóng hộp.
4. **Mở khung bên:** bấm **Side panel** để có bảng Exposure nằm cùng thang giá với chart.
5. **Lưu lại:** bấm **Layouts** → **Save…** ở dòng 1 → gõ tên → Enter. Lần sau bấm tên đó là về đúng màn hình này.

> **Mở vào cuối tuần hoặc ngày lễ thì Heat Tracker trống trơn và không báo lý do.** Trang đang hỏi số của ngày nghỉ. Bấm **Replay** rồi chọn phiên trước là có số ([mục 10](#10-replay-xem-lại-phiên-cũ)).

Đọc nhanh các mức hay gặp:

| Chữ trên chart | Nghĩa |
|---|---|
| **CR** (Call Resistance) | Giá thực hiện có gamma dương lớn nhất. Hay được xem như vùng cản |
| **PS** (Put Support) | Giá thực hiện có gamma âm lớn nhất. Hay được xem như vùng đỡ |
| **Flip** | Chỗ gamma đổi từ dương sang âm |
| **GW** (Gamma Wall) | Giá thực hiện có gamma lớn nhất, bất kể dấu |
| **0DTE** | Chỉ tính hợp đồng hết hạn trong ngày |
| **peak** | Giá thực hiện có thanh dài nhất trong bảng |

CR không nhất thiết nằm trên giá và PS không nhất thiết nằm dưới giá: trang chỉ chọn theo độ lớn.

Màu mặc định của Heat Tracker và Exposure: xanh lơ là dương, cam là âm, tím là Flip.

---

## 2. Bản đồ màn hình

```
┌──────────────────────────────────────────────────────────────┬──────────────────┐
│ Single  Layouts▾  Side panel  Replay  ↶ ↷     N drawings  ☀  │ ACTIVE▾ + ▢ ▥ ▦ ⚙│  ← thanh trên cùng
├──────────────────────────────────────────────────────────────┤                  │
│ [QQQ]  1m 3m 5m … W ▾   nến▾  ETH   Indicators               │  Exposure▾ QQQ ⚙ │  ← thanh của chart
├──┬───────────────────────────────────────────────────┬───────┤                  │
│ v│ QQQ · 5m  O H L C          (chú giải indicator)   │ trục  │   khung bên      │
│ ẽ│                                                   │ giá   │                  │
│  │                 vùng nến                          │       │                  │
│  │                                                   │ A  L  │                  │
├──┴───────────────────────────────────────────────────┴───────┤                  │
│                      trục giờ (New York)                     │                  │
└──────────────────────────────────────────────────────────────┴──────────────────┘
              ▣  Terminal  Market Data  Calendar  …               ← menu dưới
```

Nút ▣ ngoài cùng bên trái của menu dưới (**Fold the menu into a bubble**) thu menu thành một nút tròn. Chart cao thêm rõ rệt. Bấm nút tròn để mở lại.

---

## 3. Thanh trên cùng: bố cục, lưu, nền sáng

| Nút | Làm gì |
|---|---|
| **Single** (tên bố cục) | Chọn 1 trong 28 cách chia màn hình, từ 1 tới 6 chart |
| **Layouts** | 4 chỗ lưu cả màn hình |
| **Side panel** | Bật, tắt khung bên |
| **Replay** | Xem lại phiên cũ, [mục 10](#10-replay-xem-lại-phiên-cũ) |
| **↶ ↷** | Hoàn tác và làm lại hình vẽ |
| **QQQ · 2 drawings** | Số hình đang có trên mã này |
| **☀ / ☾** | Đổi nền sáng, nền tối. Ở nền sáng ô nhập mã vẫn màu đen, đó là lỗi hiển thị của trang |

### Nhiều chart cùng lúc

- Mỗi chart có ô mã, khung giờ, kiểu nến, ETH, Indicators và nút **Maximize** riêng.
- Chart đang chọn có viền sáng. Bấm vào chart nào thì chart đó thành chart đang chọn.
- Con trỏ **không** chạy theo nhau giữa các chart.
- Về lại **Single** rồi mở lại bố cục nhiều chart thì các chart cũ vẫn còn.

### Lưu màn hình (Layouts)

| Muốn | Bấm |
|---|---|
| Lưu mới | **Save…** ở dòng trống → gõ tên → Enter |
| Mở lại | Bấm vào tên |
| Lưu đè | **Save** trên dòng đã có tên. Ghi đè ngay, không hỏi lại |
| Đổi tên | **Rename** → gõ → Enter |
| Xoá | Thùng rác. **Xoá ngay, không hỏi lại** |

Một chỗ lưu giữ: cách chia, mã, khung giờ, indicator, khung bên, nền sáng hay tối. Nó **không** giữ hình vẽ và không giữ phần Chart settings.

Đổi gì sau khi mở bố cục cũng không tự lưu vào chỗ đã lưu. Muốn giữ thì bấm **Save** lại.

---

## 4. Thanh của chart: mã, khung giờ, kiểu nến, ETH

**Ô mã.** Gõ rồi Enter, trang không gợi ý. QQQ, SPY, NVDA, SPX, VIX, GLD đều có nến. Gõ sai mã thì chart trống trơn, không có thông báo lỗi.

**Khung giờ.** Ghim sẵn 1m, 3m, 5m, 15m, 30m, 1h, 4h, D, W. Mũi tên bên cạnh mở danh sách đủ:

- Có thêm 2m, 10m, 45m, 2h, 3h, M.
- Bấm ngôi sao để ghim hoặc bỏ ghim.
- Ô **Add minutes…** nhận số phút tuỳ ý. Gõ `7` thì chart chuyển ngay sang 7m và tự ghim. Khung tự thêm có nút **Delete**.
- Đổi sang khung lớn như 1h có khi trống vài giây rồi mới hiện nến.

**Kiểu nến.** Candles, Bars, Line, Area.

**ETH.** Bật thì có cả nến trước giờ, sau giờ và ban đêm, nền phần ngoài giờ sáng hơn. Tắt thì chỉ còn 09:30–16:00, các phiên nối liền nhau. Ngày đóng sớm như 24/12 (13:00) vẫn hiện nến tới 16:00.

**Indicators.** Xem [mục 8](#8-indicators).

---

## 5. Di chuyển và phóng to

| Thao tác | Kết quả |
|---|---|
| Kéo vùng nến sang ngang | Dời chart theo thời gian |
| Kéo vùng nến lên, xuống | Dời theo chiều giá. Chỉ có tác dụng **sau khi** đã tự kéo trục giá |
| Lăn chuột lên, xuống | Phóng to, thu nhỏ trục giờ |
| Kéo trục giờ sang phải, sang trái | Phóng to, thu nhỏ trục giờ |
| Kéo trục giá xuống, lên | Ép nhỏ, kéo giãn theo chiều giá |
| Nhấp đúp trục giá | Giá tự vừa khung trở lại |
| Nhấp đúp trục giờ | Trục giờ về mặc định |
| Nút tròn **→** ở góc dưới phải | Nhảy về nến mới nhất. Chỉ hiện khi đã cuộn về quá khứ |
| Shift + kéo | Đo nhanh khoảng giá, số nến, khối lượng |

Rê chuột vào góc dưới trục giá thì hiện nút **L** (thang log). Nút **A** (tự vừa khung) chỉ hiện sau khi đã tự kéo trục giá.

---

## 6. Menu chuột phải

**Trên vùng nến:** Reset chart view, Copy price, Paste, Undo, Redo, Object tree, Data window, Remove N drawings, Remove N indicators, Settings….

**Trên trục giá:** Reset price scale, Auto, Invert scale, Regular, Percent, Indexed to 100, Logarithmic, Labels, Object tree, Data window, Settings….

**Trên trục giờ:** Reset time scale, Scroll to the newest bar, Object tree, Settings….

**Trên một hình vẽ:** Clone, Copy, Object tree, Template, Visibility on intervals, Visual order, Lock, Hide, Remove, Settings….

Hai cửa sổ nhỏ mở từ đây:

- **Data window:** ngày, giá mở, cao, thấp, đóng, thay đổi, khối lượng của nến dưới con trỏ.
- **Object tree:** danh sách hình vẽ của mã đang xem, mỗi dòng có khoá, ẩn, xoá. Không liệt kê indicator.

Thang **Percent** lấy nến đầu tiên bên trái màn hình làm 0%. Kéo chart là số phần trăm đổi theo.

---

## 7. Chart settings

Mở bằng chuột phải → **Settings…**. Đổi xong phải bấm **Ok**. **Reset to defaults** trả hết về gốc nhưng cũng phải bấm Ok mới ăn.

| Tab | Chỉnh được |
|---|---|
| **Symbol** | Màu thân, viền, bấc nến; số chữ số thập phân |
| **Status line** | Dòng chữ góc trên trái: mã, khung, giá, phần trăm đổi, tên indicator, thông số indicator (mặc định tắt), số của indicator |
| **Scales and lines** | Kiểu thang giá, lật thang, nút A và L (rê mới hiện, luôn hiện, ẩn), đường giá cuối, đếm ngược tới lúc đóng nến, không cho nhãn đè nhau |
| **Canvas** | Nền, lưới, con trỏ, chữ chìm (watermark), cỡ chữ 10–16, lề trên, dưới, phải |
| **Interface** | Màu nhấn, màu bảng, màu chữ của giao diện |

---

## 8. Indicators

### 8.1. Thao tác chung

**Thêm:** bấm **Indicators**, gõ vào ô Search hoặc chọn nhóm (All, Exposure, Levels, Flow, Volatility), bấm vào dòng. Hộp vẫn mở để thêm tiếp. Search tìm cả trong phần mô tả, ví dụ gõ `gamma` ra EOD levels, Exposure và Heat ladder.

**Dòng chú giải** ở góc trên trái chart. Rê chuột lên sẽ có:

| Nút | Làm gì |
|---|---|
| Tên indicator | Bấm để ẩn, hiện nhanh |
| Hide | Ẩn |
| Settings | Mở hộp cài đặt |
| Remove | Gỡ khỏi chart |
| More → Visual order | Đưa lên trước hoặc ra sau |
| More → Visibility on intervals | Chỉ hiện ở vài khung giờ |
| More → Move to | Chuyển sang khung riêng phía trên hoặc dưới (New pane above, New pane below) |
| More → Pin to scale | Gắn vào trục giá, hoặc không gắn thang |
| Mũi tên ở dưới cùng | Gập hết các dòng chú giải |

**Hộp Settings** có ba tab: **Inputs** (tính gì), **Style** (vẽ thế nào), **Visibility** (hiện ở khung nào).

**Templates** ở góc dưới trái hộp Settings:

| Mục | Làm gì |
|---|---|
| Save as | Lưu bộ cài đặt đang có thành mẫu |
| Bấm tên mẫu | Áp cho indicator này |
| All charts | Áp cho mọi chart và khung đang có indicator này |
| Thùng rác | Xoá mẫu |
| Save as default | Lần sau thêm indicator này sẽ dùng luôn bộ này |
| Reset settings | Về mặc định của trang |

### 8.2. Bảng tóm tắt 11 indicator

| Tên | Trả lời câu hỏi | Vẽ ở đâu |
|---|---|---|
| **Heat Tracker** | Gamma mạnh nằm ở giá nào và đổi ra sao trong ngày | Trên nến |
| **EOD levels** | Các mức chốt từ lần đóng cửa gần nhất | Trên nến |
| **Expected range** | Thị trường option đang định giá biên độ bao nhiêu | Trên nến |
| **Exposure** | Gamma theo từng giá thực hiện, dạng thanh ngang | Sát trục giá |
| **Open interest** | Số hợp đồng đang mở theo từng giá thực hiện | Sát trục giá |
| **OI × IV** | Như trên, thêm đường biến động ngầm định | Sát trục giá |
| **Heat ladder** | Bảng giá thực hiện × kỳ hạn | Sát trục giá |
| **Volatility skew** | Biến động ngầm định theo giá thực hiện | Sát trục giá |
| **Flow Tracker** | Tiền vào call và put theo thời gian | Khung riêng bên dưới |
| **Volatility Flow** | IV so với biến động thật, call trừ put | Khung riêng bên dưới |
| **Big Option Trades** | Lệnh option lớn | **Khoá, cần gói Universal** |

### 8.3. Heat Tracker

Mỗi giá thực hiện là một dải ngang chạy theo thời gian. Màu là dương hay âm, càng sáng là càng mạnh. Chú giải đọc như sau:

`grid 120×30 live 2.801 (78%) CR 680 PS 660 flip 671.18`

CR 680, PS 660, Flip 671.18 là số tại nến mới nhất, không đổi theo con trỏ. Rê chuột lên một ô để xem số của riêng ô đó.

**Inputs**

| Mục | Tác dụng |
|---|---|
| Greek | GEX (gamma), DEX (delta), VEX (vanna), CHEX (charm). Đổi cả lưới lẫn các mức |
| Wall 1 · CR/PS | Hai mức chính |
| Wall 2, Wall 3 | Mức hạng hai, hạng ba |
| Flip | Đường tím |
| GWAP | Đường trắng nét đứt, mặc định tắt |
| All, None | Bật hoặc tắt cả năm |

**Style** có ba kiểu:

- **Line** (mặc định). **Intensity** quyết định ẩn bao nhiêu dải yếu: 68.4% nghĩa là chỉ khoảng một phần ba số ô mạnh nhất còn hiện. Muốn sạch hơn thì kéo lên khoảng 90%. **Strength** là độ đậm chung.
- **Dots.** Chấm to nhỏ theo độ mạnh. Chọn vẽ 5, 10 hoặc mọi giá thực hiện. Nhãn ghi theo số tiền hoặc theo % của đỉnh.
- **Surface.** Khoá theo gói Universal. Chọn được trong hộp nhưng chart vẫn vẽ kiểu Line và ghi "Surface is Universal".

Đường CR, PS, Flip, GWAP chỉnh được màu, 4 độ dày và nét liền, gạch, chấm.

### 8.4. EOD levels

Các mức của lần đóng cửa gần nhất: CR, PS, Flip, GW, bộ 0DTE riêng, và các giá thực hiện nặng nhất đánh hạng `Γ-1`, `Γ-2`, `Γ-3`…

| Mục | Mặc định | Ghi chú |
|---|---|---|
| Metric | Gamma | Có Delta, Charm, Vanna |
| Most lines | 20 | 4 tới 24. Để 8 là đủ nhìn |
| 0DTE levels | Bật | Tắt nếu nhãn đè nhau |
| Ranked strikes | Bật | Các mức đánh hạng |
| Lines, Boxes | Lines bật, Boxes tắt | Boxes vẽ mỗi mức thành một dải |
| Box height | 0.04% | Chiều cao dải |

### 8.5. Expected range

Vẽ hai đường trên, dưới và đường giữa. Ví dụ `ER ±1.32% hi/lo 676.79 / 659.21`, giữa 668.00.

- **Width σ**: 1 là một độ lệch chuẩn. Chỉnh từ 0.25 tới 3.
- **Middle line**, **Shading**: bật tắt đường giữa và nền màu.

### 8.6. Exposure

Thanh ngang theo giá thực hiện. Rê chuột lên thanh: `$673 net −$2.4M`, Net Call `+$52.0M`, Net Put `−$54.4M`.

- **Metric**: gamma hoặc greek khác.
- **Session**: để trống là phiên mới nhất.
- **Expiry**: All hoặc một kỳ. Đổi xong phải chờ khoảng 5 giây sau khi bấm Ok.
- **Width**: 40 tới 320 điểm ảnh.

Trong Replay, bảng này dùng số của **phiên trước** ngày đang xem.

### 8.7. Open interest và OI × IV

`C 125.1K P 122.0K most at 660.00` nghĩa là 125.1 nghìn call, 122.0 nghìn put, nhiều nhất ở giá 660.

**Expiry** chọn Nearest, Front (0DTE) hoặc Second. OI × IV thêm đường biến động ngầm định và số `IV at money`.

### 8.8. Heat ladder

Bảng có mỗi cột một kỳ hạn, mỗi hàng một giá thực hiện. Ô tím là ô lớn nhất. Rê chuột lên ô: `Dec 23 $670 · net −6.85M (call 53.37M, put −60.23M)`.

- **Measure** có rất nhiều lựa chọn: các greek ròng, Open Interest, Premium, Volume, Trade Count, và từng greek của riêng call hoặc put.
- **Expiries**: từ 0DTE tới 60DTE, mặc định tới 7DTE.
- **Width** lớn thì bảng che nến. Muốn xem rộng thì đặt nó ở khung bên.

### 8.9. Volatility skew

Mặc định chỉ thấy **một** kỳ dù ô "Expiries drawn" ghi 3. Muốn thấy nhiều kỳ phải đổi cả **Expiry cut-off** sang một ngày xa hơn. **Sides** chọn call, put, cả hai hoặc trung bình.

### 8.10. Flow Tracker và Volatility Flow

Hai cái này nằm ở khung riêng bên dưới. Kéo vạch ngăn để đổi chiều cao. Số trên chú giải **chạy theo con trỏ**.

- **Flow Tracker**: `Calls −$1.8M Puts +$2.2M total +$483K`. **Bar style** chọn hai cột call, put hoặc một cột chênh lệch (Flow vector).
- **Volatility Flow**: `IV 15.4% ARV 4.5% Call − Put 181.7K`. IV là biến động thị trường đang định giá, ARV là biến động thật.
- Cả hai có **Moneyness** (All, ITM, ATM, OTM) và **Expiries** (0DTE, All).
- Nhãn giá ở trục bên phải là của chart chính, không phải thang của khung này.

---

## 9. Khung bên (Side panel)

Dùng để xem bảng rộng mà không che nến. Các hàng giá thẳng với chart khi cùng mã.

| Nút | Làm gì |
|---|---|
| **ACTIVE ▾** | Khung bên đọc theo chart nào. "The active chart" là theo chart đang chọn |
| **+** (Sync crosshair) | Rê trên chart thì khung bên hiện vạch cùng mức giá |
| **▢ ▥ ▦** | Một, hai hoặc ba khung cạnh nhau |
| **⚙** trên cùng | Chọn mục nào có mặt trong menu nội dung |
| **Exposure ▾** | Đổi nội dung khung: Exposure, OI, OI×IV, Ladder, Skew, Plan |
| **QQQ** trên khung | Cho khung này đọc mã riêng: mã của chart, QQQ, SPY, SPX, NDX, IWM, DIA hoặc gõ mã khác |
| **⚙** trên khung | Hộp cài đặt, giống indicator cùng tên |

**Mở ba khung thì khung nào cũng rất hẹp.** Kéo vạch dọc giữa chart và khung bên sang trái cho rộng ra. Giữa các khung cũng có vạch kéo riêng.

### Khung Plan (Trade plan)

Tóm tắt phiên gần nhất cho **QQQ** hoặc **SPY**:

| Phần | Nội dung |
|---|---|
| Market regime | Trạng thái chung, kèm độ tin cậy và lý do |
| Spot vs strike, Expected move | Giá so với mốc, biên độ dự kiến |
| Gamma, Vanna | Nhà cái đang nghiêng bên nào |
| Hedge zone Z1, Z2, Z3 | Ba vùng giá, bấm để đổi. Có khoảng giá, độ mạnh, khoảng cách tới giá hiện tại |

Bấm SPY trong khung thì khung ghim vào SPY, dù chart vẫn là QQQ.

> Khung Plan **in mờ email tài khoản của bạn** trên nền. Che đi trước khi chụp ảnh gửi người khác.

---

## 10. Replay: xem lại phiên cũ

Bấm **Replay**. Thanh màu hổ phách hiện ra, chart mở ở 09:30 của phiên gần nhất. Mọi giờ là giờ New York.

| Nút | Làm gì |
|---|---|
| **‹ ›** | Phiên trước, phiên sau |
| Ô ngày | Mở lịch. Lùi được hơn một năm |
| Ô giờ | Gõ giờ muốn tới, ví dụ `12:00` |
| ⏮ | Về giờ bắt đầu của lần xem này, không phải 09:30 |
| ◀ ▶ (từng nến) | Lùi, tới một nến theo khung đang mở |
| ▶ Play | Chạy tự động |
| Tốc độ | 1× tới 60×, tính bằng **số phút mỗi giây**. 5× là một nến 5m mỗi giây |
| Thanh trượt | Kéo tới phút bất kỳ từ 04:01 tới 20:00 |
| **Exit** | Về chart hiện tại |

Cần biết:

- Chọn ngày lễ thì trang tự nhảy sang phiên kế. Chọn 26/11/2026 ra 27/11.
- Phiên cũ tải chậm, có khi tới 25 giây. Trống thì chờ, đừng bấm lại liên tục.
- Phiên quá xa thì Heat Tracker có thể có số mà Exposure đứng mãi ở "Building…". Gặp ở 15/10/2025.

---

## 11. Công cụ vẽ

Cột nút bên trái chart. Rê chuột lên nút có nhiều công cụ thì hiện mũi tên nhỏ để mở nhóm. Nút nhớ công cụ dùng gần nhất.

### 11.1. Các công cụ

| Công cụ | Cách vẽ | Kết quả |
|---|---|---|
| **Trend line** | Bấm hai điểm | Đoạn thẳng |
| **Ray** | Bấm hai điểm | Kéo dài một phía |
| **Extended line** | Bấm hai điểm | Kéo dài hai phía |
| **Horizontal line** | Bấm một điểm | Đường ngang cả chart, có nhãn giá |
| **Horizontal ray** | Bấm một điểm | Đường ngang từ điểm đó sang phải |
| **Vertical line** | Bấm một điểm | Đường dọc |
| **Fib retracement** | Bấm hai điểm | Điểm đầu là mức 1, điểm sau là mức 0 |
| **Long position** | Bấm một điểm | Khối lời lỗ khi mua |
| **Short position** | Bấm một điểm | Khối lời lỗ khi bán |
| **Price range** | Bấm hai điểm | `+1.54 (0.23%)` |
| **Date range** | Bấm hai điểm | `27 bars, 2h 20m` |
| **Rectangle** | Bấm hai góc | Khối có nền mờ |
| **Text** | Bấm, gõ, bấm ra ngoài | Chữ, gõ được tiếng Việt có dấu |
| **Measure** | Bấm hai điểm, hoặc Shift + kéo | `+4.91 (0.72%)`, số nến, khối lượng |

Vẽ xong thì con trỏ tự về bình thường. Riêng **Measure** vẫn bật, nhấn Esc hoặc bấm **Cross** để thôi. Thước đo cũng không được lưu thành hình.

### 11.2. Thanh nổi khi chọn một hình

Từ trái sang: Templates, màu đường, (màu nền), màu chữ, độ dày 1–4px, nét liền hoặc gạch hoặc chấm, Settings, khoá, xoá, thêm.

**Settings** của hình có các tab:

- **Style**: với Trend line có mũi tên hai đầu, kéo dài, và phần **Stats** (chênh giá, phần trăm, số nến, thời gian, góc).
- **Text**: chữ gắn vào hình.
- **Coordinates**: gõ đúng giá và giờ.
- **Visibility**: chỉ hiện ở vài khung giờ.

**Templates** của hình: lưu mẫu, đặt làm mặc định cho hình mới cùng loại, áp lại mặc định.

### 11.3. Long và Short position

Vừa đặt xuống thì mục tiêu và điểm dừng cách giá vào 1% mỗi bên, thường tràn khỏi màn hình. Vào **Settings**:

1. Tab **Coordinates**: gõ **Target price** và **Stop price**.
2. Tab **Style**: sửa **Account size** (mặc định 1000) và **Risk**.

> **Risk mặc định là 25% tài khoản mỗi lệnh.** Rất cao, nhớ sửa trước khi đọc số lượng.

Ví dụ vào 681.20, mục tiêu 683.20, dừng 680.20, tài khoản 1000, Risk 1%: trang ghi mục tiêu lời 20, dừng lỗ 10. Số này tính theo giá cổ phiếu, không phải giá option.

### 11.4. Các nút cuối cột

| Nút | Làm gì |
|---|---|
| **Magnet** | Off; Weak chỉ hút khi bấm gần giá mở, cao, thấp, đóng; Strong luôn hút |
| **Lock all drawings** | Không cho kéo hình |
| **Hide all drawings** | Ẩn hết, không xoá |
| **Thùng rác** | Xoá mọi hình của mã đang xem, có hỏi lại |

> Khi bật Magnet, điểm vẽ bị hút vào **nến kế bên phải** của nến dưới con trỏ. Thử ba lần ở khung 5m đều vậy. Bấm lệch sang trái một nến, hoặc sửa lại trong tab Coordinates.

---

## 12. Phím tắt trên Windows

Trang ghi phím kiểu máy Mac. Trên Windows: **⌥ là Alt**, **⌘ là Ctrl**, **⇧ là Shift**. Bấm vào vùng nến trước rồi mới dùng phím.

| Phím | Làm gì | Thử trên Windows |
|---|---|---|
| Alt + T | Trend line | Được |
| Alt + F | Fib retracement | Được |
| Alt + Shift + R | Rectangle | Được |
| Alt + H | Đường ngang **ngay tại con trỏ** | Được |
| Alt + J | Tia ngang ngay tại con trỏ | Được |
| Alt + V | Đường dọc ngay tại con trỏ | Được |
| Shift + kéo | Đo nhanh | Được |
| Ctrl + Z | Hoàn tác | Được |
| Ctrl + Shift + Z hoặc Ctrl + Y | Làm lại | Được |
| Ctrl + C, Ctrl + V | Chép và dán hình đang chọn | Được |
| Delete | Xoá hình đang chọn | Được |
| Esc | Thôi công cụ, đóng hộp | Được |
| Alt + R | Đưa chart về mặc định | Được |
| End | Về nến mới nhất | Được |
| Ctrl + Alt + Q | Trục giờ về mặc định | Được |
| Alt + P, Alt + L, Alt + I | Thang phần trăm, log, lật thang | **Không ăn**, dùng chuột phải trên trục giá |
| Ctrl + Alt + H | Ẩn hết hình | **Không ăn**, bấm nút con mắt |

---

## 13. Bẫy hay gặp

| Thấy gì | Vì sao | Làm gì |
|---|---|---|
| Heat Tracker trống trơn | Cuối tuần hoặc ngày lễ, trang hỏi số ngày nghỉ | Bật Replay, chọn phiên trước |
| OI và OI×IV ghi "Building this session's open interest" mãi | Cùng lý do | Bật Replay. Exposure, Ladder, Skew, Plan thì cuối tuần vẫn có số |
| Đổi mã mà bảng Exposure vẫn hiện số cũ | Tên mã đổi trước, số của mã mới chưa có. Gõ mã sai cũng vậy | Kiểm số peak có hợp với giá không trước khi tin |
| Exposure của NVDA, VIX, GLD ghi "Building…" | Chờ hơn 15 giây vẫn chưa có | Dùng QQQ, SPY, SPX |
| Vạch trong tab Coordinates lệch giờ với chart | Ô đó ghi **giờ của máy bạn**, trục chart là giờ New York. Máy ở Đài Loan: 22:45 là 09:45 New York | Cộng 13 giờ khi gõ (mùa hè cộng 12) |
| Mở hai tab, một tab bị đổi bố cục | Mọi thứ lưu chung trong trình duyệt, tab đổi sau đè tab trước | Dùng một tab, hoặc lưu vào Layouts |
| Sang máy khác thì mất hết | Bố cục, hình vẽ, mẫu chỉ nằm trong trình duyệt, không theo tài khoản | Giữ một trình duyệt chính, đừng xoá dữ liệu trang |
| Nhãn đè nhau kín chart | Bật nhiều indicator một lúc | Dùng 2 tới 3 cái, chuyển phần còn lại sang khung bên |
| Bấm × mà cài đặt vẫn đổi | Nút × của hộp Settings giữ thay đổi như Ok | Bấm **Cancel** hoặc Esc để bỏ |
| Xoá nhầm bố cục đã lưu | Không có bước hỏi lại | Lưu lại vào chỗ trống |

---

## 14. Chỗ chưa thử được

- **Số chạy trực tiếp trong phiên.** Lúc thử thị trường đóng. Tốc độ cập nhật và đếm ngược nến chưa xem.
- **Big Option Trades** và **Surface** của Heat Tracker: khoá theo gói Universal.
- **Danh sách dài.** 28 bố cục, các Measure của Heat ladder, bảng màu: chỉ thử vài lựa chọn tiêu biểu, không bấm hết từng cái.
- **Trình duyệt khác.** Bốn phím không ăn ở mục 12 được thử trong trình duyệt của ứng dụng Claude trên Windows. Chrome hoặc Edge có thể khác.
- **Các trang khác** (Market Data, Calendar, Integrations, Community, Account) nằm ngoài phần Chart nên không thử.
