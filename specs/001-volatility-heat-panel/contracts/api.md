# API cục bộ (thiết kế riêng, không phải schema của trtrade1)

Gốc: `http://127.0.0.1:8765`. Lỗi trả `{"error": "..."}` với mã 400, 404, 500 hoặc 502.

| Lệnh | Tham số | Trả về |
|---|---|---|
| `GET /api/vol/snapshot` | `ticker` | spot, option_time, iv30, term_shape, expiries[], surface, expected_move |
| `GET /api/vol/intraday` | `ticker`, `exp` 0/1/2, `minutes` 1/5/15 | columns, rows: giờ, giá, iv, arv, premium call/put |
| `GET /api/vol/history` | `ticker`, `lookback` 20/60/120, `window` 10/20/30 | rank, rank_index, vrp, vrp_rank (phân vị 200 phiên), rows theo ngày: date, close, iv_index, iv_atm30, rv, rank, vrp, iv, hrv, estimated |
| `GET /api/gex/heat` | `ticker`, `scope` 0dte/week/all, `mode` live/oi/volume, `greek` gex/dex/vex/chex, `minutes` 1/2/3/5/10/15/30/45/60/120/180 (mặc định 5) | minutes, unit (luôn usd; CHEX là số cổ phiếu delta mỗi ngày, ghi kèm $ như mẫu), strikes (120 strike gần giá nhất), times (một cột mỗi nến từ 09:30), grid, flips, gwaps, walls (wall của từng nến), levels, source, source_note, gex_time, volume_time, realtime_columns, odd_oi, candles, profile |
| `GET /api/gex/exposure` | `ticker`, `greek` gex/dex/vex/chex, `exp` all hoặc một ngày đáo hạn, `session` YYYY-MM-DD hoặc trống (phiên mới nhất) | exp, session, rows [strike, call, put], levels, levels_0dte, peak, flip_note (lý do gamma_flip trống, null khi có flip), greek_levels {call_resistance, put_support, flip, wall} tính từ greek đang chọn (CHEX ngược dấu; wall là CR hoặc PS có |net| lớn hơn), unit luôn usd, greek_levels_0dte (như trên, chỉ kỳ 0DTE), greek_balance [tổng phần dương của chân call, tổng phần âm của chân put] trên các strike trong rows, balance, unit, expiries, front, adjusted, source, source_note, gex_time. Phiên cũ: số trtrade1 lúc 15:59, chỉ strike quanh giá khoảng 5%, lần đầu mất khoảng 16 giây; `session` sai dạng, thứ Bảy/Chủ nhật hay chưa tới trả 400 |
| `GET /api/gex/surface`, `/api/gex/layers`, `/api/bars` | xem `server/exposure.py` | surface có thêm unit: usd với gex/dex/vex/chex, null với greek của một hợp đồng |
| `GET /api/triggers` | `ticker` | events, older, rules (trạng thái từng luật), last_tick, errors |

Đơn vị: IV và RV là số thập phân (0.20 = 20%); RR, BF, VRP là điểm vol; GEX là USD cho mỗi 1% giá; giờ nến là epoch giây.
