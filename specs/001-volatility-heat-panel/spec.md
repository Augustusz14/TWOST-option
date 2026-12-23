# Feature Specification: Volatility và Heat Tracker trong Option Terminal

**Feature Branch**: `001-volatility-heat-panel` (thư mục chưa dùng git)

**Created**: 2026-12-21

**Status**: Draft

**Input**: "Clone lại bộ Volatility và Heat Tracker, cắm vào Option Terminal của trtrade1.xyz để xài, có trigger, rồi lấy dữ liệu 1 tháng đối chiếu với Quantdecay"

## User Scenarios & Testing

### User Story 1 - Đọc biến động của phiên (Priority: P1)

Người dùng mở một trang, chọn QQQ, SPY hoặc GLD và đọc được IV hôm nay đang cao hay thấp, skew nghiêng về đâu, thị trường định giá biên độ bao nhiêu.

**Why this priority**: Đây là phần được yêu cầu đầu tiên và tự nó đã dùng được.

**Independent Test**: Mở trang trong giờ giao dịch, thấy đủ 10 phần có số và giờ dữ liệu.

**Acceptance Scenarios**:

1. **Given** thị trường đang mở, **When** mở trang với QQQ, **Then** hiện IV trong phiên, dòng premium, IV Rank, skew, smile, RR/BF, term structure, expected move, VRP và surface.
2. **Given** đang xem QQQ, **When** đổi sang SPY, **Then** mọi phần chuyển sang SPY và không lẫn số cũ.
3. **Given** smile khớp kém, **When** hiển thị RR/BF, **Then** kỳ hạn đó được đánh dấu là kém tin cậy.

### User Story 2 - Thấy wall và gamma flip theo thời gian (Priority: P1)

Người dùng xem nến giá nằm trên lưới GEX strike × thời gian, kèm call wall, put wall và đường gamma flip.

**Why this priority**: Được yêu cầu trực tiếp và liên quan tới quyết định trong phiên.

**Independent Test**: So call wall, put wall và flip với một nguồn khác tại cùng thời điểm.

**Acceptance Scenarios**:

1. **Given** phiên đang mở, **When** mở Heat Tracker, **Then** thấy nến 5 phút, ô GEX theo strike, ba call wall, ba put wall và flip.
2. **Given** con trỏ ở một ô, **When** dừng lại, **Then** hiện strike, giờ và GEX của ô.

### User Story 3 - Một indicator gắn lên chart có sẵn của trtrade1 (Priority: P2)

Người dùng mở chart sẵn có trong Option Terminal của trtrade1 và bật **một** indicator gồm lưới Heat Tracker, wall, gamma flip và đường GWAP, vẽ đúng trục giá và trục thời gian của chart đó. Bộ Volatility là mục riêng bên cạnh.

**Why this priority**: Cần file terminal do người dùng tải về; hai story trên không phụ thuộc bước này.

**Independent Test**: Ghép với một file terminal, mở lên thấy các chức năng cũ vẫn chạy và có hai mục mới.

**Acceptance Scenarios**:

1. **Given** đã có file terminal, **When** chạy lệnh ghép, **Then** tạo ra file mới và file gốc giữ nguyên.
2. **Given** indicator đang bật, **When** kéo hoặc phóng to chart, **Then** các lớp di chuyển khớp với nến.
3. **Given** chart là NQ hoặc ES, **When** bật indicator, **Then** mức giá được quy đổi từ QQQ hoặc SPY và ghi rõ là đã quy đổi.
4. **Given** máy chủ cục bộ đang tắt, **When** mở mục mới, **Then** hiện hướng dẫn bật và phần cũ của terminal không bị ảnh hưởng.

### User Story 4 - Nhận trigger (Priority: P2)

Người dùng được báo khi điều kiện biến động đáng chú ý xảy ra và không bị báo lặp.

**Independent Test**: Phát lại một chuỗi số có một lần vượt ngưỡng rồi dao động quanh ngưỡng, chỉ có một lần báo.

**Acceptance Scenarios**:

1. **Given** term structure đang dốc lên, **When** đảo ngược đủ số mẫu xác nhận, **Then** có đúng một thông báo.

