# Hiến chương dự án Option

## Nguyên tắc cốt lõi

### I. Số liệu trung thực
Mỗi con số hiển thị phải kèm nguồn, giờ của dữ liệu và độ trễ. Ước tính phải ghi là ước tính. Thiếu dữ liệu thì để trống, không bịa và không ngoại suy.

### II. Tự tính, tự thiết kế
Công thức, mã nguồn và giao diện do dự án tự viết. Không sao chép mã, logo hay luồng dữ liệu trả phí của Quantdecay hoặc trtrade1.

### III. Key ở lại trên máy
API key chỉ nằm trong `.env`, ô nhập của Option Terminal, hoặc trình duyệt của người nhập nó trên trang GitHub của dự án. Trang đó chỉ được gửi key tới trtrade1. Không ghi key vào mã, log, tài liệu hay kết quả đối chiếu. Máy chủ chỉ nghe ở 127.0.0.1.

### IV. Kiểm được bằng số
Phần tính toán phải có kiểm thử tự động. Kết quả phải đối chiếu với nguồn độc lập và báo cả chỗ lệch.

### V. Đơn giản
Chỉ dùng Python kèm numpy, requests và JavaScript thuần, không cần bước build. Không thêm thư viện khi chưa cần.

## Giới hạn
Công cụ phục vụ đọc dữ liệu, không đặt lệnh và không khuyến nghị mua bán. Nguồn không chính thức chỉ dùng cá nhân, có cache và giới hạn lượt gọi.

## Quản trị
Thay đổi nguyên tắc phải ghi lý do và tăng phiên bản.

**Version**: 1.1.0 | **Ratified**: 2026-12-21 | **Last Amended**: 2026-12-25

1.1.0: thêm ô nhập key trên trang GitHub, vì người dùng cần một link xem số thời gian thực mà không phải bật server.
