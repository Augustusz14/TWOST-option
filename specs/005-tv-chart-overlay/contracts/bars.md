# Contract: `GET /api/bars`

Giữ địa chỉ và các trường đang có; chỉ thêm cột và trường mới, nên panel cũ vẫn đọc được.

## Yêu cầu

`GET /api/bars?ticker=QQQ&interval=1m`

`ticker` thuộc `QQQ`, `SPY`, `GLD`; `interval` thuộc `1m, 3m, 5m, 15m, 30m, 1h, 4h, D, W` (như hiện nay).

## Trả lời 200

```json
{
  "ticker": "QQQ",
  "interval": "1m",
  "step": 60,
  "columns": ["t", "open", "high", "low", "close", "volume", "src"],
  "rows": [[1798131600, 681.27, 681.45, 681.24, 681.34, 51234, "sip"]],
  "source": "Alpaca (SIP, IEX)",
  "source_note": "SIP cho nến cũ hơn 15 phút; IEX (một sàn) cho 15 phút gần nhất",
  "segments": [{"src": "sip", "from": 1798110000, "to": 1798131600}, {"src": "iex", "from": 1798131660, "to": 1798132500}],
  "fallback": null
}
```

- `rows[i][0..5]` giữ đúng nghĩa cũ; `volume` là `null` khi nguồn không có hoặc là nến `iex`.
- `rows[i][6]` là `src` của nến (xem [data-model.md](../data-model.md)).
- `fallback`: `null` khi Alpaca trả số; khi quay về trtrade1 là câu lý do, ví dụ `"Alpaca: 403 forbidden, dùng nến trtrade1"`.
- Không có key trong `.env`: trả như hiện nay (`source: "trtrade1"`, mọi `src` là `"trtrade1"`, `fallback: null`).

## Lỗi

Như hiện nay: `SourceError` của trtrade1 thành 502 kèm `error`. Lỗi của Alpaca không bao giờ thành lỗi của địa chỉ này; nó thành `fallback`.

## Key

Đọc `ALPACA_API_KEY_ID`, `ALPACA_API_SECRET_KEY` từ `.env`; không ghi vào log, không trả ra ngoài (Hiến chương III).
