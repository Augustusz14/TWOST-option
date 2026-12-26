# Tasks: Link GitHub nhập key, chạy số thời gian thực

## Phase 1: User Story 1 - Nhập key thấy số đang chạy (P1)
- [x] T001 Kiểm trtrade1 có cho trang web gọi thẳng: có, nhận header X-API-Key từ mọi địa chỉ
- [x] T002 [US1] Chạy server/ trong trình duyệt theo từng nhịp, trong pages/desk.py và pages/worker.js
- [x] T003 [US1] Nối giao diện với luồng tính, trong pages/desk.js
- [x] T004 [US1] Hiện hai phiên gần nhất trước, phiên cũ tải ở nền và lưu lại, trong pages/desk.py và pages/worker.js
- [x] T005 [US1] Giữ số vừa có khi nguồn lỗi tạm thời, trong server/trtrade.py (trước đây 429 làm số lùi về phiên trước)

## Phase 2: User Story 2 - Key do người dùng giữ (P1)
- [x] T010 [US2] Ô nhập, chọn nhớ key, nút đổi key, trong pages/index.html và pages/desk.js
- [x] T011 [US2] CSP chỉ cho kết nối tới trtrade1 và nơi chứa Pyodide, trong pages/index.html

## Phase 3: Đưa lên và đo
- [x] T020 Gói và đưa lên nhánh gh-pages bằng tools/build_pages.py, bật GitHub Pages
- [x] T021 Kiểm thử gói và cách chạy từng nhịp, trong tests/test_pages.py và tests/test_trtrade.py
- [x] T022 So số với server ở cùng phút 12:19 ngày 24/12: GEX, DEX, Heat Tracker 1m và nến 1m trùng hết (SC-003)
- [x] T023 Rà nhánh gh-pages: không có key, chỉ có mã (SC-004)
- [x] T024 Ghi cách dùng vào README.md, sửa hiến chương lên 1.1.0
- [ ] T025 (chờ người dùng) Nhập key thật trên link và xem số chạy; phần này tới nay mới đo ở bản thử trên máy

## Phase 4: Hai bản xem theo kịp mã ngày 25 và 26/12
- [x] T030 Bản chụp có đủ lựa chọn mới: Exposure với `est=1`; bài thử so mọi tham số giao diện gửi đi với danh sách chụp, trong tools/snapshot_page.py và tests/test_pages.py. Ô Session (phiên cũ) cố ý không chụp vì mỗi phiên tốn tới 18 lượt hỏi trtrade1
- [x] T031 Bản chụp nói lý do khi không có số: lựa chọn chưa chụp, phiên khác, lỗi đã lưu mà thẻ đang giữ số cũ, file số không tải được, trong tools/snapshot_page.py
- [x] T032 Gói lại từ mã hiện tại và chạy ở cổng 8772: trang mở được, bộ tính nạp được, Heat Tracker, Exposure, EOD levels có số
- [x] T033 So trang với server lúc phiên mở (dựng lại 12:50 ngày 24/12 từ số trtrade1): 29 địa chỉ, 95.440 số trùng hết, có cả `est=1` (SC-003). Bài thử với nguồn giả giữ phép so này trong tests/test_pages.py
- [x] T034 Quét key: không có trong gói và trong bản chụp (SC-004)
- [ ] T035 (chờ người dùng duyệt) Gói lại sau khi `panel/` sửa xong rồi đưa lên link: `python -m tools.build_pages --push`
- [ ] T036 (chờ người dùng duyệt) Chụp lại rồi cập nhật bản đã đăng trên claude.ai: `python tools/snapshot_page.py`
- [x] T037 Bỏ khung sau giờ đóng cửa (13:00 ngày đóng sớm, 16:00 ngày thường), trong server/trtrade.py và tests/test_trtrade.py: ngày 24/12 nguồn trả thêm khung 13:14 nên trang lệch với server. So lại phiên 24/12 cả ba mã: 24 bảng Exposure và EOD levels trùng hết. Còn lệch ở vài phút nguồn đã sửa sau khi máy lưu (QQQ 09:30 và 10:02, SPY 11:12) và ở dải Expected range, vì trang không có giá 09:00 mà máy đã ghi (FR-002)
