# Feature Specification: Heat Tracker kiểu Dots vẽ như mẫu, Intensity của Dots có tác dụng

**Feature Branch**: `indicator-exposure` (chưa tách nhánh riêng)

**Created**: 2026-12-25

**Status**: Đã làm 25/12/2026, chờ người dùng xem

**Input**: "thiết lập intensity đang không hoạt động với chart"; "t chỉnh dạng dot thì chart vẫn còn line"; "dùng speckit phân tích fix lỗi này khảo sát quandecay rồi làm lại cho giống". Kèm ba ảnh: hộp Style kiểu Dots (Number of strikes 5, Intensity 50.4%, Strength 70%) và chart QQQ 1m sau khi bấm Ok.

## Vì sao cần

- Người dùng chọn Dots, kéo Intensity tới 50,4%: chart không đổi gì.
- Cũng ở Dots, chart vẫn có một dải ngang dày ở strike 680 chạy hết chiều ngang. Người dùng thấy như kiểu Line vẫn còn.
- Ảnh của người dùng: hai strike cách nhau khoảng 445 px (trục giá chỉ trải 1,2 điểm vì chart mới có vài nến). Dải dày 10% khoảng cách, tức khoảng 45 px, còn chấm bị giới hạn tối đa 7 px. Chấm gần như biến mất sau dải.

## Quan sát mẫu (Quantdecay, 25/12/2026, QQQ 1m, phiên đang chạy)

Đọc trong tab riêng, chỉ xem trước trong hộp Settings rồi bấm Cancel, không lưu gì vào tài khoản. Đo bằng điểm ảnh của canvas chart (tỉ lệ điểm ảnh 1).
Đổi chiều cao khung xem để có ba khoảng cách strike khác nhau, bề ngang giữ nguyên nên chấm nằm đúng cột cũ.

| Khoảng cách hai strike | Chấm bậc lớn nhất (đường kính lõi) | Chấm bậc nhỏ nhất | Hàng của mức (bật Wall 1) |
|---|---|---|---|
| 110 px | 16 đến 17 px | chưa đo | 11 px |
| 214 px | 33 đến 34 px | 8 px | 21 px |
| 455 px | 72 đến 73 px | 18 px | 46 px |

- Hộp Style kiểu Dots của mẫu **không có** Intensity và Strength (đúng như ghi chú 21/12). Hai thanh này là phần riêng của tool, người dùng yêu cầu ngày 23/12.
- Chấm **to theo khoảng cách strike**: bậc lớn nhất khoảng 16% khoảng cách, bậc nhỏ nhất khoảng một phần tư số đó. Khi strike sát nhau thì vẫn như số đo cũ: bậc lớn nhất 7 px, bậc nhỏ nhất 3 px.
- Chấm có **quầng sáng** cùng màu bao quanh, toả ra khoảng bằng bán kính chấm (8 px quanh chấm 16 px, 15 px quanh chấm 33 px), sáng nhất ở mép chấm và nhạt dần.
- Chấm liền kề chồng lên nhau khi chấm to hơn bề rộng cột (cột 7 px, chấm 16 đến 72 px), nên một hàng nhiều chấm liền trông như một vệt dày có hai đầu tròn.
- **Hàng của mức vẫn còn ở kiểu Dots** khi Wall 1 bật: dày 10% khoảng cách như kiểu Line, cộng sáng lên trên chấm (giữa chấm thành xanh trắng), kéo tới mép phải. Layout mẫu đang mở có cả năm nút ở tab Inputs tắt, nên lúc đầu không thấy hàng này.
- Chưa đo: cỡ chấm của bốn bậc giữa khi strike cách xa; hai bậc đầu cuối đã đo ở trên.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Kiểu Dots trông như mẫu ở mọi mức phóng to (Priority: P1)

Người dùng chọn Dots. Dù trục giá đang trải rộng hay hẹp, các strike mạnh hiện thành chấm to rõ, vệt chấm của một strike mạnh trùm lên hàng sáng của mức, giống chart mẫu ở cùng khoảng cách strike.

