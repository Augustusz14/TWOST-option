# Feature Specification: Heat Tracker và Exposure trên chart, giống mẫu từng nút

**Feature Branch**: `002-heat-tracker-exposure` (thư mục không phải git repo)

**Created**: 2026-12-22

**Status**: Draft

**Input**: "xem tương tác các setting ảnh hưởng thế nào đến indi cũng phải làm giống, dùng speckit tổng hợp context, lên plan, build, test, kiểm tra đến khi giống 100% từng nút từng chức năng"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Đọc Heat Tracker realtime trên chart (Priority: P1)

Người dùng mở chart 5 phút của QQQ và thấy lưới GEX theo strike và thời gian, các wall, đường gamma flip, đường GWAP. Số tự cập nhật trong phiên.

**Why this priority**: Đây là phần người dùng nhìn mỗi ngày; không có nó thì các cài đặt không có gì để chỉnh.

**Independent Test**: Mở chart trong giờ giao dịch, so mức wall, flip, GWAP với mẫu tại cùng một phút.

**Acceptance Scenarios**:

1. **Given** thị trường đang mở, **When** mở chart, **Then** lưới có một cột cho mỗi nến từ 09:30 và cột cuối không cũ quá 2 phút.
2. **Given** nguồn realtime hỏng, **When** tới lượt cập nhật, **Then** chart ghi rõ đang dùng nguồn trễ và giờ của số liệu.

---

### User Story 2 - Chỉnh Heat Tracker và thấy indicator đổi ngay (Priority: P1)

Người dùng rê vào dòng Heat Tracker, bấm bánh răng, đổi từng mục trong Inputs, Style, Visibility. Chart đổi ngay khi chọn. Ok giữ lại, Cancel trả về như cũ.

**Why this priority**: Yêu cầu trực tiếp: từng nút, từng chức năng, từng tác động phải giống.

**Independent Test**: Đi hết bảng kiểm `checklists/parity.md` bằng chuột và bàn phím, mỗi dòng ghi đạt hoặc lỗi.

**Acceptance Scenarios**:

1. **Given** hộp cài đặt đang mở, **When** đổi Type từ Line sang Dots, **Then** Intensity và Strength biến mất, hiện Number of strikes, Labels show, Labels at, và nhóm SHOW.
2. **Given** đã đổi vài mục, **When** bấm Cancel hoặc Esc, **Then** mọi mục và hình vẽ trở về như trước khi mở hộp.
3. **Given** đã bấm Ok, **When** tải lại trang, **Then** cài đặt vẫn giữ nguyên.
4. **Given** Visibility đặt From 5m To 1h, **When** đổi chart sang 1m, **Then** indicator ẩn đi; về 15m thì hiện lại.

---

### User Story 3 - Exposure theo strike trên chart (Priority: P1)

Người dùng thấy thanh call và put theo strike ở mép phải chart, thẳng hàng với trục giá, đổi được greek và kỳ hạn.

**Why this priority**: Được nêu là ưu tiên cùng Heat Tracker.

**Independent Test**: Chọn 0DTE, so GEX từng strike với số mẫu cùng phút.

**Acceptance Scenarios**:

1. **Given** Exposure đang bật, **When** kéo hoặc zoom trục giá, **Then** mỗi thanh vẫn nằm đúng strike của nó.
2. **Given** đang xem GEX, **When** đổi sang DEX, VEX hoặc CHEX, **Then** thanh, đơn vị và dòng chú giải đổi theo.

---

### User Story 4 - Thao tác chart (Priority: P2)

Người dùng đổi mã, đổi khung thời gian, kéo, zoom, rê chuột đọc số, ẩn, xoá và thêm lại indicator, bằng chuột hoặc bàn phím.

**Why this priority**: Cần để dùng hai indicator, nhưng vẫn xem được số khi chưa hoàn chỉnh.

**Independent Test**: Làm hết thao tác trong bảng kiểm mà không cần tải lại trang.

**Acceptance Scenarios**:

1. **Given** con trỏ trên một nến, **When** rê ngang, **Then** dòng chú giải đổi theo giờ và strike dưới con trỏ.
2. **Given** Heat Tracker đã bị xoá, **When** thêm lại từ danh sách indicator, **Then** nó trở lại với cài đặt mặc định.

