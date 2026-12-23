# Feature Specification: Bảng test đối chiếu Heat Tracker với Quantdecay

**Feature Branch**: `003-heat-parity` (thư mục không phải git repo)

**Created**: 2026-12-22

**Status**: Draft

**Input**: "kiểm tra phần Heat Tracker đã clone xong chưa, tạo 1 bảng test so sánh từng tick giá, từng setting, đánh giá hồi quy ngược công thức option dựa trên data thời điểm đó, loop tới khi tool local và Quantdecay giống 95%"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Biết Heat Tracker giống mẫu bao nhiêu phần trăm (Priority: P1)

Người dùng chạy một lệnh và nhận bảng: mỗi phiên, mỗi mức (CR, PS, wall 2, wall 3, flip) khớp bao nhiêu phần trăm số phút, và phút nào lệch.

**Why this priority**: Không có số đo thì không trả lời được "xong chưa".

**Independent Test**: Chạy trên các phiên đã ghi Replay, tự chọn một dòng và so với file gốc.

**Acceptance Scenarios**:

1. **Given** phiên có số của cả hai bên, **When** chạy bảng test, **Then** mỗi phút có một dòng gồm giá, số của mình, số của mẫu, khớp hay lệch.
2. **Given** một phút thiếu số ở một bên, **When** chạy, **Then** phút đó không được tính là khớp và lý do thiếu được ghi ra.

### User Story 2 - Tìm lại công thức từ dữ liệu của chính phút đó (Priority: P1)

Hệ thống thử nhiều công thức trên số option của từng phút, chọn công thức trên một nhóm phiên rồi chấm trên nhóm phiên khác.

**Why this priority**: Tỉ lệ khớp chỉ có nghĩa khi công thức đúng cả ở phiên chưa dùng để chọn.

**Independent Test**: So điểm nhóm chọn và nhóm chấm; chênh lớn là học vẹt.

**Acceptance Scenarios**:

1. **Given** danh sách công thức ứng viên, **When** chạy hồi quy, **Then** có bảng xếp hạng với điểm của cả hai nhóm.
2. **Given** công thức thắng, **When** đổi cách chia phiên, **Then** điểm chấm vẫn được báo cho từng phiên bị để riêng.

### User Story 3 - So từng cài đặt (Priority: P2)

Mỗi cài đặt của Heat Tracker có một dòng: tác động trên mẫu, tác động trên bản của mình, đạt hay lệch hay chưa có số mẫu.

**Independent Test**: Đếm dòng, so với danh sách mục trong hợp đồng cài đặt của spec 002.

**Acceptance Scenarios**:

1. **Given** cài đặt chưa từng quan sát trên mẫu, **When** lập bảng, **Then** dòng ghi "chưa có số mẫu", không ghi đạt.

### Edge Cases

- Mẫu để trống flip: hai bên cùng trống là khớp, một bên trống là lệch.
- Hai strike gần bằng nhau: vẫn chấm đúng hoặc sai theo strike, không nới.
- Nguồn không còn số của một kỳ hạn: ghi là thiếu, không lấy nguồn khác.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Bảng test PHẢI so từng phút của mọi phiên có đủ số hai bên.
- **FR-002**: Số của mình PHẢI chỉ dùng nguồn đã được phép; Quantdecay chỉ dùng để chấm.
- **FR-003**: Thước đo PHẢI cố định: wall trùng đúng strike; flip lệch không quá 0,25 điểm.
- **FR-004**: Điểm công bố PHẢI là điểm trên phiên không dùng để chọn công thức.
- **FR-005**: Vòng lặp PHẢI dừng khi đạt 95%, hoặc khi phần còn lệch được chứng minh là do thiếu dữ liệu; khi đó PHẢI ghi rõ thiếu gì và mất bao nhiêu điểm.
- **FR-006**: Số quan sát và số ước lượng PHẢI được phân biệt.
- **FR-007**: Mỗi cài đặt PHẢI có một dòng kết quả.

### Key Entities

- **Phút đối chiếu**: phiên, giờ, giá, các mức hai bên, kết quả.
- **Công thức ứng viên**: bộ tham số, điểm nhóm chọn, điểm nhóm chấm.
- **Dòng cài đặt**: mục, lựa chọn, bằng chứng trên mẫu, kết quả của mình.

## Success Criteria *(mandatory)*

- **SC-001**: CR, PS, flip mỗi mức khớp từ 95% số phút trở lên, chấm trên phiên để riêng.
- **SC-002**: Wall 2 và wall 3 báo riêng, cùng mục tiêu 95%.
- **SC-003**: 100% mục cài đặt có dòng kết quả.
- **SC-004**: Chạy lại toàn bộ bảng test trong khoảng một phút.

## Assumptions

- "Từng tick" là từng phút: Replay của mẫu và nguồn option đều có bước nhỏ nhất là 1 phút.
- "Giống 95%" tính theo tỉ lệ số phút khớp của từng mức, không lấy trung bình để che mức yếu.
- Phạm vi là QQQ; mẫu chưa có Replay của SPY và GLD.
- Mã máy chủ và giao diện do hai phiên khác giữ; tính năng này giao lại công thức kèm số đo.
