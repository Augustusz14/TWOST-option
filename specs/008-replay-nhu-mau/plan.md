# Implementation Plan: Replay (back test) chạy như Quantdecay

**Branch**: `indicator-exposure` (chưa tách nhánh riêng) | **Date**: 2026-12-26 | **Spec**: [spec.md](spec.md)

## Summary

Ba việc, làm bằng các sửa nhỏ vì file `panel/terminal.js` đang có người khác cùng sửa:

1. **Không lộ số của tương lai.** Phép cắt số tới giờ đang xem nằm trong một file riêng không đụng giao diện, `panel/replay.js`. Khung bên phải và các lớp chỉ có một ảnh chụp đều đi qua đó.
2. **Exposure như mẫu.** Máy chủ có thêm một bảng, `server/exposure.py: at_open`, gọi bằng `replay=1` kèm `session`. Bảng cuối phiên (`_past`) giữ nguyên công thức.
3. **Mở, chọn ngày, đổi mã như mẫu.** Sửa trong phần Replay của `panel/terminal.js`.

## Cách tính Exposure trong Replay

Mẫu đổi bảng đúng một lần mỗi phiên, lúc 09:31, rồi đứng yên tới 17:00 (thử 8 giờ mỗi ngày, 09 tới 23/12/2026, `data/ours/exposure-thu/replay/README.md`).

| Phần | Lấy từ đâu |
|---|---|
| OI | Suy từ GEX, DEX của trtrade1 lúc đóng cửa phiên **trước** (`gex._book`) |
| Giá | Phút đầu tiên của phiên đang xem |
| IV | Mặt IV muộn nhất mà nguồn có tới 09:31 của phiên đang xem; không có thì IV cuối phiên trước, và ghi rõ |
| Lãi suất | 4,7%, như lúc phiên mở (`LIVE_RATE`) |
| Kỳ xa nguồn không trả riêng | Cộng vào All như Heat Tracker (`gex.far_ready`); chỉ có số ròng |
| Trước 09:31 | Bảng cuối phiên trước, công thức cũ |

### Độ khớp (chấm chính hàm `at_open`, QQQ, 10 phiên 09 tới 23/12, bỏ 21/12)

CR, PS, wall phải trùng strike; flip lệch tới 0,67; cùng trống là đúng. Cách tính lấy nguyên từ quy tắc đã khoá ở vòng dò trước, lần này không chỉnh tham số nào.

| Nhóm | Số bảng | CR | PS | Flip | Wall | Chung |
|---|---|---|---|---|---|---|
| Từ 8 ngày | 47 | 44 | 45 | 40 | 44 | 92% |
| 1 tới 7 ngày | 47 | 42 | 41 | 44 | 41 | 89% |
| **Mọi kỳ sau 0DTE** | 94 | 86 | 86 | 84 | 85 | **91%** |
| All | 10 | 10 | 4 | 8 | 5 | 68% |
| 0DTE | 9 | 5 | 6 | 8 | 5 | 67% |

- Bảy phiên có mặt IV buổi sáng khớp hơn ba phiên không có (09, 10, 23/12): All 79% và 42%; kỳ sau 0DTE 92% và 87%.
- Các bảng cùng một ngày không độc lập: 103 bảng nhưng chỉ có 10 ngày.
- Đổi sang OI sáng cùng ngày thì chỉ khớp 44% tới 62%, nên OI phiên trước là đúng.

## Technical Context

- JavaScript thuần, không bước build; Python 3 với numpy và requests. Không thêm thư viện.
- Nguồn duy nhất là trtrade1; số phiên cũ đã hỏi thì nằm trên đĩa, lần sau không hỏi lại.
- 08 và 09/12 nguồn đã bỏ: bảng cuối phiên lấy từ ảnh đã lưu, từ 35 tới 59 giây rồi báo lỗi thành 2,7 giây có số.

## Constitution Check

| Nguyên tắc | Kết quả |
|---|---|
| Số trung thực, có nguồn và giờ | Đạt: chú thích ghi phiên của OI, giờ của giá và IV, tỉ lệ khớp; chưa có số thì để trống kèm lý do |
| Key không ra ngoài | Đạt: không đụng tới |
| Kiểm thử bằng số | Đạt: `tests/test_replay.py`, 13 kiểm thử |
| Không thêm thư viện | Đạt |

## Kiểm bằng trình duyệt thật

Edge ẩn, chuột và bàn phím thật, máy chủ thử riêng: 25 mục, theo từng dòng của bảng đối chiếu trong spec. Kết quả ở [tasks.md](tasks.md).
