# Trigger cho bộ Volatility (QQQ, SPY, GLD)

Bản máy đọc: [trigger-volatility.json](trigger-volatility.json), gồm 22 luật. Khi hai file lệch nhau, lấy JSON làm chuẩn cho ngưỡng và biểu thức, lấy file này cho cách tính biến và cách gộp thông báo.

**Đây là thiết kế riêng, không phải luật của Quantdecay.** Phần công khai của họ chỉ nêu một loại cảnh báo: báo khi spot cắt qua một mức. Tên các module (IV Rank, RR/BF, Term Structure...) lấy theo trang Volatility của họ, còn mọi điều kiện và ngưỡng dưới đây do chúng ta tự đặt.

Trigger chỉ mô tả trạng thái biến động. Tần suất trong tài liệu là **số lần báo**, không phải tỷ lệ đúng hay lợi nhuận, và không luật nào là gợi ý mua bán.

## 1. Bảng tóm tắt

Thứ tự trong bảng cũng là thứ tự đánh giá và thứ tự trong JSON.

| # | id | Bắn khi | Xác nhận | Lên đạn lại khi | Nghỉ | Mỗi phiên | Mức độ | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|
| 1 | `EM_EXTREME` | giá đóng nến ngoài 2,0 lần expected move | 2 nến 5m | phiên mới | – | 1 lần mỗi phía | critical | có |
| 2 | `EM_BREAK` | giá đóng nến ngoài 1,25 lần | 2 nến 5m | phiên mới | – | 1 lần mỗi phía | warn | có |
| 3 | `EM_REACH` | giá chạm 1,0 lần (high/low nến) | 1 nến | phiên mới | – | 1 lần mỗi phía | info | có |
| 4 | `IV_SPIKE` | IV7 tăng ≥ max(2,0 điểm; 10%) trong 30 phút | 2 mẫu | mức tăng còn ≤ nửa ngưỡng | 60 phút | nhiều lần | warn | **chưa** |
| 5 | `IV_CRUSH` | IV7 giảm ≥ max(1,5 điểm; 8%) trong 30 phút | 2 mẫu | mức giảm còn ≤ nửa ngưỡng | 60 phút | nhiều lần | warn | **chưa** |
| 6 | `IV_X_BELOW_ARV` | IV7 − ARV ≤ −1,0 điểm | 2 mẫu | ≥ +1,0 (2 mẫu) | 30 phút | nhiều lần | warn | **chưa** |
| 7 | `IV_X_ABOVE_ARV` | IV7 − ARV ≥ +1,0 điểm | 2 mẫu | ≤ −1,0 (2 mẫu) | 30 phút | nhiều lần | info | **chưa** |
| 8 | `TS_INVERT` | IV7 / IV30 ≥ 1,03 | 3 mẫu | ≤ 0,97 (3 mẫu) | 120 phút | 1 lần | warn | chỉ SPY |
| 9 | `TS_NORMAL` | IV7 / IV30 ≤ 0,97 | 3 mẫu | ≥ 1,03 (3 mẫu) | 120 phút | 1 lần | info | chỉ SPY |
| 10 | `RR25_PUT_STEEPEN` | z ≤ −2,5 và thấp hơn trung vị ≥ 1,0 điểm | 3 mẫu | z ≥ −1,0 (3 mẫu) | – | 1 lần | warn | **chưa** |
| 11 | `RR25_CALL_STEEPEN` | z ≥ +2,5 và cao hơn trung vị ≥ 1,0 điểm | 3 mẫu | z ≤ +1,0 (3 mẫu) | – | 1 lần | info | **chưa** |
| 12 | `BF25_WIDEN` | z ≥ 2,5 và cao hơn trung vị ≥ 0,4 điểm | 3 mẫu | z ≤ 1,0 (3 mẫu) | – | 1 lần | info | **chưa** |
| 13 | `IVR_HIGH_ENTER` | IV Rank ≥ 80 | 1 (cuối phiên) | ≤ 70 | – | 1 lần | warn | có |
| 14 | `IVR_HIGH_EXIT` | IV Rank ≤ 70 | 1 (cuối phiên) | ≥ 80 | – | 1 lần | info | có |
| 15 | `IVR_LOW_ENTER` | IV Rank ≤ 20 | 1 (cuối phiên) | ≥ 30 | – | 1 lần | info | có |
| 16 | `IVR_LOW_EXIT` | IV Rank ≥ 30 | 1 (cuối phiên) | ≤ 20 | – | 1 lần | info | có |
| 17 | `VRP_NEG` | VRP ≤ −1,0 điểm | 1 (cuối phiên) | ≥ +1,0 | – | 1 lần | warn | có |
| 18 | `VRP_POS` | VRP ≥ +1,0 điểm | 1 (cuối phiên) | ≤ −1,0 | – | 1 lần | info | có |
| 19 | `VRP_RICH` | hạng VRP 60 phiên ≥ 90 | 1 (cuối phiên) | ≤ 75 | – | 1 lần | info | có |
| 20 | `VRP_CHEAP` | hạng VRP 60 phiên ≤ 10 | 1 (cuối phiên) | ≥ 25 | – | 1 lần | info | có |
| 21 | `FLOW_PREMIUM_BURST` | premium 30 phút ≥ 3 lần cùng khung giờ | 2 mẫu | ≤ 1,5 lần | 60 phút | nhiều lần | info, ước lượng | **chưa** |
| 22 | `FLOW_PC_SWING` | P/C 60 phút gấp đôi hoặc còn một nửa so với trước đó | 2 mẫu | còn trong 1,4 lần | 90 phút | nhiều lần | info, ước lượng | **chưa** |

