# Tasks: Heat Tracker và Exposure trên chart

## Phase 1: Nền
- [x] T001 Nguồn realtime trong server/trtrade.py
- [x] T002 Giờ đáo hạn 17:00 dùng chung trong server/volatility.py và server/gex.py
- [x] T003 API Exposure bốn greek, mọi kỳ hạn trong server/exposure.py
- [x] T004 Ghi đủ mục cài đặt vào contracts/heat-tracker-settings.md

## Phase 2: User Story 1 - Heat Tracker realtime (P1)
- [x] T010 [US1] Lưới, flip, wall dùng số realtime, trả nguồn và giờ
- [x] T011 [US1] Heat Tracker cho DEX, VEX, CHEX (tham số greek)
- [x] T012 [US1] Giao diện ghi nguồn và giờ của từng loại số (26/12: góc dưới mỗi thẻ và mỗi khung bên; bảng đầy đủ mở từ ô trạng thái trên cùng; `panel/sources.js`)

## Phase 3: User Story 2 - Cài đặt (P1)
- [x] T020 [US2] Quan sát trên mẫu tác động từng mục, ghi vào checklists/parity.md (đọc xong 26/12, xem quan-sat-mau.md). Mẫu chưa cho thấy: lưu và áp dụng một mẫu trong Templates, Save as default; hình của Move to và No scale; độ hút của Magnet; Ray, Horizontal line, Vertical line, Short position mới đọc tên; lưu bố cục; hình của Big Option Trades
- [x] T021 [US2] Hộp cài đặt ba tab, mục ẩn hiện theo Type
- [x] T022 [US2] Kiểu vẽ Line với Intensity, Strength
- [x] T023 [US2] Kiểu vẽ Dots với số strike, nhãn, giữ hàng
- [x] T024 [US2] Kiểu vẽ Surface với Opacity
- [x] T025 [US2] Màu, hoàn tác, bộ màu
- [x] T026 [US2] Ok, Cancel, Esc, Templates, lưu qua lần tải lại
- [x] T027 [US2] Visibility theo khung thời gian

## Phase 4: User Story 3 - Exposure (P1)
- [x] T030 [US3] Thanh call và put theo strike, dính trục giá
- [x] T031 [US3] Đổi greek và kỳ hạn; hộp cài đặt Exposure (đã đọc trên mẫu 21 và 24/12)

## Phase 5: User Story 4 - Thao tác chart (P2)
- [x] T040 [US4] Kéo, zoom, con trỏ, đổi mã và khung
- [x] T041 [US4] Ẩn, xoá, thêm lại indicator, dùng được bằng bàn phím

## Phase 6: Kiểm chứng
- [x] T050 Thử hết checklists/parity.md bằng chuột (26/12; bảng chọn màu của Windows không bấm được bằng công cụ, đặt giá trị qua ô màu)
- [x] T051 Thử hết checklists/parity.md bằng bàn phím (26/12; riêng dời hình đã vẽ chỉ có chuột)
- [ ] T052 Đối chiếu số theo phút và theo 21 ngày
