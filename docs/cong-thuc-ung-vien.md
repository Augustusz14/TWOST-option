# Công thức ứng viên để dò số liệu Quantdecay

Ngày đọc nguồn: **21/12/2026**. Mốc số liệu: QQQ, khoảng 10:34 New York, spot 675.48. Tài liệu nền: [tai-lieu-option.md](tai-lieu-option.md). Bản cho máy đọc, cùng ID: [cong-thuc-ung-vien.json](cong-thuc-ung-vien.json).

**Không nguồn nào đọc được nói Quantdecay tính thế nào.** Công thức dưới đây lấy từ nền tảng khác, từ mã nguồn mở, hoặc do tôi suy ra. Xếp hạng là phán đoán của tôi, chưa chạy thử công thức nào trên chain thật. Đây không phải lời khuyên giao dịch.

| Nhãn | Nghĩa |
|---|---|
| [NGUỒN] | Trang được dẫn ghi rõ |
| [SUY LUẬN] | Tôi suy ra, không trang nào ghi |

## 0. Nên thử theo thứ tự này

| # | Đại lượng | Ứng viên đầu | Phép thử rẻ để loại nhanh |
|---|---|---|---|
| 1 | Dealer balance | DB-1, rồi DB-2 | Tỉ số dương/âm phải bằng 20.20 / 15.05 = **1.342**. Tỉ số này không phụ thuộc đơn vị |
| 2 | Gamma flip | **FLIP-1**: đổi dấu giữa hai strike kề nhau | All: cần `G674 < 0 < G675` và `G675 / \|G674\| ≈ 0.12`. 0DTE: cần `G675 < 0 < G676` và `G676 / \|G675\| ≈ 0.43` (`G` là GEX ròng của strike, mục Ký hiệu) |
| 3 | IV 0DTE | **T-1**: phút lịch tới sau 16:00 (khoảng 17:00 đến 17:45) | Giải "giờ đáo hạn ngầm" tại nhiều phút (mục 5) |
| 4 | GWAP | **GWAP-1**: giá trung bình từ giờ mở, trọng số gamma khớp | Điểm đầu có bằng giá mở không, và đường có ra ngoài biên độ ngày không (mục 2) |
| 5 | Wall | **WALL-1**: GEX ròng theo strike | 650 và 640 phải đứng thứ 2 và 3 phía âm, 685 và 700 thứ 2 và 3 phía dương |

Hai thứ nên sửa **trước** khi quét công thức, vì chúng làm lệch mọi kết quả (đọc từ mã hiện tại, tôi không sửa):

1. `server/gex.py:16`: "all" chỉ gồm **18 kỳ** gần nhất. Nếu bộ dò cũng vậy, thử lại flip all với toàn bộ kỳ đáo hạn.
2. `server/gex.py:36-49`: IV là smile phía OTM nội suy, dùng chung cho call và put. Trang Quantdecay (theo đề bài) nói giải IV **từ mid của từng hợp đồng**. Thử cả `iv_mode = per_contract`.

## Ký hiệu dùng chung

```text
Hợp đồng i: strike K, phi = +1 (call) hoặc -1 (put), kỳ e, OI, V (khối lượng tích lũy tới t), IV s_i, T_i (năm)
S          = spot tại thời điểm t
gamma_i(x) = n(d1) / (x * s_i * sqrt(T_i)),  d1 = [ln(x/K) + (r - q + s_i^2/2) T_i] / (s_i * sqrt(T_i))
             (mã hiện tại dùng bản forward: x * F_e/S thay cho x bên trong d1)
w_i        = trọng số hợp đồng: OI | OI + V | V | OI đã điều chỉnh (mục 6)
g_i(x)     = gamma_i(x) * w_i * 100 * x^2 * 0.01        (USD mỗi 1%, không dấu)
C_K, P_K   = tổng g_i(S) của call, của put tại strike K  (cả hai dương)
G_K        = C_K - P_K                                   (GEX ròng của strike)
E          = tập kỳ đáo hạn: {0DTE} hoặc {tất cả}
iv_mode    = per_contract (mid của chính hợp đồng) | otm_shared (như mã hiện tại)
```

## 1. Gamma flip

Cần khớp: all 674.89, 0DTE 675.70. Đồ thị của họ: 675.66 lúc khoảng 10:22, 675.63 trong khoảng 10:20 đến 10:33.

