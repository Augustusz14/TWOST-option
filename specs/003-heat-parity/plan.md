# Implementation Plan: Bảng test đối chiếu Heat Tracker

**Branch**: `003-heat-parity` | **Date**: 2026-12-22 | **Spec**: [spec.md](spec.md)

## Summary

Tính lại các mức từng phút từ số trtrade1, so với Replay của Quantdecay, dò công thức bằng cách để riêng từng phiên.

## Technical Context

**Language**: Python 3 với numpy
**Storage**: `data/trtrade/` (0DTE từng phút), `data/parity/expiries/` (kỳ khác, 4 mốc mỗi phiên), `data/quantdecay/replay/` (số mẫu)
**Testing**: `unittest`, `tests/test_parity.py`
**Constraints**: API giữ khoảng 10 phiên, khoảng 10 kỳ gần nhất, 120 lượt dữ liệu cũ mỗi phút; không có khối lượng từng hợp đồng

## Constitution Check

| Nguyên tắc | Cách tuân thủ |
|---|---|
| Số liệu trung thực | thiếu thì ghi lý do; không nội suy số mẫu |
| Tự tính | chỉ dùng số mẫu hiển thị, không đọc mã hay API của mẫu |
| Key ở lại trên máy | dùng lại hàm đọc `.env` của `tools/fetch_trtrade.py` |
| Kiểm được bằng số | chấm trên phiên để riêng |
| Đơn giản | không thêm thư viện |

## Project Structure

```text
tools/parity/fetch_expiries.py  tải kỳ hạn khác
tools/parity/model.py           tính mức từng phút, chấm điểm
tools/parity/fit.py             hồi quy, để riêng từng phiên
tools/parity/report.py          xuất bảng test
tests/test_parity.py            kiểm phép tính
data/parity/minutes.csv         bảng từng phút
docs/doi-chieu-heat-tracker.md  báo cáo
```