"Có" nghĩa là đã đếm số lần bắn trên 1 năm dữ liệu ngày, với chỉ số vol thay cho IV. "Chưa" nghĩa là ngưỡng chỉ là giá trị khởi đầu.

## 2. Quy ước chung

- **Đơn vị.** Mọi biến IV, ARV, RV, RR, BF, VRP trong luật là **điểm vol** (20,1 nghĩa là 20,1%). API hiện trả IV và RV dạng thập phân, nên nhân 100 trước khi đưa vào luật. RR25, BF25 và VRP trong API đã là điểm vol.
- **Giờ.** Dùng `America/New_York`. Phiên chính 09:30 đến 16:00. NYSE đóng sớm lúc 13:00 vào **24/12/2026** và 26/11/2027; trong năm 2026 còn có 27/11 ([lịch NYSE](https://www.nyse.com/markets/hours-calendars)). Ngày đóng sớm dùng `to_early_close` và `at_early_close` trong JSON.
- **Nhịp.** Mỗi 5 phút một nhịp, khoảng 20 giây sau khi nến 5 phút đóng.
- **Hai đồng hồ.**
  - `bar_time`: giờ đóng của nến 5 phút của ETF, gần thời gian thực. Chỉ nhóm EM dùng.
  - `quote_time`: giờ của báo giá option (`option_time` trong `/api/vol/snapshot`), trễ khoảng 15 phút. Mọi luật còn lại dùng giờ này để xét khung giờ chạy.
- **Mẫu cuối phiên.** Luật `daily` chạy một lần, tại mẫu đầu tiên có `quote_time ≥ 15:45`, tức khoảng 16:00 giờ thật. Chờ thêm tối đa 20 phút. Nếu vẫn không có mẫu hợp lệ, chạy lúc 09:00 phiên sau bằng giá đóng cửa chính thức và ghi rõ "theo giá đóng cửa hôm trước".

## 3. Cách tính biến đầu vào

Tên hàm là hàm đang có trong `server/volatility.py` lúc viết tài liệu này.

### 3.1 IV từ chuỗi option

| Biến | Cách tính |
|---|---|
| `iv7` | `100 × constant_maturity(ts, ivs, 7/365)`, chỉ đưa vào các kỳ có **dte ≥ 1** (bỏ 0DTE) |
| `iv30` | `100 × constant_maturity(ts, ivs, 30/365)`, cũng chỉ dte ≥ 1 |
| `ts_ratio` | `iv7 / iv30` |
| `iv7_ago` | `iv7` của mẫu cùng phiên có `quote_time` gần nhất với 30 phút trước, lệch tối đa 5 phút. Không có thì `None` |
| `d_iv7` | `iv7 − iv7_ago` |
| `iv7_legs_ok` | có đủ hai kỳ kẹp: kỳ gần dte ≥ 1, kỳ xa dte ≤ 21, cả hai có `atm_iv` |
| `iv30_legs_ok` | kỳ gần dte từ 14 đến 30, kỳ xa dte từ 30 đến 60, cả hai có `atm_iv` |
| `iv7_width_pts`, `iv30_width_pts` | spread quy ra điểm vol: `100 × s / (F × df × 0,3989 × √T)`, với `s` là trung bình (ask − bid) của call và put ở hai strike kẹp F. Lấy giá trị lớn hơn của hai kỳ kẹp |
| `legs_same_direction` | hai kỳ kẹp 7 ngày có `atm_iv` cùng tăng hoặc cùng giảm trong cửa sổ 30 phút |
| `window_gap_max_min` | khoảng trống dài nhất giữa hai mẫu hợp lệ liền nhau trong cửa sổ, tính bằng phút |
| `option_age_min` | `now − option_time`, phút |
| `chain_stale` | `True` nếu qua 2 nhịp liên tiếp mà `option_time` không tiến, hoặc tổng volume option không tăng |
| `fwd_spot_gap_pct` | `100 × (F × e^(−rT) / S − 1)`, với F của kỳ gần nhất có dte ≥ 1 và S là giá đóng nến 1 phút **tại `quote_time`** |

**Vì sao dùng IV 7 ngày cố định thay vì kỳ gần nhất.** Kỳ gần nhất của QQQ và SPY thường là 0DTE, IV của nó phình lên vô nghĩa khi gần đóng cửa. Bảy ngày lịch luôn chứa đúng một cuối tuần, nên bớt được hiệu ứng thứ Sáu và thứ Hai.

**Vì sao phải dùng forward từ put-call parity.** Báo giá option trễ 15 phút còn spot thì không. Giải IV bằng spot hiện tại sẽ tạo ra IV nhảy giả mỗi khi giá chạy nhanh. `forward_from_parity` lấy F từ chính ảnh chụp option nên tránh được lỗi này.

### 3.2 ARV

Luật dùng ARV riêng, **không dùng cột `arv` 30 phút của biểu đồ**:

```
r[b]   = ln(close[b] / close[b-1]); nến đầu phiên: ln(close[0] / open[0])     # nến 5 phút, b = 0..77
m2[b]  = trung bình r[b]^2 của 20 phiên trước (không tính hôm nay, cần >= 10 phiên)
m2s[b] = trung bình trượt giữa 3 ô của m2
f[b]   = m2s[b] / trung bình(m2s)
arv    = 100 * sqrt(252 * 78 * trung bình 24 nến gần nhất của (r[b]^2 / f[b]))
```

`arv_bars` là số nến hợp lệ trong 24 nến đó. `diurnal_sessions` là số phiên dùng để tính `f`. ARV lấy tại `quote_time` để khớp giờ với IV. Dữ liệu: `bars(ticker, "60d", "5m")`.

Lý do chia cho `f`: biến động trong ngày có dạng chữ U, cao ở đầu và cuối phiên ([Andersen và Bollerslev 1997](https://is.muni.cz/el/econ/podzim2009/MPM_AEMM/um/NotSortedYet/Andersen__Bollerslev_-_Intraday_Periodicity_And_Volatility_Persistence_In_Financial_Markets__art_.pdf?lang=en)). Trên 60 ngày vừa rồi, phương sai nến đầu phiên của QQQ gấp khoảng 5 lần mức trung bình ngày. Không chỉnh thì sáng nào ARV cũng vượt IV.

### 3.3 Skew

| Biến | Cách tính |
|---|---|
| `rr30`, `bf30` | nội suy tuyến tính theo T giữa hai kỳ kẹp 30 ngày của `rr25`, `bf25` trong snapshot. RR25 = IV call 25Δ − IV put 25Δ, âm nghĩa là put đắt hơn ([Wikipedia](https://en.wikipedia.org/wiki/Risk_reversal)). BF25 = trung bình IV hai cánh 25Δ − IV ATM |
| `rr30_med`, `bf30_med` | trung vị 20 giá trị cuối phiên gần nhất, **không tính hôm nay** |
| `rr30_z`, `bf30_z` | `(x − trung vị) / max(1,4826 × MAD, mad_floor_pts)` |
| `n_hist` | số phiên hợp lệ trong 20 phiên đó |
| `rr_legs_fit_ok` | cả hai kỳ kẹp có `fit_ok = True` và có `rr25` |
| `fit_error_max_pts` | `fit_error` lớn hơn của hai kỳ |

Phải tự lưu mỗi phiên một dòng cuối ngày: `{date, iv7, iv30, rr30, bf30, fit_error, option_time}`. Yahoo không có lịch sử chuỗi option, nên ba luật này **im lặng ít nhất 15 phiên đầu**. Giao diện nên hiện "đang gom dữ liệu n/15".

### 3.4 IV Rank và VRP

| Biến | Cách tính |
|---|---|
| `iv_index` | `100 × vol_idx[-1]`: ^VXN cho QQQ, ^VIX cho SPY, ^GVZ cho GLD |
| `ivr` | `rank(vol_idx, 60)` = (hiện tại − thấp nhất) / (cao nhất − thấp nhất) × 100, tính cả hôm nay. Công thức chuẩn của IV Rank ([tastytrade](https://tastytrade.com/learn/platforms-and-tools/research/what-is-iv-rank/)), nhưng họ dùng 52 tuần còn ở đây là 60 phiên theo Quantdecay |
| `ivr_range_pts` | cao nhất − thấp nhất trong 60 phiên, điểm vol |
| `n_hist` | số giá trị hợp lệ trong 63 phiên gần nhất, tính tối đa 60 (cho phép thiếu 3 ngày) |
| `rv20` | `100 × realised_vol(adjclose, 20)[-1]`. Lúc 15:45 lấy giá hiện tại làm giá đóng cửa tạm của hôm nay |
| `rv_returns` | số lợi suất ngày hợp lệ trong 20 phiên |
| `vrp` | `iv_index − rv20` |
| `vrp_rank60` | `rank(vrp, 60)`. Lưu ý trường `vrp_rank` của `/api/vol/history` dùng cửa sổ khác (tối đa 180 phiên), không thay thế được |
| `index_age_min` | `now − regularMarketTime` của chỉ số vol, phút. Đo ngày 21/12: ba chỉ số trễ 15 phút |

**Nguồn IV.** Dùng chỉ số vol cho tới khi kho IV30 tự tính đủ 60 phiên. **Không trộn hai nguồn trong một cửa sổ**: trên 14 phiên có đủ cả hai, IV30 ATM của QQQ chỉ bằng khoảng 0,89 lần ^VXN. Khi đổi nguồn, đặt lại trạng thái các luật IVR và VRP về "chưa lên đạn" để không bắn giả.

VRP ở đây là hiệu của hai độ lệch chuẩn cho dễ đọc. Tài liệu học thuật định nghĩa theo **phương sai** ([Fed, Bollerslev và Zhou](https://www.federalreserve.gov/pubs/feds/2007/200711/200711abs.html)), nên số không so trực tiếp được.

### 3.5 Expected move

| Biến | Cách tính |
|---|---|
| `ref` | giá mở cửa 09:30, giống `expected_move()` hiện tại |
| `em_iv` | `iv30` cuối phiên **hôm trước**. Thiếu thì dùng chỉ số vol đóng cửa hôm trước, nhân 0,89 với QQQ, nhân 1,0 với SPY và GLD (hai hệ số sau chưa đo) |
| `move` | `ref × em_iv/100 × √(1/252)` |
| `em_close` | phía trên: `(px − ref)/move`; phía dưới: `(ref − px)/move`, với `px` là giá đóng nến 5 phút |
| `em_touch` | phía trên: `(high − ref)/move`; phía dưới: `(ref − low)/move` |
| `em_frozen` | `True` khi `ref` và `move` đã chốt sau nến đầu phiên |

**Dải phải đóng băng cả phiên.** Lúc viết tài liệu này, `snapshot()` truyền IV của kỳ gần nhất (có thể là 0DTE) vào `expected_move()` và tính lại mỗi lần gọi, nên dải trên biểu đồ sẽ co giãn theo giờ. Biểu đồ và trigger nên dùng chung một cặp `ref`, `move` đã đóng băng.

### 3.6 Flow (ước lượng)

Lấy từ `intraday(ticker, which=0, minutes=5)`, premium = giá đóng nến × volume × 100, chỉ gồm các strike quanh ATM của kỳ gần nhất.

| Biến | Cách tính |
|---|---|
| `prem30` | tổng premium 6 nến gần nhất của một bên (call hoặc put) |
| `prem30_med` | trung vị của `prem30` ở **cùng khung giờ, cùng bên, cùng nhóm DTE** (0, 1, từ 2 trở lên) trong tối đa 20 phiên |
| `prem_ratio` | `prem30 / prem30_med` |
| `pc60` | premium put / premium call trong 60 phút gần nhất |
| `pc_before` | premium put / premium call từ đầu phiên tới lúc bắt đầu cửa sổ 60 phút, cần ít nhất 6 nến |
| `pc_swing` | phía put: `ln(pc60 / pc_before)`; phía call: giá trị đối của nó. Mẫu số bằng 0 thì `None` |
| `prem60_total`, `prem_before_total` | tổng premium call + put của hai cửa sổ, USD |
| `flow_bars_missing` | số nến `None` trong cửa sổ |
| `flow_strikes` | số strike có volume > 0 trong cửa sổ (cần thêm vào kết quả của `intraday()`) |

`side_vi` là chữ hiển thị: `up` → "trên", `down` → "dưới", `call` → "call", `put` → "put".

## 4. Bộ máy trạng thái

Mỗi bộ `(id, ticker, side)` giữ: `armed`, `streak`, `rearm_streak`, `last_fire`, `fired_today`. Lưu ra đĩa để khởi động lại không mất.

```
sang phiên mới:
    streak = rearm_streak = fired_today = 0; last_fire = None
    nếu reset_on_session: armed = (init == "armed")

mỗi nhịp, nếu nằm trong schedule:
    nếu có input bằng None/NaN, hoặc một expr trong data_quality sai:
        streak = rearm_streak = 0; bỏ qua nhịp này            # armed giữ nguyên
    nếu armed:
        streak = streak + 1 nếu condition đúng, ngược lại 0
        nếu streak >= confirm:
            armed = False; streak = rearm_streak = 0
            nếu (once_per_session và fired_today > 0) hoặc (now - last_fire < cooldown_min): ghi nhật ký "bị chặn"
            ngược lại: bắn; fired_today += 1; last_fire = now
    ngược lại, nếu rearm != "new_session":
        rearm_streak = rearm_streak + 1 nếu rearm đúng, ngược lại 0
        nếu rearm_streak >= confirm_rearm: armed = True; streak = rearm_streak = 0
```

- `condition`, `rearm` và `expr` là biểu thức kiểu Python. Tên biến lấy từ `inputs`, `params` và `params_by_ticker` (giá trị theo mã đè lên giá trị chung). Chỉ cần thêm `max`, `min`, `abs`. JSON là file của mình, nhưng vẫn nên tắt `__builtins__` khi `eval`.
- `sides`: chạy luật riêng cho từng phía. `None` là một phía.
- `init = "disarmed"` nghĩa là **lần chạy đầu không bắn** dù điều kiện đang đúng, phải thấy mức lên đạn lại trước. Ví dụ hôm nay QQQ và SPY đã nằm sẵn trong vùng thấp của IV Rank. Giao diện nên hiện nhãn "đang ở vùng thấp" thay vì bắn.
- Trường thêm trong JSON ngoài các trường chính: `params_by_ticker`, `sides`, `init`, `reset_on_session`, `confirm_rearm`, `once_per_session`, `schedule`, `suppresses`, `estimate`, `verification` (`daily_proxy`, `daily_proxy_spy_only`, `unverified`) và `measured` (kết quả đếm, chỉ để tham khảo).
- `message_vi` dùng `str.format` với cùng các tên biến, thêm `ticker`.

## 5. Từng nhóm luật

### 5.1 Expected move (`EM_REACH`, `EM_BREAK`, `EM_EXTREME`)

- **Ngưỡng.** Mức 1,0 là đúng đường vẽ trên biểu đồ. Nó bị chạm 3 đến 5 lần mỗi tháng trong 1 năm qua và 3 đến 8 lần trong 58 phiên gần đây, nên chỉ để `info`. Mức 1,25 với 2 nến đóng cửa giảm còn khoảng 1 đến 4 lần. Mức 2,0 hiếm, khoảng 0 đến 1 lần.
- **Dải đang dùng (từ 22/12/2026).** Giá 09:30 ± giá 09:30 × IV × √(1/252), IV là IV ATM của kỳ gần nhất ở cuối phiên trước theo trtrade1, đúng dải `expected_range` trên biểu đồ. Trước đó luật lấy IV30 phiên trước nên biên lệch (QQQ 22/12: 8,14 so với 7,66). Các số lần chạm ở trên đếm theo biên cũ, **chưa đếm lại** theo biên này.
- **Giờ chạy.** 09:35 đến 16:00 theo `bar_time`.
- **Chốt dữ liệu.** Nến mới nhất không quá 7 phút; biên độ một phiên trong khoảng 0,2% đến 8%; dải đã đóng băng.
- **Không cho biết.** Giá sẽ đi tiếp hay quay lại. Khoảng trống qua đêm cũng không được tính vì tham chiếu là giá mở cửa. Với GLD điều này đáng kể: khoảng 69% phương sai ngày trong năm qua nằm ngoài phiên Mỹ.

### 5.2 IV nhảy và sụp (`IV_SPIKE`, `IV_CRUSH`)

- **Ngưỡng.** Lấy theo đuôi phân phối của ^VIX9D trên nến 5 phút: 1% lần tăng mạnh nhất trong 30 phút là +12,5%, 1% lần giảm mạnh nhất là −8%. Vì IV tăng nhanh hơn giảm nên hai ngưỡng không đối xứng. Phần "điểm" chặn trường hợp IV đang thấp, vài phần mười điểm đã thành 10%.
- **GLD.** Dùng ngưỡng thấp hơn (1,2 điểm hoặc 6%; 1,0 điểm hoặc 5%) vì IV vàng ít nhảy hơn. Đây là phỏng đoán.
- **Giờ chạy.** 10:15 đến 15:45. Cần đủ 30 phút kể từ 09:45, bỏ 15 phút đầu khi báo giá còn rộng.
- **Chốt dữ liệu.** Hai kỳ kẹp phải cùng chiều, spread quy đổi tối đa bằng nửa ngưỡng điểm.
- **Không cho biết.** Nguyên nhân. IV thường sụp ngay sau tin đã lên lịch, và bộ này không có lịch sự kiện. Bước nhảy qua đêm cũng không được bắt, vì cửa sổ chỉ nằm trong một phiên.

### 5.3 IV cắt ARV (`IV_X_BELOW_ARV`, `IV_X_ABOVE_ARV`)

- **Ngưỡng.** Dùng ARV thô 30 phút và cắt ở đúng 0 thì có 19 đến 43 lần cắt mỗi tháng cho mỗi mã. ARV 2 giờ đã chỉnh theo giờ, vùng đệm ±1,0 điểm và 2 mẫu xác nhận đưa về khoảng 2 lần mỗi tháng cho mỗi chiều.
- **Giờ chạy.** 11:30 đến 15:45, vì ARV cần đủ 24 nến.
- **Không cho biết.** IV cao hơn ARV **không** có nghĩa là option đắt. ARV chỉ đo trong phiên còn IV gồm cả đêm, nên bình thường IV đã cao hơn khoảng 8 đến 15 điểm trong mẫu 2 tháng. Riêng lần cắt xuống dưới mới là bất thường.

### 5.4 Term structure (`TS_INVERT`, `TS_NORMAL`)

- **Ngưỡng.** Với ^VIX9D/^VIX của SPY, tỷ lệ từ 1,0 trở lên chiếm 19% số phiên. Cắt ở đúng 1,0 không có vùng đệm cho 2,7 lần đổi trạng thái mỗi tháng; cặp 1,03 và 0,97 còn 1,2 lần.
- **Giờ chạy.** 09:45 đến 15:45. Trạng thái giữ qua đêm.
- **Khác với nhãn trên biểu đồ.** `term_shape` hiện so kỳ gần nhất (có thể 0DTE) với IV30 ở mức ±2%, nên nhãn và trigger có thể lệch nhau. Nên hiện thêm nhãn theo `ts_ratio`.
- **Không cho biết.** Đảo ngược do hoảng loạn hay chỉ do một sự kiện đã biết ngày nằm trong 7 ngày tới.

### 5.5 RR25 và BF25 (`RR25_PUT_STEEPEN`, `RR25_CALL_STEEPEN`, `BF25_WIDEN`)

- **Ngưỡng.** Cần đồng thời hai điều kiện: lệch lớn so với chính nó (z theo trung vị và MAD, ít bị một ngày cực đoan kéo lệch) và lệch đủ lớn về điểm vol để vượt sai số khớp smile. Thử cùng dạng z này trên ^VVIX, ^SKEW và ^VIX9D − ^VIX, mức 2,5 cho 0,1 đến 0,9 lần mỗi tháng mỗi chiều. Phép thử đó chỉ cho thấy **dạng công thức** không bắn dồn dập, chưa nói gì về RR25 hay BF25 thật.
- **Có cả chiều call**, vì với vàng call có lúc đắt hơn put.
- **Giờ chạy.** 10:00 đến 15:45.
- **Chốt dữ liệu.** `fit_ok` ở cả hai kỳ; sai số khớp tối đa 1,0 điểm cho RR và 0,75 điểm cho BF; ít nhất 15 phiên lịch sử. BF25 là hiệu của ba số gần nhau nên nhiễu nhất.
- **Không cho biết.** Ai đang mua put. RR25 cũng tự đổi khi mức IV chung đổi, nên hay đi cùng `IV_SPIKE`.

### 5.6 IV Rank (`IVR_*`)

- **Ngưỡng.** 20 và 80 là hai dải tô trên trang mẫu. Vùng đệm 10 điểm (rời ở 30 và 70) giảm tổng số lần báo mỗi tháng của QQQ từ 4,7 xuống 2,5, SPY từ 5,8 xuống 3,0, GLD từ 4,4 xuống 3,1. Tăng đệm lên 15 chỉ giảm thêm chút ít.
- **Vì sao chỉ chạy cuối phiên.** Đánh giá mỗi 5 phút (xác nhận 3 mẫu) trong 2 tháng gần nhất cho 7,0 lần mỗi tháng với QQQ và 8,3 với SPY, so với 4,8 và 5,4 nếu chỉ xét lúc 15:45. Muốn báo trong phiên thì đổi `schedule` sang `intraday` và `confirm`, `confirm_rearm` thành 3.
- **Chốt dữ liệu.** Đủ 60 phiên; biên cao trừ thấp ít nhất 2 điểm; chỉ số vol không cũ quá 35 phút.
- **Không cho biết.** Rank thấp không có nghĩa IV thấp. Một cú tăng vọt trong 60 phiên kéo đỉnh lên và làm rank thấp cả tháng sau đó, đúng như QQQ hiện nay: rank 12% trong khi ^VXN vẫn 23,5. Khi cú vọt rơi khỏi cửa sổ, rank có thể nhảy dù IV đứng yên.

### 5.7 VRP (`VRP_NEG`, `VRP_POS`, `VRP_RICH`, `VRP_CHEAP`)

- **Ngưỡng.** Vùng đệm ±1 điểm giảm tổng số lần đổi dấu của GLD từ 3,2 xuống 1,6 mỗi tháng; QQQ từ 1,2 xuống 0,8; SPY từ 1,0 xuống 0,6. Hạng 90 và 10 cho tối đa 0,7 lần mỗi tháng.
- **Không cho biết.** RV20 nhìn về quá khứ còn IV nhìn tới trước. Một ngày biến động lớn đi vào hoặc rời khỏi cửa sổ 20 phiên đủ làm VRP đổi dấu dù IV không đổi. Dùng IV30 ATM thay chỉ số vol sẽ kéo VRP xuống khoảng 2 đến 3 điểm.
- **GLD.** VRP âm ở 47% số phiên trong năm qua, nên `VRP_NEG` của GLD là chuyện thường, ít thông tin hơn QQQ (30%) và SPY (17%).

### 5.8 Flow (`FLOW_PREMIUM_BURST`, `FLOW_PC_SWING`)

- **Luôn ghi "ước lượng"** và chỉ ở mức `info`. Yahoo không cho biết bên chủ động. Trên dữ liệu CBOE, tick rule chỉ xếp đúng 59% lệnh option, so với 83% của quote rule vốn cần bid/ask tại thời điểm khớp ([Savickas và Wilson 2003](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/on-inferring-the-direction-of-option-trades/FDA4541B57F78B2C8DCE129AFC25AAF0)). Vì vậy **không có trigger nào trên net flow có dấu**, đường đó chỉ để xem.
- **Ngưỡng.** 3 lần cùng khung giờ, và P/C gấp đôi hoặc còn một nửa (`ln 2 = 0,693`), đều là điểm khởi đầu. Sàn premium 5 triệu USD cho QQQ và SPY, 500 nghìn cho GLD cũng chưa đo.
- **Giờ chạy.** 10:00 và 11:00 đến 15:30. Cuối phiên 0DTE làm premium biến dạng.
- **Lịch sử.** `FLOW_PREMIUM_BURST` cần 10 phiên cùng nhóm DTE. `FLOW_PC_SWING` chạy được từ ngày đầu. Cuối ngày cần lưu lại `rows` của `intraday()`.
- **Không cho biết.** Mở hay đóng vị thế, mua hay bán, một chân của spread hay lệnh đơn. Premium tính bằng giá đóng nến nên chỉ gần đúng.

## 6. Chốt chất lượng dữ liệu

Chốt hỏng thì luật im lặng ở nhịp đó và bộ đếm xác nhận về 0. Không được giữ giá trị cũ để tính tiếp.

| Chốt | Giới hạn | Chặn lỗi gì |
|---|---|---|
| `option_age` | tối đa 25 phút | báo giá cũ hơn mức trễ 15 phút bình thường |
| `chain_moving` | không đứng yên 2 nhịp | chuỗi bị treo |
| `forward_vs_spot` | lệch tối đa 1% | lệch giờ, lỗi call/put mid |
| `iv7_legs`, `iv30_legs` | đủ kỳ kẹp, spread hẹp | 0DTE phình IV, thanh khoản mỏng, ngoại suy |
| `same_direction` | hai kỳ cùng chiều | một báo giá lỗi giả làm IV nhảy |
| `smile_fit` | `fit_ok` và sai số khớp | smile khớp lỏng |
| `history`, `range` | đủ số phiên | thống kê trên quá ít điểm |
| `index_fresh` | tối đa 35 phút | chỉ số vol đứng |
| `em_frozen`, `em_sane` | dải cố định và hợp lý | dải co giãn theo 0DTE |

Hai điều gặp thật khi kéo dữ liệu:

- Nến 5 phút của ^VXN và ^GVZ **trống hoàn toàn 20 trên 59 phiên**, trong khi ^VIX và ^VIX9D gần như đủ. Dữ liệu ngày của cả ba thì đầy đủ. Vì vậy luật cuối phiên cần phương án chạy lại lúc 09:00 hôm sau.
- Với spread 0,10 USD, sai số quy đổi của IV 7 ngày khoảng 0,3 điểm ở QQQ nhưng 0,55 điểm ở GLD. Giới hạn của GLD là 0,6 và 0,5 nên có thể chặn khá thường xuyên. Hãy ghi lại số nhịp bị từng chốt chặn trong tuần đầu rồi chỉnh.

## 7. Gộp thông báo

Các trigger này phần lớn cùng xuất phát từ một nguồn: IV tăng thì `IV_SPIKE`, `TS_INVERT`, `RR25_PUT_STEEPEN` và `IVR_HIGH_ENTER` hay bắn cùng lúc. **Nhiều trigger cùng bắn không phải là nhiều bằng chứng độc lập**, nên không tự nâng mức độ khi gộp.

**Thứ tự mỗi nhịp:** cập nhật dữ liệu → tính chốt chất lượng → tính biến → chạy luật theo thứ tự JSON (giá, IV nhanh, IV cắt ARV, term structure, skew, IV Rank, VRP, flow) → khử trùng → gộp → gửi → lưu trạng thái.

1. **Khử trùng.** Luật có `suppresses` xóa các luật bị nêu tên nếu cùng nhịp, cùng mã, cùng phía. `EM_EXTREME` xóa `EM_BREAK` và `EM_REACH`; `EM_BREAK` xóa `EM_REACH`. Luật bị xóa vẫn tính là đã bắn.
2. **Gộp theo nhóm mã.** QQQ và SPY là một nhóm vì hay chạy cùng nhau, GLD là nhóm riêng. Mọi trigger cùng nhịp trong một nhóm thành một thông báo: tiêu đề là trigger nặng nhất (bằng nhau thì lấy cái đứng trước trong JSON), tối đa 4 dòng, phần còn lại ghi "+n".
3. **`info` không bật thông báo**, chỉ vào nhật ký và nhãn trên bảng.
4. **Cửa sổ 30 phút.** Trong 30 phút sau một thông báo của nhóm, trigger mới có mức độ bằng hoặc thấp hơn được nối thêm vào thông báo cũ, không kêu lại. Mức độ cao hơn thì báo mới ngay.
5. **Trần.** Tối đa 4 thông báo `warn` mỗi nhóm mỗi phiên, phần vượt vào nhật ký. `critical` không bị trần.
6. **Luật cuối phiên** (IV Rank, VRP) gộp thành một bản tóm tắt sau 16:00.
7. **Mất dữ liệu trên 20 phút:** đặt lại `streak` và `rearm_streak`, không bắn bù.

Chạy thử quy tắc này trên 58 phiên nến 5 phút với các luật EM, IV, ARV và term structure (chưa có skew, flow, IV Rank, VRP): 115 lần bắn, trong đó 60 lần `warn` hoặc `critical`, còn **42 thông báo, khoảng 0,7 mỗi phiên cho cả ba mã**, ngày nhiều nhất 4.

## 8. Tần suất đo được

Dữ liệu ngày từ Yahoo, 22/12/2025 đến 18/12/2026 (250 phiên, bỏ nến dở ngày 21/12). Một tháng tính là 21 phiên. Chỉ số vol thay cho IV.

**IV Rank và VRP, số lần bắn mỗi tháng (tổng số lần trong ngoặc):**

| id | QQQ | SPY | GLD | Số phiên dùng được |
|---|---|---|---|---|
| `IVR_HIGH_ENTER` | 0,9 (8) | 0,7 (6) | 0,3 (3) | 191 |
| `IVR_HIGH_EXIT` | 0,9 (8) | 0,7 (6) | 0,3 (3) | 191 |
| `IVR_LOW_ENTER` | 0,4 (4) | 0,9 (8) | 1,2 (11) | 191 |
| `IVR_LOW_EXIT` | 0,3 (3) | 0,8 (7) | 1,2 (11) | 191 |
| `VRP_NEG` | 0,5 (5) | 0,4 (4) | 0,8 (9) | 230 |
| `VRP_POS` | 0,4 (4) | 0,3 (3) | 0,7 (8) | 230 |
| `VRP_RICH` | 0,4 (3) | 0,7 (6) | 0,1 (1) | 171 |
| `VRP_CHEAP` | 0,5 (4) | 0,6 (5) | 0,4 (3) | 171 |

**Expected move, số lần mỗi tháng.** Nến ngày chỉ cho biết giá có chạm mức hay không và đóng cửa ở đâu, nên với `EM_BREAK` và `EM_EXTREME` tần suất thật của luật nằm giữa "đóng ngoài" và "chạm".

| id | Phép đo | QQQ | SPY | GLD |
|---|---|---|---|---|
| `EM_REACH` | 1 năm, chạm 1,0 lần | 4,6 | 3,5 | 3,0 |
| | 58 phiên 5 phút, chạy đúng luật | 6,5 | 6,2 | 2,9 |
| `EM_BREAK` | 1 năm, đóng ngoài đến chạm 1,25 lần | 0,8 đến 2,2 | 0,8 đến 1,7 | 0,8 đến 1,8 |
| | 58 phiên 5 phút, chạy đúng luật | 2,2 | 2,2 | 0,7 |
| `EM_EXTREME` | 1 năm, đóng ngoài đến chạm 2,0 lần | 0,3 đến 0,4 | 0,2 đến 0,3 | 0,0 đến 0,4 |
| | 58 phiên 5 phút, chạy đúng luật | 0,4 | 0,4 | 0,0 |

IV ATM thấp hơn chỉ số vol nên dải thật hẹp hơn và báo nhiều hơn. Với IV nhân 0,89: `EM_REACH` 1 năm thành 5,7 / 4,6 / 4,2; `EM_BREAK` 58 phiên thành 4,0 / 4,0 / 1,1.

**Term structure, chỉ SPY** (^VIX9D/^VIX, 250 phiên): `TS_INVERT` 0,6 lần (7), `TS_NORMAL` 0,6 lần (7) mỗi tháng.

**Thử phụ cho luật trong phiên, không tính là kiểm chứng.** Dùng ^VIX9D cho SPY, ^VXN và ^GVZ cho QQQ và GLD. Hai chỉ số sau có kỳ hạn 30 ngày, ít nhảy hơn IV 7 ngày, nên số của QQQ và GLD nhiều khả năng thấp hơn thực tế.

| id | QQQ | SPY | GLD |
|---|---|---|---|
| `IV_SPIKE` | 1,7 | 4,7 | 0,6 |
| `IV_CRUSH` | 0,0 | 4,3 | 0,0 |
| `IV_X_BELOW_ARV` | 2,2 | 2,2 | 2,2 |
| `IV_X_ABOVE_ARV` | 2,2 | 2,2 | 0,0 |

Giới hạn cần nhớ:

- Các luật IV Rank, VRP, term structure, IV và ARV chỉ có 0 đến 13 lần bắn mỗi mã, nên chênh nhau vài phần mười mỗi tháng không có ý nghĩa.
- Chỉ một năm, một kiểu thị trường. Hai tháng cuối biến động mạnh (RV20 của QQQ khoảng 44%), nên số đo 58 phiên cao hơn mức thường.
- Chỉ số vol tính từ cả dải strike, còn IV ATM chỉ từ quanh giá. Phải đếm lại khi kho IV30 đủ 60 phiên.

## 9. Việc cần kiểm tra sau

| Luật | Cần gì để kiểm chứng |
|---|---|
| `IV_SPIKE`, `IV_CRUSH`, `IV_X_*` | 20 phiên mẫu `iv7` mỗi 5 phút; chỉnh để mỗi luật còn 1 đến 4 lần mỗi tháng mỗi mã |
| `TS_*` cho QQQ, GLD | 40 phiên `iv7`, `iv30` tự tính |
| `RR25_*`, `BF25_WIDEN` | 40 phiên dòng cuối ngày; xem lại `abs_pts` theo độ lệch thường ngày |
| `FLOW_*` | 20 phiên `rows` cuối ngày; xem lại sàn USD theo từng mã |
| Chốt spread, forward, smile | Tôi chưa chạy trên chuỗi option thật: khi gọi thẳng, endpoint option trả lỗi 401 và tôi dừng ở đó |

Khi so với Quantdecay, hãy thống nhất cửa sổ RV trước. HRV 38,9% họ hiện ngày 21/12 chưa xác định được cửa sổ. Từ Yahoo, 20 phiên cho 44,1% tới hết 18/12, hoặc 37,9% nếu tính cả giá giữa phiên 21/12; 30 phiên cho 39,7%; 45 phiên cho 38,9%. Trùng một ngày chưa đủ kết luận, cần so nhiều ngày. Rank khoảng 13% của họ thì gần với 12% tính từ ^VXN.

## 10. Nguồn

- [Lịch giao dịch NYSE](https://www.nyse.com/markets/hours-calendars)
- [tastytrade, IV Rank và IV Percentile](https://tastytrade.com/learn/platforms-and-tools/research/what-is-iv-rank/)
- [Wikipedia, Risk reversal](https://en.wikipedia.org/wiki/Risk_reversal)
- [Andersen và Bollerslev 1997, biến động theo giờ trong ngày](https://is.muni.cz/el/econ/podzim2009/MPM_AEMM/um/NotSortedYet/Andersen__Bollerslev_-_Intraday_Periodicity_And_Volatility_Persistence_In_Financial_Markets__art_.pdf?lang=en) (đọc qua kết quả tìm kiếm, chưa đọc toàn văn)
- [Fed, Bollerslev và Zhou, variance risk premium](https://www.federalreserve.gov/pubs/feds/2007/200711/200711abs.html)
- [Savickas và Wilson 2003, xác định chiều lệnh option](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/abs/on-inferring-the-direction-of-option-trades/FDA4541B57F78B2C8DCE129AFC25AAF0)
- Giá: Yahoo Finance `v8/finance/chart`, không chính thức, lấy ngày 21/12/2026
