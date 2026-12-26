# Data Model: nến có nguồn từng cây

## Nến (Bar)

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `t` | số nguyên, giây epoch | giờ bắt đầu nến, giờ New York khi hiển thị |
| `o`, `h`, `l`, `c` | số, 2 chữ số thập phân | giá mở, cao, thấp, đóng |
| `v` | số hoặc null | khối lượng; null với nến `iex` (vài phần trăm thị trường, dễ hiểu lầm) và nến `trtrade1` (nguồn không có) |
| `src` | `"sip"` \| `"iex"` \| `"trtrade1"` | nguồn của chính nến này |

Quy tắc:

- `l ≤ min(o, c) ≤ max(o, c) ≤ h`.
- Nến `sip` chỉ có khi giờ kết thúc nến cũ hơn 15 phút, trừ khi người dùng có gói SIP thời gian thực (khi đó mọi nến là `sip`).
- Nến `iex` chỉ nằm trong 15 phút gần nhất; quá mốc đó phải được thay bằng nến `sip` cùng `t` ở lần nạp sau.
- Phút nguồn không có lệnh khớp: không có nến (không bịa, không kéo giá cũ sang).
- Gộp khung lớn hơn 1m (3m, 5m, …): một nến gộp mang `src` kém nhất trong các nến con (`trtrade1` < `iex` < `sip`).

## Đoạn nguồn (Segment)

Dãy nến liền nhau cùng `src`, dùng cho dòng trạng thái và vạch đánh dấu trên chart.

| Trường | Ý nghĩa |
|---|---|
| `src` | nguồn của đoạn |
| `from`, `to` | `t` của nến đầu và nến cuối |

## Lớp indicator (không đổi)

Heat Tracker, Exposure, EOD levels giữ nguyên dữ liệu và cách tính từ trtrade1 (FR-004). Chúng chỉ dùng chung khung nhìn `xOf`, `yOf`, `barWidth` với nến. Cột Heat Tracker dừng ở phút ảnh trtrade1 mới nhất.

## Trạng thái nguồn nến

```text
alpaca_ok ──lỗi 401/403, hết giờ, rỗng──▶ fallback_trtrade1 (ghi lý do)
fallback_trtrade1 ──lần nạp sau thành công──▶ alpaca_ok
không có key trong .env ──▶ trtrade1 (như hiện nay, không báo lỗi)
```
