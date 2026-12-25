# Contract: phần Dots của hộp Style (Heat Tracker)

Sửa từ `specs/002-heat-tracker-exposure/contracts/heat-tracker-settings.md`. Chỉ ghi phần đổi.

| Nút | Khi nào hiện | Giá trị | Mặc định | Tác động trên chart |
|---|---|---|---|---|
| Intensity | Type = Dots (riêng của tool, mẫu không có) | 0 tới 97%, dưới 25% ghi "all" | all | ẩn chấm nhỏ hơn mức này so với chấm lớn nhất cùng phút; chấm còn lại giữ cỡ và độ đậm |
| Strength | Type = Dots (riêng của tool) | 10 tới 100% | 100% | độ đậm của chấm và quầng sáng |

Cỡ chấm (không có nút): to theo khoảng cách strike như mẫu, xem [data-model.md](../data-model.md).

Hàng của mức (Wall 1, 2, 3 ở Inputs) vẫn vẽ ở kiểu Dots như mẫu; tắt Wall thì hàng mất.
