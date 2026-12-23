# Research

## Nguồn dữ liệu
- **Decision**: Yahoo Finance trước, thêm trtrade1 khi có key.
- **Rationale**: Đã thử ngày 2026-12-21: đủ 29 kỳ hạn, bid/ask, OI, nến từng hợp đồng. Giá option trễ khoảng 15 phút.
- **Alternatives considered**: Cboe chặn yêu cầu tự động (403). Nasdaq có chuỗi option nhưng không có lịch sử từng hợp đồng.

## Lịch sử 1 tháng
- **Decision**: Tính IV30 từ giá đóng cửa của hợp đồng còn niêm yết.
- **Rationale**: Hợp đồng đáo hạn quá khoảng 1 tuần thì Yahoo không còn. IV30 vẫn tính được cho khoảng 22 phiên.
- **Alternatives considered**: ^VXN, ^VIX, ^GVZ dùng cho IV Rank vì có đủ 1 năm.

## Wall và gamma flip
- **Decision**: Wall tính từ OI của mọi kỳ hạn, flip tính từ OI của 0DTE.
- **Rationale**: Khoảng 10:22 New York ngày 2026-12-21, cách này cho call wall 680/685/700, put wall 674 và flip 675,77; ảnh Quantdecay cho 680/685/700, 674 và 675,66.
- **Alternatives considered**: Dùng khối lượng cho flip 677 tới 678, lệch xa hơn. Mới so tại một thời điểm.

## Chỗ ghép
- **Decision**: Chèn vào bản sao của file Option Terminal và phục vụ từ máy chủ cục bộ.
- **Rationale**: API trtrade1 cho phép gọi từ mọi nguồn (Access-Control-Allow-Origin: *), nên terminal vẫn chạy khi mở từ 127.0.0.1. Cần thử lại với file thật.
- **Alternatives considered**: Tiện ích trình duyệt; nhúng iframe bị chặn vì trang đặt X-Frame-Options: SAMEORIGIN.

## Định nghĩa đọc từ menu Indicators của Quantdecay (2026-12-21)
- **Expected range**: 1 phiên theo IV ATM kỳ gần nhất, quanh giá mở phiên.
- **Volatility Flow**: ô trên là IV và RV; ô dưới là số hợp đồng call trừ put cộng dồn từ lúc mở cửa.
- **Flow Tracker**: tổng premium mỗi nến, call cạnh put, kèm đường cộng dồn.
- **GWAP**: hiện trong lớp Exposure, không có mô tả công thức. Dự án dùng: tổng(|GEX| x strike) / tổng(|GEX|).

## Indicator trên chart trtrade1
- **Decision**: Viết phần vẽ độc lập với thư viện chart, chỉ cần hai hàm đổi giá và thời gian sang toạ độ.
- **Rationale**: Chưa xem được chart của trtrade1 vì trang đòi đăng nhập và chưa có file Option Terminal.
- **Alternatives considered**: Viết cứng cho một thư viện chart cụ thể; có thể sai ngay từ đầu.
