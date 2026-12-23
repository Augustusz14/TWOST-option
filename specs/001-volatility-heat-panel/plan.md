# Implementation Plan: Volatility và Heat Tracker trong Option Terminal

**Date**: 2026-12-21 | **Spec**: [spec.md](spec.md)

## Summary

Máy chủ Python cục bộ lấy dữ liệu, tự giải IV và GEX, trả JSON. Một panel JavaScript thuần vẽ 11 biểu đồ. Công cụ ghép chèn panel vào bản sao của Option Terminal; máy chủ phục vụ bản đã ghép cùng địa chỉ nên không cần mở quyền gọi chéo.

## Technical Context

**Language/Version**: Python 3.13, JavaScript ES2022

**Primary Dependencies**: numpy, requests (đã có sẵn)

**Storage**: file JSON trong `data/`

**Testing**: unittest có sẵn trong Python; kiểm giao diện trong trình duyệt

**Target Platform**: Windows 11, Chrome hoặc Edge

**Project Type**: web app chạy cục bộ

**Performance Goals**: lần đầu mỗi ngày dưới 10 giây, sau đó dưới 3 giây

**Constraints**: chỉ nghe 127.0.0.1; tối đa 6 luồng tới nguồn dữ liệu; nghỉ 5 phút khi bị báo quá tải

**Scale/Scope**: 1 người dùng, 3 mã, 11 biểu đồ

## Constitution Check

| Nguyên tắc | Kết quả |
|---|---|
| I. Số liệu trung thực | Đạt: có giờ dữ liệu, bỏ trống khi thiếu |
| II. Tự tính, tự thiết kế | Đạt: không dùng mã hay API của Quantdecay |
| III. Key ở lại trên máy | Đạt: `.env`, máy chủ chỉ nghe 127.0.0.1 |
| IV. Kiểm được bằng số | Đạt khi có kiểm thử và báo cáo đối chiếu |
| V. Đơn giản | Đạt: hai thư viện, không bước build |

## Project Structure

```text
server/      yahoo.py, pricing.py, volatility.py, gex.py, triggers.py, app.py
panel/       index.html, app.js, charts.js, style.css
tools/       patch_terminal.py, compare_month.py
tests/
data/        cache và lịch sử (tạo khi chạy)
docs/        tài liệu của subagent, báo cáo đối chiếu
```

**Structure Decision**: Tiện ích trình duyệt bị loại vì ghép vào file terminal đơn giản hơn và dùng được với key realtime sẵn có.
