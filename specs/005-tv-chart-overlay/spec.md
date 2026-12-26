# Feature Specification: Vẽ indicator của tool lên nến có bấc thật

**Feature Branch**: `indicator-exposure` (chưa tách nhánh riêng)

**Created**: 2026-12-25

**Status**: Dừng. Người dùng giữ chỉ trtrade1 (2026-12-25), nên FR-001 (nến cao/thấp thật) không đạt được trên chart của tool; xem [research.md](research.md)

**Input**: "tạo nến có wick như đúng cấu trúc nến trading view"; "đem nến trading view vào tool"; "nhưng indi đè lên chart này được không"; "dùng spec tìm cách vẽ đè lên giúp t"; "tìm cách dùng 2 agent biện luận đến khi nào chọn cách làm hợp với option desk hiện tại"

## Vì sao cần

- Nến 1m của chart tool vẽ từ trtrade1. Nguồn này chỉ có một giá mỗi phút, nên nến 1m chỉ có giá đầu phút và giá phút sau, gần như không có bấc. Người dùng không thấy trong phút giá đã lên cao, xuống thấp tới đâu.
- Kiểu chart "TradingView candles" (thêm ngày 25/12) cho nến có bấc thật, nhưng đứng riêng: Heat Tracker, Exposure, EOD levels không nằm trên nó, vì tool không biết chart đó đang đặt giá nào ở độ cao nào, giờ nào ở chỗ nào.
- Người dùng muốn một chart duy nhất: nến có bấc thật, và các mức, dải, lưới của ba indicator nằm đúng giá, đúng giờ trên đó, ngay trong Option Desk.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Đọc các mức trên nến có bấc thật (Priority: P1)

Người dùng mở chart, chọn mã và khung 1m. Nến có giá cao, thấp thật của từng phút. Các mức CR, PS, wall, flip, các đường EOD levels và dải Exposure nằm đúng giá trên cùng chart đó.

**Why this priority**: Đây là điều người dùng hỏi. Các mức chỉ phụ thuộc giá, nên là phần dễ kiểm nhất và đã đủ dùng khi làm riêng.

**Independent Test**: Bật EOD levels và Exposure, rê chuột tới đường CR rồi đọc giá ở trục; so với giá CR ghi trong chú giải. Chọn vài nến, so cao, thấp với nguồn nến.

**Acceptance Scenarios**:

1. **Given** chart QQQ khung 1m trong giờ giao dịch, **When** mở chart, **Then** mỗi nến có giá cao và thấp thật của phút đó, và bấc hiện ra ở mọi nến có cao hoặc thấp khác thân.
2. **Given** EOD levels đang bật, **When** nhìn đường CR, **Then** đường nằm đúng giá CR, lệch không quá 1 điểm ảnh so với giá đó trên trục giá.
3. **Given** chart đang hiện mức, **When** cuộn, phóng to hay thu nhỏ, **Then** nến và mức đi cùng nhau, không có lúc nào mức bị tụt lại sau nến.

---

### User Story 2 - Lưới Heat Tracker đúng giờ, đúng strike dưới nến (Priority: P2)

Lưới Heat Tracker là các cột theo giờ. Mỗi cột phải nằm dưới đúng nến của khoảng thời gian đó, mỗi hàng đúng giá strike.

**Why this priority**: Lưới cần khớp cả giờ lẫn giá, khó hơn các mức, và chỉ có nghĩa khi phần mức đã khớp.

**Independent Test**: Rê chuột vào ô lưới: giờ của ô trong tooltip và nến dưới con trỏ phải cùng một phút.

**Acceptance Scenarios**:

1. **Given** khung 1m, **When** rê chuột vào một ô lưới, **Then** giờ của ô và nến dưới con trỏ trùng phút.
2. **Given** đổi sang khung 5m, **When** chart vẽ lại, **Then** mỗi cột rộng đúng một nến 5m và bắt đầu đúng giờ của nến đó.

---

### User Story 3 - Giữ cách dùng hiện có (Priority: P3)

Cài đặt indicator, chú giải trên dòng trạng thái, nhãn màu trên trục giá và nút bật tắt indicator vẫn dùng được như trên chart hiện tại.

**Why this priority**: Người dùng đã quen các nút này; mất chúng thì chart mới kém chart cũ.

**Independent Test**: Trên chart mới, mở cài đặt Heat Tracker, đổi Intensity, bấm Ok; tắt Exposure trong chú giải.

**Acceptance Scenarios**:

1. **Given** chart nến bấc thật đang hiện Heat Tracker, **When** đổi Intensity và bấm Ok, **Then** lưới trên chart đổi theo.
2. **Given** Exposure đang bật, **When** tắt nó trong chú giải, **Then** dải Exposure biến mất, nến vẫn còn nguyên.

### Edge Cases

