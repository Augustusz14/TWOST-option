# Tasks: Bảng test đối chiếu Heat Tracker

## Phase 1: Dữ liệu
- [x] T001 Tải kỳ hạn khác của 10 phiên trong tools/parity/fetch_expiries.py
- [x] T002 Tính lại mức từng phút trong tools/parity/model.py

## Phase 2: User Story 1 - Bảng từng phút (P1)
- [x] T010 [US1] Xuất data/parity/minutes.csv và docs/doi-chieu-heat-tracker.md trong tools/parity/report.py
- [x] T011 [US1] Test phép tính trong tests/test_parity.py

## Phase 3: User Story 2 - Hồi quy (P1)
- [x] T020 [US2] Dò tham số, để riêng từng phiên trong tools/parity/fit.py
- [x] T021 [US2] Lặp 5 vòng, CHƯA đạt 95%
- [x] T022 [US2] Đo phần lệch do thiếu dữ liệu

## Phase 4: User Story 3 - Cài đặt (P2)
- [x] T030 [US3] Bảng từng cài đặt trong tools/parity/report.py

## Phase 5: Bàn giao
- [x] T040 Gửi công thức kèm số đo cho phiên giữ server/
- [ ] T041 (ĐANG CHỜ trtrade1 có khối lượng từng hợp đồng 0DTE; người dùng không nhận nguồn khác) thêm khối lượng 0DTE vào mô hình rồi chấm lại. Có thể là cả khối lượng trong ngày chứ không phải 6%, xem research.md mục 26/12/2026
- [x] T042 Kiểm quy tắc cộng dồn và chấm lại trong tools/parity/cumulative.py
- [x] T043 Kiểm quy tắc CR, PS, flip trên lưới 16, 18, 21/12: khớp 234/234 cột khung 5m
- [x] T044 Kiểm lưới 18/12 và giả thuyết kỳ xa bị cộng thừa (tools/parity/far_weight.py): không được ủng hộ
- [x] T045 Lấy GEX gộp mọi kỳ (tools/parity/fetch_all.py) và so từng ô: 10 kỳ thì thiếu, đủ kỳ thì thừa
- [x] T046 Tìm danh sách kỳ hạn Heat Tracker cộng: số đo nghiêng về không có danh sách cố định, ô chỉ cộng hợp đồng có khớp lệnh trong cột; trtrade1 không trả riêng kỳ xa trên 35 ngày kể cả khi phiên mở, nên không ghi từng kỳ được. Xem research.md mục 26/12/2026
- [ ] T046a (CHỜ phiên QQQ từ 28/12/2026, không bắt buộc) chấm lại hệ số 0,5 của phần kỳ xa trên phiên chưa dùng để chọn nó. Phép thử trên SPY đã dừng ngày 26/12/2026 vì phạm vi chỉ còn QQQ (docs/pham-vi.md); trtrade1 không có số trước 08/12 nên các phiên cũ hơn không dùng được
- [x] T047 Thử ngày cắt kỳ hạn trên ba lưới: 16/12 ủng hộ cắt ở tháng 1, 18/12 thì không; chưa áp dụng
- [x] T048 Kiểm hiệu chỉnh strike bội số 5: nên tắt cho Heat Tracker QQQ (server do phiên Clone option sửa)
- [x] T049 Kiểm giả thuyết ô chỉ cộng kỳ có khớp lệnh trong cột (khung 5m): có dấu hiệu, giải thích phần nhỏ, không đoán được từ trtrade1
- [x] T050 Kiểm ở khung 1m, 22/12: ủng hộ việc hợp đồng không khớp lệnh thì vắng mặt trong cột
- [x] T051 Trọng số phần trong tiền của kỳ sau: chấm trên 45 cột để riêng, KHÔNG nhận làm công thức (ô sát hơn, PS vẫn sai)