**Why this priority**: Đây là lỗi người dùng thấy ngay ("vẫn còn line"). Sửa cỡ chấm là đủ để chart Dots đọc được, kể cả khi chưa đụng tới Intensity.

**Independent Test**: Bật Dots trên chart có hai strike cách nhau khoảng 110, 214 và 455 px; đo đường kính chấm bậc lớn nhất, bậc nhỏ nhất và bề dày hàng của mức, so với bảng quan sát mẫu.

**Acceptance Scenarios**:

1. **Given** kiểu Dots, hai strike cách 455 px, **When** chart vẽ, **Then** chấm bậc lớn nhất có đường kính 72 ± 4 px và chấm bậc nhỏ nhất 18 ± 3 px.
2. **Given** kiểu Dots, hai strike cách 15 px, **When** chart vẽ, **Then** chấm bậc lớn nhất vẫn 7 px, bậc nhỏ nhất 3 px, như trước khi sửa.
3. **Given** kiểu Dots, Wall 1 bật, strike CR có chấm ở các phút gần nhất, **When** chart vẽ, **Then** vệt chấm trùm lên hàng của mức, hàng chỉ lộ ra ở đoạn không có chấm và ở phần kéo tới mép phải.
4. **Given** kiểu Dots, Wall 1, 2, 3 đều tắt, **When** chart vẽ, **Then** không còn dải ngang nào, chỉ còn chấm.

---

### User Story 2 - Intensity của Dots làm thay đổi chart thấy được (Priority: P2)

Người dùng kéo Intensity của Dots lên: chấm yếu so với chấm mạnh nhất của cùng phút biến mất dần. Về "all" thì chart như mẫu.

**Why this priority**: Thanh có trong hộp mà không làm gì là lỗi, nhưng mẫu không có thanh này, nên xếp sau phần vẽ cho giống mẫu.

**Independent Test**: Cùng một chart, đếm chấm ở Intensity "all", 50% và 90%.

**Acceptance Scenarios**:

1. **Given** Dots, Number of strikes 5, Intensity "all", **When** kéo lên 50%, **Then** mọi chấm nhỏ hơn một nửa chấm lớn nhất của cùng phút biến mất, số chấm giảm ở ít nhất một phần năm số phút có chấm.
2. **Given** Intensity 90%, **When** chart vẽ, **Then** mỗi phút chỉ còn chấm từ 90% chấm lớn nhất trở lên, nên luôn còn ít nhất một chấm ở phút có số.
3. **Given** Intensity ở bất kỳ mức nào, **When** chart vẽ, **Then** cỡ và độ đậm của các chấm còn lại không đổi so với "all"; chấm chỉ có thể mất đi, không thêm, không đổi chỗ.
4. **Given** Intensity "all", **When** chart vẽ, **Then** kết quả trùng từng chấm với bản trước khi có Intensity (bản giống mẫu).

---

### User Story 3 - Strength và nhãn giữ như cũ (Priority: P3)

Strength vẫn làm mờ cả lớp chấm (kể cả quầng sáng); nhãn Value, % of peak, Right edge, Last candle, Left edge vẫn đúng chỗ.

**Why this priority**: Không phải lỗi được báo, chỉ cần không làm hỏng.

**Independent Test**: Đổi Strength 100%, 50%, 10%: độ đậm chấm giảm theo; nhãn đọc lại đúng như trước.

**Acceptance Scenarios**:

1. **Given** Dots, Strength 50%, **When** chart vẽ, **Then** chấm và quầng sáng đều nhạt bằng một nửa so với 100%, số chấm không đổi.
2. **Given** Dots có nhãn, **When** chấm to ra theo khoảng cách strike, **Then** nhãn vẫn ở chỗ cũ (đã đo trên mẫu ở khung 1m).

### Edge Cases

