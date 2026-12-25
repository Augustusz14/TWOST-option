# Data Model: chấm của kiểu Dots

Không có dữ liệu mới từ server. Phần dưới là các đại lượng mà hàm vẽ dùng.

## Chấm

| Trường | Nghĩa | Ràng buộc |
|---|---|---|
| `i` | chỉ số strike trong lưới | ô khác 0 |
| `share` | trị tuyệt đối của ô / ô lớn nhất cùng cột | từ `max(0,25, dotCut)` tới 1 |
| `tier` | bậc 1 tới 6 theo `share` trên thang 25% tới 100% chia 8 nấc, ba nấc đầu gộp | không đổi theo `dotCut` |
| đường kính | `max(min(cột, 7) × DOT_SIZE[tier], 0,16 × khoảng cách strike × Q[tier])` | `DOT_SIZE` = 0,435; 0,505; 0,585; 0,67; 0,84; 1. `Q` = 0,25; 0,571; 0,679; 0,786; 0,893; 1 |
| độ đậm | `DOT_ALPHA[tier] × dotStrength` | `DOT_ALPHA` = 0,22; 0,28; 0,345; 0,46; 0,655; 0,94 |
| quầng sáng | bóng cùng màu, mờ 0,9 bán kính | chỉ khi bán kính từ 3 px |

## Cài đặt (không đổi tên khoá)

| Khoá | Thang | Mặc định | Nghĩa từ bản này |
|---|---|---|---|
| `dotCut` (hiện là Intensity) | 0 tới 0,97, bước 0,002 | 0 ("all") | ẩn chấm có `share` dưới `dotCut`; dưới 0,25 thì như "all" |
| `dotStrength` (hiện là Strength) | 0,1 tới 1, bước 0,05 | 1 | nhân độ đậm cả chấm và quầng sáng |

Chọn N strike (`n`) và Hold làm sau bước ẩn theo `dotCut`, như trước làm sau mốc 25%.
