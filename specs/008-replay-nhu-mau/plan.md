# Implementation Plan: Replay (back test) chạy như Quantdecay

**Branch**: `indicator-exposure` (chưa tách nhánh riêng) | **Date**: 2026-12-26 | **Spec**: [spec.md](spec.md)

## Summary

Ba việc, làm bằng các sửa nhỏ vì file `panel/terminal.js` đang có người khác cùng sửa:

1. **Không lộ số của tương lai.** Phép cắt số tới giờ đang xem nằm trong một file riêng không đụng giao diện, `panel/replay.js`. Khung bên phải và các lớp chỉ có một ảnh chụp đều đi qua đó.
2. **Exposure như mẫu.** Máy chủ có thêm một bảng, `server/exposure.py: at_open`, gọi bằng `replay=1` kèm `session`. Bảng cuối phiên (`_past`) giữ nguyên công thức.
3. **Mở, chọn ngày, đổi mã như mẫu.** Sửa trong phần Replay của `panel/terminal.js`.

## Cách tính Exposure trong Replay

Mẫu đổi bảng đúng một lần mỗi phiên, lúc 09:31, rồi đứng yên tới 17:00 (thử 8 giờ mỗi ngày, 09 tới 23/12/2026, `data/ours/exposure-thu/replay/README.md`).

Công thức đổi tối 26/12/2026, sau khi giải ngược bốn greek từng hợp đồng của mẫu. Bảng 09:31 của mẫu là bảng cuối phiên **trước**, chỉ thay giá.

| Phần | Lấy từ đâu |
|---|---|
| OI | Giải riêng từng hợp đồng từ GEX, DEX của trtrade1 lúc đóng cửa phiên trước (`model.solve`) |
| IV | Cùng bảng cuối phiên trước. Mỗi strike một số, lấy từ quyền ngoài tiền (`model.table_iv`) |
| Giá | Phút đầu tiên của phiên đang xem |
| Thời gian | Từ 16:00 phiên trước tới 17:00 ngày đáo hạn. Phiên trước đóng sớm lúc 13:00 vẫn tính từ 16:00 |
| Lãi suất | 4,5% (`model.RATE`). Greek của trtrade1 thì đọc với lãi suất 0 |
| Kỳ xa nguồn không trả riêng | All cộng các kỳ tới 120 ngày, đủ bốn greek, tách từ bản gộp của phiên trước (`gex.far_whole`, `model.near_part`). Không có bản gộp thì All thiếu phần này và ghi rõ. Chỉ QQQ |
| Ô Session | Đổi sang bảng của phiên đó, giá vẫn là của ngày đang xem |
| Trước 09:31 | Bảng cuối phiên trước, công thức cũ |

Công thức viết đủ, cách tách kỳ xa và phần đính chính lãi suất: mục cuối của `docs/suy-nguoc-cong-thuc.md`.

### Độ khớp (chấm chính hàm `at_open`, QQQ, 12 phiên 09 tới 24/12/2026)

CR, PS, wall phải trùng strike; flip lệch không quá 0,25 USD; cùng trống là đúng. Mức của mẫu tính từ bảng từng strike của mẫu, cùng một quy tắc chọn mức. Mỗi greek 137 bảng, 548 mức.

| Greek | Nhóm | Số bảng | CR | PS | Flip | Wall | Chung |
|---|---|---|---|---|---|---|---|
| GEX | All | 12 | 12 | 9 | 11 | 9 | 85% |
| GEX | 0DTE | 12 | 12 | 12 | 10 | 12 | 96% |
| GEX | 1 tới 7 ngày | 55 | 53 | 47 | 52 | 51 | 92% |
| GEX | Từ 8 ngày | 58 | 56 | 57 | 57 | 57 | 98% |
| **GEX** | **Tổng** | 137 | 133 | 125 | 130 | 129 | **94,3%** |
| DEX | All | 12 | 9 | 9 | 12 | 9 | 81% |
| DEX | 0DTE | 12 | 11 | 8 | 11 | 10 | 83% |
| DEX | 1 tới 7 ngày | 55 | 45 | 48 | 53 | 48 | 88% |
| DEX | Từ 8 ngày | 58 | 56 | 58 | 58 | 58 | 99% |
| **DEX** | **Tổng** | 137 | 121 | 123 | 134 | 125 | **91,8%** |
| VEX | All | 12 | 10 | 8 | 11 | 9 | 79% |
| VEX | 0DTE | 12 | 11 | 12 | 12 | 10 | 94% |
| VEX | 1 tới 7 ngày | 55 | 47 | 47 | 52 | 44 | 86% |
| VEX | Từ 8 ngày | 58 | 53 | 55 | 56 | 52 | 93% |
| **VEX** | **Tổng** | 137 | 121 | 122 | 131 | 115 | **89,2%** |
| CHEX | All | 12 | 11 | 12 | 11 | 9 | 89,6% |
| CHEX | 0DTE | 12 | 11 | 12 | 12 | 11 | 96% |
| CHEX | 1 tới 7 ngày | 55 | 48 | 49 | 50 | 47 | 88% |
| CHEX | Từ 8 ngày | 58 | 55 | 57 | 47 | 53 | 91% |
| **CHEX** | **Tổng** | 137 | 125 | 130 | 120 | 120 | **90,3%** |

