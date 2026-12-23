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
- [ ] T014a [US5] Session riêng ghi số Quantdecay từng ngày vào data/quantdecay/YYYY-MM-DD.json
- [ ] T014 [US5] Đối chiếu từng ngày trong 1 tháng bằng tools/compare_month.py
- [ ] T015 [US5] Tìm nguyên nhân IV 0DTE lệch
- [x] T016 Suy ngược công thức GEX, flip, GWAP từ số hiển thị, ghi ở docs/suy-nguoc-cong-thuc.md
- [ ] T017 Tìm nguồn gốc hệ số ở strike bội số 5 (ảnh hưởng wall 2 và 3)
