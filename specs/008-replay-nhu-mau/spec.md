# Feature Specification: Replay (back test) chạy như Quantdecay

**Feature Branch**: `indicator-exposure` (chưa tách nhánh riêng)

**Created**: 2026-12-26

**Status**: Đã làm 26/12/2026, chờ người dùng xem; trang GitHub đã dựng lại và đẩy lên 26/12 21:31 giờ Đài Loan. Công thức Exposure đổi lại sau đó trong tối 26/12, trang GitHub chưa có bản này

**Input**: "dùng spec đọc code là chức năng back test giống quantdecey có thể đọc file hướng dãn". Kèm ảnh chart QQQ 1m, Replay 24/12/2026 09:30: Heat Tracker và Exposure đều ghi "error: trtrade1 chưa có greek theo strike của QQQ phiên 2026-12-24", nến cuối (679,64) nằm ngoài khung giá.

**Mẫu để theo**: mục 10 của [docs/huong-dan-chart-quantdecay.md](../../docs/huong-dan-chart-quantdecay.md) và phần Replay của [quan-sat-mau.md](../002-heat-tracker-exposure/quan-sat-mau.md).

## Vì sao cần

- Người dùng nghiệm thu tool bằng Replay 1m, ngày giờ bất kỳ (xem [docs/pham-vi.md](../../docs/pham-vi.md)). Replay sai thì không so được indicator nào.
- Ảnh gửi kèm chụp từ **trang GitHub bản 25/12 01:43**. Bản đó hỏi số lúc 15:59 của 24/12, trong khi phiên này đóng cửa sớm lúc 13:00, nên không có số nào. Mã trong thư mục dự án đã hỏi đúng 12:59; trang GitHub dựng lại ngày 26/12 (bản `89d0a79` trên gh-pages) nên cũng hết lỗi.
- Chạy từng dòng của hướng dẫn trên bản hiện tại còn thấy năm chỗ khác mẫu, trong đó có chỗ **lộ số của tương lai**: xem lại lúc 12:00 mà khung bên phải ghi giá cuối phiên.

## Đối chiếu trước khi làm (26/12/2026, QQQ, đo bằng trình duyệt thật)

| Mục trong hướng dẫn | Tool trước khi làm | Kết luận |
|---|---|---|
| Mở ở 09:30 của phiên gần nhất | Mở ở 09:31 | Khác |
| Đổi ngày thì khung giá về tự động; mở Replay thấy nến | Đã kéo trục giá rồi mới mở Replay thì nến nằm ngoài khung | Khác |
| ‹ › phiên trước, phiên sau, giữ giờ | Như mẫu | Đạt |
| Chọn ngày nghỉ thì nhảy sang phiên kế | Đứng yên, báo không có số | Khác |
| Gõ giờ, ⏮, từng nến, Play, 1× tới 60×, Exit | Như mẫu | Đạt |
| Đổi mã giữ ngày giờ đang xem | Thoát Replay | Khác |
| Exposure dùng OI phiên trước, đứng yên cả ngày, chỉ giá chạy | Để trống tới phút cuối phiên | Khác |
| Không hiện số sau giờ đang xem | Khung Gamma regime, Exposure, Key Levels hiện số cuối phiên | Khác, và là lỗi nặng nhất |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Xem lại một phút thì chỉ thấy số của tới phút đó (Priority: P1)

Người dùng mở Replay, tới 12:00 của một phiên. Mọi khung trên trang, gồm chart, chú giải và các khung bên phải, chỉ dùng số đã có tới 12:00.

**Why this priority**: Back test mà lộ giá hoặc mức của cuối phiên thì kết luận rút ra đều sai, và người xem không nhận ra.

**Independent Test**: Ở 12:00 ngày 24/12, giá ghi trong mọi khung bằng giá đóng của nến 11:59, không khung nào có giờ muộn hơn 12:00.

**Acceptance Scenarios**:

