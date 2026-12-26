# Phạm vi: trang Charts, mã QQQ

Người dùng chốt ngày 26/12/2026: dự án chỉ cần hoàn thành phần tương ứng trang Charts của Quantdecay, và chỉ cho mã QQQ. Mọi trang khác giữ nguyên như đang có, không làm tiếp.

## Trong phạm vi

| Phần | Còn phải làm |
|---|---|
| Heat Tracker | Mức đổi theo DEX, VEX, CHEX; các khác biệt trong hộp cài đặt và chú giải; đo thêm các phiên cũ chưa dùng để chọn công thức |
| Exposure trên chart | Các khác biệt về đường, khung viền, ô giá; đo công thức trên các phiên cũ |
| EOD levels | Các khác biệt về mặc định và nhãn; đo công thức trên các phiên cũ, nhất là mức mọi kỳ hạn |
| Replay | Xem lại phiên cũ: nút đổi ngày đang bị khoá. trtrade1 có số từ 08/12/2026 |
| Nến và khung giờ | Kiểu Area; khung 2m, 10m, 45m, 2h, 3h |
| Công cụ vẽ, con trỏ, cuộn, phóng, chú giải | Đã có; chỉ sửa chỗ khác mẫu |

## Ngoài phạm vi

- Trang Volatility, Exposure, Triggers đứng riêng; trade plan; bản TradingView; bản chụp tĩnh và trang GitHub; ghép vào Option Terminal.
- Trên trang Charts: nhiều bố cục (28 kiểu, 6 khung), lưu bố cục, Light chart, khung tháng (M), Heat ladder.
- SPY, GLD: vẫn mở được trên chart như đang có, nhưng không đối chiếu và không sửa công thức riêng cho hai mã này.
- Đo lúc sàn đang chạy: không bắt buộc. Bộ chấm phiên mới ở `data/ours/phien-moi/` giữ lại, muốn thì dùng.

## Không làm được bằng trtrade1

- Nến ngoài giờ (ETH) và bấc nến 1 phút: nguồn chỉ có một giá mỗi phút, trong giờ chính.
- Flow Tracker, Volatility Flow, Big Option Trades, GWAP thật: cần khối lượng hoặc lệnh khớp của từng hợp đồng.
- CR, PS, flip của Heat Tracker, Exposure kỳ dưới 8 ngày và mọi kỳ gộp, EOD mọi kỳ: công thức đã đo riêng, phần lệch còn lại do thiếu khối lượng và thiếu kỳ hạn. Số đo ở `docs/heat-tracker-cai-dat.md`, mục 6.

## Mốc hoàn thành

Người dùng chỉ trực tiếp trên chart Quantdecay ngày 26/12/2026. Mốc này thay cho mốc "trên 95%" ghi trước đó cùng ngày.

**Cách đối chiếu:** mở Replay khung 1m, chọn ngày bất kỳ mà trtrade1 có số (từ 08/12/2026), chạy tới giờ bất kỳ, so tool với web. Tool chạy bằng số trtrade1, không phải số của Quantdecay. Phải khớp **trên 90%**; chưa đạt thì chỉnh rồi đo lại.

**Thứ tự:** xong hẳn một indicator mới sang cái tiếp theo.

1. Heat Tracker
2. Exposure
3. EOD levels

**Một indicator xong khi đủ cả hai:**

- Từng mức (CR, PS, wall 2, 3, flip...) khớp trên 90% ở các điểm ngày giờ bốc ngẫu nhiên. Ngày dùng để chỉnh công thức và ngày để chấm phải tách nhau.
- Từng nút trong hộp cài đặt, đặt cùng một thời điểm, cho ra kết quả giống web.

Kiểu Area và khung 2m, 10m, 45m, 2h, 3h làm sau khi xong ba indicator.

### Heat Tracker, lần đo đầu 26/12/2026

260 điểm bốc ngẫu nhiên, 20 điểm mỗi phiên, 13 phiên 08/12 tới 24/12. CR, PS phải trùng strike; flip lệch không quá 0,25 USD.

| Bản | CR | PS | Flip |
|---|---|---|---|
| Tool, số trtrade1, tắt ước lượng khối lượng | 65% | 75% | 44% |
| Tool, số trtrade1, bật ước lượng khối lượng (mặc định từ 26/12) | 75% | 81% | 77% |
| Công thức của tool chạy trên lưới của web | 98% | 100% | 97% |

Dòng cuối cho thấy phần lệch nằm ở số đầu vào, không ở công thức chọn mức. Một phần các phiên này đã được dùng khi tìm công thức và ước lượng, nên hai dòng dưới có thể cao hơn thực tế ở phiên mới.