### Edge Cases

- Chưa tới 09:30: không có cột nào, chart ghi lý do thay vì để trống không lời.
- Khung D, W, M: lưới trong ngày không vẽ được, chỉ còn các mức.
- Mức nằm ngoài khung giá: nhãn dồn về mép trên hoặc dưới kèm mũi tên, không đè nhau.
- Không có chỗ đổi dấu gần giá: bỏ trống flip, không vẽ đường 0.
- Hai strike có GEX gần bằng nhau: khi bật "Hold a row against a near-equal strike" thì hàng đang giữ không nhảy qua lại.
- Khối lượng option trễ khoảng 15 phút: GWAP dừng ở giờ của khối lượng.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Lưới, flip và wall kỳ 0DTE PHẢI dùng dữ liệu option trong phiên từ nguồn realtime, và ghi nguồn cùng giờ của số liệu.
- **FR-002**: Hộp cài đặt Heat Tracker PHẢI có đủ mục và lựa chọn ghi trong `contracts/heat-tracker-settings.md`.
- **FR-003**: Mục phụ thuộc Type PHẢI hiện và ẩn đúng theo bảng trong tài liệu đó.
- **FR-004**: Mỗi thay đổi PHẢI thấy ngay trên chart khi hộp còn mở.
- **FR-005**: Ok PHẢI lưu; Cancel, Esc và nút đóng PHẢI trả về trạng thái trước khi mở.
- **FR-006**: Templates PHẢI lưu, áp dụng và xoá được bộ cài đặt đặt tên.
- **FR-007**: Mỗi màu PHẢI có nút hoàn tác về màu của chart.
- **FR-008**: Dòng chú giải PHẢI có ẩn, cài đặt, xoá và menu thêm, dùng được bằng bàn phím.
- **FR-009**: Exposure PHẢI có GEX, DEX, VEX, CHEX, chọn kỳ hạn, và nằm đúng strike khi kéo hoặc zoom.
- **FR-010**: Mã, chữ thiết kế, logo của mẫu KHÔNG được sao chép; giao diện do dự án tự viết.
- **FR-011**: Mỗi dòng trong bảng kiểm PHẢI có kết quả thử thật và bằng chứng; mục chưa xem được trên mẫu PHẢI ghi "chưa quan sát", không được ghi đạt.

### Key Entities

- **Bộ cài đặt indicator**: giá trị của từng mục, thuộc một chart, có bản đã lưu và bản đang thử.
- **Template**: bộ cài đặt có tên.
- **Khung GEX**: giờ, giá, strike, GEX call và put, nguồn.
- **Mức**: loại (wall 1 đến 3, flip, GWAP), giá, giờ tính.

## Success Criteria *(mandatory)*

- **SC-001**: 100% mục trong bảng kiểm có kết quả thử, và mọi mục đã quan sát trên mẫu đều đạt.
- **SC-002**: Tổng sai lệch GEX 0DTE theo strike so với mẫu cùng phút không quá 3%.
- **SC-003**: Gamma flip 0DTE lệch không quá 0,05 điểm, GWAP không quá 0,10 điểm ở ít nhất 90% số phút so được.
- **SC-004**: Wall 1 trùng ở ít nhất 95% số phút so được; tỉ lệ trùng của wall 2 và 3 được báo riêng.
- **SC-005**: Đổi một cài đặt thì chart đổi trong vòng 0,2 giây.
- **SC-006**: Làm được mọi thao tác trong bảng kiểm chỉ bằng bàn phím.

## Assumptions

- "Giống 100%" áp dụng cho mục, lựa chọn, cách phản ứng và bố cục. Số liệu có sai số do khác nguồn; sai số được đo và ghi rõ.
- Dùng cá nhân trên máy này, tối thiểu rộng 1280 px; điện thoại nằm ngoài phạm vi.
- Mã hỗ trợ: QQQ, SPY, GLD. Mới đối chiếu được QQQ.
- Phần Volatility, Plan, vẽ hình và Replay nằm ngoài spec này; Volatility ở spec 001.
- Quan sát tác động của từng cài đặt cần chart mẫu đang đăng nhập và có dữ liệu sống.
