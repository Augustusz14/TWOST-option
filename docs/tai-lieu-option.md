# Tài liệu tham chiếu: nền tảng phân tích quyền chọn (option analytics)

Ngày đọc nguồn: **21/12/2026**. Mọi giá tiền trong tài liệu là giá đọc trên trang của nhà cung cấp vào ngày đó và có thể thay đổi.

Tài liệu này giải thích khái niệm và công cụ để xây dựng phần mềm. Đây không phải lời khuyên giao dịch.

**Nhãn dùng trong tài liệu**

| Nhãn | Nghĩa |
|---|---|
| [TRANG] | Trang gốc viết rõ bằng chữ |
| [ẢNH] | Đọc từ ảnh chụp màn hình đăng công khai trên landing page |
| [SUY LUẬN] | Tôi suy ra, trang gốc không nói |
| [NHỚ] | Dựa trên kiến thức sẵn có, chưa đối chiếu được nguồn gốc, cần kiểm tra lại |
| [TK] | Thiết kế của chúng ta, không phải của trang nào khác |

**Mục lục**

0. [Tóm tắt cho người xây dựng](#0-tóm-tắt-cho-người-xây-dựng)
1. [trtrade1.xyz công bố những gì](#1-trtrade1xyz-công-bố-những-gì)
2. [Nền tảng quyền chọn cần cho sản phẩm](#2-nền-tảng-quyền-chọn-cần-cho-sản-phẩm)
3. [Các chỉ số exposure và mức giá](#3-các-chỉ-số-exposure-và-mức-giá)
4. [Quy đổi mức giá ETF sang futures](#4-quy-đổi-mức-giá-etf-sang-futures)
5. [Sản phẩm tương tự có tài liệu công khai](#5-sản-phẩm-tương-tự-có-tài-liệu-công-khai)
6. [Nguồn dữ liệu option chain](#6-nguồn-dữ-liệu-option-chain)
7. [Phạm vi đề xuất cho bản clone](#7-phạm-vi-đề-xuất-cho-bản-clone)
8. [Thiết kế trigger / cảnh báo cho mức option](#8-thiết-kế-trigger--cảnh-báo-cho-mức-option)
9. [Những gì không đọc được hoặc chưa xác nhận](#9-những-gì-không-đọc-được-hoặc-chưa-xác-nhận)

---

## 0. Tóm tắt cho người xây dựng

1. **"Gamma flip" không có một định nghĩa chung.** Với cùng một bộ dữ liệu mẫu ở mục 3.4, cách cộng dồn theo strike cho 638.70, còn cách quét giá cho 627.40. Spot 630 nằm *dưới* mức thứ nhất nhưng *trên* mức thứ hai. Phải chọn một cách, ghi rõ trong API, và dùng dấu của net GEX để xác định chế độ gamma.
2. **Dấu của GEX là giả định.** Quy ước phổ biến coi dealer long call và short put. Không ai ngoài sàn quan sát được vị thế dealer thật từ open interest.
3. **OI chỉ cập nhật một lần mỗi ngày**, khoảng 06:30 ET. GEX theo OI trong phiên thay đổi vì giá, IV và thời gian, không phải vì có vị thế mới.
4. **Tỉ lệ quy đổi ETF sang futures phải lấy hai giá cùng thời điểm.** Ảnh trên chính landing page của trtrade1 cho thấy ba tỉ lệ khác nhau cho cùng một ngày, chênh khoảng 107 điểm NQ ở strike 635 (mục 4.3).
5. **Trigger ngây thơ sẽ spam.** Trong mô phỏng ở mục 8.3, so sánh "giá cắt mức" đơn giản bắn 97 lần, có hysteresis và xác nhận thì bắn 1 lần.
6. **Nguồn dữ liệu rẻ phù hợp nhất cho dùng cá nhân:** ThetaData Options Value, 40 USD/tháng, tự tính IV và greeks. Gói này **không có trades**, nên trigger "lệnh lớn bất thường" cần gói cao hơn.
7. **Giấy phép là rủi ro lớn nhất nếu muốn cho người khác dùng.** Các gói cá nhân đã đọc đều cấm chia sẻ dữ liệu hoặc cung cấp ứng dụng cho người khác (mục 6.3).

---

## 1. trtrade1.xyz công bố những gì

Nguồn: landing page [tiếng Việt](https://trtrade1.xyz/login?lang=vi), [tiếng Anh](https://trtrade1.xyz/login?lang=en), và [/privacy](https://trtrade1.xyz/privacy). Hai bản ngôn ngữ có nội dung tương đương. Trang [/terms](https://trtrade1.xyz/terms) khi đọc trả về đúng nội dung của trang Privacy, nên không có điều khoản sử dụng riêng để đọc.

Trang chỉ dành cho thành viên. Đăng nhập bằng Google và phải được chủ trang duyệt. Không có tài liệu API công khai nào được liên kết từ landing page.

### 1.1 Tính năng quyền chọn được nêu bằng chữ [TRANG]

| Tính năng | Trang nói gì |
|---|---|
| Option Terminal | Call wall, put wall, gamma flip và zero gamma của QQQ, SPY nằm trên biểu đồ futures, theo tỉ lệ trực tiếp giữa ETF và future |
| Số view | 24+ view, từ gamma tới bề mặt IV |
| Exposure | GEX, DEX, vanna, charm theo strike cho QQQ, SPY, GLD |
| Bề mặt IV | Có, cho QQQ, SPY, GLD |
| Session Bias | Bullish / Neutral / Bearish, dựa trên vị trí gamma, premium call và put, VIX, VWAP, value area. Được chấm lại lúc đóng cửa |
| Replay | 10 phiên, từng phút. Mọi view, bề mặt 3D, dòng tiền và Trade Plan chạy theo một đồng hồ |
| Dark Flow | Lệnh dark pool của QQQ và SPY đặt lên giá NQ và ES, kích thước theo giá trị |
| Trade Plan | Các mức, kịch bản và điều kiện vô hiệu, có trước giờ mở cửa |
| Tích hợp | TradingView (Pine script), ATAS (bộ indicator), TopstepX (tiện ích trình duyệt) |
| Hạng truy cập | Full: thời gian thực. Delayed: trễ 5 phút |

Phần order flow (footprint, DOM, tape, big trades, volume profile, TPO) và Paper Trading cũng có trên trang nhưng nằm ngoài phạm vi quyền chọn.

### 1.2 Lệnh gọi API được nêu [TRANG]

```text
Header: X-API-Key: <key>

GET /api/opt/v1/levels?ticker=QQQ
GET /api/opt/v1/gex?ticker=SPY
GET /api/opt/v1/gex?ticker=QQQ&date=2026-12-10&minute=10:30
GET /api/opt/v1/replay?ticker=QQQ&date=2026-12-10&step=5
GET /api/opt/v1/history?ticker=SPY

# Order Flow API (beta), key có tiền tố tvof_
GET /api/of/v1/footprint?symbol=NQ&tf=5
GET /api/of/v1/book?symbol=NQ
```

Trang còn nêu các điểm sau:

- `date=` và `minute=` dùng được với mọi lệnh gọi, để lấy một phút của phiên đã qua.
- `/replay` trả cả phiên trong một lần gọi. Mỗi khung từ 1 tới 60 phút, gồm giá, tổng và từng strike.
- Order Flow API có NQ và ES: bars, footprint, volume profile, big trades, tape, sổ lệnh level 2, replay 5 phiên gần nhất.
- MCP cho AI agent đã chạy nhưng hiện chỉ admin dùng được.

**Không biết:** schema phản hồi, mã lỗi, giới hạn tần suất, độ sâu của `/history`. Chúng ta không có key nên không thể xác nhận. Khi gọi không có key, `/levels` trả 401 với thông báo thiếu header `X-API-Key` (do phiên điều phối kiểm tra trước đó).

### 1.3 Chi tiết đọc từ ảnh chụp màn hình [ẢNH]

Năm ảnh dưới đây được nhúng công khai trên landing page. Chúng cho biết nhiều hơn phần chữ.

| Ảnh | Chi tiết hữu ích |
|---|---|
| GEX theo strike | Thanh ngang theo strike, lọc ±1/2/5/10% quanh giá. Có một chỉ số riêng của họ và nút chuyển sang "Classic GEX (OI)". Có nhãn put wall theo OI, một mức "pin" và một mức "accelerator". Dòng tóm tắt có net, flip, mức short gamma và long gamma |
| Replay 3D | Các tab: Gamma 0DTE, Charm 0DTE, IV 0DTE, Measured GEX, All expiries. Trục là giá trị theo thời gian và strike, đơn vị triệu USD trên 1%. Gamma 0DTE là giá trị *chiếu* từ sổ lúc 15:45 |
| Session Bias | Chọn NQ/ES và mốc London / Pre-open / Now. Có điểm số, mục tiêu giá, số phiếu bullish/bearish. Các phiếu gồm vị trí gamma, VIX hôm nay, net drift theo bên, net GEX 0DTE, premium quyền chọn, net delta flow. Có tỉ lệ đúng trong 30 ngày |
| Dark Flow | Lọc premium tối thiểu, giờ giao dịch. Thẻ tổng hợp: tổng premium, mức lớn nhất, VWAP, số lệnh, khối lượng ở ask/bid. Ghi nguồn là FINRA TRF và loại lệnh hủy, lệnh giá trung bình, lệnh theo giá tham chiếu trước |
| Biểu đồ NQ | Gamma flip và put wall của QQQ vẽ trên nến NQ, kèm nhãn thời điểm của dữ liệu GEX và tỉ lệ quy đổi |

### 1.4 Điểm không khớp và suy luận

- **Độ phân giải replay.** Chữ ghi "từng phút", nhưng ảnh ghi "5-min snapshots" và "79/79". 79 khung bằng 6.5 giờ × 12 + 1, tức bước 5 phút. [SUY LUẬN] Ảnh có thể chụp ở chế độ bước 5 phút, hoặc view đó chỉ có dữ liệu 5 phút.
- **GLD sang GC.** Trang nói chung rằng mức quyền chọn được quy đổi sang giá futures, nhưng các thẻ tính năng chỉ nêu cụ thể NQ và ES. Chưa chắc GLD sang GC đã có đầy đủ.
- **Zero gamma và gamma flip là hai con số khác nhau.** Ảnh ngày 14/12/2026 có gamma flip 640.98 ở biểu đồ NQ và zero gamma 643.84 ở Session Bias, còn chỉ số riêng của họ có flip 620. [SUY LUẬN] Họ dùng ít nhất ba cách tính, hoặc các ảnh chụp ở thời điểm khác nhau.
- **Dữ liệu nguồn.** Trang không nêu nhà cung cấp dữ liệu quyền chọn.

---

## 2. Nền tảng quyền chọn cần cho sản phẩm

### 2.1 Điều khoản hợp đồng

| Mục | QQQ, SPY, GLD | Nguồn |
|---|---|---|
| Hệ số nhân | 100 cổ phần mỗi hợp đồng tiêu chuẩn. Hợp đồng bị điều chỉnh có thể khác | [Massive](https://massive.com/docs/rest/options/exposure/underlying) tách riêng nhóm không chuẩn |
| Kiểu thực hiện | American, có thể thực hiện trước đáo hạn | [Cboe](https://www.cboe.com/insights/posts/dont-get-stuck-paying-the-dividend-on-your-short-trade) nêu cho SPY. QQQ và GLD: [NHỚ], cùng nhóm ETF |
| Thanh toán | Giao cổ phần ETF thật | [Cboe](https://www.cboe.com/insights/posts/why-option-settlement-style-matters) |
| Giờ giao dịch | 09:30 tới 16:15 ET cho cả SPY, QQQ, GLD | [Nasdaq](https://www.nasdaqtrader.com/Trader.aspx?id=OptionsHours), [Alpaca](https://docs.alpaca.markets/us/docs/equity-options-eth) |
| Mã OCC | Gốc + YYMMDD + C/P + strike × 1000, đệm đủ 8 chữ số. Ví dụ `SPY260918C00650000` | [Massive](https://massive.com/options) |
| Ngày đáo hạn | SPY và QQQ có đáo hạn mỗi ngày giao dịch [NHỚ]. GLD từng chỉ có thứ Sáu, thêm thứ Tư từ 11/2023, và thứ Hai được đề xuất năm 2024. Dữ liệu trong `data/cache` của dự án (tải ngày 21/12/2026) có hợp đồng GLD đáo hạn từng ngày giao dịch từ 21/12 tới 31/12/2026, gồm cả thứ Ba và thứ Năm | [Nasdaq](https://www.nasdaqtrader.com/MicroNews.aspx?id=OTA+2023-55), [SEC](https://www.sec.gov/files/rules/sro/nysearca/2024/34-101557.pdf) (qua kết quả tìm kiếm), dữ liệu dự án |

**Hệ quả cho code:** đừng ghi cứng lịch đáo hạn. Lấy danh sách expiration từ API mỗi sáng. Dữ liệu dự án cho thấy GLD hiện cũng có 0DTE gần như mỗi ngày, nhưng tôi chưa tìm được thông báo chính thức của sàn, và khi replay phiên cũ thì sẽ gặp những ngày GLD không có 0DTE.

### 2.2 Black-Scholes-Merton và greeks

Ký hiệu: `S` giá ETF, `K` strike, `T` thời gian còn lại tính bằng năm, `r` lãi suất, `q` tỉ suất cổ tức, `σ` IV dạng thập phân, `N` hàm phân phối chuẩn tích lũy, `n` mật độ chuẩn. `φ = +1` cho call, `−1` cho put.

```text
d1 = [ln(S/K) + (r − q + σ²/2)·T] / (σ·√T)
d2 = d1 − σ·√T

Giá    = φ·[ S·e^(−qT)·N(φ·d1) − K·e^(−rT)·N(φ·d2) ]

Delta  = φ·e^(−qT)·N(φ·d1)
Gamma  = e^(−qT)·n(d1) / (S·σ·√T)                       (call = put)
Vega   = S·e^(−qT)·n(d1)·√T                             (call = put)
Theta  = −S·e^(−qT)·n(d1)·σ/(2√T)
         − φ·r·K·e^(−rT)·N(φ·d2) + φ·q·S·e^(−qT)·N(φ·d1)

Vanna  = ∂Delta/∂σ = −e^(−qT)·n(d1)·d2/σ                (call = put)
Charm  = ∂Delta/∂t = φ·q·e^(−qT)·N(φ·d1)
         − e^(−qT)·n(d1)·[2(r−q)T − d2·σ·√T] / (2T·σ·√T)
```

Tôi đã kiểm tra cả sáu công thức greek bằng sai phân hữu hạn trong Python, cho cả call và put, và kết quả khớp. Tài liệu nền: [Greeks trên Wikipedia](https://en.wikipedia.org/wiki/Greeks_(finance)). Sách tham khảo chuẩn là Haug, *The Complete Guide to Option Pricing Formulas* [NHỚ].

**Đơn vị, chỗ hay sai nhất**

| Greek | Công thức trên trả về | Hiển thị thường dùng |
|---|---|---|
| Vega | Thay đổi giá khi σ tăng 1.00 (100 điểm vol) | Chia 100 để ra mỗi 1 điểm vol |
| Theta | Mỗi năm | Chia 365 để ra mỗi ngày lịch |
| Vanna | Thay đổi delta khi σ tăng 1.00 | Chia 100 |
| Charm | Thay đổi delta mỗi năm khi thời gian trôi tới | Chia 365 |

### 2.3 Giải implied volatility

IV là giá trị σ làm giá mô hình bằng giá thị trường. Quy trình đề xuất [TK]:

1. **Lấy giá mid** `(bid + ask)/2`. Bỏ hợp đồng có bid = 0, ask ≤ bid, hoặc spread quá rộng so với mid.
2. **Tìm forward từ chính chain** bằng put-call parity ở vài strike gần ATM: `F = K + e^(rT)·(C − P)`. Lấy trung vị. Cách này tránh phải đoán cổ tức và tránh lệch thời điểm giữa giá ETF và giá quyền chọn. ORATS cũng [lấy giá cơ sở từ put-call parity](https://orats.com/data-api). Parity chỉ đúng tuyệt đối với quyền chọn European, nên với ETF đây là xấp xỉ, tốt nhất ở kỳ hạn ngắn.
3. **Chỉ giải IV ở phía OTM**: put khi K < F, call khi K ≥ F. Dùng chung IV đó cho cả call và put cùng strike. Phía OTM có spread hẹp hơn và ít ảnh hưởng của quyền thực hiện sớm.
4. **Kiểm tra biên trước khi giải.** Giá ngoài biên không chênh lệch giá thì trả `null`.
5. **Giải bằng Newton** với vega, và chuyển sang bisection hoặc Brent khi vega quá nhỏ hoặc bước nhảy ra ngoài khoảng.
6. **Làm mượt** bằng nội suy theo strike để lấp strike thiếu, và đánh dấu điểm nội suy.

Nhà cung cấp cũng trả thiếu greek: Massive ghi rõ có trường hợp [không trả greek, ví dụ hợp đồng deep ITM](https://massive.com/docs/rest/options/snapshots/option-chain-snapshot). Code phải xử lý `null`, không coi là 0.

### 2.4 American và European

Black-Scholes giả định European. SPY, QQQ, GLD là American, nên có phần giá trị thực hiện sớm. Tôi so sánh bằng cây nhị thức CRR 2.000 bước với S = 630, r = 4%, q = 0.5%, σ = 20%:

| Put | European | American | Chênh |
|---|---|---|---|
| K = 630, 7 ngày | 6.7478 | 6.7719 | +0.36% |
| K = 660, 30 ngày | 32.8391 | 33.2788 | +1.34% |
| K = 700, 90 ngày | 69.6423 | 71.9682 | +3.34% |

**Kết luận cho MVP:** dùng Black-Scholes với IV giải từ phía OTM là đủ tốt cho GEX. Sai số do giả định vị thế dealer lớn hơn nhiều. Muốn chính xác hơn thì dùng CRR hoặc Bjerksund-Stensland ở giai đoạn sau.

Call chủ yếu bị thực hiện sớm ngay trước ngày ETF giao dịch không hưởng cổ tức, khi cổ tức lớn hơn giá trị thời gian còn lại ([Cboe](https://www.cboe.com/insights/posts/dont-get-stuck-paying-the-dividend-on-your-short-trade)). GLD không trả cổ tức [NHỚ], nên với call GLD lý do này không có.

### 2.5 Hành vi 0DTE

Gamma ATM tăng theo 1/√T. Với S = K = 630, σ = 20%:

| Thời gian còn lại | 30 ngày | 7 ngày | 1 ngày | 1 giờ |
|---|---|---|---|---|
| Gamma ATM | 0.0110 | 0.0228 | 0.0605 | 0.2963 |

Hệ quả cho code:

- **Tính `T` theo phút**, không theo ngày. Làm tròn theo ngày sẽ ra `T = 0` và chia cho 0.
- **Đặt sàn cho `T`**, ví dụ 5 phút, để gamma không nổ ở cuối phiên. Ghi sàn này vào metadata.
- **Tách riêng 0DTE** với tất cả kỳ hạn. Cuối phiên, gamma 0DTE dồn vào một hai strike quanh giá và làm wall nhảy liên tục.
- **IV 0DTE rất nhiễu** trong 30 phút cuối vì giá quyền chọn chỉ còn vài cent.

### 2.6 OI và volume

- **Volume** là số hợp đồng giao dịch trong ngày. **Open interest** là số hợp đồng còn mở. Một lệnh có thể làm OI tăng, giảm hoặc giữ nguyên, tùy hai bên đang mở hay đóng vị thế.
- OCC chỉ tính được OI mới [sau khi bù trừ cuối ngày](https://www.optionseducation.org/referencelibrary/faq/general-information). OPRA phát OI [khoảng 06:30 ET mỗi sáng, phản ánh cuối ngày hôm trước](https://thetadata.net/docs/operations/option_snapshot_open_interest.html).
- Vì vậy OI **không** thấy hợp đồng 0DTE vừa mở sáng nay. Đây là điểm yếu lớn nhất của GEX theo OI với 0DTE. Một số nhà cung cấp dùng volume có phân loại bên mua/bán để bù (mục 3.6).
- OI [không cho biết xu hướng tăng hay giảm](https://www.optionseducation.org/referencelibrary/faq/general-information), vì mỗi hợp đồng luôn có một bên mua và một bên bán.

---

## 3. Các chỉ số exposure và mức giá

### 3.1 Công thức

Với mỗi hợp đồng `i`, `OI` là open interest, `100` là hệ số nhân, `w` là dấu vị thế dealer. Theo giả định phổ biến, `w = +1` cho call và `w = −1` cho put.

```text
GEX_i  = w · Gamma · OI · 100 · S² · 0.01     → USD mỗi 1% giá cơ sở
DEX_i  = Delta_có_dấu · OI · 100 · S          → USD delta (xem cảnh báo bên dưới)
VEX_i  = w · Vanna · OI · 100 · S · 0.01      → USD delta mỗi 1 điểm vol
CHEX_i = w · Charm · OI · 100 · S / 365       → USD delta mỗi ngày lịch
```

**GEX, các biến thể đơn vị.** Cùng một dữ liệu có thể hiện ra rất khác:

| Đơn vị | Công thức | Ai dùng |
|---|---|---|
| Cổ phần mỗi 1 điểm giá | `Gamma·OI·100` | [SqueezeMetrics](https://squeezemetrics.com/monitor/download/pdf/white_paper.pdf), bài gốc năm 2016, sửa 2017 |
| USD mỗi 1% | `Gamma·OI·100·S²·0.01` | [Massive](https://massive.com/docs/rest/options/exposure/underlying), [Unusual Whales](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.spot_exposures_by_strike) |
| USD mỗi 1 USD | `Gamma·OI·100·S` | Một lựa chọn của [Quant Data](https://quantdata.us/api/docs/endpoints/exposure-by-strike) |

Quant Data cho chọn ba chế độ: thô, mỗi 1 USD, mỗi 1%. Đây là ý tưởng nên học: **luôn trả đơn vị kèm số liệu.**

**DEX, cảnh báo về dấu.** Có hai quy ước trái nhau:

- [Massive](https://massive.com/docs/rest/options/exposure/underlying): cộng delta có dấu, put âm. Đây là delta của *người nắm giữ*, không áp giả định dealer.
- [Quant Data](https://quantdata.us/api/docs/endpoints/exposure-by-strike): long call và short put đều đóng góp dương.

Với dữ liệu mẫu ở mục 3.3, cách thứ nhất cho 61.7 triệu USD, cách thứ hai cho 2,606.9 triệu USD. Đề xuất [TK]: dùng delta có dấu và ghi rõ trong API là `dex_convention: "holder_signed_delta"`.

**VEX và CHEX.** Đơn vị giữa các nhà cung cấp không thống nhất. Unusual Whales biểu diễn cả vanna và charm theo [mỗi 1% giá](https://api.unusualwhales.com/docs/websocket/gex). Không so sánh số tuyệt đối giữa hai trang nếu chưa đối chiếu đơn vị.

### 3.2 Giả định vị thế dealer và điểm yếu

Bài gốc của SqueezeMetrics nêu [bốn giả định](https://squeezemetrics.com/monitor/download/pdf/white_paper.pdf):

1. Mọi hợp đồng đều có một bên là người phòng hộ delta.
2. Call do nhà đầu tư bán, market maker mua.
3. Put do nhà đầu tư mua, market maker bán.
4. Market maker phòng hộ đúng theo delta.

**Cơ chế suy ra.** Khi net gamma dealer dương, phòng hộ nghĩa là bán khi giá lên và mua khi giá xuống, nên làm giảm biến động. Khi net gamma âm thì ngược lại.

**Bằng chứng ủng hộ**

- Baltussen và cộng sự (JFE 2021) dùng gần như cùng công thức với dấu call dương, put âm. Họ thấy [động lượng cuối phiên rõ hơn khi net gamma âm, và không đáng kể khi dương](https://academicweb.nd.edu/~zda/intramom.pdf).

**Bằng chứng chống lại hoặc giới hạn**

- Cboe nhìn thấy trực tiếp giao dịch SPX của mình. Họ thấy net gamma 0DTE của market maker trung bình chỉ [170 tới 670 triệu USD trong ngày, bằng 0.04% tới 0.17% thanh khoản futures S&P](https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options), vì lệnh mua và bán khá cân bằng. Cập nhật tháng 5/2025 nêu [tối đa khoảng 0.2% thanh khoản ngày](https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact). Cboe có lợi ích thương mại trong chủ đề này, và phân tích không gồm SPY hay E-mini.
- Nghiên cứu của Dim, Eraker và Vilkov, theo [tóm tắt một buổi seminar ở Oxford](https://www.maths.ox.ac.uk/node/67396), cho rằng gamma OI cao của 0DTE không lan truyền biến động quá khứ. Tôi chỉ đọc tóm tắt, chưa đọc bài gốc.

**Điểm yếu cần nói với người dùng ngay trên giao diện**

- Nhà đầu tư cũng mua call (nhất là 0DTE) và cũng bán put. Khi đó dấu bị sai.
- OI không cho biết ai mở, ai đóng, hay có phải chân của spread.
- Không thấy phòng hộ chéo giữa SPY, SPX, ES và giữa các kỳ hạn.
- OI cũ một ngày.

### 3.3 Ví dụ số đã kiểm tra bằng Python

Đầu vào giả định: S = 630, T = 5 ngày, σ = 20% cho mọi strike, r = 4%, q = 0.5%. Hệ số chung: `100 × 630² × 0.01 = 396,900`.

| Strike | OI call | OI put | Gamma | GEX call (triệu) | GEX put (triệu) | Net (triệu) | Cộng dồn (triệu) |
|---|---|---|---|---|---|---|---|
| 620 | 3,000 | 12,000 | 0.0209 | 24.89 | −99.54 | −74.66 | −74.66 |
| 625 | 5,000 | 15,000 | 0.0252 | 50.01 | −150.03 | −100.02 | −174.68 |
| 630 | 10,000 | 11,000 | 0.0270 | 107.16 | −117.88 | −10.72 | −185.39 |
| 635 | 14,000 | 6,000 | 0.0258 | 143.36 | −61.44 | 81.92 | −103.47 |
| 640 | 20,000 | 4,000 | 0.0220 | 174.64 | −34.93 | 139.71 | 36.24 |

- **Net GEX = +36,236,970 USD mỗi 1%.**
- Tính tay một ô: `0.0220 × 20,000 × 396,900 = 174,636,000`.
- **Diễn giải theo giả định:** net gamma là 9,130 cổ phần mỗi 1 USD. Giá tăng 1% (6.30 USD) thì dealer cần bán khoảng 57,519 cổ phần, tương đương 36.2 triệu USD.
- Tổng gộp `Σ|GEX|` là 963.9 triệu. Net chỉ bằng 3.8% tổng gộp, tức gần trung tính. Đây là lý do trigger đổi dấu cần vùng chết (mục 8.5).
- Cùng dữ liệu: VEX = +24.19 triệu USD mỗi điểm vol, CHEX = −48.70 triệu USD mỗi ngày.

Đoạn code tái tạo bảng:

```python
from math import log, sqrt, exp, pi

S, T, r, q, iv = 630.0, 5/365, 0.04, 0.005, 0.20
rows = [(620,3000,12000),(625,5000,15000),(630,10000,11000),(635,14000,6000),(640,20000,4000)]

def gamma(S, K):
    d1 = (log(S/K) + (r - q + iv*iv/2)*T) / (iv*sqrt(T))
    return exp(-q*T) * exp(-d1*d1/2) / sqrt(2*pi) / (S*iv*sqrt(T))

def net_gex(x):                       # định giá lại toàn chain tại giá giả định x
    return sum((c-p)*gamma(x,K) for K,c,p in rows) * 100 * x*x * 0.01

unit = 100*S*S*0.01
net = sum((c-p)*round(gamma(S,K),4)*unit for K,c,p in rows)

lo, hi = 620.0, 630.0                 # net_gex(620) < 0 < net_gex(630)
for _ in range(60):
    mid = (lo+hi)/2
    lo, hi = (mid, hi) if net_gex(mid) < 0 else (lo, mid)

print(round(net), round(lo, 2))       # 36236970 627.4
```

### 3.4 Gamma flip / zero gamma: hai cách tính cho hai kết quả

**Cách A, cộng dồn theo strike.** Giữ nguyên gamma tại spot hiện tại, cộng net GEX từ strike thấp lên cao, tìm chỗ tổng đổi dấu, rồi nội suy tuyến tính. [Massive](https://massive.com/docs/rest/options/exposure/underlying) mô tả đúng cách này. Rẻ và chỉ cần dữ liệu theo strike.

**Cách B, quét giá.** Giả định giá cơ sở là `x`, tính lại gamma của mọi hợp đồng tại `x`, tìm `x` có net GEX = 0. Đúng với câu "giá mà tại đó dealer đổi từ long sang short gamma". Tốn tính toán hơn, và phải chọn giả định về IV khi giá di chuyển (giữ IV theo strike là đơn giản nhất).

Trên dữ liệu mẫu ở mục 3.3:

| | Flip | Spot 630 so với flip | Net GEX tại spot |
|---|---|---|---|
| Cách A | **638.70** | Dưới flip | +36.2 triệu |
| Cách B | **627.40** | Trên flip | +36.2 triệu |

Cách A nói spot ở dưới flip trong khi net GEX dương, tức tự mâu thuẫn nếu dùng để xác định chế độ. Unusual Whales cũng cảnh báo đừng dùng mức flip của họ [để xác định chế độ gamma](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.gex_levels), mà dùng dấu của net gamma.

**Đề xuất [TK]:**

- Chế độ gamma = dấu của net GEX tại spot, có vùng chết.
- `gamma_flip` = cách B, quét trong ±10% quanh spot.
- Trả thêm `strike_cumulative_flip` theo cách A để so với các trang khác.
- Nếu có nhiều điểm cắt, trả danh sách. Nếu không có, trả `null`. Không bịa ra số.

### 3.5 Call wall và put wall

Định nghĩa trên các trang đã đọc:

| Nhà cung cấp | Call wall | Put wall |
|---|---|---|
| [Massive](https://massive.com/docs/rest/options/exposure/underlying) | Strike ≥ giá có GEX **call** lớn nhất | Strike ≤ giá có GEX **put** âm nhất |
| [Unusual Whales](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.gex_levels) | Strike trên giá có **net** gamma dương lớn nhất | Strike dưới giá có **net** gamma **dương** lớn nhất |
| [SpotGamma, qua TrendSpider](https://trendspider.com/blog/spotgamma-levels-indicator-added-to-trendspider/) | Strike có net call gamma lớn nhất | Strike có net put gamma lớn nhất |
| [MenthorQ](https://menthorq.com/academy/gamma-levels/lessons/understanding-gamma-levels/) | "Call Resistance": net call GEX cao nhất | "Put Support": net put GEX cao nhất |
| [GEXBot](https://docs.gexbot.com/apidocs/classic/classic-chain/) | "major positive", có hai bản theo volume và theo OI | "major negative", cũng hai bản |

Trên dữ liệu mẫu: theo Massive, call wall = 640 và put wall = 625. Theo định nghĩa của Unusual Whales, put wall là `null`, vì không strike nào dưới giá có net gamma dương.

**Đề xuất [TK]:** dùng định nghĩa của Massive, vì rõ ràng và có tài liệu công khai để đối chiếu.

### 3.6 Các mức khác

- **HVL (MenthorQ)** là điểm đổi *độ dốc* của đường gamma cộng dồn, [không đơn thuần là điểm đổi dấu](https://menthorq.com/academy/gamma-levels/lessons/understanding-gamma-levels/). **Volatility Trigger (SpotGamma)** là mức độc quyền. Không nên cố tái tạo hai mức này.
- **Gamma theo volume có phân loại.** Unusual Whales coi lệnh khớp gần ask là dealer bán, gần bid là dealer mua ([tài liệu](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.spot_exposures_by_strike)). GEXBot có gói "State" dựa trên [order flow đã phân loại](https://docs.gexbot.com/apidocs/state/state-chain/). Cách này thấy được 0DTE trong ngày, nhưng không biết lệnh là mở hay đóng.
- **Max pain** là strike làm tổng giá trị nội tại trả cho người nắm quyền chọn **nhỏ nhất**: `argmin_x Σ OI_c·max(x−K,0) + OI_p·max(K−x,0)`. Dữ liệu mẫu cho 630. Một số bài viết ghi nhầm là "lớn nhất": [Option Alpha](https://optionalpha.com/learn/max-pain-options) viết "highest" ở bước 4 nhưng ví dụ của họ lại chọn giá trị thấp nhất. Bằng chứng rằng giá bị hút về max pain là yếu [NHỚ].
- **Expected move**, hai cách thường gặp:
  - `S · IV_ATM · √T`, là một độ lệch chuẩn.
  - `0.85 × straddle ATM`, theo [tastylive](https://www.tastylive.com/definitions/expected-move), dùng cho sự kiện hoặc sát đáo hạn.
  - Hai số này **không bằng nhau**. Với S = 630, IV = 20%, 1 ngày: straddle = 5.262, `0.85 × straddle` = 4.473, còn `S·IV·√T` = 6.595. Straddle xấp xỉ 0.80 độ lệch chuẩn. Phải ghi rõ cách tính trong API.

---

## 4. Quy đổi mức giá ETF sang futures

### 4.1 Ba mô hình

GEXBot có [endpoint công khai tài liệu](https://docs.gexbot.com/apidocs/general/futures-conversion/) cho việc này, với ba mô hình:

```text
Cộng     (additive)        F = K + a
Nhân     (multiplicative)  F = K · m
Affine                     F = K · m + a
```

Mặc định của họ là *cộng* cho SPX/ES, NDX/NQ, RUT/RTY và *affine* cho SPY/ES, QQQ/NQ, GLD/GC. Lý do hợp lý [SUY LUẬN]: chỉ số và futures cùng thang giá, còn ETF thì khác thang nên bắt buộc có phép nhân.

trtrade1 nêu dùng [tỉ lệ trực tiếp giữa ETF và future](https://trtrade1.xyz/login?lang=vi), tức mô hình nhân.

### 4.2 Chọn mô hình nào

- **ETF sang futures:** dùng tỉ lệ `m = F/S`, hai giá lấy cùng thời điểm. Về lý thuyết, `F = Chỉ số · e^((r−q)τ)` và ETF gần như tỉ lệ với chỉ số, nên quan hệ là phép nhân.
- **Chỉ số sang futures** (nếu sau này thêm SPX/NDX): dùng basis cộng cũng được.
- **Sai khác giữa hai cách nhỏ khi mức gần giá.** Với futures cao hơn chỉ số 1%, mức cách giá 3%, chênh khoảng 7.75 điểm NQ (đã tính bằng Python). Ngay tại giá thì bằng 0.

**Lỗi lệch thời điểm lớn hơn nhiều so với lỗi chọn mô hình.**

### 4.3 Ví dụ thật về lỗi lệch thời điểm [ẢNH] + [SUY LUẬN]

Ba ảnh trên landing page của trtrade1, cùng dữ liệu GEX ngày 14/12/2026 lúc 16:15:

| Nơi hiện | Tỉ lệ QQQ sang NQ | Strike 635 quy ra NQ |
|---|---|---|
| Thanh đầu Option Terminal | 41.10 | 26,098.50 |
| Góc biểu đồ NQ | 41.253 | 26,195.65 |
| Session Bias (tính ngược) | 41.269 | 26,205.81 |

Tỉ lệ 41.269 chính là 26,073.75 / 631.80: giá NQ lúc 23:20 chia cho giá QQQ còn đứng ở mức đóng cửa. NQ đã đi tiếp sau khi QQQ ngừng cập nhật, nên mọi mức bị dịch theo. Chênh lệch giữa hai đầu là khoảng **107 điểm NQ** cho cùng một strike.

### 4.4 Các bẫy khác

| Bẫy | Tác động | Cách xử lý [TK] |
|---|---|---|
| Ngoài giờ ETF | Tỉ lệ trôi theo futures | Chốt tỉ lệ cuối phiên, lưu `ratio_asof`, không chia cho giá ETF cũ |
| Roll hợp đồng | Tỉ lệ nhảy bậc | Lưu tên hợp đồng (NQZ6, NQH7) với mỗi tỉ lệ. Tính lại lịch sử theo đúng hợp đồng lúc đó |
| Ngày không hưởng cổ tức | SPY/QQQ giảm bằng cổ tức, futures đã chiết khấu trước | Tính lại tỉ lệ mỗi phiên, không dùng tỉ lệ hôm qua |
| Dữ liệu futures trễ 10 phút | Tỉ lệ sai khi thị trường chạy nhanh | Ghép ETF và futures theo cùng mốc thời gian, rồi mới chia |
| Nhiễu tick | Mức rung liên tục | Lấy trung vị tỉ lệ 1 tới 5 phút |
| Bước giá | Mức lẻ | Làm tròn theo tick: NQ và ES 0.25, GC 0.10 [NHỚ, trừ NQ] |

Hợp đồng NQ có hệ số 20 USD mỗi điểm, tick 0.25, đáo hạn quý ([CME](https://www.cmegroup.com/markets/equities/nasdaq/e-mini-nasdaq-100.contractSpecs.html), đọc qua kết quả tìm kiếm). ES 50 USD mỗi điểm và GC 100 troy ounce là [NHỚ], vì trang CME từ chối truy cập tự động.

**Riêng GLD sang GC:**

- Mỗi cổ phần GLD ban đầu tương ứng 1/10 ounce và [giảm dần theo phí 0.40% mỗi năm](https://www.spdrgoldshares.com/usa/key-information) (đọc qua kết quả tìm kiếm). Đừng ghi cứng tỉ lệ 10. Luôn tính lại từ giá.
- GC là futures có contango, và giao dịch gần như cả ngày. Phần lớn biến động vàng có thể xảy ra khi quyền chọn GLD đóng cửa.
- Quyền chọn GLD chỉ là một phần thị trường quyền chọn vàng. Quyền chọn trên chính futures vàng nằm ở COMEX, nên wall của GLD có thể không phải wall chính của vàng [SUY LUẬN].

---

## 5. Sản phẩm tương tự có tài liệu công khai

### 5.1 QuantDecay, trang thứ hai người dùng muốn mô phỏng

Phần này **do phiên điều phối đọc trên [trang chủ công khai](https://quantdecay.com)**. Tôi không tự đọc lại. Dashboard và bài hướng dẫn cần đăng nhập, và robots.txt không cho phép `/dashboard`, nên không ai trong chúng tôi mở phần đó.

| Nhóm | Nội dung trang chủ nêu |
|---|---|
| Exposure | Net gamma, delta, vanna, charm theo strike. IV giải từ mid của bid/ask |
| Mức và nhiệt | Levels, Heat Tracker, Heat Ladder, OI Explorer |
| Biến động | Volatility, Volatility Skew, Volatility Flow |
| Dòng lệnh | Scanner (tape quyền chọn: size, premium, bên), Flow Tracker, Dark Pool |
| Khác | Charts, Daily Trade Plan, News Events, My Dashboard |
| **Trigger** | **Cảnh báo mức, bắn khi spot cắt qua một mức** |
| Tần suất | Gói Premium tính lại toàn chain mỗi 2 giây |
| Xuất | DeepChart, ATAS, MotiveWave, TradingView |
| Quy đổi | QQQ/NDX → NQ, SPY/SPX → ES, IWM/RUT → RTY, DIA → YM |

**Không biết:** điều kiện chính xác của trigger, có hysteresis hay cooldown không, gửi qua kênh nào. Vì vậy mục 8 là thiết kế riêng của chúng ta.

### 5.2 So sánh các sản phẩm khác

| Sản phẩm | View và khái niệm đã mô tả | Dạng API công khai | Ghi chú |
|---|---|---|---|
| **[Massive](https://massive.com/docs/rest/options/exposure/underlying)** | Exposure theo underlying, strike, expiration | `GET /options/v1/analytics/{underlying,strike,expiration}`. Trả `gamma_exposure`, `gamma_exposure_calls/puts`, `call_wall`, `put_wall`, `gamma_flip`, `delta_exposure`, OI, `put_call_ratio` | **Tài liệu công thức rõ nhất.** Chỉ có số cuối ngày, lịch sử từ 01/09/2022. Cần gói Options Advanced |
| **[Unusual Whales](https://unusualwhales.com/public-api)** | GEX theo OI, theo volume, theo volume có hướng. Flow alerts, dark pool, IV, max pain | REST Bearer. `/api/stock/{ticker}/gex-levels`, `/spot-exposures/strike`, `/greek-exposure`. WebSocket `gex:`, `gex_strike:` | Trả tới 5 `nearby_flips`. Có alert API đầy đủ |
| **[GEXBot](https://docs.gexbot.com/apidocs/)** | Classic (OI và volume), State (flow đã phân loại), Orderflow, Quant | `GET /{ticker}/classic/{full\|zero\|one}`. Mỗi strike là mảng `[strike, gex_vol, gex_oi, priors]` | Tính mỗi giây. Có `max_priors`: strike đổi GEX nhiều nhất trong 1/5/10/15/30 phút |
| **[FlashAlpha](https://flashalpha.com/docs/lab-api-alerts)** | GEX, DEX, VEX, CHEX, max pain, 0DTE, screener | REST `X-Api-Key`. Có Alerts API với webhook ký HMAC | **Tài liệu trigger tốt nhất** đã đọc |
| **[Quant Data](https://quantdata.us/api/docs/endpoints/exposure-by-strike)** | Exposure theo strike và expiration | `POST /v1/options/tool/exposure-by-strike`, chọn `greekMode` và `representationMode` | Trả `callExposure` và `putExposure` tách riêng |
| **[MenthorQ](https://menthorq.com/academy/gamma-levels/lessons/understanding-gamma-levels/)** | Call Resistance, Put Support, HVL, bản 0DTE, 1D Min/Max, 10 mức phụ | Không thấy API công khai | Nói có mức gamma tính riêng cho futures |
| **SpotGamma** | Call Wall, Put Wall, Volatility Trigger, Absolute Gamma, Implied 1-Day Move ([qua TrendSpider](https://trendspider.com/blog/spotgamma-levels-indicator-added-to-trendspider/)) | Không xác nhận được | Trang chính và trang hỗ trợ trả 403 với truy cập tự động |
| **[QuantWheel](https://quantwheel.com/how-to/gamma-flip-events)** | Heatmap, replay bước 1/5/15 phút, tab lịch sử flip | Không đọc tới API | Có nhật ký sự kiện flip và wall dịch chuyển |

**Bài học cho thiết kế**

- Trả call và put tách riêng, kèm net. Người dùng sẽ hỏi con số nào từ đâu ra.
- Luôn có `asof` cho dữ liệu, không chỉ thời điểm gọi API.
- Cho chọn nguồn: `oi` hoặc `volume`.
- Lưu lịch sử thay đổi theo strike để làm view kiểu "Heat Tracker".

---

## 6. Nguồn dữ liệu option chain

### 6.1 Bảng so sánh

Giá đọc ngày 21/12/2026 trên trang của chính nhà cung cấp, gói cá nhân, trả theo tháng.

| Nguồn | Thời gian thực | Lịch sử | Greeks / OI | Giá đã xác nhận |
|---|---|---|---|---|
| **ThetaData Options Value** | [Thời gian thực](https://thetadata.net/docs/Articles/Getting-Started/Subscriptions.html), quote và OI | 1 phút, từ 2020-01-01 | OI có. IV và greeks **không**. Trades **không** | [40 USD](https://www.thetadata.net/pricing) |
| ThetaData Options Standard | Thời gian thực, stream | Tick, từ 2016 | Thêm IV, greeks bậc 1, trades | [80 USD](https://www.thetadata.net/pricing) |
| ThetaData Options Pro | Thời gian thực, toàn bộ trades | Tick, từ 2012-06 | Thêm greeks bậc 2 và 3 | [160 USD](https://www.thetadata.net/pricing) |
| **Massive Options Starter** | Trễ 15 phút | 2 năm, aggregate | Greeks, IV, OI **hiện tại** | [29 USD](https://massive.com/options) |
| Massive Options Developer | Trễ 15 phút | 4 năm, có trades | Như trên | [79 USD](https://massive.com/options) |
| Massive Options Advanced | Thời gian thực | 5+ năm, có quotes | Thêm lịch sử greeks/OI và endpoint exposure | [199 USD](https://massive.com/options) |
| Alpaca Basic | Chỉ feed "indicative": [trades trễ, quotes bị chỉnh sửa](https://docs.alpaca.markets/us/reference/optionchain) | [Từ 02/2024](https://docs.alpaca.markets/us/docs/historical-option-data) | Greeks trong snapshot chain. OI ở [endpoint contracts](https://docs.alpaca.markets/us/reference/get-options-contracts) | [Miễn phí](https://docs.alpaca.markets/us/docs/about-market-data-api) |
| Alpaca Algo Trader Plus | OPRA | Từ 02/2024 | Như trên | [99 USD](https://docs.alpaca.markets/us/docs/about-market-data-api) |
| Tradier | [Thời gian thực cho chủ tài khoản](https://docs.tradier.com/brokerage-api/market-data), sandbox trễ 15 phút | Nến ngày, không có hợp đồng đã hết hạn | Greeks từ ORATS, cập nhật **mỗi giờ** | [Lite 0 USD, Pro 10 USD](https://tradier.com/pricing), cần tài khoản môi giới |
| Interactive Brokers | Có, qua OPRA | Yếu với hợp đồng đã hết hạn [NHỚ] | Greeks và OI qua TWS API [NHỚ] | [OPRA 1.50 USD, CME L1 1.55 USD, COMEX L1 1.55 USD](https://www.interactivebrokers.com/en/pricing/market-data-pricing.php), mức non-professional, cần tài khoản |
| Databento | Có | [OPRA từ 2013](https://databento.com/options), CME từ 2010 | OI có. IV và greeks [không cung cấp](https://databento.com/options) | [Standard 199 USD](https://databento.com/pricing). Lịch sử OPRA từ 0.04 USD/GB. Tặng 125 USD cho người mới |
| ORATS | Gói trễ và gói live | Cuối ngày từ 2007 | Có, kèm chỉ số riêng | [Trễ: 199 USD, 20,000 request](https://orats.com/data-api) |
| Unusual Whales API | Có | Có | Có cả GEX tính sẵn | [150 USD có GEX](https://unusualwhales.com/public-api). Gói 99 USD không có GEX |
| Cboe DataShop | Chủ yếu dữ liệu lịch sử | [Từ 01/2012](https://datashop.cboe.com/option-eod-summary), snapshot 15:45 và cuối ngày | OI có, IV/greeks là phần thêm | **Chưa xác nhận**, giá chỉ hiện khi cấu hình đơn hàng |
| Yahoo / yfinance | Không chính thức, có thể trễ | Không có lịch sử chain [NHỚ] | IV và OI có, greeks không [NHỚ] | Miễn phí. Thư viện ghi rõ [không liên kết với Yahoo, chỉ cho cá nhân](https://github.com/ranaroussi/yfinance) |
| Cboe feed công khai | Trễ | Không [NHỚ] | Có [NHỚ] | Trả **403** với truy cập tự động (phiên điều phối kiểm tra). Không dùng |

**Dữ liệu futures để quy đổi**

| Nguồn | Độ trễ | Giá |
|---|---|---|
| Massive Futures Starter | 10 phút | [29 USD](https://massive.com/futures) |
| Massive Futures Advanced | Thời gian thực | [199 USD](https://massive.com/futures) |
| Interactive Brokers CME và COMEX L1 | Thời gian thực | [1.55 USD mỗi loại](https://www.interactivebrokers.com/en/pricing/market-data-pricing.php), cần tài khoản |
| Databento Standard | Thời gian thực | [199 USD](https://databento.com/pricing) |

### 6.2 Những giới hạn dễ bỏ sót

- **ThetaData cần chạy Theta Terminal** trên cùng máy với ứng dụng. API gọi vào [`127.0.0.1:25503`](https://thetadata.net/docs/operations/option_snapshot_quote.html). Nếu triển khai lên máy chủ thì phải chạy terminal trên máy chủ đó. Gói Value chỉ cho [2 request đồng thời](https://www.thetadata.net/pricing).
- **ThetaData lấy cả chain trong một request** với `expiration=*`, có `max_dte` và `strike_range` để giới hạn. Rất hợp với GEX.
- **ThetaData Options không kèm giá cổ phiếu thời gian thực.** Gói Stocks Value 30 USD bị [trễ 15 phút](https://thetadata.net/docs/Articles/Getting-Started/Subscriptions.html). Giải pháp: suy spot từ put-call parity, hoặc dùng [IEX miễn phí của Alpaca](https://docs.alpaca.markets/us/docs/about-market-data-api).
- **Massive phân trang tối đa 250 hợp đồng** mỗi trang ở endpoint chain. Chain lớn sẽ cần nhiều request.
- **Tradier nói thẳng họ không phải nhà cung cấp dữ liệu.** Dùng dữ liệu để [làm phân tích, nghiên cứu hoặc sản phẩm dữ liệu nằm ngoài mục đích cho phép](https://docs.tradier.com/brokerage-api/market-data). Không phù hợp cho dự án này.
- **Interactive Brokers giới hạn 100 dòng dữ liệu đồng thời** theo mặc định ([IBKR](https://www.interactivebrokers.com/support/faq/content/1136177958), qua kết quả tìm kiếm). Quét cả chain sẽ chậm.

### 6.3 Giấy phép và phân phối lại

| Nguồn | Điều khoản đã đọc |
|---|---|
| Massive cá nhân | [Không được chia sẻ dữ liệu, cũng không được cung cấp dịch vụ hay ứng dụng cho người dùng khác](https://massive.com/legal/market-data-terms-of-service). Phân tích của chính mình thì được giữ, cho mục đích cá nhân, nếu không tái tạo lại được dữ liệu |
| ThetaData cá nhân | [Chỉ dùng cá nhân, không phân phối lại, không dùng cho kinh doanh](https://www.thetadata.net/pricing). [Điều khoản](https://www.thetadata.net/terms-and-conditions) còn cấm hiển thị, xuất bản và tạo sản phẩm phái sinh từ nội dung |
| Unusual Whales API | [Chỉ cá nhân, cấm phân phối lại](https://unusualwhales.com/public-api). Có gói Startup [750 USD/tháng gồm quyền thương mại](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.gex_levels) |
| GEXBot | [Cá nhân, phi thương mại. Phân phối lại cần giấy phép riêng](https://docs.gexbot.com/apidocs/) |
| OPRA (gốc của dữ liệu quyền chọn Mỹ) | Bên phân phối lại, dù thời gian thực hay trễ, trả [phí Redistribution 1,500 USD/tháng, hoặc 650 USD nếu chỉ có dịch vụ truy vấn, cộng phí theo người dùng](https://cdn.opraplan.com/documents/OPRA_Fee_Schedule.pdf). Dữ liệu thuần lịch sử được miễn phí này |

**Ý nghĩa:** dùng một mình thì gói cá nhân là đủ. Nếu mở cho học viên, bạn bè hoặc khách hàng, kể cả miễn phí, phải hỏi nhà cung cấp bằng văn bản và gần như chắc cần gói thương mại. Việc chỉ hiển thị mức đã tính (call wall, flip) có được coi là phân phối lại hay không thì **chưa rõ**, cần hỏi trực tiếp.

### 6.4 Khuyến nghị cho bản cá nhân, chi phí thấp

**Chọn chính: ThetaData Options Value, 40 USD/tháng.** Lý do:

1. Quote thời gian thực cho cả chain trong một request.
2. OI hằng ngày.
3. Lịch sử 1 phút từ 2020, tức **có ngay dữ liệu để làm replay**, không cần chờ tự ghi.
4. Tự tính IV và greeks bằng công thức ở mục 2, nên không phụ thuộc đơn vị của người khác.

Bổ sung: IEX miễn phí của Alpaca cho giá ETF, và một nguồn futures. Bắt đầu với tỉ lệ ghép theo cùng mốc thời gian từ Massive Futures Starter (29 USD, trễ 10 phút). Nếu đã có tài khoản Interactive Brokers thì dùng CME L1. **Tổng khoảng 40 tới 69 USD/tháng.**

**Chọn thay thế rẻ nhất: Massive Options Starter, 29 USD/tháng.** Có sẵn greeks, IV và OI nên viết code nhanh hơn, nhưng trễ 15 phút và không có quote lịch sử. Hợp để dựng giao diện thử, không hợp cho trigger trong phiên.

**Khi cần trigger lệnh lớn:** nâng lên ThetaData Standard (80 USD) để có trades.

---

## 7. Phạm vi đề xuất cho bản clone

Tất cả nội dung mục này là [TK].

### 7.1 Danh sách tính năng theo ưu tiên

**Giai đoạn 1, MVP**

| # | Tính năng | Ghi chú |
|---|---|---|
| 1 | Nạp OI lúc 06:45 ET, nạp quote mỗi 15 tới 60 giây từ 09:30 tới 16:15 ET | Đo tốc độ thật rồi mới giảm chu kỳ. QuantDecay quảng cáo 2 giây, đừng đặt đó là mục tiêu ban đầu |
| 2 | Tính forward, IV, greeks | Mục 2.2 và 2.3 |
| 3 | GEX theo strike, lọc 0DTE / tất cả kỳ hạn, lọc ±1/2/5/10% | View chính |
| 4 | Levels: call wall, put wall, flip, chế độ gamma, expected move | Mục 3 |
| 5 | Quy đổi QQQ → NQ, SPY → ES | GLD → GC sau, vì nhiều bẫy hơn |
| 6 | **Trigger spot cắt call wall / put wall / flip** | Mục 8, vì người dùng muốn trigger |
| 7 | Lưu mọi snapshot từ ngày đầu | Để replay và hiệu chỉnh trigger |

**Giai đoạn 2**

- Replay một phiên, bước 1 tới 60 phút, một đồng hồ chung cho mọi view.
- DEX, VEX, CHEX theo strike.
- Trigger: wall dịch, flip dịch, net GEX đổi dấu.
- IV skew, term structure, bề mặt IV.
- OI Explorer: thay đổi OI so với hôm trước.
- GLD → GC. API key cho script riêng.

**Giai đoạn 3, cần dữ liệu trades**

- Tape quyền chọn, premium call và put, phân loại bên.
- Trigger lệnh lớn, premium dồn dập, IV và skew nhảy.
- Heat tracker: strike đổi GEX nhiều nhất trong 1/5/15/30 phút.
- Dark pool.

**Giai đoạn 4**

- Trade Plan và Session Bias, có chấm điểm lại sau phiên.
- Xuất sang TradingView và ATAS. MCP. Order flow futures.

**Không nên sao chép:** tên thương hiệu, logo, và các chỉ số độc quyền có tên riêng của trtrade1, SpotGamma, MenthorQ. Dùng tên chung và công thức công khai ở mục 3.

### 7.2 Kiến trúc gợi ý

```text
Nguồn quote/OI ─► Bộ thu ─► Kho snapshot thô (Parquet hoặc DuckDB)
                     │
Nguồn futures ───────┤
                     ▼
        Bộ tính: forward → IV → greeks → exposure → levels
                     │
        ┌────────────┼──────────────┐
        ▼            ▼              ▼
   Bảng levels   Bảng theo      Bộ trigger ─► Nhật ký sự kiện ─► Web / webhook
   mỗi phút      strike/phút    (mục 8)
        └────────────┴──► API /levels /gex /replay ──► Giao diện
```

Ước lượng dung lượng: một phiên 391 phút × 127 strike (±10% quanh 630, bước 1 USD) ≈ 50 nghìn dòng mỗi mã cho dữ liệu đã tính. Nhỏ, một máy cá nhân xử lý được.

### 7.3 Hình dạng JSON đề xuất

> **Đây là thiết kế của chúng ta.** Schema thật của trtrade1 không được công khai và chúng ta không biết nó.

Quy tắc chung: thời gian ISO 8601 có múi giờ, mọi con số có đơn vị trong `units`, giá trị không tính được là `null`, và luôn có `asof` cùng `stale`.

**GET /v1/levels?ticker=QQQ&expiry=all**

```json
{
  "ok": true,
  "ticker": "QQQ",
  "asof": "2026-12-14T10:30:00-05:00",
  "oi_date": "2026-12-11",
  "stale": false,
  "spot": 630.0,
  "expiry_filter": "all",
  "regime": "neutral",
  "net_gex": 36236970,
  "gross_gex": 963870000,
  "levels": {
    "call_wall": 640,
    "put_wall": 625,
    "gamma_flip": 627.4,
    "all_flips": [627.4],
    "strike_cumulative_flip": 638.7,
    "max_pain": 630,
    "expected_move": { "value": 6.6, "method": "iv_sqrt_t", "days": 1 }
  },
  "futures": {
    "symbol": "NQ",
    "contract": "NQH7",
    "model": "ratio",
    "ratio": 41.10,
    "ratio_asof": "2026-12-14T10:30:00-05:00",
    "call_wall": 26304.00,
    "put_wall": 25687.50,
    "gamma_flip": 25786.25
  },
  "method": {
    "weight": "oi",
    "dealer_sign": "long_call_short_put",
    "flip": "spot_grid_sticky_strike",
    "walls": "max_side_gex_beyond_spot"
  },
  "units": { "net_gex": "USD per 1% move" }
}
```

**GET /v1/gex?ticker=QQQ&greek=gamma&date=2026-12-10&minute=10:30**

```json
{
  "ok": true,
  "ticker": "QQQ",
  "greek": "gamma",
  "asof": "2026-12-10T10:30:00-05:00",
  "spot": 630.0,
  "units": "USD per 1% move",
  "totals": { "call": 500060000, "put": -463820000, "net": 36236970 },
  "strikes": [
    { "k": 625, "call": 50010000, "put": -150030000, "net": -100020000, "oi_call": 5000, "oi_put": 15000, "iv": 0.20 },
    { "k": 640, "call": 174640000, "put": -34930000, "net": 139710000, "oi_call": 20000, "oi_put": 4000, "iv": 0.20 }
  ],
  "quality": { "contracts_used": 10, "contracts_skipped": 0, "skip_reasons": {} }
}
```

`strikes` trong ví dụ được rút gọn. `greek` nhận `gamma`, `delta`, `vanna`, `charm`.

**GET /v1/replay?ticker=QQQ&date=2026-12-10&step=5**

Dùng dạng cột để giảm kích thước, vì danh sách strike lặp lại ở mọi khung:

```json
{
  "ok": true,
  "ticker": "QQQ",
  "date": "2026-12-10",
  "step_minutes": 5,
  "frames": 79,
  "strikes": [620, 625, 630, 635, 640],
  "t": ["09:30", "09:35"],
  "spot": [629.4, 630.0],
  "net_gex": [28100000, 36236970],
  "call_wall": [640, 640],
  "put_wall": [625, 625],
  "gamma_flip": [627.9, 627.4],
  "futures_ratio": [41.09, 41.10],
  "gex_by_strike": [
    [-70100000, -98800000, -12400000, 79200000, 130200000],
    [-74660000, -100020000, -10720000, 81920000, 139710000]
  ]
}
```

Các mảng `t`, `spot` và những mảng khác có độ dài bằng `frames`. Ví dụ chỉ hiện 2 khung. Số ở khung 09:30 là minh họa.

**Lỗi**

```json
{ "ok": false, "error": { "code": "NO_DATA", "message": "Không có snapshot cho phút này", "nearest": "10:29" } }
```

### 7.4 Câu hỏi mở cho người dùng

1. **Chỉ mình bạn dùng, hay sẽ mở cho người khác?** Câu trả lời quyết định gói dữ liệu và chi phí giấy phép.
2. Ngân sách dữ liệu mỗi tháng là bao nhiêu?
3. Bạn có tài khoản Interactive Brokers, Alpaca, ThetaData hoặc Massive chưa?
4. Trễ 15 phút có chấp nhận được trong giai đoạn đầu không, hay trigger phải thời gian thực?
5. Mã nào trước: QQQ và SPY, hay cần GLD ngay? Có cần SPX, NDX, IWM, DIA như QuantDecay không?
6. **"Trigger" với bạn là gì:** thông báo khi giá cắt mức, hay điều kiện để vào lệnh, hay cả hai?
7. Muốn nhận cảnh báo qua đâu: web, điện thoại, Telegram, Discord, webhook?
8. Chạy trên máy cá nhân hay máy chủ? ThetaData cần chương trình chạy kèm.
9. Giao diện tiếng Việt, tiếng Anh, hay cả hai?
10. Có tài khoản thành viên trtrade1 không? Nếu có key hợp lệ và điều khoản cho phép, có thể đối chiếu kết quả của mình với `/levels` của họ.

---

## 8. Thiết kế trigger / cảnh báo cho mức option

**Toàn bộ mục này là thiết kế của chúng ta [TK]**, trừ chỗ có dẫn nguồn. Các ngưỡng số là **giá trị khởi đầu**, phải hiệu chỉnh bằng dữ liệu replay. QuantDecay chỉ công bố rằng cảnh báo bắn khi spot cắt mức. Họ không công bố điều kiện chi tiết trên phần công khai.

### 8.1 Nhà cung cấp khác mô tả điều kiện thế nào

| Nguồn | Điều đã ghi trong tài liệu | Bài học |
|---|---|---|
| [FlashAlpha](https://flashalpha.com/docs/lab-api-alerts) | Bắn khi chuyển từ "không khớp" sang "khớp", theo từng mã. Lần đánh giá đầu chỉ lấy mốc, không gửi. Cooldown mặc định 60 phút, cho phép 5 tới 1,440 phút, tính theo rule. Sự kiện trong cooldown bị **bỏ**, không xếp hàng. Bắn 5 lần trong một ngày ET thì rule tự tạm dừng | Khung chống spam tốt nhất để học theo |
| FlashAlpha, mẫu có sẵn | `giá − call_wall > 0`, `giá − put_wall < 0`, chế độ gamma đổi, IV ATM vượt ngưỡng, giá trong 0.5% của mức hút 0DTE | Danh mục sự kiện cơ bản |
| [Unusual Whales](https://api.unusualwhales.com/docs/operations/PublicApi.AlertsController.create_config) | Cảnh báo giá có `repeat` và `rearm_ticks`. Sau khi bắn, chỉ nạp lại khi giá quay về bên trong mục tiêu ít nhất 2 tick, và **không dưới 0.1% của mục tiêu**. Tối đa một lần mỗi phút mỗi mục tiêu. Sau khi khởi động lại, chờ giá quay vào trong rồi mới bắn | Hysteresis có số cụ thể |
| [QuantWheel](https://quantwheel.com/how-to/gamma-flip-events) | Ba loại: flip, call wall, put wall. Flip chỉ báo khi giá gần mức flip, ngưỡng mặc định 1%. Wall báo strike cũ và mới. Họ thừa nhận mã dao động quanh flip có thể bắn nhiều lần | Tách "giá cắt" và "mức dịch" |
| [TradingView](https://www.tradingview.com/support/solutions/43000474415-differences-between-alert-frequencies/) | Các tần suất: một lần, mỗi nến, khi đóng nến, mỗi phút | "Khi đóng nến" là cách xác nhận người dùng đã quen |
| [Massive](https://massive.com/docs/rest/options/unusual-options-activity/unusual-trades) | Lệnh bất thường: premium ≥ 100,000 USD, **hoặc** ≥ 1,000 hợp đồng, **hoặc** lệnh quét liên sàn. Loại lệnh hủy và báo trễ | Ngưỡng khởi đầu cho lệnh lớn |
| [GEXBot](https://docs.gexbot.com/apidocs/classic/classic-chain/) | Strike đổi GEX nhiều nhất trong 1, 5, 10, 15, 30 phút | Khung thời gian cho trigger thay đổi |

### 8.2 Năm quy tắc chống bắn lặp

Áp dụng cho mọi trigger:

1. **Hysteresis (vùng đệm).** Coi là "ở trên" khi `S ≥ L + b`, "ở dưới" khi `S ≤ L − b`. Trong khoảng giữa thì **giữ nguyên trạng thái cũ**. Khởi đầu: `b = max(0.10% × L, 0.05 × expected_move_ngày)`.
2. **Xác nhận.** Giá phải ở bên mới liên tục 15 giây, hoặc nến 1 phút đóng ở bên mới. Cho người dùng chọn.
3. **Lấy mốc im lặng.** Lần đánh giá đầu tiên sau khi khởi động, sửa rule hoặc mất dữ liệu chỉ ghi trạng thái, không bắn.
4. **Cooldown.** Khởi đầu 10 phút, theo khóa `(rule, mã, loại mức, hướng)`. Sự kiện trong cooldown được ghi vào nhật ký với `suppressed: true`, không gửi bù.
5. **Trần mỗi phiên.** Khởi đầu 5 lần mỗi rule, sau đó tự tạm dừng tới phiên sau. Có tùy chọn "một lần mỗi phiên".

Cộng thêm ba cổng dữ liệu:

- **Dữ liệu cũ:** không đánh giá nếu quote cũ hơn 3 chu kỳ hoặc `stale = true`.
- **Giờ:** bỏ 5 phút đầu phiên với trigger dựa trên mức, vì quote còn rộng. Mặc định chỉ chạy 09:35 tới 16:00 ET.
- **Đổi OI:** khi OI mới nạp buổi sáng, mức sẽ nhảy. Phát một sự kiện `LEVELS_READY` cho cả ngày, không phát "wall dịch".

### 8.3 Máy trạng thái cho sự kiện cắt mức

```text
            S ≥ L+b giữ 15s                    
   BELOW ───────────────────► ABOVE   → phát CROSS_UP
     ▲                          │
     └──────────────────────────┘
            S ≤ L−b giữ 15s           → phát CROSS_DOWN

   UNKNOWN ──(lần đầu ra khỏi vùng đệm)──► BELOW hoặc ABOVE, không phát
```

```python
def step(st, t, S, L, b, hold=15, cooldown=600, cap=5):
    """st: dict trạng thái của một khóa (rule, mã, loại mức). Trả về hướng nếu bắn."""
    zone = "ABOVE" if S >= L + b else "BELOW" if S <= L - b else None
    if st.get("side") is None:                 # lấy mốc, im lặng
        if zone: st["side"] = zone
        return None
    if zone is None or zone == st["side"]:     # trong vùng đệm hoặc không đổi bên
        st["cand"] = None
        return None
    if st.get("cand") != zone:                 # bắt đầu xác nhận
        st["cand"], st["since"] = zone, t
    if t - st["since"] < hold:
        return None
    st["side"], st["cand"] = zone, None
    last = st.setdefault("last", {}).get(zone, float("-inf"))
    if t - last < cooldown or st.get("count", 0) >= cap:
        return None                            # ghi nhật ký suppressed=true ở lớp gọi
    st["last"][zone] = t
    st["count"] = st.get("count", 0) + 1
    return "CROSS_UP" if zone == "ABOVE" else "CROSS_DOWN"
```

**Kết quả mô phỏng.** Giá giả lập 1 giây, tiến tới mức 640, dao động quanh đó khoảng ±0.56 trong gần 30 phút, rồi bứt lên hẳn:

| Cấu hình | Số lần bắn |
|---|---|
| So sánh đơn giản giá với mức | 97 |
| Đệm 0.32 (0.05%), giữ 15 giây | 5 |
| Đệm 0.64 (0.10%), giữ 15 giây | **1** |

Đây là dữ liệu giả lập để minh họa cơ chế, không phải thống kê thị trường. Cái giá phải trả là bắn muộn hơn: lần bắn duy nhất xảy ra khi giá đã vượt mức khoảng 0.64.

### 8.4 Mức cũng di chuyển: tách nguyên nhân

`S − L` có thể đổi dấu vì **giá** chạy, hoặc vì **mức** nhảy qua giá. Hai chuyện này khác nghĩa và phải báo khác nhau.

- Lưu `level_version` và giá trị mức dùng để so sánh.
- Khi trạng thái đổi, so `|ΔS|` với `|ΔL|` trong khoảng từ lúc còn ở bên cũ.
- Nếu `|ΔS| ≥ |ΔL|` thì `cause = "price"`, ngược lại `cause = "level"`.
- Mặc định chỉ gửi thông báo cắt mức khi `cause = "price"`. Trường hợp kia đi vào nhóm "mức dịch".

### 8.5 Danh mục sự kiện

Ký hiệu: `EM` là expected move một ngày, "snapshot" là một chu kỳ tính lại chain.

**Nhóm A. Giá và mức (MVP)**

| Sự kiện | Điều kiện chính xác | Chống lặp riêng |
|---|---|---|
| `SPOT_CROSS_CALL_WALL` | Máy trạng thái 8.3 với L = call wall, chỉ hướng lên. Kèm `cause = price` | Đóng băng L: dùng call wall **trước** khi giá cắt, vì theo định nghĩa mục 3.5 call wall luôn ≥ giá và sẽ nhảy sang strike cao hơn ngay khi giá vượt qua |
| `SPOT_CROSS_PUT_WALL` | Như trên với put wall, chỉ hướng xuống | Như trên |
| `SPOT_CROSS_FLIP` | Máy trạng thái 8.3 với L = gamma flip, cả hai hướng | Chỉ chạy khi có đúng một flip trong ±2% quanh giá. Có nhiều flip thì hạ mức ưu tiên |
| `APPROACH_LEVEL` | `|S − L| ≤ 0.25 × EM`, và trước đó đã cách xa hơn `0.50 × EM` | Một lần mỗi mức mỗi phiên |

**Ghi chú quan trọng về đóng băng mức.** Nếu mỗi snapshot đều so giá với call wall mới nhất, điều kiện `S > call_wall` gần như **không bao giờ đúng**, vì wall được chọn trong các strike từ giá trở lên. Phải giữ một `reference_level`, chỉ cập nhật khi giá còn ở bên cũ và mức mới đã ổn định 3 snapshot.

**Nhóm B. Mức dịch chuyển (giai đoạn 2)**

| Sự kiện | Điều kiện chính xác | Chống lặp riêng |
|---|---|---|
| `WALL_MOVED` | Strike của wall khác mốc trong 3 snapshot liên tiếp, **và** GEX ở strike mới lớn hơn strike cũ ít nhất 10%, **và** không phải do giá vượt qua wall cũ | Mốc cập nhật sau khi bắn. Biên 10% ngăn hai strike gần bằng nhau đổi chỗ qua lại |
| `FLIP_MOVED` | `|flip − flip_mốc| ≥ max(0.25% × S, 0.25 × EM)` trong 3 snapshot | Mốc cập nhật sau khi bắn |
| `FLIP_LOST` / `FLIP_FOUND` | Flip chuyển giữa `null` và có giá trị trong 5 snapshot | Một lần mỗi chiều mỗi phiên |

**Nhóm C. Chế độ gamma (giai đoạn 2)**

| Sự kiện | Điều kiện chính xác | Chống lặp riêng |
|---|---|---|
| `NET_GEX_SIGN_CHANGE` | Đặt `x = net / gross`. Dương khi `x ≥ +5%`, âm khi `x ≤ −5%`, giữa là trung tính. Bắn khi chuyển từ dương sang âm hoặc ngược lại, giữ 3 snapshot | Vùng chết ±5%. Đi vào vùng trung tính không bắn. Ví dụ ở mục 3.3 có `x = 3.8%`, tức trung tính |

Chạy riêng cho 0DTE và cho tất cả kỳ hạn, vì hai con số có thể trái dấu. `SPOT_CROSS_FLIP` và `NET_GEX_SIGN_CHANGE` thường xảy ra cùng lúc khi flip tính theo cách B. Gộp thành một thông báo nếu cách nhau dưới 2 phút.

**Nhóm D. Lệnh bất thường (giai đoạn 3, cần trades)**

| Sự kiện | Điều kiện chính xác | Chống lặp riêng |
|---|---|---|
| `UNUSUAL_PRINT` | `premium = giá × size × 100`. Bắn khi `premium ≥ max(100,000 USD, phân vị 99.5 của 20 phiên)` cho cùng mã và nhóm DTE, **hoặc** `size > OI` của hợp đồng và `size ≥ 1,000` | Gộp các khớp cùng hợp đồng, cùng bên trong 1 giây thành một sự kiện. Cooldown 60 giây mỗi hợp đồng, cộng dồn số lần |
| `PREMIUM_BURST` | Premium ròng (ask trừ bid) trong 5 phút có z-score ≥ 3 so với cùng khung giờ của 20 phiên | 15 phút mỗi mã, mỗi hướng |

SPY và QQQ có thanh khoản rất cao nên ngưỡng 100,000 USD cố định sẽ quá nhiều. Đó là lý do dùng phân vị.

Phân loại bên: giá ≥ ask là "ask", ≤ bid là "bid", còn lại là "mid", dùng NBBO **ngay trước** lệnh. Loại lệnh hủy và báo trễ. Gắn cờ lệnh nhiều chân, vì một chân của spread không nói lên hướng.

**Nhóm E. IV và skew (giai đoạn 3)**

| Sự kiện | Điều kiện chính xác | Chống lặp riêng |
|---|---|---|
| `IV_JUMP` | IV ATM kỳ hạn cố định 7 ngày (nội suy) đổi trong 15 phút ≥ `max(1.5 điểm vol, 3 độ lệch chuẩn cùng khung giờ)` | 30 phút, mỗi hướng |
| `SKEW_SHIFT` | `RR25 = IV(put 25Δ) − IV(call 25Δ)`. Đổi so với đầu phiên ≥ 1.0 điểm vol **và** z-score ≥ 3 | 60 phút, mỗi hướng |

Dùng kỳ hạn cố định thay vì 0DTE, vì IV 0DTE trôi tự nhiên theo giờ. Bỏ 30 phút cuối phiên. Bỏ snapshot có spread ATM rộng bất thường.

**Nhóm F. Hệ thống**

`DATA_STALE` khi nguồn ngừng cập nhật quá 3 chu kỳ, `DATA_RECOVERED` khi có lại. Người dùng cần biết im lặng là do thị trường yên hay do hệ thống hỏng.

### 8.6 Hình dạng rule và sự kiện

Thiết kế của chúng ta:

```json
{
  "id": "rule_01",
  "name": "QQQ thủng put wall",
  "ticker": "QQQ",
  "event": "SPOT_CROSS_PUT_WALL",
  "expiry_filter": "all",
  "params": { "buffer_pct": 0.10, "buffer_em": 0.05, "confirm": { "mode": "seconds", "value": 15 } },
  "limits": { "cooldown_s": 600, "max_per_session": 5, "once_per_session": false },
  "session": { "start": "09:35", "end": "16:00", "tz": "America/New_York" },
  "channels": ["web"],
  "enabled": true
}
```

```json
{
  "event_id": "QQQ:rule_01:2026-12-14:DOWN:1",
  "event": "SPOT_CROSS_PUT_WALL",
  "fired_at": "2026-12-14T11:42:15-05:00",
  "direction": "DOWN",
  "cause": "price",
  "spot": 624.3,
  "level": { "type": "put_wall", "value": 625, "version": 118, "asof": "2026-12-14T11:41:30-05:00" },
  "futures": { "symbol": "NQ", "ratio": 41.10, "level": 25687.50 },
  "context": { "regime": "negative", "net_gex": -81200000, "gamma_flip": 627.4 },
  "suppressed": false
}
```

- `event_id` cố định để bên nhận bỏ qua bản gửi trùng khi webhook gửi lại.
- Webhook ký HMAC, thử lại có giãn cách.
- Lưu trạng thái máy vào đĩa. Sau khi khởi động lại, nếu trạng thái cũ hơn 5 phút thì lấy mốc lại trong im lặng.
- Nội dung thông báo chỉ nêu sự kiện và số liệu. Không viết "mua" hay "bán".

### 8.7 Hiệu chỉnh và kiểm thử

1. **Chạy trigger trên dữ liệu replay** ít nhất 60 phiên trước khi bật thật.
2. Đo cho mỗi trigger: số lần bắn mỗi phiên, tỉ lệ đảo chiều trong 5 phút, độ trễ so với lúc giá chạm mức.
3. Mục tiêu khởi đầu: dưới 3 lần mỗi mức mỗi phiên, và dưới 20% đảo chiều trong 5 phút.
4. **Không nhìn trước:** chỉ dùng OI và mức đã có tại đúng phút đó.
5. Ca kiểm thử bắt buộc: khởi động khi giá đã vượt mức, giá dao động quanh mức, mức nhảy qua giá, flip là `null`, dữ liệu ngắt giữa chừng, call wall nhảy strike khi giá vượt, ngày nghỉ sớm, ngày đổi giờ.

---

## 9. Những gì không đọc được hoặc chưa xác nhận

| Mục | Tình trạng |
|---|---|
| Schema API thật của trtrade1 | Không công khai, cần key |
| Điều kiện trigger của QuantDecay | Sau đăng nhập, không đọc. Phần trang chủ do phiên điều phối đọc |
| [SpotGamma](https://spotgamma.com) và trang hỗ trợ | Trả 403 với truy cập tự động. Dùng bài của TrendSpider thay thế |
| [OCC](https://www.theocc.com), [CME](https://www.cmegroup.com), trang API của IBKR Campus | Trả 403. Thông số ES và GC dựa trên trí nhớ |
| Giá GEXBot, SpotGamma, MenthorQ, Cboe DataShop | Chưa xác nhận |
| Trang GLD chính thức | Trả 404 khi đọc trực tiếp. Phí 0.40% lấy từ kết quả tìm kiếm |
| Lịch đáo hạn GLD hiện tại | Dữ liệu dự án cho thấy có mỗi ngày giao dịch. Thông báo chính thức tìm được chỉ tới thứ Tư (2023) và hồ sơ đề xuất thứ Hai (2024) |
| Interactive Brokers: greeks, OI, lịch sử hợp đồng hết hạn | Dựa trên trí nhớ |
| Mức đã tính có bị coi là phân phối lại dữ liệu OPRA không | Chưa rõ, cần hỏi nhà cung cấp |
| Bài gốc của Dim, Eraker, Vilkov | Chỉ đọc tóm tắt seminar |
| Tốc độ thật của ThetaData khi lấy cả chain QQQ/SPY | Chưa đo, cần tài khoản |
