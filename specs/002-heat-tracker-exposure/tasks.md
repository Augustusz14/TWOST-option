# Tasks: Heat Tracker và Exposure trên chart

## Phase 1: Nền
- [x] T001 Nguồn realtime trong server/trtrade.py
- [x] T002 Giờ đáo hạn 17:00 dùng chung trong server/volatility.py và server/gex.py
- [x] T003 API Exposure bốn greek, mọi kỳ hạn trong server/exposure.py
- [x] T004 Ghi đủ mục cài đặt vào contracts/heat-tracker-settings.md

## Phase 2: User Story 1 - Heat Tracker realtime (P1)
- [x] T010 [US1] Lưới, flip, wall dùng số realtime, trả nguồn và giờ
- [x] T011 [US1] Heat Tracker cho DEX, VEX, CHEX (tham số greek)
- [ ] T012 [US1] Giao diện ghi nguồn và giờ của từng loại số

## Phase 3: User Story 2 - Cài đặt (P1)
- [ ] T020 [US2] Quan sát trên mẫu tác động từng mục, ghi vào checklists/parity.md (cần đăng nhập)
- [ ] T021 [US2] Hộp cài đặt ba tab, mục ẩn hiện theo Type
- [ ] T022 [US2] Kiểu vẽ Line với Intensity, Strength
- [ ] T023 [US2] Kiểu vẽ Dots với số strike, nhãn, giữ hàng
- [ ] T024 [US2] Kiểu vẽ Surface với Opacity
- [ ] T025 [US2] Màu, hoàn tác, bộ màu
- [ ] T026 [US2] Ok, Cancel, Esc, Templates, lưu qua lần tải lại
- [ ] T027 [US2] Visibility theo khung thời gian

## Phase 4: User Story 3 - Exposure (P1)
- [ ] T030 [US3] Thanh call và put theo strike, dính trục giá
- [ ] T031 [US3] Đổi greek và kỳ hạn; hộp cài đặt Exposure (cần đọc trên mẫu)

## Phase 5: User Story 4 - Thao tác chart (P2)
- [ ] T040 [US4] Kéo, zoom, con trỏ, đổi mã và khung
- [ ] T041 [US4] Ẩn, xoá, thêm lại indicator, dùng được bằng bàn phím

## Phase 6: Kiểm chứng
- [ ] T050 Thử hết checklists/parity.md bằng chuột
- [ ] T051 Thử hết checklists/parity.md bằng bàn phím
- [ ] T052 Đối chiếu số theo phút và theo 21 ngày
