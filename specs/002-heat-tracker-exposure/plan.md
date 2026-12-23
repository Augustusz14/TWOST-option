# Implementation Plan: Heat Tracker và Exposure trên chart

**Branch**: `002-heat-tracker-exposure` | **Date**: 2026-12-22 | **Spec**: [spec.md](spec.md)

## Summary

Hai indicator trên chart tự vẽ, chạy bằng số option realtime, với hộp cài đặt cùng mục và cùng phản ứng như mẫu. Máy chủ tính số; giao diện chỉ vẽ và giữ cài đặt.

## Technical Context

**Language**: Python 3.13 (numpy, requests), JavaScript thuần, không cần bước build
**Storage**: cài đặt và template trong bộ nhớ trình duyệt; số liệu có cache ngắn trong máy chủ
**Testing**: `unittest` cho phép tính; thử bằng chuột và bàn phím theo `checklists/parity.md`
**Target**: trình duyệt trên máy này, http://127.0.0.1:8765
**Constraints**: chỉ nghe ở 127.0.0.1; key chỉ nằm trong `.env`; không thêm thư viện

## Constitution Check

| Nguyên tắc | Cách tuân thủ |
|---|---|
| Số liệu trung thực | trả `source`, `gex_time`, `volume_time`; thiếu thì để trống |
| Tự tính, tự thiết kế | chỉ ghi tên mục, lựa chọn, màu, kích thước nhìn thấy; không đọc mã nguồn hay API của mẫu |
| Key ở lại trên máy | `server/trtrade.py` đọc `.env`, chỉ gửi tới trtrade1.xyz |
| Kiểm được bằng số | so từng strike và từng phút, báo cả chỗ lệch |
| Đơn giản | không thêm thư viện |

## Nguồn số

| Phần | Nguồn | Độ trễ |
|---|---|---|
| GEX 0DTE từng phút | trtrade1 (phần OI) | khoảng 1 phút |
| Khối lượng option, GWAP | Yahoo | khoảng 15 phút |
| Kỳ hạn khác | trtrade1 theo từng kỳ; thiếu thì Yahoo | vài phút đến 15 phút |
| Nến | Yahoo | gần thời gian thực |

## Chia việc

| Phần | Phiên giữ |
|---|---|
| `server/`, `tests/`, `tools/`, `specs/` | phiên chính |
| `panel/` | phiên "Trigger layout options" |
| `data/quantdecay/` | phiên ghi dữ liệu |

## Thứ tự

1. Số realtime và API Exposure. 2. Quan sát tác động từng mục trên mẫu, ghi vào bảng kiểm. 3. Dựng hộp cài đặt và ba kiểu vẽ. 4. Thử từng dòng, sửa, thử lại. 5. Đối chiếu số theo ngày và phút.