1. **Given** Replay ở 12:00, **When** nhìn khung Gamma regime, **Then** giá và flip là của 12:00, giờ ghi không quá 12:00.
2. **Given** Replay ở 12:00 của phiên mới nhất, **When** một loại số chỉ có ảnh chụp cuối phiên, **Then** chỗ đó để trống và ghi lý do.
3. **Given** Replay ở 12:00, **When** xem danh sách trigger đã bắn, **Then** chỉ có những lần bắn tới 12:00.

---

### User Story 2 - Exposure trong Replay như mẫu (Priority: P1)

Người dùng xem lại một phiên và thấy cột Exposure ngay từ đầu phiên, không phải chờ tới phút cuối. Cột đứng yên cả ngày, chỉ vạch giá chạy.

**Why this priority**: Đây là một trong ba indicator phải nghiệm thu, mà trước đó gần như cả phiên để trống.

**Independent Test**: So Call Resistance, Put Support, Flip, Wall của bốn greek, All và từng kỳ, với bảng 09:31 của mẫu ở 12 phiên 09 tới 24/12/2026.

**Acceptance Scenarios**:

1. **Given** Replay ở 10:00, 12:00 và 15:00 cùng một ngày, **When** so ba lần, **Then** mọi cột và bốn mức giống hệt nhau, chỉ vạch giá đổi.
2. **Given** Replay trước 09:31, **When** nhìn Exposure, **Then** thấy bảng cuối phiên trước.
3. **Given** một kỳ hạn đáo hạn đúng ngày đang xem, **When** mở danh sách kỳ hạn sau 09:31, **Then** kỳ đó là 0DTE, và kỳ của phiên trước không còn.
4. **Given** ngày đầu tiên nguồn có số, **When** mở Exposure, **Then** để trống và nói không có phiên trước.
5. **Given** bất kỳ lúc nào trong Replay, **When** đọc chú thích, **Then** thấy OI và IV của phiên nào, giá mở cửa của ngày nào.
6. **Given** Replay ở 11:00 ngày 17/12, **When** chọn ô Session là 15/12, **Then** OI và IV là của 15/12, giá vẫn là của 17/12. Ngày nghỉ thì lùi về phiên liền trước; từ phiên trước của ngày đang xem trở đi thì như để trống.

---

### User Story 3 - Mở Replay và chọn ngày như mẫu (Priority: P2)

Bấm Replay thì chart mở ở 09:30 của phiên gần nhất, nến nằm trong khung. Chọn ngày nghỉ thì trang tự sang phiên kế. Đổi mã thì vẫn ở ngày giờ đang xem.

**Why this priority**: Không làm sai số, nhưng thao tác khác mẫu và có lúc chart trông như trống (ảnh người dùng gửi).

**Independent Test**: Làm từng dòng của bảng đối chiếu ở trên bằng chuột và bàn phím.

**Acceptance Scenarios**:

1. **Given** trục giá đã bị kéo lệch, **When** bấm Replay, **Then** mở ở 09:30 và nến cuối nằm trong khung giá.
2. **Given** đang Replay, **When** chọn thứ Bảy 19/12, **Then** sang thứ Hai 21/12, giữ giờ, có câu báo đã đổi ngày.
3. **Given** đang Replay, **When** chọn ngày ngoài khoảng nguồn có, **Then** ở nguyên và ghi khoảng ngày xem được.
4. **Given** đang Replay 17/12 lúc 11:00 của QQQ, **When** đổi sang SPY, **Then** vẫn là 17/12 lúc 11:00, số là của SPY.

### Edge Cases

