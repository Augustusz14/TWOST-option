# Phạm vi: trang Charts, mã QQQ

Người dùng chốt ngày 26/12/2026: dự án chỉ cần hoàn thành phần tương ứng trang Charts của Quantdecay, và chỉ cho mã QQQ. Mọi trang khác giữ nguyên như đang có, không làm tiếp.

## Trong phạm vi

| Phần | Còn phải làm |
|---|---|
| Heat Tracker | CR, PS, flip chưa tới 90% ở cả bốn greek (bảng cuối trang); các khác biệt trong hộp cài đặt và chú giải; đo thêm các phiên cũ chưa dùng để chọn công thức |
| Exposure trên chart | Bảng trong Replay đã đổi công thức, số ở cuối trang: VEX chưa tới 90%, vài mức của DEX và CHEX cũng chưa. Hộp cài đặt và hình vẽ đã sửa trong mã, còn phải thử lại trên trang |
| EOD levels | Các khác biệt về mặc định và nhãn; đo công thức trên các phiên cũ, nhất là mức mọi kỳ hạn |
| Replay | Đổi ngày, giờ mở 09:30, đổi mã, Exposure từ 09:31: đã làm, xem `specs/008-replay-nhu-mau`. trtrade1 có số từ 08/12/2026 |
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
- CR, PS, flip của Heat Tracker, Exposure kỳ dưới 8 ngày và mọi kỳ gộp lúc phiên đang mở, EOD mọi kỳ: công thức đã đo riêng, phần lệch còn lại do thiếu khối lượng và thiếu kỳ hạn. Số đo ở `docs/heat-tracker-cai-dat.md`, mục 6.
- Bảng Exposure trong Replay từ 09:31 không thuộc nhóm trên: mẫu chỉ dùng OI và IV của phiên trước, nên trtrade1 đủ số để dựng lại. Riêng All của ba phiên 09, 10, 11/12 thiếu phần kỳ xa vì nguồn đã bỏ phiên trước.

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

### Heat Tracker, số hiện hành

Lần đo đầu ở trên đã được thay bằng lệnh `python tools/nghiem_thu.py heat`, gọi đúng hàm mà trang web gọi. Mọi phút, 13 phiên, khung 1m:

| Bản | CR | PS | Flip |
|---|---|---|---|
| Tool, tắt ước lượng khối lượng | 67,5% | 70,7% | 48,6% |
| Tool, mặc định (bật ước lượng) | 75,6% | 76,6% | 76,7% |
| Công thức của tool chạy trên lưới của web | 98,3% | 99,7% | 99,2% |

Chưa mức nào tới 90%. Chi tiết từng phiên và các cách đã thử: `docs/nghiem-thu-charts.md`.

DEX, VEX, CHEX, bật ước lượng, mọi phút, 6 phiên không dùng để dò công thức (trong ngoặc là lúc tắt):

| Greek | CR | PS | Flip |
|---|---|---|---|
| DEX | 49% (6%) | 47% (28%) | 84% (51%) |
| VEX | 63% (77%) | 55% (24%) | 49% (55%) |
| CHEX | 70% (70%) | 88% (87%) | 64% (31%) |

Quy tắc mức đã kiểm trên Replay của web từ 02/11 tới 24/12/2026, 38 phiên, bốn greek: 455/456 số trùng. Cách tính và lý do chưa đạt: cuối mục 6 của `docs/heat-tracker-cai-dat.md`.

### Exposure trong Replay, số hiện hành

Bảng từ 09:31, công thức đổi tối 26/12/2026. Chấm đúng hàm mà trang web gọi, 12 phiên 09 tới 24/12/2026, 137 bảng và 548 mức mỗi greek. CR, PS, wall phải trùng strike; flip lệch không quá 0,25 USD.

| Greek | All | 0DTE | 1 tới 7 ngày | Từ 8 ngày | Chung |
|---|---|---|---|---|---|
| GEX | 41/48 = 85,4% | 46/48 = 95,8% | 203/220 = 92,3% | 227/232 = 97,8% | 517/548 = 94,3% |
| DEX | 39/48 = 81,3% | 40/48 = 83,3% | 194/220 = 88,2% | 230/232 = 99,1% | 503/548 = 91,8% |
| VEX | 38/48 = 79,2% | 45/48 = 93,8% | 190/220 = 86,4% | 216/232 = 93,1% | 489/548 = 89,2% |
| CHEX | 43/48 = 89,6% | 46/48 = 95,8% | 194/220 = 88,2% | 212/232 = 91,4% | 495/548 = 90,3% |

Mốc ở trên tính theo từng mức. Gộp mọi nhóm kỳ, 137 bảng:

| Greek | CR | PS | Flip | Wall |
|---|---|---|---|---|
| GEX | 97,1% | 91,2% | 94,9% | 94,2% |
| DEX | 88,3% | 89,8% | 97,8% | 91,2% |
| VEX | 88,3% | 89,1% | 95,6% | 83,9% |
| CHEX | 91,2% | 94,9% | 87,6% | 87,6% |

- **Exposure chưa xong.** Chỉ GEX có cả bốn mức trên 90%, và All của GEX vẫn dưới 90%.
- All của GEX thiếu ở ba phiên 09, 10, 11/12, vì nguồn đã bỏ phiên trước nên không có phần kỳ xa. Chín phiên có đủ thì đúng 35/36.
- Các tỉ lệ trên có cả phiên đã dùng để dò: hằng số phần kỳ xa dò trên 5 phiên (14, 16, 18, 22, 24/12), chấm riêng trên 4 phiên (15, 17, 21, 23/12). Quy ước của mẫu thì suy từ chính 12 phiên này. Phiên mới có thể thấp hơn.
- Bảng trước 09:31 vẫn dùng cách cũ, GEX khớp 75,7%.

Công thức: mục cuối của `docs/suy-nguoc-cong-thuc.md`. Bảng đủ CR, PS, flip, wall theo từng nhóm: `specs/008-replay-nhu-mau/plan.md`.