- VEX chưa đạt 90%. DEX và CHEX qua 90% khi gộp, nhưng từng mức thì chưa: DEX thiếu ở CR và PS, CHEX thiếu ở flip và wall.
- SC-003, kỳ sau 0DTE: GEX 430/452 (95,1%), DEX 424/452 (93,8%) đạt; VEX và CHEX cùng 406/452 (89,8%), chưa đạt.
- All của GEX 41/48 (85%), chưa đạt. Ba phiên 09, 10, 11/12 thiếu phần kỳ xa vì nguồn đã bỏ phiên trước. Chín phiên có đủ: GEX 35/36, DEX 32/36, VEX 31/36, CHEX 32/36.
- Tỉ lệ trên có cả phiên đã dùng để dò. Hằng số phần kỳ xa dò trên 14, 16, 18, 22, 24/12 và chấm riêng trên 15, 17, 21, 23/12. Quy ước của mẫu suy từ chính 12 phiên này.
- Bên trong tiền, phần kỳ xa mượn tỉ lệ của quyền ngoài tiền. All trên bốn phiên để riêng: DEX từ 11 lên 16/16, VEX từ 15 xuống 13/16, GEX 15/16 và CHEX 14/16 giữ nguyên.
- Các bảng cùng một ngày không độc lập: 137 bảng nhưng chỉ có 12 ngày.
- Bản đầu trong ngày 26/12 dùng giá và IV đầu phiên, lãi suất 4,7%. GEX lúc đó, 10 phiên: kỳ sau 0DTE 91%, All 68%, 0DTE 67%. Lần đó flip được lệch tới 0,67 USD và ít phiên hơn, nên không so thẳng với bảng trên.
- Đổi sang OI sáng cùng ngày thì chỉ khớp 44% tới 62%, nên OI phiên trước là đúng. Số này đo với bản đầu.

### Bảng trước 09:31

Vẫn dùng cách cũ. GEX, 12 phiên 08 tới 23/12, 596 mức:

| Cách | Khớp |
|---|---|
| Đang chạy | 451/596 = 75,7% |
| Công thức mới, giá trtrade1 | 462/596 = 77,5% |
| Công thức mới, giá của mẫu (chỉ để chẩn đoán) | 500/596 = 83,9% |

Công thức mới không hơn bao nhiêu nên không đổi. Giá trong bảng này của mẫu khác giá cuối phiên của trtrade1, có phiên lệch 3,6 USD; trtrade1 chỉ có giá trong giờ chính. Sửa được giá thì vẫn chưa tới 90%.

## Technical Context

- JavaScript thuần, không bước build; Python 3 với numpy và requests. Không thêm thư viện.
- Nguồn duy nhất là trtrade1; số phiên cũ đã hỏi thì nằm trên đĩa, lần sau không hỏi lại.
- 08 và 09/12 nguồn đã bỏ: bảng cuối phiên lấy từ ảnh đã lưu, từ 35 tới 59 giây rồi báo lỗi thành 2,7 giây có số.

## Constitution Check

| Nguyên tắc | Kết quả |
|---|---|
| Số trung thực, có nguồn và giờ | Đạt: chú thích ghi phiên của OI và IV, ngày của giá mở cửa, tỉ lệ khớp; chưa có số thì để trống kèm lý do |
| Key không ra ngoài | Đạt: không đụng tới |
| Kiểm thử bằng số | Đạt: `tests/test_replay.py` 15 kiểm thử, `tests/test_model.py` 9 kiểm thử |
| Không thêm thư viện | Đạt |

## Kiểm bằng trình duyệt thật

Edge ẩn, chuột và bàn phím thật, máy chủ thử riêng: 25 mục, theo từng dòng của bảng đối chiếu trong spec. Kết quả ở [tasks.md](tasks.md).
