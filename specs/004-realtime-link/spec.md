# Feature Specification: Link GitHub nhập key, chạy số thời gian thực

**Feature Branch**: `indicator-exposure` (chưa tách nhánh riêng)

**Created**: 2026-12-25

**Status**: Đã làm, chờ người dùng nhập key thật trên link

**Input**: "kiểm tra giúp tôi sao data này không chạy real time, dùng speckit đổi real time giúp tôi"; "lên trên GitHub tạo 1 link để chạy real time giúp tôi"; "sẵn 1 form rồi nhập API key thì sẽ đọc được real time"

## Nguyên nhân đang sửa

Artifact Option Desk là bản chụp: mỗi lựa chọn trên giao diện đọc một file đã lưu lúc 20:29 ngày 24/12 (giờ Đài Loan), chứa số của phiên 23/12. Trang không có đường nào lấy số mới, và nơi chứa artifact chặn mọi yêu cầu ra ngoài. Server trên máy vẫn chạy đúng: lúc 12:09 giờ New York ngày 24/12 nó trả số của 12:08.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Nhập key và thấy số đang chạy (Priority: P1)

Người dùng mở link, nhập key trtrade1 vào ô có sẵn và thấy đủ bốn trang với số mới nhất, tự làm mới. Không cần bật gì trên máy.

**Why this priority**: Đây là điều người dùng hỏi.

**Independent Test**: Mở link trong giờ giao dịch, nhập key, so giờ của số với giờ New York, chờ hai phút và so lại.

**Acceptance Scenarios**:

1. **Given** key đúng và thị trường mở, **When** bấm Mở, **Then** trang hiện số của phút gần nhất mà nguồn có.
2. **Given** trang đang mở, **When** hai phút trôi qua, **Then** số và giờ của số đổi theo, không cần tải lại trang.
3. **Given** key sai, **When** bấm Mở, **Then** trang nói key không được nhận và cho nhập lại.

### User Story 2 - Key do người dùng giữ (Priority: P1)

Key chỉ ở trong trình duyệt của người nhập. Người dùng chọn nhớ hay không, và xoá được bất cứ lúc nào.

**Independent Test**: Nhập key, bấm "Đổi key", mở lại trang: ô nhập trống và không có số nào.

**Acceptance Scenarios**:

1. **Given** đã chọn nhớ key, **When** mở lại link, **Then** trang tự vào.
2. **Given** bỏ chọn nhớ key, **When** mở lại link, **Then** trang hỏi key.

### Edge Cases

- Người khác mở link: chỉ thấy ô nhập key, không thấy số nào.
- Nguồn bận hoặc mất mạng giữa phiên: giữ số của phút vừa có kèm giờ của nó, không lùi về phiên trước.
- Thị trường đóng: hiện số cuối phiên kèm giờ của số.
- Trình duyệt chặn lưu: vẫn dùng được, mỗi lần mở phải nhập lại key.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Link PHẢI chạy được khi máy người dùng không bật server.
- **FR-002**: Số trên link PHẢI trùng với số của server trên máy ở cùng một phút.
- **FR-003**: Key và số lấy từ trtrade1 KHÔNG được có mặt trong bất cứ thứ gì đưa lên GitHub.
- **FR-004**: Key PHẢI chỉ được gửi tới trtrade1.
- **FR-005**: Người dùng PHẢI chọn được có nhớ key hay không, và xoá được key đã nhớ.
- **FR-006**: Mỗi số PHẢI giữ nguyên giờ và ghi chú nguồn như bản trên máy.

### Key Entities

- **Key**: do người dùng nhập, nằm trong trình duyệt của người đó.
- **Phiên đã lưu**: số của phiên đã đóng, giữ trong trình duyệt để lần sau mở nhanh.

## Success Criteria *(mandatory)*

- **SC-001**: Trong giờ giao dịch, số trên link trễ không quá 3 phút so với giờ hiện tại.
- **SC-002**: Để trang mở 2 phút thì giờ của số tăng mà không tải lại trang.
- **SC-003**: Ở cùng một phút, GEX, DEX, Heat Tracker và nến trùng 100% với server trên máy.
- **SC-004**: Không tìm thấy key hay số trtrade1 nào trong nhánh đưa lên GitHub.

## Assumptions

- "Real time" là theo phút: nguồn chụp khoảng 70 giây một lần, không có số từng giây.
- Mỗi người xem dùng key trtrade1 của chính mình. Link và server cùng một key thì chia nhau mức 120 lượt mỗi phút.
- Luật trigger trên link chỉ chạy khi trang đang mở; server trên máy vẫn là nơi theo dõi cả phiên.
- Artifact cũ để nguyên là bản chụp.