| ID | Ưu tiên | Cách tính | Ai ghi | Khả năng khớp và lý do |
|---|---|---|---|---|
| FLIP-1 | 1 | Đổi dấu của `G_K` giữa hai strike kề nhau, nội suy tuyến tính, lấy điểm gần spot nhất | [NGUỒN] [FlashAlpha](https://flashalpha.com/concepts/gamma-flip). [Mã mẫu của họ](https://github.com/FlashAlpha-lab/gex-explained) lấy điểm đổi dấu **đầu tiên** từ strike thấp | **Cao** [SUY LUẬN]. Số lẻ nằm giữa hai strike sát spot; 674.89 ngay trên put support 674. Giải thích được vì sao all không ra 671. Cần đúng hai điều kiện ở mục 0 |
| FLIP-2 | 2 | Định giá lại gamma khi spot giả định thay đổi, tìm `x` có tổng GEX = 0 | [NGUỒN] [SpotGamma](https://spotgamma.com/gamma-exposure-gex/), [Perfiliev](https://perfiliev.com/blog/how-to-calculate-gamma-exposure-and-zero-gamma-level/), [Gex-Multi](https://github.com/itsfabtrading/Gex-Multi), [gamma-seed](https://github.com/Timonkru/gamma-seed), [AyourElwazani97/gamma](https://github.com/AyourElwazani97/gamma), [datanalyste](https://www.tradingview.com/script/TfBS3GjM-GEX-Levels-Dealer-Gamma-Exposure/) | **Trung bình** cho 0DTE (đang ra 675.4), **thấp** cho all (đang ra 671). Đáng quét lại theo tham số bên dưới |
| FLIP-3 | 3 | Cộng dồn `G_K` từ strike thấp nhất, nội suy chỗ tổng đổi dấu | [NGUỒN] [Massive](https://massive.com/docs/rest/options/exposure/underlying), [Gamma Sonar](https://gammasonar.com/academy/guide.html). [Unusual Whales](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.gex_levels) ghi nội suy giữa hai strike, gọi đây là điểm cắt cộng dồn | **Thấp đến trung bình**. Phụ thuộc cả chain, có thể rất xa spot hoặc không có (chính Unusual Whales cảnh báo) |
| FLIP-4 | 4 | Strike tại đáy của đường cộng dồn (kiểu HVL) | [NGUỒN] [MenthorQ](https://menthorq.com/academy/gamma-levels/lessons/understanding-gamma-levels/) mô tả HVL là chỗ đường cộng dồn đổi độ dốc | **Loại** cho số lẻ: chỉ ra được strike nguyên. [SUY LUẬN] "đổi độ dốc" tương đương `G_K` đổi dấu, tức ủng hộ FLIP-1 |

```text
FLIP-1: với mọi cặp strike kề nhau (a, b) có w > 0, nếu G_a * G_b < 0:
            x = a + (b - a) * |G_a| / (|G_a| + |G_b|)
        trả x gần S nhất.
        Quét: w in {OI, OI+V, V}; iv_mode; pick in {nearest_spot, first_from_low};
              chiều in {bất kỳ, chỉ âm sang dương}; E

FLIP-2: F(x) = tổng phi_i * gamma_i(x) * w_i * 100 * x^2 * 0.01, trên lưới đều S*(1 -/+ band), n điểm
        nội suy tuyến tính giữa hai điểm đổi dấu, lấy điểm gần S nhất (Perfiliev lấy điểm đầu tiên)
        Quét: (band, n) in {(0.04, 81) hiện tại, (0.20, 60) Perfiliev và Gex-Multi, (0.10, 201), (0.20, 900)}
              kỳ: tất cả | DTE <= 7 | DTE <= 45 | bỏ kỳ gần nhất | bỏ tháng kế tiếp (thứ Sáu thứ 3)
              cửa sổ strike: tất cả | +/-2% | +/-5% | +/-10%
              iv khi x đổi: giữ theo strike (các nguồn đọc được) | giữ theo moneyness [SUY LUẬN]
              T: mục 5 (T ảnh hưởng cả gamma, không chỉ IV)

FLIP-3: H(K) = tổng G_k với k <= K;  nội suy như FLIP-1 trên H, lấy điểm gần S nhất; không có thì null
        Quét: cửa sổ strike; chiều cộng thấp->cao | cao->thấp; w
```

Đơn vị cả bốn cách: giá QQQ.

[SUY LUẬN] Với FLIP-1 và chỉ OI, flip gần như đứng yên khi spot chạy (khoảng -0.01 điểm mỗi 1 điểm spot, ước lượng lúc 10:18 với IV 27%). Nếu chuỗi ghi được dao động nhiều hơn vậy trong khi spot ít đổi, trọng số có chứa khối lượng.

## 2. GWAP

Cần khớp: đường bắt đầu gần 679 lúc mở cửa, xuống khoảng 675.7 đến 676 lúc 10:15, bám giá lỏng.

**Không tìm được nguồn nào định nghĩa đường GWAP trong phiên.** Chỉ [Gamma Sonar](https://gammasonar.com/learn/how-to-read-gex-chart.html) mô tả một mức tên GVWAP: trung bình strike, trọng số GEX và OI, không ghi công thức. Trang [TradingView "GWAP"](https://vn.tradingview.com/script/9yVhO03o-GWAP-Gamma-Weighted-Average-Price) chỉ là trung bình giá suy giảm theo cấp số nhân, "gamma" ở đó không phải greek.

| ID | Ưu tiên | Cách tính | Ai ghi | Khả năng khớp và lý do |
|---|---|---|---|---|
| GWAP-1 | 1 | Giá QQQ trung bình **từ 09:30**, mỗi nến có trọng số = gamma khớp trong nến | [SUY LUẬN], tương tự VWAP | **Cao nhất**: tên là "average price", bắt đầu đúng ở giá mở, bám giá lỏng |
| GWAP-2 | 2 | Trọng tâm **strike** tại từng thời điểm, trọng số gamma | [NGUỒN] Gamma Sonar (GVWAP, với OI). Mã hiện tại là biến thể khối lượng 0DTE | **Trung bình**. Hợp nếu đường có lúc nằm ngoài biên độ giá đã đi |
| GWAP-3 | 2 | Trung bình **strike** cộng dồn từ 09:30, trọng số gamma khớp | [SUY LUẬN]. Gamma Sonar có "PULSE" là trung bình strike theo khối lượng mua, không nhân gamma | **Trung bình** |
| GWAP-4 | 4 | Giá trung bình từ 09:30, trọng số = độ lớn tổng GEX, không dùng khối lượng | [SUY LUẬN] | **Thấp** |
| GWAP-5 | 5 | EWMA của giá | [NGUỒN] TradingView (EdgeTools) | **Loại**: không dùng dữ liệu quyền chọn |

```text
Nến b dài 1 phút từ 09:30; P_b = (H+L+C)/3 (thử thêm close); dV_ib = khối lượng hợp đồng i trong nến b
GWAP-1: W_b = tổng_{i thuộc E} dV_ib * gamma_i(P_b)        (call và put cộng, không dấu)
        GWAP(t) = tổng_{b<=t} P_b W_b / tổng_{b<=t} W_b
        Quét: E; nhân thêm 100*P_b^2*0.01 hay không; nến 1 hoặc 5 phút
GWAP-2: M_K = C_K + P_K (thử |G_K|);  GWAP(t) = tổng K M_K / tổng M_K
        Quét: w in {OI, V, OI+V}; E; cửa sổ strike
GWAP-3: GWAP(t) = tổng_{b<=t} tổng_i K_i dV_ib gamma_i(P_b) / tổng_{b<=t} tổng_i dV_ib gamma_i(P_b)
GWAP-4: W_b = |tổng_i phi_i g_i(P_b)|;  GWAP(t) như GWAP-1
```

Đơn vị: giá QQQ. Bản có dấu (put âm) làm mẫu số có thể gần 0, nên tôi không đề xuất.

**Ba phép thử phân biệt** [SUY LUẬN], dùng chuỗi ghi được:

1. Đường neo theo giá (GWAP-1, 4): điểm đầu bằng giá nến đầu tiên.
2. Đường neo theo giá không bao giờ ra ngoài khoảng thấp nhất đến cao nhất kể từ 09:30. Ra ngoài một lần là loại.
3. Đường cộng dồn (GWAP-1, 3, 4) càng về chiều càng "ì". GWAP-2 phản ứng như nhau cả ngày.

## 3. Wall

Cần khớp: call resistance 680, put support 674 (all và 0DTE); gamma wall 680 (all), 674 (0DTE); call wall 2/3 là 685, 700; put wall 2/3 là 650, 640.

| ID | Ưu tiên | Cách tính | Ai ghi | Khả năng khớp và lý do |
|---|---|---|---|---|
| WALL-1 | 1 | Xếp hạng theo `G_K`: dương lớn nhất là kháng cự, âm nhất là hỗ trợ | [NGUỒN] [MenthorQ](https://menthorq.com/academy/gamma-levels/lessons/understanding-gamma-levels/) ("net call/put gamma", mức phụ xếp theo net gamma), [GEXBot](https://docs.gexbot.com/apidocs/classic/classic-chain/) (strike dương nhất và âm nhất) | **Cao**. Tên gọi trùng MenthorQ. [SUY LUẬN] 675 không nằm trong put wall dù thường nhiều OI, hợp với `G675 > 0`, đúng điều kiện FLIP-1 cần |
| WALL-2 | 2 | Một phía: xếp `C_K` và `P_K` riêng | [NGUỒN] [Massive](https://massive.com/docs/rest/options/exposure/underlying) (call ở strike >= giá, put <= giá), [FlashAlpha](https://flashalpha.com/concepts/call-wall) (mọi strike) | **Trung bình**. Theo cách này 675 dễ lọt vào put wall |
| WALL-3 | 3 | Xếp theo OI thuần | [SUY LUẬN] | **Trung bình cho mức 2/3**: 700, 650, 640 là strike tròn xa giá, OI thường dồn ở đó |

```text
WALL-1: R1,R2,R3 = ba strike có G_K > 0 lớn nhất;  S1,S2,S3 = ba strike có G_K < 0 nhỏ nhất
        Quét: side in {không lọc, call K >= S và put K <= S (mã hiện tại)}; cửa sổ strike (ít nhất +/-5.3% thì 640 mới còn);
              w; E cho mức 2/3; bỏ strike sát mức 1 hay không
WALL-2: như trên với C_K cho kháng cự, P_K cho hỗ trợ
WALL-3: như trên với tổng OI call, tổng OI put
```

Gamma wall:

| ID | Ưu tiên | Cách tính | Ai ghi | Khả năng khớp |
|---|---|---|---|---|
| GW-1 | 1 | `argmax \|G_K\|` | [NGUỒN] Unusual Whales gọi là "gamma magnet" | **Cao**: cho phép 0DTE ra 674 (put) và all ra 680 (call) |
| GW-2 | 1 | `argmax (C_K + P_K)` | [NGUỒN] [Gex-Multi](https://github.com/itsfabtrading/Gex-Multi) (magnet) | **Cao**. Khác GW-1 ở strike có cả call và put lớn, ví dụ 675 |
| GW-3 | 4 | `argmax G_K` (chỉ phía dương) | [SUY LUẬN] | **Loại**: 0DTE sẽ trùng call resistance 680, không phải 674 |

Đơn vị: strike.

## 4. Dealer balance (+20.20B / -15.05B)

Không nguồn nào đọc được dùng tên "dealer balance". Tổng ròng là +5.15B, tổng gộp 35.25B.

| ID | Ưu tiên | Cách cộng | Ai ghi | Khả năng khớp |
|---|---|---|---|---|
| DB-1 | 1 | Dương = tổng GEX call, âm = tổng GEX put | [NGUỒN] [Massive](https://massive.com/docs/rest/options/exposure/underlying) trả riêng hai tổng này | **Cao** |
| DB-2 | 1 | Cộng ròng theo strike trước, rồi tách `G_K > 0` và `G_K < 0` | [SUY LUẬN] | **Cao**. Luôn cho cùng số ròng với DB-1 nhưng hai vế nhỏ hơn |
| DB-3 | 3 | Delta exposure call và put thay vì gamma | [NGUỒN] công thức DEX của Massive; gán vào tên này là [SUY LUẬN] | **Thấp đến trung bình** |
| DB-4 | 4 | Cộng ròng theo từng kỳ đáo hạn rồi tách dương âm | [SUY LUẬN] | **Thấp** |

```text
DB-1: (+tổng_K C_K, -tổng_K P_K)
DB-2: (tổng G_K với G_K > 0,  tổng G_K với G_K < 0)
DB-3: DEX_i = delta_i * w_i * 100 * S (delta put âm); (tổng DEX call, tổng DEX put)
DB-4: N_e = tổng GEX ròng của kỳ e; (tổng N_e dương, tổng N_e âm)
```

| Đơn vị | Hệ số mỗi hợp đồng | So với "mỗi 1%" tại S = 675.48 | Ai ghi |
|---|---|---|---|
| USD mỗi 1% (thử trước) | `gamma*w*100*S^2*0.01` | 1 | Massive, Unusual Whales, SpotGamma, Perfiliev |
| USD mỗi 1 USD | `gamma*w*100*S` | chia 6.75 | [Trang call wall của FlashAlpha](https://flashalpha.com/concepts/call-wall) viết công thức không có 0.01 |
| USD, không nhân 0.01 | `gamma*w*100*S^2` | nhân 100 | Công thức GEX trực tiếp của [FlashAlpha](https://flashalpha.com/articles/effective-open-interest-methodology-live-gex-from-flow) viết như vậy |
| Cổ phần mỗi 1 USD | `gamma*w*100` | chia 4,563 | [SqueezeMetrics](https://squeezemetrics.com/monitor/download/pdf/white_paper.pdf) |

Cách làm: tìm cách cộng ra tỉ số 1.342 (thử `w` = OI và OI+V, `E` = tất cả và 0DTE), rồi mới chọn đơn vị theo độ lớn.

## 5. Thời gian đến đáo hạn của 0DTE

Họ hiện khoảng 24.5% lúc 10:18, ta giải ra 27 đến 28%. Với quyền chọn ATM, `IV * sqrt(T)` gần như cố định theo giá, nên `IV_mới = IV_cũ * sqrt(T_cũ / T_mới)`. Muốn từ 27–28 xuống 24.5 thì `T` phải dài hơn **1.21 đến 1.31 lần**.

Bảng tính bằng Python cho 10:18, `T_cũ` = 342 phút / 525,600:

| ID | Ưu tiên | Quy ước `T` | Lần | Từ 27% | Từ 28% | Ai ghi |
|---|---|---|---|---|---|---|
| T-1 | 1 | Phút lịch tới **17:30** / 525,600 | 1.263 | **24.0** | **24.9** | [SUY LUẬN]. 17:30 là [hạn quyết định thực hiện quyền thông thường](https://www.finra.org/rules-guidance/notices/information-notice-20261116) [NGUỒN], nhưng không nền tảng nào ghi dùng nó để tính IV |
| T-1 | 1 | Phút lịch tới 17:00 / 525,600 | 1.175 | 24.9 | 25.8 | [SUY LUẬN] |
| T-2 | 2 | Phút tới 16:00 / (252 × 1,440) | 1.448 | 22.4 | 23.3 | [SUY LUẬN]. Chỉ khớp nếu số gốc khoảng 29.5% |
| T-3 | 4 | Phút lịch tới 16:15 / 525,600 | 1.044 | 26.4 | 27.4 | [SUY LUẬN]; 16:15 là giờ đóng giao dịch quyền chọn QQQ. Thiếu |
| T-4 | 3 | Phút lịch tới 16:00 / 525,600 (đang dùng) | 1.000 | 27.0 | 28.0 | [NGUỒN] [Cboe VIX](https://cdn.cboe.com/resources/indices/Cboe_Volatility_Index_Mathematics_Methodology.pdf) dùng phút / 525,600. [Public](https://public.com/api/docs/additional-info/greeks) dùng ngày lịch / 365.25, sàn khoảng 63 giây, không ghi giờ |
| T-5 | 5 | Phút giao dịch tới 16:00 / (252 × 405) | 5.15 | 11.9 | 12.3 | [NGUỒN] [Cboe VIX1D](https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_1-Day_Volatility_Index.pdf), giữ giá trị cuối khi còn dưới 60 phút. **Loại** |
| T-6 | 5 | Số ngày làm việc / 262, sàn 1/262 | 5.87 | 11.2 | 11.6 | [NGUỒN] Perfiliev, Gex-Multi. **Loại cho IV**, nhưng vẫn thử cho gamma trong FLIP-2 |
| T-7 | 5 | Đêm 30%, giờ giao dịch 70% (chia đều trong phiên, bỏ hình chữ U) / 365 | 2.59 | 16.8 | 17.4 | [NGUỒN] [Moontower](https://moontowermeta.com/pricing-0dtes/) cho tỉ lệ 30/70; chia đều là đơn giản hóa của tôi. **Loại** |

**Phép thử quyết định** [SUY LUẬN]. Lấy cùng mid, cùng phút, rồi với mỗi phút `t` có số của họ `IV_q` và số của ta `IV_c` (theo T-4):

```text
R(t)     = (IV_c / IV_q)^2
E_ngầm(t) = t + R(t) * (16:00 - t)        (giờ đáo hạn ngầm)

E_ngầm gần như không đổi cả ngày  -> phút lịch, đáo hạn lúc E_ngầm (T-1)
R gần như không đổi cả ngày       -> khác mẫu số năm (R = 1.448 là 252 x 1,440: T-2)
```

Đo thêm vào buổi chiều thì hai giả thuyết tách rõ: với giờ đáo hạn 17:30, `R` là 1.26 lúc 10:18 nhưng 2.5 lúc 15:00.

**Một nguyên nhân khác phải loại trước** (ID IV-1, ưu tiên 2, [SUY LUẬN]). Nếu họ lấy IV một phía (chỉ call hoặc chỉ put) trên spot không khớp forward, thì lúc 10:18 mỗi 1 điểm lệch làm IV đổi khoảng 7 điểm vol. Chỉ cần lệch 0.4 điểm giá là đủ tạo khoảng cách 3 điểm vol. Hãy giải riêng IV call, IV put, trung bình hai phía, với spot và với forward parity, ở strike gần spot nhất và nội suy tại spot.

## 6. Điều chỉnh OI trong phiên

| ID | Ưu tiên | Công thức `w_i` | Ai ghi | Cần dữ liệu |
|---|---|---|---|---|
| OI-0 | 1 | `OI` | [NGUỒN] Massive, SqueezeMetrics, phần lớn mã nguồn mở | OI |
| OI-1 | 2 | `OI + V` | [NGUỒN] [Edge-GEX-Lab](https://github.com/simonro/Edge-GEX-Lab) cho bật tùy chọn này. [GEXBot](https://docs.gexbot.com/apidocs/classic/classic-chain/) công bố thêm bản GEX theo khối lượng (không ghi công thức) | Khối lượng |
| OI-2 | 3 | `max(0, OI + 0.43 × tổng(size × s))`, `s` = +1 mua, -1 bán, 0 giữa | [NGUỒN] [FlashAlpha](https://flashalpha.com/articles/effective-open-interest-methodology-live-gex-from-flow). Trang tài liệu và bài viết của họ phân loại bên hơi khác nhau | Từng lệnh khớp |
| OI-3 | 3 | Vị thế dealer = `V_bid - V_ask` cho cả call lẫn put (khách mua ở ask thì dealer bán) | [NGUỒN] [Unusual Whales](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.spot_exposures_by_strike) mô tả dấu; mức flip và wall của họ [mặc định dùng cách này](https://api.unusualwhales.com/docs/operations/PublicApi.TickerController.gex_levels) | Khối lượng theo bên |

Đơn vị: số hợp đồng. Yahoo không cho từng lệnh khớp, nên OI-2 và OI-3 chưa thử được với nguồn hiện tại. OI-3 thay cả quy ước "call dương, put âm".

## 7. Không đọc được hoặc chưa xác nhận

| Nguồn | Tình trạng |
|---|---|
| SpotGamma: hai bài hỗ trợ và trang Bloomberg | 403. Chỉ đọc hai trang công khai |
| [Barchart QQQ gamma exposure](https://www.barchart.com/etfs-funds/quotes/QQQ/gamma-exposure) | Trả trang rỗng |
| useThinkScript (chủ đề GWAP), MarketsWiki (GWAP) | 403. **Đây là hai nơi có thể định nghĩa GWAP mà tôi chưa thấy** |
| MenthorQ, PDF đào tạo Gamma Levels | Quá 10 MB |
| Interactive Brokers, FAQ cách tính volatility | 403 |
| floe, whitepaper | 404 |
| ORATS | Trang định nghĩa không nói cách tính ngày đáo hạn; hai trang intraday trả 404 |
| Cboe Hanweck, TOPS, phương pháp IV kiểu Âu | Đọc được, không ghi quy ước `T` |
| GEXBot | Không ghi công thức flip, đơn vị GEX, hay cách tính `T` |
| TradingView (datanalyste, BackQuant, EdgeTools) | Chỉ đọc mô tả, chưa đọc mã |
| Unusual Whales, FlashAlpha, Gamma Sonar | Sản phẩm thương mại, công thức công bố có chỗ thiếu hoặc không khớp nhau |

Phần lớn trang web được đọc qua công cụ tải trang của một tác tử phụ. Riêng phần thời gian của Cboe VIX, VIX1D và bài SqueezeMetrics tôi đọc trực tiếp từ PDF.
