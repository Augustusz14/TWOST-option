# Tasks: Heat Tracker kiểu Dots vẽ như mẫu, Intensity của Dots có tác dụng

**Input**: `specs/006-heat-dots-intensity/` (spec.md, plan.md, research.md, data-model.md, contracts/dots-style.md, quickstart.md)

**Tests**: có, vì hiến chương IV bắt phần vẽ có kiểm thử bằng số.

## Phase 1: Foundational

- [x] T001 Đo lại nguyên nhân Intensity: đếm chấm theo cách cũ trên lưới 1m 22/12 (research.md mục 4)

## Phase 2: User Story 1 - Dots trông như mẫu ở mọi mức phóng to (P1) 🎯 MVP

**Goal**: chấm to theo khoảng cách strike, có quầng sáng; hàng của mức giữ như mẫu.

**Independent Test**: kiểm thử cỡ chấm ở bốn khoảng cách; đo điểm ảnh trên chart thật.

- [x] T002 [US1] Kiểm thử cỡ chấm (hàm thuần, bốn khoảng cách 15, 110, 214, 455 px, bậc 1 và 6) trong tests/test_indicator.py
- [x] T003 [US1] Hàm cỡ chấm `dotSize(tier, barWidth, gap)` theo data-model.md trong panel/indicators/heat-tracker.js, xuất qua panel/indicator.js
- [x] T004 [US1] Ảnh chấm kèm quầng sáng vẽ sẵn theo (màu, bán kính, tỉ lệ điểm ảnh), vẽ bằng `drawImage`; không có `document` hoặc bán kính dưới 3 px thì vẽ `arc` như cũ, trong panel/indicators/heat-tracker.js
- [x] T005 [US1] Kiểm thử vẽ thật: strike cách 455 px thì bán kính 36,4 px và số chấm không đổi, trong tests/test_indicator.py (node không có `document` nên đi nhánh `arc`; nhánh ảnh quầng sáng kiểm trong trình duyệt, T012)

## Phase 3: User Story 2 - Intensity của Dots có tác dụng (P2)

**Goal**: Intensity là ngưỡng so với chấm lớn nhất cùng phút.

**Independent Test**: đếm chấm ở "all", 50%, 90%.

- [x] T006 [US2] Kiểm thử: "all" trùng bản cũ; 50%, 90% chỉ bớt chấm, không đổi bậc; N = 5 ở 50% giảm từ 20% số chấm, trong tests/test_indicator.py
- [x] T007 [US2] `dotsOf`: ngưỡng `max(DOT_MIN, cut)` thay cho cắt theo hạng, trong panel/indicators/heat-tracker.js
- [x] T008 [US2] Thanh Intensity của Dots ghi "all" khi dưới 25%, trong panel/settings.js

## Phase 4: User Story 3 - Strength và nhãn giữ như cũ (P3)

- [x] T009 [US3] Strength nhân độ đậm cả ảnh chấm kèm quầng sáng; kiểm thử Strength 50% giữ số chấm, giảm độ đậm, trong tests/test_indicator.py

## Phase 5: Polish

- [x] T010 Ghi số đo 25/12 và nghĩa mới của Intensity vào docs/heat-tracker-cai-dat.md mục 3 và specs/002-heat-tracker-exposure/contracts/heat-tracker-settings.md
- [x] T011 Chạy `python -m unittest` toàn bộ
- [x] T012 Kiểm trên chart thật theo quickstart.md: đo cỡ chấm, quầng sáng, Intensity, ảnh chụp cho người dùng; chỉnh độ đậm quầng sáng nếu mép vệt bậc 6 ở 214 px lệch khỏi 0,3 tới 0,4 (đã chỉnh 0,6 → 0,4). Chart thật chỉ kiểm được phần cỡ chấm trước khi phiên đóng; Intensity và cảnh 445 px kiểm bằng hàm vẽ của tool trên lưới 1m 22/12 trong trình duyệt

## Dependencies

- T002 → T003 → T004 → T005; T006 → T007 → T008; T009 sau T004; T010 tới T012 sau cùng.
- US1 và US2 sửa cùng một file nên làm lần lượt, không song song.