- Cột hẹp hơn 7 px (thu nhỏ trục thời gian): giữ như cũ, chấm không lớn hơn bề rộng cột khi strike sát nhau; khi strike xa nhau thì chấm vẫn to theo khoảng cách như mẫu (mẫu cho chấm chồng nhau).
- Chỉ một strike trong khung nhìn: khoảng cách strike lấy theo lưới như hiện nay (trung vị khoảng cách), không chia cho 0.
- Phút không có ô nào khác 0: không vẽ chấm, Intensity không gây lỗi.
- Intensity lưu từ trước (ví dụ 0,504 theo thang cũ): đọc theo nghĩa mới, tức ẩn chấm dưới 50,4% chấm lớn nhất cùng phút.
- Kiểu Line và Surface: không đổi gì.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Chấm bậc lớn nhất MUST có đường kính bằng số lớn hơn giữa 7 px và 16% khoảng cách hai strike; chấm bậc nhỏ nhất bằng số lớn hơn giữa 3 px và 4% khoảng cách (bảng quan sát mẫu).
- **FR-002**: Bốn bậc giữa MUST nằm giữa hai bậc đầu cuối, tăng dần theo bậc; khi strike sát nhau thì giữ đúng cỡ đã đo trước đây (3,0; 3,5; 4,1; 4,7; 5,9; 7,0 px).
- **FR-003**: Mỗi chấm MUST có quầng sáng cùng màu toả ra khoảng bằng bán kính chấm, nhạt dần ra ngoài; quầng sáng theo độ đậm của chấm và theo Strength.
- **FR-004**: Ở kiểu Dots, hàng của các mức đang bật MUST vẽ như mẫu: dày 10% khoảng cách strike, cộng sáng lên trên chấm, kéo tới mép phải; tắt Wall nào thì hàng đó mất.
- **FR-005**: Intensity của Dots MUST là ngưỡng so với chấm lớn nhất của cùng phút: chấm nhỏ hơn ngưỡng đó bị ẩn. "all" nghĩa là ngưỡng 25% của mẫu.
- **FR-006**: Intensity của Dots MUST chỉ ẩn chấm; không đổi bậc, cỡ, độ đậm hay vị trí của chấm còn lại.
- **FR-007**: Kiểu Line, kiểu Surface, các mức, đường flip, GWAP và nhãn MUST không đổi.
- **FR-008**: Ghi chú cài đặt (`docs/heat-tracker-cai-dat.md`) MUST ghi lại số đo mới, phần nào đo trên mẫu và phần nào còn là suy ra.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Ở ba khoảng cách strike 110, 214, 455 px, đường kính chấm bậc lớn nhất lệch không quá 6% so với mẫu; bậc nhỏ nhất ở 214 và 455 px lệch không quá 2 px.
- **SC-002**: Ở khoảng cách strike dưới 40 px, số chấm và cỡ chấm trùng hoàn toàn với bản trước khi sửa (giữ độ khớp 1m đã đo: N = 10 là 99,0%, N = all là 99,6%).
- **SC-003**: Kéo Intensity từ "all" lên 50% trên một phiên QQQ 1m, Number of strikes 5, làm số chấm giảm thấy được (ít nhất 20% số chấm biến mất); từ 50% lên 90% giảm thêm.
- **SC-004**: Với ảnh như của người dùng (strike cách khoảng 445 px, Wall 1 bật), vệt chấm của strike CR rộng hơn hàng của mức ở mọi phút có chấm bậc lớn nhất, nên người dùng không còn thấy "line" thay cho chấm.

## Assumptions

- Giữ Intensity và Strength ở kiểu Dots vì người dùng đã yêu cầu ngày 23/12, dù mẫu không có. Nếu người dùng muốn giống mẫu tuyệt đối thì bỏ hai thanh này là việc riêng.
- Cỡ bốn bậc giữa khi strike cách xa là suy ra (nội suy theo tỉ số của bậc), chưa đo trên mẫu.
- Độ đậm của quầng sáng là ước lượng từ ba lần đo, sai số nhìn được nhỏ; không có số nào phụ thuộc vào nó.
- Hàng của mức ở kiểu Dots đã có trong tool và mẫu cũng vẽ; phần sửa là cỡ chấm, không phải bỏ hàng của mức.
- Trục giá bị phóng rất to vì chart mới có vài nến là chuyện khác (nguồn nến), không thuộc spec này.
