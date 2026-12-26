# Tasks: Replay (back test) chạy như Quantdecay

**Input**: [spec.md](spec.md), [plan.md](plan.md)

## Phase 1: Tìm nguyên nhân

- [x] T001 Dựng lại đúng lỗi trong ảnh: chạy mã của trang GitHub bản 25/12 01:43 thì ra đúng câu báo; mã hiện tại thì có số
- [x] T002 Thử từng dòng của hướng dẫn mục 10 trên bản hiện tại, ghi bảng đối chiếu vào spec.md
- [x] T003 Chấm cách tính "OI phiên trước, giá và IV đầu phiên" với 10 phiên mẫu trước khi viết vào tool

## Phase 2: User Story 1 - Không lộ số của tương lai (P1)

- [x] T004 [US1] `known`, `gammaAt`, `firedBy` trong panel/replay.js, kiểm thử bằng số
- [x] T005 [US1] Khung Triggers: giá, flip, GWAP, lần bắn lấy tới giờ đang xem; bỏ phần trạng thái luật của lúc này
- [x] T006 [US1] Khung Exposure, Key Levels và các lớp OI, OI × IV, skew, Expected range: ảnh chụp muộn hơn giờ đang xem thì để trống kèm lý do

## Phase 3: User Story 2 - Exposure như mẫu (P1)

- [x] T007 [US2] `at_open` và `replay=1` trong server/exposure.py, kiểm thử bằng số
- [x] T008 [US2] Giao diện đổi bảng ở 09:31; vạch giá ở khung bên phải chạy theo nến
- [x] T009 [US2] Chú thích ghi phiên của OI, giờ giá và IV, độ khớp đã đo
- [x] T010 [US2] Phiên nguồn đã bỏ (08, 09/12): lấy bảng đã lưu của chính ngày đó, không hỏi từng kỳ

## Phase 4: User Story 3 - Mở, chọn ngày, đổi mã (P2)

- [x] T011 [US3] Mở ở 09:30, khung giá và khung giờ về tự động; nhảy giờ mà nến ra ngoài khung thì về tự động
- [x] T012 [US3] Ngày nghỉ sang phiên kế, có câu báo; ngoài khoảng thì ở nguyên và ghi khoảng xem được
- [x] T013 [US3] Đổi mã giữ ngày và giờ

## Phase 5: Kiểm lại

- [x] T014 Toàn bộ kiểm thử tự động
- [x] T015 25 mục bằng trình duyệt thật
- [x] T016 Dựng lại trang GitHub và đẩy lên (người dùng cho phép 26/12): bản `89d0a79`; thử trước trên máy đúng cảnh trong ảnh (1m, 24/12, 09:30 và 10:00) không còn lỗi, rồi so 20/20 file trên link trùng với bản đã thử

## Phase 6: Công thức Exposure mới (tối 26/12/2026)

- [x] T017 [US2] Giải ngược bốn greek từng hợp đồng của mẫu: lãi suất 4,5%, thời gian từ 16:00 phiên trước tới 17:00 ngày đáo hạn, mỗi strike một IV
- [x] T018 [US2] `server/model.py`; `at_open` dùng OI, IV cuối phiên trước và giá mở cửa; kiểm thử bằng số
- [x] T019 [US2] Phần kỳ xa của All, tới 120 ngày: `far_whole` trong server/gex.py, `near_part` trong server/model.py
- [x] T020 [US2] Ô Session trong Replay chỉ đổi OI và IV, giá giữ nguyên (đã sửa trong mã)
- [x] T021 [US2] Chấm lại 12 phiên, bốn greek: GEX 94,3%, DEX 91,8%, CHEX 90,3%, VEX 89,2% (plan.md)
- [x] T022 Chấm lại Heat Tracker: không đổi số nào
- [x] T023 Hộp cài đặt, tooltip, menu ba chấm và hình vẽ của Exposure: thử lại trên trang ở Replay 17/12 11:00, khung 1m
- [ ] T024 Dựng lại trang GitHub với công thức mới (hỏi người dùng trước khi đẩy)

## Còn lại, chưa làm được

- Nến ngoài giờ và ngày trước 08/12/2026: trtrade1 không có.
- VEX trong Replay mới khớp 89,2%, thấp nhất ở wall và ở All.
- All của GEX mới 41/48 (85%): ba phiên 09, 10, 11/12 thiếu phần kỳ xa vì nguồn đã bỏ phiên trước, không lấy lại được.
- Bảng trước 09:31 khớp 75,7%, công thức mới chỉ lên 77,5% nên giữ cách cũ.
- SPY: chưa có bảng Replay mẫu để so.
- Cột Heat Tracker của kỳ sau 0DTE ở phiên cũ dùng IV và OI cuối phiên đó (xem Assumptions của spec).
