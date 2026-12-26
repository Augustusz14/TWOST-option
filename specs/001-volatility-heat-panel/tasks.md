# Tasks: Volatility và Heat Tracker trong Option Terminal

## Phase 1: Nền tảng
- [x] T001 Giải IV và greeks trong server/pricing.py
- [x] T002 Nguồn dữ liệu có cache trong server/yahoo.py
- [x] T003 Máy chủ cục bộ trong server/app.py

## Phase 2: User Story 1 - Volatility (P1)
- [x] T004 [US1] Tính 10 phần trong server/volatility.py
- [x] T005 [US1] Thư viện biểu đồ trong panel/charts.js
- [x] T006 [US1] Trang Volatility trong panel/app.js

## Phase 3: User Story 2 - Heat Tracker (P1)
- [x] T007 [US2] Lưới GEX, wall, flip trong server/gex.py
- [x] T008 [US2] Indicator Heat Tracker + wall + flip + GWAP trong panel/indicator.js, độc lập với thư viện chart

## Phase 4: User Story 4 - Trigger (P2)
- [x] T009 [US4] Nhận đặc tả docs/trigger-volatility.json từ subagent
- [x] T010 [US4] Bộ máy trigger trong server/triggers.py và khung thông báo

## Phase 5: User Story 3 - Ghép vào Option Terminal (P2)
- [x] T011 [US3] Công cụ ghép tools/patch_terminal.py, thử với file giả lập
- [ ] T012 [US3] Nối indicator vào chart có sẵn; Ghép với file Option Terminal thật (chờ người dùng tải về)

## Phase 6: Kiểm chứng
- [x] T013 Kiểm thử tự động trong tests/
- [x] T014a [US5] Session riêng ghi số Quantdecay từng ngày vào data/quantdecay/YYYY-MM-DD.json: 24 phiên, 20/11 tới 24/12/2026
- [x] T014 [US5] Đối chiếu từng ngày trong 1 tháng bằng tools/compare_month.py: bảng dùng 24 phiên, so được 13 (08/12 tới 24/12), 11 phiên trước đó trtrade1 không còn số. Kết quả từng thẻ ở docs/doi-chieu-quantdecay.md
- [x] T015 [US5] Tìm nguyên nhân IV 0DTE lệch: giờ đáo hạn 17:00 thay vì 16:00, lấy khung sớm một phút, trộn hai strike. Đã sửa. Phiên thường 42/48 (88%), để riêng 7/8, CHƯA đạt 95%; ngày đóng sớm 24/12 lệch 5 điểm, chưa rõ. Số đo ở docs/suy-nguoc-cong-thuc.md, mục 26/12/2026
- [x] T016 Suy ngược công thức GEX, flip, GWAP từ số hiển thị, ghi ở docs/suy-nguoc-cong-thuc.md
- [x] T017 Tìm nguồn gốc hệ số ở strike bội số 5: là phần gamma thứ hai ở các kỳ kiểu thứ Sáu, chỉ có ở Exposure, chấm 24/12 trên 96% cho kỳ từ 8 ngày của QQQ và SPY. Vì sao mẫu cộng phần đó vẫn là giả thuyết. Xem docs/suy-nguoc-cong-thuc.md, mục 26/12/2026
