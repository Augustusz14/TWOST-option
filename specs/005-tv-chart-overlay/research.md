# Research: Vẽ indicator của tool lên nến có bấc thật

Ngày 2026-12-25. Cách làm được chọn bằng tranh luận hai agent, hai vòng (mở đầu, phản biện). Bên A bênh "để TradingView tự vẽ nến và indicator trong tool"; bên B bênh "giữ chart canvas của tool, lấy nến thật từ nguồn chính thức". Người dùng thêm tiêu chí giữa chừng: nến chậm 15 phút là không chấp nhận được.

## Kết quả tranh luận

Sau vòng 2 hai bên cùng chấp nhận một đề xuất (D1–D6). Phần còn bất đồng là việc người dùng phải quyết (mục "Người dùng quyết").

### D1. Giữ chart canvas của tool, không vẽ đè lên TradingView

- **Decision**: lớp indicator tiếp tục vẽ trên canvas của `panel/terminal.js`; chỉ đổi nguồn nến.
- **Rationale**: canvas đã có `xOf`/`yOf`, nến vẽ theo thuật toán điểm ảnh của Lightweight Charts, giữ được cài đặt, chú giải, nhãn trục, công cụ vẽ, Replay (FR-002, FR-003, FR-007). Bên A tự rút mọi cách "TradingView vẽ trong tool".
- **Alternatives considered**:
  - Widget miễn phí (iframe, cả Web Component tháng 10/2026): `studies` chỉ nhận indicator có sẵn, không nạp Pine, không nhận dữ liệu riêng, không có API toạ độ; tool không đọc được trục của iframe. Loại. ([FAQ widget](https://www.tradingview.com/widget-docs/faq/general.md), [FAQ dữ liệu](https://www.tradingview.com/widget-docs/faq/data.md))
  - Trang chart đầy đủ `tradingview.com/chart` (chạy được Pine): trả `frame-ancestors 'none'`, không nhúng được. Loại.
  - Advanced Charts / Trading Platform: chỉ cấp cho công ty làm web công khai, cấm repo công khai, không kèm dữ liệu, không chạy Pine. Loại. ([free-charting-libraries](https://www.tradingview.com/free-charting-libraries/), [quick-start](https://www.tradingview.com/charting-library-docs/latest/quick-start/))
  - Pine Seeds (`request.seed`): ngừng nhận repo mới, chỉ dữ liệu từ 1D. Loại. ([pine-seeds docs](https://github.com/tradingview-pine-seeds/docs))
  - Lightweight Charts v5.4 làm bộ vẽ ("TV engine"): Apache-2.0, có `priceToCoordinate`/`timeToCoordinate` và primitives, nhưng không có dữ liệu, thêm ~200 KB, phải nối lại Replay và công cụ vẽ, trái Hiến chương V khi canvas đã làm được. Bên A rút; chỉ xét lại nếu canvas trượt SC-004.

### D2. Nguồn nến: Alpaca Market Data, cách lai SIP + IEX, miễn phí

- **Decision**: server lấy nến qua REST `GET https://data.alpaca.markets/v2/stocks/bars` (một lần gọi cho `QQQ,SPY,GLD`):
  - nến kết thúc từ 15 phút trước trở về trước: `feed=sip` (toàn thị trường, bấc đủ);
  - 15 nến gần nhất: `feed=iex` (thời gian thực, một sàn), đánh dấu "IEX tạm";
  - mỗi phút, nến vừa qua mốc 15 phút được thay bằng nến SIP (bấc có thể dài ra).
- **Rationale**:
  - Nến mới nhất có khoảng 1 giây sau khi hết phút, tính lại ở giây 30, nên đi trước số option trtrade1 (chậm 1–2 phút) thay vì chậm 15 phút như widget. ([stock-minute-bars](https://alpaca.markets/learn/stock-minute-bars))
  - Gói Basic lấy được SIP khi `end` cũ hơn 15 phút ([market-data-faq](https://docs.alpaca.markets/docs/market-data-faq), [about-market-data-api](https://docs.alpaca.markets/docs/about-market-data-api), [nhân viên Alpaca trên diễn đàn](https://forum.alpaca.markets/t/cant-read-spy-minutes/14293)).
  - Khoảng 2 lượt gọi mỗi phút, hạn mức 200 lượt/phút.
  - Muốn bấc đủ theo thời gian thực: gói Algo Trader Plus 99 USD/tháng, chỉ đổi thành `feed=sip` cho toàn bộ, không viết thêm mã.
- **Giới hạn đã biết**:
  - IEX chỉ khoảng 1,8–2,5% khối lượng (ví dụ AAPL 29/09/2023: IEX ~923 nghìn cổ phiếu, SIP ~51,9 triệu), nên 15 nến IEX có bấc ngắn hơn và có phút trống (nhất là GLD). Không tính các nến này vào SC-001; ẩn khối lượng của chúng.
  - IEX chỉ khớp lệnh 8:00–17:00; nến ngoài giờ trong 15 phút cuối có thể trống.
  - Trang Paper Only của Alpaca ghi "chỉ IEX", mâu thuẫn với ba nguồn nói Basic được SIP cũ hơn 15 phút ([paper-trading](https://docs.alpaca.markets/docs/paper-trading)). Phải thử bằng key thật trước khi tin.
- **Alternatives considered**:

  | Nguồn | Nến 1m mới nhất | Giá | Lý do không chọn |
  |---|---|---|---|
  | Massive (Polygon) Advanced | thời gian thực, có ngoài giờ | 199 USD/tháng | đắt gấp đôi Alpaca SIP; gói rẻ hơn chậm 15 phút |
  | Databento Standard | thời gian thực | 199 USD/tháng | đắt, dư cho một người |
  | Tiingo IEX | thời gian thực, một sàn | 0 | 50 lượt/giờ, không có CORS cho trang GitHub |
  | Twelve Data Basic | ~5% khối lượng | 0 | 8 lượt/phút, không có ngoài giờ |
  | Alpha Vantage | thời gian thực phải trả phí | từ 49,99 USD | đắt hơn, kém hơn Alpaca |
  | IBKR | Cboe One, IEX miễn phí | cần tài khoản | phải chạy TWS/Gateway trên máy |

### D3. Ghi nguồn từng đoạn nến, quay về trtrade1 khi lỗi

- **Decision**: mỗi nến mang nguồn của nó (`sip`, `iex`, `trtrade1`). Dòng trạng thái ghi ví dụ "SIP tới 10:41 · IEX (một sàn) 10:42–10:56 · số option trtrade1 10:55". Lỗi 401/403, hết giờ chờ, mã không có hay nguồn trả rỗng: dùng nến trtrade1 như hiện nay và ghi lý do.
- **Rationale**: Hiến chương I và FR-005, FR-008; mục 7(g) điều khoản dữ liệu Alpaca cũng bắt ghi nguồn và độ trễ.
- **Heat Tracker khi nến chạy trước số option**: cột dừng ở phút của ảnh trtrade1 mới nhất, nến sau đó không có lưới.

### D4. Trang GitHub làm sau, mỗi người tự dùng key của mình

- **Decision**: làm bản chạy server trước (key trong `.env`). Khi bản đó đạt SC-001..SC-005 mới đưa lên trang GitHub: thêm `https://data.alpaca.markets` vào `connect-src`, thêm ô nhập key Alpaca, sửa `tests/test_pages.py`, nâng Hiến chương lên 1.2.0 (nguyên tắc III cho gửi key tới data.alpaca.markets, chỉ để lấy nến).
- **Rationale**: điều khoản dữ liệu Alpaca (bản 19/10/2026) mục 6(b) chỉ cho dùng cá nhân, không phân phối lại (kể cả qua website), mục 5(d) cấm chia sẻ key. Trang GitHub chỉ được là mã; dữ liệu đi thẳng từ Alpaca về trình duyệt của người nhập key. Alpaca trả `Access-Control-Allow-Origin: *` (bên B đã thử). ([Master Services Agreement](https://files.alpaca.markets/disclosures/library/Alpaca+-+Market+Data+-+Master+Services+Agreement.pdf), [redistribute](https://alpaca.markets/support/redistribute-alpaca-api))

### D5. Kiểu "TradingView candles" giữ lại, đổi sang giá CFD không chậm

- **Decision**: giữ kiểu chart nhúng (FR-010), đổi mã sang `VANTAGE:QQQ`, `VANTAGE:SPY`, `VANTAGE:GLD`. Đã làm trong `panel/terminal.js`.
- **Rationale**: thử trong widget ngày 25/12: `NASDAQ:QQQ`, `BATS:QQQ` luôn "Cboe One · 15 min delayed"; `AMEX:`, `CBOE:`, `NYSE:QQQ` không hợp lệ; 14 sàn khác của QQQ phần lớn ở ngoài Mỹ, tính bằng tiền khác. Nguồn CFD của broker Vantage ghi "Indicative data", không chậm. Phút 12:36 ngày 24/12: Vantage 681,24–681,36, trtrade1 681,27 rồi 681,45.
- **Giới hạn**: giá CFD là giá báo của broker, không phải lệnh khớp ở sàn; khối lượng là số lần đổi giá. Vẫn không vẽ indicator đè lên được.

### D6. Pine trên tradingview.com là việc phụ

- **Decision**: giữ `tradingview/heat_tracker.pine` như hiện có, chưa mở rộng.
- **Rationale**: nến Cboe "real-time indicative" miễn phí và khớp từng điểm ảnh, nhưng nằm ngoài tool (FR-007 không đạt) và số option phải dán tay nên cũ dần; chuỗi tối đa 40.960 ký tự, tối đa 500 box.

## Quyết định của người dùng (2026-12-25)

**Giữ chỉ trtrade1.** Không dùng Alpaca hay nguồn nến nào khác cho server. D2, D3, D4 không làm. Tính năng dừng ở:

- chart của tool: nến trtrade1 vẽ theo thuật toán điểm ảnh của TradingView, đồng hồ đếm ngược theo giờ thật; nến 1m gần như không có bấc vì nguồn chỉ có một giá mỗi phút (FR-001 không đạt được với nguồn này);
- kiểu "TradingView candles" (D5): nến Vantage có bấc, không chậm, nhưng không có indicator đè lên.

Bốn câu hỏi dưới đây giữ lại để biết vì sao dừng.

## Người dùng quyết (đã trả lời: giữ chỉ trtrade1)

1. **Nới luật "chỉ trtrade1" cho riêng nến** bằng Alpaca (luật hiện có trong bộ nhớ dự án). Không đồng ý thì tính năng dừng ở D5.
2. **Mở tài khoản Alpaca** (Paper Only là đủ, chỉ cần email, key không đặt được lệnh tiền thật) và đặt `ALPACA_API_KEY_ID`, `ALPACA_API_SECRET_KEY` vào `.env`. Claude không tạo tài khoản thay người dùng.
3. **Miễn phí (cách lai) hay 99 USD/tháng** (SIP thời gian thực toàn bộ).
4. **Có đưa lên trang GitHub không** (D4, phải sửa Hiến chương III).

## Việc phải kiểm khi có key (trước khi làm)

- Key Paper Only có lấy được `feed=sip` với `end` cũ hơn 15 phút không.
- Một phiên QQQ, SPY, GLD: đếm phút IEX thiếu, so cao/thấp IEX với SIP.
- Lịch phiên Alpaca trả giờ đóng 13:00 cho ngày 24/12.