- Phiên đóng cửa sớm (24/12): cuối phiên là 13:00, không phải 16:00.
- Mã mới không có số của ngày đang xem: sang phiên kế có số, như chọn ngày nghỉ.
- Người dùng tự kéo trục giá trong lúc Replay: giữ nguyên, trừ khi nhảy tới giờ mà nến cuối ra ngoài khung.
- Nguồn đã bỏ phiên trước nên không có phần kỳ xa (xem lại 09, 10, 11/12): All thiếu các kỳ đó và ghi rõ.
- Phiên trước đóng cửa sớm (xem lại 30/11, phiên trước là 27/11): thời gian tới đáo hạn vẫn tính từ 16:00 của phiên đó.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Trong Replay, không khung nào ĐƯỢC hiện giá, mức, trigger hay giờ muộn hơn giờ đang xem.
- **FR-002**: Số chỉ có một ảnh chụp muộn hơn giờ đang xem PHẢI để trống kèm lý do.
- **FR-003**: Từ 09:31, Exposure PHẢI dùng OI và IV cuối phiên liền trước với giá mở cửa của phiên đang xem, và không đổi tới hết phiên. Trước 09:31 PHẢI là bảng cuối phiên trước.
- **FR-004**: Exposure trong Replay PHẢI ghi phiên của OI và IV, ngày của giá mở cửa, và độ khớp đã đo.
- **FR-005**: Vạch giá của Exposure PHẢI chạy theo nến cuối đang xem, trên chart và ở khung bên phải.
- **FR-006**: Replay PHẢI mở ở 09:30 của phiên gần nhất, khung giá và khung giờ về tự động.
- **FR-007**: Chọn ngày không có phiên nằm trong khoảng nguồn có PHẢI sang phiên kế và báo cho người dùng; ngoài khoảng thì ở nguyên và ghi khoảng xem được.
- **FR-008**: Đổi mã trong Replay PHẢI giữ ngày và giờ đang xem.
- **FR-009**: Nhảy tới giờ mà nến cuối nằm ngoài khung giá thì khung giá PHẢI về tự động.
- **FR-010**: Các phần đã đạt trong bảng đối chiếu KHÔNG ĐƯỢC đổi.
- **FR-011**: Trong Replay, ô Session của Exposure PHẢI chỉ đổi phiên của OI và IV, không đổi giá.

### Key Entities

- **Đồng hồ Replay**: ngày phiên, giờ đang xem, giờ bắt đầu xem.
- **Bảng Exposure đầu phiên**: phiên đang xem, phiên của OI và IV, giá mở cửa, các strike, bốn mức, danh sách kỳ hạn.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Mọi dòng của bảng đối chiếu đạt khi chạy lại bằng trình duyệt thật.
- **SC-002**: Ở ba giờ bất kỳ của một phiên, số khung có giờ muộn hơn giờ đang xem là 0.
- **SC-003**: Kỳ hạn sau 0DTE: từ 90% mức của Exposure trùng bảng mẫu đã ghi. 0DTE và All ghi đúng tỉ lệ đo được, không gọi là đạt khi chưa tới.
- **SC-004**: 13 phiên từ 08 tới 24/12 đều mở được trong Replay; phiên nào thiếu loại số nào thì có lý do.

## Assumptions

- Nguồn duy nhất là trtrade1. Quantdecay chỉ để so.
- Phạm vi theo docs/pham-vi.md: trang Charts, QQQ. SPY chạy cùng cách nhưng chưa có bảng mẫu Replay để so, và All của SPY chưa cộng phần kỳ xa.
- **Giới hạn của nguồn, không sửa được ở đây**: không có nến ngoài giờ nên thanh trượt chỉ chạy trong giờ giao dịch; ngày sớm nhất là 08/12/2026, mẫu lùi được hơn một năm; ngày chưa mở lần nào có thể tải tới một phút.
- **Chưa hết hẳn số cuối phiên**: ở phiên cũ, cột Heat Tracker của các kỳ sau 0DTE tính bằng IV và OI cuối phiên đó, vì nguồn không giữ hai thứ này theo từng phút. Vị trí cột đúng giờ, nhưng độ lớn có dùng thông tin cuối ngày. Spec này không đổi phần đó.