- Nến chậm hơn số option (ví dụ nguồn nến miễn phí chậm 15 phút): indicator vẫn vẽ tới phút mới nhất của nó; chart ghi rõ nến chậm bao nhiêu phút và số option là của giờ nào.
- Nguồn nến lỗi hoặc không có mã đó: chart quay về nến trtrade1 và nói lý do.
- Nến ngoài giờ có nhưng trtrade1 không có số option: lưới và mức theo giờ để trống ở đó, không kéo dài.
- Ngày đóng cửa sớm (24/12 đóng lúc 13:00) và ngày nghỉ: không vẽ nến hay cột cho giờ không giao dịch.
- Đổi mã giữa chừng: không để mức của mã cũ nằm trên nến của mã mới.
- Giá nến và giá trtrade1 lệch nhau vài cent: indicator giữ nguyên số tính từ trtrade1, không chỉnh theo giá nến.
- Thang log (nút L) và khung giá tự chọn: mức vẫn nằm đúng giá.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Chart PHẢI hiện nến có giá mở, cao, thấp, đóng thật của từng khoảng thời gian, từ khung 1m trở lên, lấy từ một nguồn nến chính thức. Nguồn cụ thể (chính TradingView, hay một nhà cung cấp dữ liệu khác có cao, thấp thật) được chọn ở bước kế hoạch sau khi so các cách, và người dùng chốt.
- **FR-002**: Ba indicator PHẢI nằm trên cùng chart với nến, cùng trục giá và trục giờ. Mức lệch không quá 1 điểm ảnh theo giá; cột lưới lệch không quá nửa nến theo giờ.
- **FR-003**: Khi cuộn, phóng, đổi khung, đổi mã hay đổi thang log, nến và lớp indicator PHẢI đổi cùng lúc.
- **FR-004**: Số option của indicator PHẢI chỉ lấy từ trtrade1. Nguồn nến không được dùng để tính indicator.
- **FR-005**: Chart PHẢI ghi nguồn và độ trễ của nến, và giờ của số option (Hiến chương, nguyên tắc I).
- **FR-006**: KHÔNG được dùng đường lấy dữ liệu không chính thức (websocket, API ẩn, đọc trộm trang) của TradingView hay của nguồn nào khác.
- **FR-007**: Cài đặt, chú giải, nhãn trên trục giá, bật tắt indicator, công cụ vẽ và Replay PHẢI giữ như chart hiện tại. Thứ nào không giữ được phải ghi rõ trong kế hoạch và trên giao diện.
- **FR-008**: Khi nguồn nến không trả số, chart PHẢI vẫn chạy bằng nến trtrade1 và nói lý do.
- **FR-009**: Nếu nguồn nến cần key, key PHẢI theo Hiến chương, nguyên tắc III: chỉ nằm trong `.env` hoặc ô nhập, không có trong mã, log hay tài liệu.
- **FR-010**: Kiểu chart "TradingView candles" hiện có PHẢI giữ nguyên cho tới khi cách mới chạy được.

### Key Entities

- **Nến**: thời điểm bắt đầu, giá mở, cao, thấp, đóng, khối lượng nếu nguồn có, nguồn và độ trễ.
- **Lớp indicator**: các mức (một giá), dải (giá và độ mạnh), lưới (giờ × strike × giá trị), kèm giờ của số option.
- **Khung nhìn**: khoảng giờ và khoảng giá đang hiện, dùng chung cho nến và lớp indicator.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Trên 20 nến 1m chọn ngẫu nhiên trong một phiên, giá cao và thấp trên chart trùng nguồn nến ở cả 20 nến.
- **SC-002**: Mọi mức của EOD levels, Exposure và Heat Tracker lệch không quá 1 điểm ảnh so với giá của nó trên trục, đo ở ba mức phóng khác nhau.
- **SC-003**: Rê chuột vào 20 ô lưới Heat Tracker: giờ của ô và nến dưới con trỏ trùng nhau ở cả 20 ô.
- **SC-004**: Khi cuộn và phóng liên tục 10 giây, mắt thường không thấy lúc nào nến và lớp indicator lệch nhau.
- **SC-005**: Mở trang, chọn chart nến bấc thật và đọc được giá CR, PS trên nến trong vòng 10 giây.

## Assumptions

- Người dùng chủ yếu xem QQQ, SPY, GLD, khung 1m tới 15m, trong giờ chính.
- Nến chậm vẫn chấp nhận được nếu nguồn miễn phí chỉ cho nến chậm, miễn là chart ghi rõ độ trễ.
- Một người dùng, trên máy của họ và trên trang GitHub của dự án.
- Bản Pine chạy trên trang TradingView (`tradingview/heat_tracker.pine`) là cách khác, nằm ngoài spec này vì không chạy trong tool; vẫn được đem ra so ở bước kế hoạch.
- Lệch nhỏ giữa giá spot của trtrade1 và giá nến được chấp nhận và không chỉnh.
