# Implementation Plan: Heat Tracker kiểu Dots vẽ như mẫu, Intensity của Dots có tác dụng

**Branch**: `indicator-exposure` (chưa tách nhánh riêng) | **Date**: 2026-12-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/006-heat-dots-intensity/spec.md`

## Summary

Hai lỗi cùng một chỗ, hàm vẽ kiểu Dots trong `panel/indicators/heat-tracker.js`:

1. **"Vẫn còn line"**: chấm bị khoá tối đa 7 px, trong khi hàng sáng của mức dày 10% khoảng cách strike. Khi trục giá phóng to (strike cách 445 px) hàng dày 45 px, chấm chỉ 7 px. Mẫu cho chấm to theo khoảng cách strike (16% khoảng cách ở bậc lớn nhất) và có quầng sáng, nên vệt chấm trùm lên hàng của mức. Sửa: cỡ chấm = số lớn hơn giữa cỡ cũ (đo khi strike sát nhau) và một phần khoảng cách strike theo bậc; thêm quầng sáng vẽ sẵn thành ảnh nhỏ để không chậm khi rê chuột. Hàng của mức giữ nguyên vì mẫu cũng vẽ.
2. **Intensity không làm gì**: thanh đang cắt theo hạng trên cả lưới. Chấm được chọn (5 strike lớn nhất mỗi phút, từ 25% ô lớn nhất cột) gần như luôn có hạng trên 0,9, nên kéo tới 50% không mất chấm nào. Sửa: Intensity là ngưỡng so với chấm lớn nhất cùng phút, thay cho mốc 25% khi lớn hơn 25%.

Chi tiết số đo và lựa chọn: [research.md](research.md).

## Technical Context

**Language/Version**: JavaScript thuần ES module (panel/), không bước build; Python 3.13 cho kiểm thử gọi node

**Primary Dependencies**: canvas 2D của trình duyệt; node để chạy kiểm thử vẽ (đã dùng ở `tests/test_indicator.py`)

**Storage**: cài đặt Heat Tracker lưu như cũ (localStorage của panel); không đổi tên khoá `dotCut`, `dotStrength`

**Testing**: `python -m unittest tests.test_indicator` (node chạy hàm vẽ trên lưới 1m của mẫu ngày 22/12); đo điểm ảnh trên chart thật bằng preview "volatility" (cổng 8765)

**Target Platform**: trình duyệt máy bàn, tỉ lệ điểm ảnh 1 hoặc 2

**Project Type**: web app cục bộ (server Python + giao diện JS)

**Performance Goals**: chart vẽ lại mỗi lần rê chuột (requestAnimationFrame); kiểu Dots với N = all, 390 cột, không chậm hơn rõ so với trước (ảnh quầng sáng vẽ sẵn, mỗi chấm một lần `drawImage`)

**Constraints**: kiểu Line, Surface và các mức không đổi; khi strike sát nhau chấm giữ đúng cỡ cũ (độ khớp 1m đã đo); không lấy mã của mẫu, chỉ đo ảnh

**Scale/Scope**: một file vẽ, một dòng trong hộp Settings, kiểm thử và ghi chú

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Nguyên tắc | Trước Phase 0 | Ghi chú |
|---|---|---|
| I. Số liệu trung thực | Đạt | Không đổi số nào; ghi chú phân rõ phần đo trên mẫu và phần suy ra (bốn bậc giữa, độ đậm quầng sáng) |
| II. Tự tính, tự thiết kế | Đạt | Cỡ chấm đo bằng điểm ảnh trên chart mẫu, mã tự viết |
| III. Key ở lại trên máy | Đạt | Không đụng key |
| IV. Kiểm được bằng số | Đạt | Kiểm thử node cho cỡ chấm và Intensity; đo điểm ảnh trên chart thật |
| V. Đơn giản | Đạt | Không thêm thư viện |
| Giới hạn | Đạt | Chỉ phần vẽ |

### Kiểm lại sau Phase 1

| Nguyên tắc | Kết quả | Ghi chú |
|---|---|---|
| I | Đạt | `docs/heat-tracker-cai-dat.md` ghi bảng số đo 25/12 và đánh dấu phần suy ra |
| IV | Đạt | kiểm thử mới: cỡ chấm ở ba khoảng cách, Intensity chỉ bớt chấm, mặc định trùng bản cũ |
| V | Đạt | ảnh quầng sáng dùng canvas có sẵn; trong node (không có `document`) vẽ chấm thường |

## Project Structure

### Documentation (this feature)

```text
specs/006-heat-dots-intensity/
├── spec.md
├── plan.md              # file này
├── research.md          # số đo mẫu 25/12, lựa chọn cỡ chấm, quầng sáng, Intensity
├── data-model.md        # chấm, bậc, cỡ; nghĩa của dotCut
├── quickstart.md        # cách kiểm trên chart và bằng kiểm thử
├── contracts/
│   └── dots-style.md    # hợp đồng phần Dots của hộp Style (sửa từ 002)
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
panel/indicators/heat-tracker.js   # dotsOf (Intensity), cỡ chấm theo khoảng cách, ảnh quầng sáng
panel/settings.js                  # thanh Intensity của Dots: thang và chữ hiện
tests/test_indicator.py            # kiểm thử cỡ chấm và Intensity mới
docs/heat-tracker-cai-dat.md       # mục 3 kiểu Dots: số đo 25/12
specs/002-heat-tracker-exposure/contracts/heat-tracker-settings.md  # nghĩa mới của Intensity ở Dots
```

**Structure Decision**: chỉ sửa trong `panel/indicators/heat-tracker.js` và hộp Settings; không đổi server, Pine hay trang GitHub (trang GitHub tự lấy panel/ khi build).

## Complexity Tracking

Không có vi phạm hiến chương cần giải thích.