### User Story 5 - Tin được số liệu (Priority: P2)

Một session riêng thao tác chuột và bàn phím trên Quantdecay để ghi lại số hiển thị của từng phiên trong 1 tháng. Sau khi build xong, người dùng xem báo cáo so từng ngày giữa số đó và số tự tính.

**Independent Test**: Báo cáo liệt kê từng ngày, chênh lệch và những ngày không so được.

**Acceptance Scenarios**:

1. **Given** 1 tháng dữ liệu, **When** chạy đối chiếu, **Then** có bảng từng ngày kèm sai số trung bình và lớn nhất.

### Edge Cases

- Thị trường đóng cửa, ngày lễ hoặc phiên rút ngắn: hiện số của phiên gần nhất kèm giờ.
- Nguồn báo quá tải: ngừng gọi vài phút, giữ số cũ và ghi rõ là số cũ.
- IV 0DTE sát giờ đóng cửa: bỏ trống khi còn dưới 5 phút.
- Strike không có báo giá hai chiều: bỏ khỏi đường cong.
- Quantdecay hoặc terminal đổi giao diện: báo lỗi rõ ràng, không ghép sai.

## Requirements

### Functional Requirements

- **FR-001**: Hệ thống PHẢI hiển thị đủ 10 phần Volatility nêu ở Story 1 cho QQQ, SPY, GLD.
- **FR-002**: Hệ thống PHẢI hiển thị GEX theo strike và thời gian, ba call wall từ giá trở lên, ba put wall từ giá trở xuống và gamma flip.
- **FR-002a**: Heat Tracker, wall, gamma flip và GWAP PHẢI bật tắt được như một indicator duy nhất trên chart, từng lớp ẩn hiện được.
- **FR-003**: Mỗi phần PHẢI ghi giờ dữ liệu và độ trễ.
- **FR-004**: Dòng premium PHẢI ghi rõ là không biết bên mua hay bán.
- **FR-005**: Người dùng PHẢI xem được số liệu của mỗi biểu đồ dưới dạng bảng.
- **FR-006**: Bước ghép PHẢI tạo file mới và không sửa file terminal gốc.
- **FR-007**: Hệ thống KHÔNG ĐƯỢC lưu, ghi log hay gửi API key tới nơi nào ngoài trtrade1.xyz.
- **FR-008**: Mỗi trigger PHẢI có ngưỡng, xác nhận, mức tái kích hoạt và thời gian nghỉ.
- **FR-009**: Báo cáo đối chiếu PHẢI nêu cả chỗ lệch và chỗ chưa so được.

### Key Entities

- **Ảnh chụp biến động**: mã, giờ dữ liệu, danh sách kỳ hạn với IV ATM, skew, RR, BF.
- **Lưới GEX**: strike, mốc giờ, giá trị GEX, wall, flip.
- **Lịch sử ngày**: ngày, giá đóng cửa, IV, RV, rank, VRP.
- **Bản ghi Quantdecay theo ngày**: ngày, giờ đọc, các số hiển thị, mục không đọc được.
- **Trigger**: điều kiện, ngưỡng, trạng thái, lần báo gần nhất.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Mở trang tới lúc thấy đủ số trong dưới 10 giây ở lần đầu mỗi ngày, dưới 3 giây các lần sau.
- **SC-002**: IV Rank lệch Quantdecay không quá 3 điểm ở ít nhất 90% số phiên so được.
- **SC-003**: IV 30 ngày lệch trung bình không quá 1 điểm vol.
- **SC-004**: Wall chính trùng strike với Quantdecay tại cùng thời điểm; flip lệch không quá 0,1% giá.
- **SC-005**: Một lần vượt ngưỡng chỉ tạo một thông báo.

## Assumptions

- Chỉ dùng cá nhân trên một máy; không chia sẻ lại dữ liệu.
- Giá option hiện lấy từ nguồn miễn phí trễ khoảng 15 phút. Khi có key realtime sẽ thêm nguồn trtrade1.
- Người dùng tự tải file Option Terminal và tự nhập key của mình.
- Heat Tracker dùng quy ước call dương, put âm; đây là giả định về vị thế dealer.
