# Implementation Plan: Link GitHub nhập key, chạy số thời gian thực

**Branch**: `indicator-exposure` | **Date**: 2026-12-25 | **Spec**: [spec.md](spec.md)

## Summary

GitHub Pages chứa giao diện trong `panel/` và chính mã Python trong `server/`. Trình duyệt chạy mã đó bằng Pyodide và gọi thẳng trtrade1 bằng key người dùng nhập. Công thức không viết lại nên không lệch với bản trên máy.

## Technical Context

**Language**: Python 3.14 trong Pyodide 314.0.8 (numpy, tzdata), JavaScript thuần
**Hosting**: GitHub Pages, nhánh `gh-pages`, gói bằng `python -m tools.build_pages --push`
**Storage**: key trong localStorage; phiên đã đóng trong IndexedDB
**Testing**: `unittest` (`tests/test_pages.py`, `tests/test_trtrade.py`); `python -m tools.dev_pages` để thử với số thật mà không nhập key
**Constraints**: trình duyệt một luồng; trtrade1 cho 120 lượt mỗi phút

trtrade1 trả `Access-Control-Allow-Origin: *` và nhận header `X-API-Key`, nên trang web gọi thẳng được (đo 25/12/2026).

## Cách xử lý một luồng

`server/` tải nhiều kỳ hạn song song. Trong trình duyệt, mỗi yêu cầu chạy từng nhịp 1,5 giây; hết nhịp mà còn phải gọi mạng thì dừng, nhường yêu cầu khác, rồi chạy lại từ đầu với phần đã tải nằm sẵn trong cache. Nến đi trước, rồi Exposure, Heat Tracker, sau cùng là việc nền.

## Các cách đã cân nhắc

| Cách | Kết luận |
|---|---|
| Chạy mã Python trong trình duyệt | **Chọn**. Không cần bật gì trên máy, công thức một bản duy nhất |
| Viết lại công thức bằng JavaScript | Hai bản công thức, dễ lệch khi sửa một bên |
| Trang vỏ đọc server ở 127.0.0.1 | Phải bật `start.bat`, chỉ xem được trên máy đó |
| GitHub Actions tải số theo lịch | Lịch thưa nhất 5 phút và hay trễ; phải công khai số của trtrade1 |
| Đưa server ra Internet | Công khai số trả phí dưới key của một người |

## Constitution Check

| Nguyên tắc | Cách tuân thủ |
|---|---|
| Số liệu trung thực | giờ và ghi chú nguồn giữ nguyên; chưa có key thì không hiện số |
| Tự tính, tự thiết kế | không đưa số của trtrade1 lên GitHub |
| Key ở lại trên máy | sửa hiến chương lên 1.1.0 theo yêu cầu của người dùng: key được nhập trên trang GitHub, chỉ lưu trong trình duyệt; CSP chỉ cho kết nối tới trtrade1 và nơi chứa Pyodide |
| Kiểm được bằng số | so từng số với server ở cùng phút |
| Đơn giản | thêm Pyodide (tải từ CDN, khoá phiên bản) để khỏi viết lại công thức; không có bước build phức tạp |

## Project Structure

```text
pages/index.html, desk.js  ô nhập key, nối giao diện với luồng tính
pages/worker.js, desk.py   chạy server/ trong trình duyệt
tools/build_pages.py       gói và đưa lên nhánh gh-pages
tools/dev_pages.py         bản thử ở cổng 8772
server/trtrade.py          giữ số vừa có khi nguồn lỗi tạm thời
```
