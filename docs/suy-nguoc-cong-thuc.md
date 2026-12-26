# Suy ngược công thức Heat Tracker từ dữ liệu option

Ngày đo: 21/12/2026, QQQ, 10:34 đến 10:54 New York. Số Quantdecay là số hiển thị trên trang Exposure và trên chart, lưu ở [exposure-2026-12-21.json](../data/quantdecay/exposure-2026-12-21.json). Số của mình tính từ chuỗi option Yahoo cùng phút (Yahoo trễ 15 phút nên phải chờ rồi mới so). Không dùng mã nguồn hay API của họ.

Cập nhật 22/12: thêm nguồn OI realtime trtrade1 và 21 phiên số ngày (20/11 đến 21/12) ghi từ Quantdecay.

## Đã khớp

| Đại lượng | Công thức | Bằng chứng |
|---|---|---|
| GEX một hợp đồng | dấu × số hợp đồng × 100 × gamma × S² × 1%, call dương, put âm | Kỳ 10DTE, strike 674, 677, 678: số hợp đồng quy ngược lệch OI không quá 3% |
| Số hợp đồng 0DTE | trong tiền: OI. Ngoài tiền: OI + **6% khối lượng** trong ngày | 8 strike cho 5,96 đến 6,20%. Lấy tỉ lệ call/put cùng strike nên không phụ thuộc gamma |
| Gamma flip | chỗ GEX ròng đổi từ âm sang dương giữa **hai strike kề nhau**, nội suy tuyến tính | 0DTE 675,69 và 675,69; 10DTE 674,07 và 674,07; mọi kỳ hạn 674,84 và 674,83 |
| Flip nhảy khi giá qua strike | do hợp đồng đổi từ ngoài tiền sang trong tiền | Khi giá vượt 676: mình 675,99, họ 675,98 |
| GWAP | Σ(strike × gamma × khối lượng từng nến) / Σ(gamma × khối lượng), luỹ kế từ đầu phiên, chỉ 0DTE | So 7 điểm trên đường vẽ từ 09:42 đến 10:19: lệch trung bình 0,075, dùng giá đóng nến 5 phút. Số của họ đọc từ hình, sai số đọc khoảng 0,05 đến 0,1 |
| Wall 1 | strike có GEX ròng lớn nhất về phía trên và phía dưới giá | 680 và 674, trùng |
| Giờ đáo hạn khi tính IV và greek | **17:00 New York**, không phải 16:00 | Quét giờ, IV và độ nghiêng trên 26 số DEX, VEX, CHEX: 17:00 sai trung bình 2,8%, 16:00 sai 8,8%. IV 0DTE sáng 21/12: 10:15 mình 24,8, họ 24,4; 10:40 mình 20,9, họ 20,9 |
| DEX, VEX, CHEX | số hợp đồng × 100 × delta × S; × vanna × S × 1%; × charm / 365 (cổ phiếu). Put không đảo dấu | Lệch tổng 1,4%, 10,9%, 3,9% lúc 10:37 |
| GEX 0DTE từng strike với OI trtrade1 | như trên | Lệch tổng 1,5% (dùng OI Yahoo: 4,6%). Flip 675,69 và 675,69 |
| HRV (thẻ IV Rank) | vol 30 phiên, **không trừ trung bình**, 252 | 21 ngày: lệch trung bình 0,04, lớn nhất 0,14 |
| Realised (thẻ VRP) | vol 20 phiên, độ lệch chuẩn mẫu, 252 | 21 ngày: lệch trung bình 0,12, số của họ đọc từ hình |
| IV (thẻ IV Rank, VRP) | IV ATM 30 ngày, không phải chỉ số VXN | Từ 25/11: lệch không quá 0,9. Ngày 20/11 lệch 3,3 |
| Expected move | giá mở nến **09:00** × IV ATM kỳ gần nhất × √(1/252) | Công thức đúng 20 trên 21 ngày; giá mốc lệch trung vị 0,00, lớn nhất 0,17 |
| Call trừ put luỹ kế | mọi strike trong khoảng 1,6% quanh giá | 10:15: 4,5K và 3,9K; 10:40: 85,1K và 84,4K; 09:50: −13,9K và −7,2K |

Mức 6% và cửa sổ flip 1,5% mới đo trong một buổi sáng của một mã. Cửa sổ 1,5% là phỏng đoán: kỳ 25DTE có chỗ đổi dấu cách giá 1,7% nhưng họ để trống.

## Sửa tối 21/12

- **Kỳ 1DTE sau giờ đóng cửa bị cộng nhầm khối lượng.** Yahoo bỏ kỳ đáo hạn hôm nay sau giờ đóng cửa, kỳ "gần nhất" thành kỳ ngày mai, và phần 6% khối lượng (chỉ dành cho 0DTE) bị cộng vào nó: put 669–676 và call 679–681 gấp 3 đến 4,8 lần Quantdecay. Nay chỉ cộng cho hợp đồng đáo hạn đúng ngày của phiên (`same_day` trong `gex._book`), và kỳ đó lấy OI của trtrade1: lệch còn 0–6%.
- **Giữ kỳ của phiên sau giờ đóng cửa** (`yahoo._keep_session_expiry`): lúc Yahoo còn kỳ hôm nay thì lưu, tối cùng ngày mất thì lấy lại bản lưu, để Heat Tracker sau giờ vẫn là phiên vừa xong như Quantdecay. Bắt đầu có tác dụng từ phiên 22/12.

## Chưa khớp

1. **Strike bội số 5 ở kỳ từ 3DTE trở lên: đã mô tả được, chưa biết lý do.** (Câu trả lời mới nhất ở mục 26/12/2026 cuối trang. Đính chính 23/12/2026: chấm 123 lượt đọc trên nhiều phiên thì phần cộng thêm này làm CR, PS, wall của QQQ kém đi, nên đã bỏ với QQQ; mẫu lúc có lúc không, nghi là bản ghi đôi và hợp đồng FLEX. Xem `data/ours/exposure-thu/README.md`.) Quantdecay cộng thêm một phần gamma ở strike bội số 5, call và put như nhau: `0,19 / (1 + |K − F| / 5)²` với F là giá forward. Phần này không phụ thuộc kỳ hạn hay IV, nên **không phải gamma Black-Scholes** và không phản ánh thêm vị thế nào. Đưa vào để số giống mẫu, đánh dấu là hiệu chỉnh trong `server/gex.py` (`ROUND_*`), áp cho QQQ, SPY, GLD, 3 đến 45 ngày.
   - Khớp trên 22 số của kỳ 3, 10 và 25DTE: lệch trung bình 56% xuống 5,4%. Khớp một kỳ rồi chấm trên kỳ kia: 2,8% và 4,5%.
   - Chấm trên số không dùng khi khớp: 5 strike bội số 5 của bảng mọi kỳ hạn, tổng lệch 50,5% xuống 7,7%; dealer balance họ +22,66 / −17,31 tỉ, mình +23,38 / −16,81 (trước đó +12,49 / −10,80); flip 10DTE họ 674,07, mình 674,06 (trước đó 674,33).
   - Mức trên 45 ngày: dữ liệu không phân biệt được giới hạn 25 với 67 ngày; từ 88 ngày thì sai rõ (23%). Kỳ 1 và 2 ngày chưa đo.
   - Tối 21/12 (18:50 New York) đo thêm bằng cách rê chuột từng strike trên Quantdecay (`data/quantdecay/exposure-strike5.json`):
     - Kỳ 1 và 2 ngày của QQQ: không cộng gì, số trtrade1 khớp họ trong 0–6% ở mọi strike, kể cả bội số 5.
     - SPY, GLD kỳ 10 và 25 ngày: có cộng, hình dạng tính bằng đô la như QQQ. Dùng nguyên hằng số của QQQ, không chỉnh: lệch trung bình ở strike tròn SPY từ x2,21 xuống x1,52, GLD từ x2,88 xuống x1,17. Đã bật cho SPY, GLD.
     - Khớp lại trên cả 30 điểm thì được 0,215 / 3,25, nhưng bỏ từng mã ra chấm lại không tốt hơn rõ, nên giữ 0,19 / 5.
     - Còn lệch: QQQ 3 ngày strike 670 mình gấp 2,1 lần (họ không cộng ở đó), SPY 10 ngày strike 720 và 745 gấp 2,2 lần. Hình dạng thật có thể phụ thuộc kỳ hạn.
2. **Wall 2 và wall 3**: call nay ra 680, 685 như mẫu; put 2 và 3 họ 650/640, mình 640/600.
3. **OI Yahoo sai ở vài strike 0DTE** (673 put 217, 678 put 13, 682 put 1 trong khi strike bên cạnh hàng nghìn). Đã tránh được khi có số trtrade1; lúc phải lùi về Yahoo thì giao diện liệt kê các strike này.
4. **Ô GEX quá khứ**: từ 22/12 phần OI lấy theo từng phút của trtrade1; phần khối lượng vẫn dùng IV hiện tại cho cả phiên. Chưa đo lại.
5. **Cửa sổ flip 1,5% cần kiểm lại bằng Replay.** (Đã kiểm 23/12/2026: flip GEX nhận cả hai chiều đổi dấu, trong 0,684% quanh giá; đúng 56/60 trên số của mẫu ở phiên để riêng, quy tắc cũ 44/60.) Áp công thức lên 9 phiên QQQ của trtrade1 (08 đến 18/12): 17/12 trống cả 390 phút, 10/12 trống 157 phút, 14/12 trống 15, 18/12 trống 22. Nếu Quantdecay vẫn vẽ flip ở những phút đó thì cửa sổ này sai.
6. **ARV** (vol thực tế trong phiên). (Đã tìm ra công thức 26/12/2026, xem mục cuối trang.) Quét 4.736 cách trên 7 mốc, cách tốt nhất vẫn lệch tới 23% và phải nhân hệ số tự chọn, nên không nhận.
7. **IV Rank** lệch trung bình 2,2, lớn nhất 7,1: cần IV 60 phiên trước, mà hợp đồng cũ không còn, nên các ngày đó ước tính từ VXN.
8. **Hạng của VRP**: phân vị trên 200 phiên ra 4,0, họ hiện 4. Mới có một điểm; cửa sổ từ 180 đến 230 phiên đều ra gần 4.

Flip có sẵn trong API trtrade1 không dùng thay được: 2.037 trên 3.510 phút của 9 phiên đó nằm cách giá hơn 5%.

## Đã loại

- Flip bằng cách tính lại gamma ở nhiều mức giá: ra 674,4 đến 676,2, trôi theo giá, không khớp.
- Flip bằng tổng cộng dồn theo strike: không có điểm đổi dấu gần giá.
- GWAP là ảnh chụp tại một thời điểm, theo OI, theo |GEX| ròng, VWAP hoặc TWAP của QQQ: lệch 0,3 đến 2,2 điểm, riêng TWAP và giá QQQ × gamma lệch 0,2 đến 0,3.
- GWAP là bình quân **giá QQQ** theo gamma × khối lượng (ứng viên GWAP-1 trong [cong-thuc-ung-vien.md](cong-thuc-ung-vien.md)): lệch trung bình 0,26 đến 0,65, luôn thấp hơn đường của họ.

## Đo thêm sáng 22/12 (giờ máy), từ quan sát mẫu

- **Lưới Heat Tracker.** Mẫu luôn ghi "grid 120×C". Lưới có 120 hàng, mỗi hàng một strike gần giá nhất. C là số nến của khung biểu đồ tính từ 09:30. Server đổi theo: `HEAT_ROWS = 120`; tham số `minutes` nhận 1/2/3/5/10/15/30/45/60/120/180. Khung Yahoo không trả thẳng thì gộp từ nến 1m, mốc 09:30.
- **Mức theo greek** (`greek_levels`). Nhãn trục trang Exposure của mẫu đổi theo greek (VANNA FLIP, CHARM WALL, CHARM FLIP). Vậy mẫu tính mức trên greek đang chọn. Với greek khác GEX, flip lấy chỗ đổi dấu gần giá nhất theo cả hai chiều. Đo 21/12, All expiries:

| Greek | Mình | Mẫu |
|---|---|---|
| VEX | CR 700, PS 650, flip 678,62 | CR 685, PS 660, flip 678,21 |
| CHEX | CR 678, wall 670, flip 678,55 | CR 680, wall 680, flip 677,92, PS 670 |

  Flip lệch dưới 0,1%. Wall, CR, PS còn lệch, chưa rõ lý do.
- **Độ lớn DEX/VEX/CHEX từng strike (21/12, All expiries).** Mỗi greek mới có một điểm, chưa đủ để suy công thức.
  - Bỏ kỳ 21/12 (như trang của mình lúc này), mình/mẫu: GEX 678 ×0,34; VEX 685 ×0,10. CHEX 675: mình khoảng 57,5 nghìn cổ phiếu, mẫu "+$310K".
  - Thêm kỳ 21/12 lúc 15:59 theo trtrade1: GEX ×2,78, VEX ×0,12.
  - Mẫu nằm giữa hai cách, nên tập kỳ hạn của mẫu lúc đọc chưa rõ. Đã nhờ đọc tooltip của một kỳ duy nhất (2026-12-23), để tách công thức greek khỏi tập kỳ hạn.
- **PS ngày 17/12, All expiries.** Mình 640, mẫu 650.
  - Trong 51 strike hiển thị quanh giá, strike âm nhất là 650.
  - Ở 0DTE, mẫu ghi PS 630. trtrade1 chỉ lưu strike từ 634 trở lên, nên mình không thể ra 630.
  - Chưa đổi quy tắc; đang chờ Key Levels của các ngày khác.
- **Flip ngày 17/12.** Mẫu ghi "—", khớp quy tắc ±1,5% của mình (chỗ đổi dấu gần nhất 650,40, cách giá 2,5%).

## Mức và đơn vị theo greek: đối chiếu một kỳ đáo hạn (22/12, giờ máy)

Phiên ghi đọc tooltip của kỳ 2026-12-23 trên trang Exposure lúc 20:11 NY ngày 21/12: 5 strike (670–690) cho cả 4 greek, kèm Key Levels. Đọc một kỳ thì công thức greek không còn bị lẫn với việc mẫu gộp những kỳ nào.

- **Độ lớn từng strike** (mình/mẫu, chân call và chân put riêng):
  - GEX 0,97–1,02 (trừ put 690 ×0,10, số rất nhỏ);
  - DEX 0,98–1,05;
  - VEX 0,78–1,13;
  - CHEX 0,72–1,21.
  - Strike 680 lệch nhiều nhất ở VEX (0,84 và 0,78) và CHEX (0,78 và 0,72), nhưng các strike tròn khác (670, 675, 685) không lệch theo cùng một chiều. Vì vậy chưa đưa hiệu chỉnh strike tròn sang VEX và CHEX.
- **Đơn vị CHEX:** số "$" của mẫu bằng chính số cổ phiếu delta mỗi ngày của mình, chưa nhân với giá. Server nay trả `unit: usd` để hiện "$" như mẫu; cách tính giữ nguyên.
- **Mức theo greek** (`greek_levels`, `greek_levels_0dte`):
  - CR là strike dương lớn nhất từ giá trở lên; PS là strike âm nhất từ giá trở xuống.
  - **CHEX đảo dấu:** CR là strike âm nhất, PS là strike dương nhất.
  - Wall là CR hoặc PS, cái nào có |net| lớn hơn. Ở cả 8 ngày đã ghi, wall của mẫu luôn bằng CR hoặc PS.
  - Kết quả kỳ 23/12, mình / mẫu:
    - GEX 680/665/674,06/680 — khớp đủ cả bốn số;
    - DEX 680/650/—/680 — khớp đủ cả bốn số;
    - VEX 685/665/678,29/685 so với 678,00;
    - CHEX 685/665/678,30/665 so với 677,93.
  - Tổng 14/16 số; hai flip lệch dưới 0,4.
  - Với một kỳ, CHEX gần như tỉ lệ ngược với VEX, nên CR/PS của hai greek trùng nhau. Mẫu cũng vậy: 0DTE ngày 21/12, VEX và CHEX đều 689/675.
- **DEALER BALANCE** (`greek_balance`):
  - Bằng tổng phần dương của chân call và tổng phần âm của chân put, chỉ cộng trên các strike đang vẽ trên trục. Trục của mẫu ở kỳ 23/12 là 647–740, gồm 54 strike, tức bằng số strike của mình trong cùng dải đó.
  - Cộng trên đúng dải 647–740 (mình/mẫu, triệu):
    - GEX 424/−137 so với 429/−142;
    - DEX 935/−169 so với 972/−171;
    - VEX 12,5/−8,9 so với 12,7/−10,5;
    - CHEX 0,057/−0,0010 so với 0,053/−0,001.
  - Cộng trên mọi strike thì DEX lệch xa (1.406 so với 972), vì có các call sâu trong tiền ở xa giá.
  - Server cộng trên 51 hàng mình đang vẽ (653–760 ở kỳ này). Mẫu chọn dải trục thế nào chưa rõ: 647–740 không cân quanh giá, 31 strike dưới giá và 23 strike trên giá. Đã nhờ đọc dải trục của vài kỳ khác.
- **CR/PS của GEX ở 8 ngày đã ghi:**
  - Trang Exposure của mẫu có lúc ghi CR dưới giá (11/12, 0DTE: CR 639, giá 640,22) và PS trên giá (10/12: PS 635, giá 630,95). Như vậy CR/PS của GEX có thể không bị giới hạn theo phía giá.
  - Thử hai quy tắc trên số trtrade1: không giới hạn phía khớp 13/32 số, có giới hạn phía khớp 11/32.
  - trtrade1 chỉ lưu strike quanh giá khoảng 5%, nên nhiều ngày mẫu chọn strike nằm ngoài số mình có. Chưa đổi quy tắc GEX.
- **Heat Tracker từng phút** (8 ngày, 3.112 phút):
  - Mức call_wall/put_wall của chính trtrade1 trùng CR/PS Heat Tracker của mẫu ở 66% và 68% số phút; có ngày 100%.
  - Ngược lại, CR tính riêng trên 0DTE chỉ trùng 11%.
  - Vậy CR/PS của Heat Tracker gần với wall tính trên mọi kỳ, như server đang làm.
  - PS tính trên 0DTE với quy tắc không giới hạn phía trùng 47%, có giới hạn phía trùng 43%. Riêng 11/12: 100% so với 70%.
  - Số ghi trong phiên 22/12 sẽ cho phép so trực tiếp.

## 22/12/2026: chỉ dùng nguồn trtrade1, mốc đạt trên 95%

Người dùng đặt hai luật: số chỉ lấy từ trtrade1; mỗi mục phải khớp trên 95%, không qua thì coi là sai công thức. Các đoạn phía trên nói về Yahoo là số đo cũ, server không còn dùng nguồn đó.

| Mục | Khớp | Cách đo | Kết luận |
|---|---|---|---|
| Giá từng phút | 100% | 3.900 phút, 10 phiên, lệch ≤ 0,25 | đạt |
| Biên độ Expected Move (dùng IV của mẫu) | 10/10 | lệch ≤ 0,1 | đạt |
| IV ATM kỳ 21–60 ngày | 98% | 41 điểm, 10 phiên, lệch ≤ 0,5 điểm vol | đạt |
| IV30 (bản 16:14) | 9/10 | lệch ≤ 0,3 điểm vol | chưa đạt |
| IV ATM kỳ 9–20 ngày | 84% | 38 điểm | chưa đạt |
| IV ATM kỳ 1–8 ngày | 0–51% | 55 điểm | chưa đạt |
| Exposure 0DTE lúc đóng cửa: CR, PS, flip, wall | 24/32 | 8 phiên | chưa đạt |
| Exposure mọi kỳ: CR, PS, wall | 12/24 | 8 phiên, quy tắc tốt nhất | chưa đạt |
| Heat Tracker CR = `levels.call_wall` | 67,1% | 3.890 phút | chưa đạt |
| Heat Tracker PS = `levels.put_wall` | 62,1% | 3.890 phút | chưa đạt |
| Heat Tracker flip, 0DTE cắt gần giá nhất | 25,4% | 2.982 phút | chưa đạt |

Tìm được:
- **CR/PS của GEX trên trang Exposure không giới hạn theo phía giá.** Năm lần đọc có CR dưới giá hoặc PS trên giá (10, 11, 14, 15/12), quy tắc cũ không ra được. Đã sửa `exposure._levels`.
- **Số phiên cũ của trtrade1 chỉ có các kỳ trong khoảng 35 ngày.** Hỏi kỳ xa hơn trả 404. Ngày 21/12 cộng 11 kỳ được +10,0/−6,7 tỷ, mẫu ghi +30,98/−17,62 tỷ. Vì vậy mức "mọi kỳ" không khớp được bằng số phiên cũ, dù đổi quy tắc. Trong giờ giao dịch cũng vậy, xem mục dưới. (Cập nhật 26/12/2026: bảng Exposure trong Replay lấy được phần kỳ xa từ bản gộp, xem mục cuối trang.)
- **trtrade1 không có khối lượng từng hợp đồng**, nên thiếu phần 6% khối lượng của công thức 0DTE và không có GWAP.
- **OI suy ngược** từ GEX/DEX lệch vài phần trăm, vì họ không công bố IV riêng từng hợp đồng. (Cập nhật 26/12/2026: IV riêng giải được từ tỉ số DEX/GEX, OI khi đó lệch mẫu khoảng 0,5%, xem mục cuối trang.)

### Thử kỳ xa trong giờ giao dịch (22/12, 10:31 đến 10:47)

- Hỏi riêng kỳ 19/02/2027 và 19/03/2027 kèm ngày và phút: 404. Không kèm ngày: nguồn bỏ qua `expiry` và luôn trả 0DTE.
- `gex?expiry=all` kèm ngày và phút: có greek theo strike và có gồm kỳ xa (call gấp 1,38 lần, put gấp 1,52 lần tổng 12 kỳ riêng, cùng giờ
  ảnh). Nhưng ảnh thưa: QQQ cách nhau khoảng 5 đến 15 phút, SPY chỉ có 09:42 và 09:49 rồi thôi, GLD không có. Không lưu được từng phút.
- So với trang Exposure của Quantdecay, QQQ, mọi kỳ, hai mốc:

| | CR | PS | Flip | Wall | Tổng call / put, tỷ USD |
|---|---|---|---|---|---|
| 10:37, Quantdecay | 680 | 660 | 667,68 | 680 | +17,50 / −18,27 |
| 12 kỳ riêng | 680 | 669 | 669,84 | 680 | +6,65 / −8,07 |
| 12 kỳ riêng, thêm kỳ xa lấy từ `all` | 680 | 650 | 660,90 | 650 | +9,06 / −12,51 |
| Server (có hiệu chỉnh strike tròn) | 670 | 665 | 669,24 | 670 | +13,99 / −15,39 |
| 10:47, Quantdecay | 680 | 665 | 669,15 | 680 | +18,10 / −18,42 |
| 12 kỳ riêng | 680 | 669 | 669,89 | 669 | +6,44 / −8,24 |
| 12 kỳ riêng, thêm kỳ xa lấy từ `all` | 680 | 669 | 674,66 | 669 | +8,85 / −12,68 |
| Server (có hiệu chỉnh strike tròn) | 670 | 665 | 669,21 | 670 | +15,46 / −15,81 |

- Thêm kỳ xa không làm mức khớp hơn, và flip lệch thêm. **Không đưa vào server.** Giả thuyết "thiếu kỳ xa nên mức mọi kỳ chưa khớp" chưa
  được số liệu ủng hộ: có kỳ xa rồi, tổng call vẫn chỉ bằng nửa của mẫu. (Đính chính 26/12/2026: lần đó cộng cả các kỳ quá 120 ngày và chưa đổi quy ước
  lãi suất. Bảng Exposure trong Replay nay có cộng phần kỳ xa, chỉ các kỳ tới 120 ngày, xem mục cuối trang.)
- Hiệu chỉnh strike tròn: 8 phiên lúc đóng cửa, có hay không đều đúng 12/24 (CR, PS, wall), nên chưa có lý do để đổi.
- `python -m tools.save_gex` lưu thêm bản gộp này (`all.json.gz`) để phân tích sau.

## 26/12/2026: bộ Volatility trên 13 phiên, IV 0DTE và strike bội số 5

Số của mình là bản trtrade1 trả sau giờ đóng cửa. Công thức chọn trên 10 phiên 08/12 tới 21/12. Ba phiên 22, 23, 24/12 để riêng: số mẫu chỉ có sau khi đã chốt công thức. Bảng đủ thẻ và đủ phiên: [doi-chieu-quantdecay.md](doi-chieu-quantdecay.md).

### Vì sao IV 0DTE lệch

Tìm được ba nguyên nhân, cả ba đã sửa trong `server/volatility.py`:

| Nguyên nhân | Số đo | Đã sửa |
|---|---|---|
| Giờ đáo hạn. trtrade1 tính tới 16:00, mẫu tính tới 17:00 | Thời gian còn lại suy từ greek của nguồn: 21/12 lúc 09:45, 12:00, 15:30 ra 6,23, 4,02, 0,54 giờ, tức đúng 16:00. Lệch trung bình với mẫu khi thử 16:00, 16:30, 17:00, 17:30: 10,2, 3,6, 0,4, 2,3 điểm vol | từ trước |
| Sớm một phút. Số nguồn ghi ở phút m là lúc phút m bắt đầu, nên nến 10:00 đóng ở khung 10:05, không phải 10:04 | Giá lệch trung vị 0,24 xuống 0,03 USD | 26/12 |
| Trộn hai strike. Mẫu dùng strike gần giá nhất, trung bình call và put | Đạt 75% lên 88% (35/40) | 26/12 |

- Kết quả: 42/48 mốc của 12 phiên thường lệch không quá 0,5 điểm (88%), riêng hai phiên thường để riêng 7/8. Bỏ từng phiên rồi chọn lại phút từ các phiên kia: vẫn 42/48. **Chưa đạt 95%.**
- Sáu mốc trượt: 09/12 lúc 12:00 và 14:00, 10/12 lúc 12:00 và 15:30, 11/12 lúc 12:00, 22/12 lúc 10:00. Bốn mốc lệch dưới 1 điểm. 11/12 lệch 3,9 điểm và không phút nào quanh đó ra số của mẫu; có thể số mẫu bị đọc nhầm, chưa kiểm được.
- **Ngày đóng sớm 24/12 lệch hẳn:** 10:00 mình 19,3, mẫu 14,5; 12:00 mình 15,8, mẫu 10,0. IV suy từ greek của nguồn hôm đó còn tăng tới 71% lúc 12:59. Mới có một ngày đóng sớm nên chưa sửa gì. Tính cả ngày này thì đạt 42/50 (84%).

Đã loại:
- Strike: nội suy hai strike quanh giá 82%, chỉ hợp đồng ngoài tiền 75%, chỉ trong tiền 82%.
- Khung khác: 3 phút sau đầu nến 67%, 4 phút 77%, 6 phút 69%, 7 phút 62%, so với 5 phút 88%.
- Lãi suất: đổi từ 0 tới 0,047 gần như không đổi kết quả.
- Giá giữa hay giá khớp: không thử được, trtrade1 chỉ trả IV và greek, không trả giá mua bán.

### ARV

ARV của nến 5 phút = căn(tổng bình phương 5 lợi suất 1 phút của nến / 6 × 252 × 390). Mẫu số là 6, không phải 5; chưa rõ vì sao.
- Trên giá từng phút của chính mẫu (11 phiên 07/12 tới 21/12): 44/44 mốc, lệch lớn nhất 0,2 điểm. Công thức đúng.
- Trên giá trtrade1: 28/51 mốc (55%), phiên để riêng 7/11. **Chưa đạt**, vì giá mỗi phút của nguồn lệch mẫu khoảng 0,03 USD, và lợi suất 1 phút nhỏ nên lệch đó thành 0,75 điểm vol.
- Mới kiểm ở khung 5 phút. Khung khác đang dùng cùng cách tính nhưng chưa có số mẫu để so.

### Mặt IV cuối phiên

- **Mẫu chụp sau 16:15, không phải 15:59.** Kỳ từ 4 ngày, IV ATM lệch không quá 0,5 điểm: bản 16:45 đạt 85/85 ở 6 phiên 17/12 tới 24/12, trong đó phiên để riêng 47/47. Bốn phiên 08/12 tới 11/12 nguồn chỉ còn bản 16:14, ba phiên 14/12 tới 16/12 còn bản 16:30; gộp 13 phiên là 173/193 (90%). Server nay hỏi 16:45, 16:30, 16:14 theo thứ tự.
- **trtrade1 chưa trừ cổ tức.** Trước 21/12, IV put và IV call hở nhau như forward thừa khoảng 1,0 tới 1,5 USD, chỉ ở các kỳ từ 21/12 trở đi. Từ phiên 21/12 thì hết hở. Trùng ngày QQQ trừ cổ tức. Server nay dời forward cho hai phía gặp nhau: RR25 kỳ từ 4 ngày từ 25% lên 61% trên 10 phiên, phiên để riêng 17/20 (85%). Vẫn chưa đạt.
- **Kỳ 1 tới 3 ngày không khớp được:** 5/23. Ở kỳ 1 ngày, giá lệch 0,07 USD đã làm IV đổi 0,5 điểm, còn sau giờ đóng cửa nguồn chỉ có một giá mỗi 10 phút. Biên độ Expected Move, C và P gần giá nhất, Smile kỳ đầu đều dùng kỳ này nên trượt theo.
- **Giá mốc Expected Move lúc 09:00:** hai phiên có ghi giá lúc 09:00 (23 và 24/12) lệch 0,13 và 0,02 USD. Các phiên trước không có giá này nên dùng giá 09:30 và phần lớn trượt.
- **Số "fit" của mẫu không dựng lại được.** Thử 13 cách tính sai số, tương quan cao nhất 0,47. Mẫu khớp đường cong trên báo giá thô, trtrade1 chỉ cho một IV đã lọc mỗi strike. Vì vậy tool không đánh dấu kỳ nào "fit quá lỏng", còn mẫu đánh dấu 69/102 kỳ.
- **Realised 20 phiên:** công thức của server tính trên giá đóng cửa của chính mẫu ra 37,8, 30,5, 29,6, 29,2 cho 21 tới 24/12; mẫu ghi 38,0, 30,4, 29,5, 29,1. Tool chưa hiện được vì trtrade1 mới có 13 phiên.

### Strike bội số 5: câu trả lời hiện tại

Đo được:
- Mẫu cộng một phần gamma thứ hai ở strike bội số 5 của các kỳ kiểu thứ Sáu, dạng φ((K − F) / s) / s, cao bằng phần thường. Bề rộng s tuỳ strike cách giá bao nhiêu nấc 5 điểm.
- Bộ số khoá ngày 23/12, chấm ngày 24/12 trong phiên, kỳ từ 8 ngày: QQQ CR, PS, flip, wall đúng 29, 30, 29, 29 trên 30; SPY 29 trên 29 cả bốn. Hai ngày, giá QQQ 670 tới 683, SPY 728 tới 741.
- Công thức cũ `0,19 / (1 + |K − F| / 5)²` sai với QQQ và đã bỏ. Heat Tracker không có phần cộng thêm này.

Còn là giả thuyết:
- Vì sao mẫu cộng phần đó. s gần với bề rộng của một kỳ sắp đáo hạn, nhưng không mặt IV nào của trtrade1 cho ra đúng s (sai ít nhất 21%).
- Bản ghi đôi hoặc hợp đồng FLEX. Giải thích được vài trường hợp lúc đóng cửa (khoảng 381.000 hợp đồng ở kỳ 08/01), chưa giải thích được hết.
- Vì sao sau giờ đóng cửa phần này lúc có lúc không theo từng kỳ.

Chi tiết: `data/ours/exposure-thu/README.md` (chỉ có trên máy).

## 26/12/2026: bảng Exposure trong Replay

Áp dụng cho bảng mà mẫu hiện từ 09:31 tới hết phiên. Bảng lúc phiên đang mở và Heat Tracker không dùng công thức này, số của hai phần đó không đổi.

### Công thức

Mẫu lấy nguyên bảng cuối phiên **trước**, chỉ thay giá bằng giá mở cửa, rồi đứng yên cả phiên. Đây là Black-Scholes với:

| Đại lượng | Giá trị |
|---|---|
| S | giá mở cửa của ngày đang xem |
| n | OI từng hợp đồng, cuối phiên trước |
| σ | IV cuối phiên trước, mỗi strike một số, lấy từ quyền ngoài tiền |
| r | 4,5% |
| T | từ 16:00 phiên trước tới 17:00 ngày đáo hạn, chia cho 365 ngày |

Đặt d1 = (ln(S / K) + r × T) / (σ√T) + σ√T / 2, d2 = d1 − σ√T, φ là mật độ chuẩn. Số của một hợp đồng, nhân với n rồi cộng theo strike:

- GEX = dấu × S × φ(d1) / (σ√T), call dương, put âm.
- DEX = 100 × S × delta, delta của put âm.
- VEX = −S × φ(d1) × d2 / σ, put không đảo dấu.
- CHEX = 100 × φ(d1) × (d2 / (2T) − r / (σ√T)) / 365, put không đảo dấu.

Hợp đồng đáo hạn trong phiên trước thì bỏ. Công thức này không có phần cộng thêm ở strike bội số 5.

### Lấy OI và IV từ trtrade1

- trtrade1 tính greek với lãi suất 0, tức forward bằng giá. Với giả định đó, OI khớp mẫu trong khoảng 0,5% ở mọi kỳ 1 tới 38 ngày. Giả định 4% thì kỳ 16 tới 38 ngày lệch 5%.
- Tỉ số DEX/GEX của một hợp đồng chỉ phụ thuộc IV, nên giải được IV riêng của hợp đồng đó, rồi ra OI. Trong tiền có thể có hai nghiệm, khi đó lấy nghiệm gần mặt IV. Không giải được thì dùng mặt IV như cách cũ.
- IV đó được đổi sang lãi suất 4,5% sao cho giá quyền chọn không đổi. Sau đó mỗi strike chỉ giữ một số, của quyền ngoài tiền.

### Phần kỳ xa của All

trtrade1 trả riêng các kỳ tới khoảng 38 ngày, còn lại chỉ có bản gộp. All của mẫu chỉ cộng các kỳ tới 120 ngày. Các bước:

1. Lấy bản gộp của phiên trước, ở mốc đầu tiên mà mọi kỳ đều có bảng riêng, rồi trừ hết các kỳ đó. Trừ thiếu một kỳ thì kỳ đó bị cộng hai lần.
2. Coi phần còn lại là hai nhóm: tới 120 ngày, và xa hơn. DEX/GEX của hai nhóm khác nhau, nên tỉ số của phần còn lại cho biết mỗi strike có bao nhiêu thuộc nhóm gần.
3. Strike nào hai tỉ số quá sát nhau thì kéo về tỉ lệ chung 0,6.
4. Bên trong tiền đo kém chắc hơn, nên nghiêng về tỉ lệ của quyền ngoài tiền cùng strike. Lý do là gamma của call và put cùng strike bằng nhau.
5. Trong tiền quá 5% thì gamma quá nhỏ, đổi từ DEX thay cho GEX. Strike không chia hết cho 5 coi như thuộc nhóm gần.

Mốc 120 ngày lấy theo mẫu. Các số dò được: kỳ đại diện của nhóm xa là 270 ngày; tỉ trọng kỳ tuần 0,1 so với kỳ tháng; tỉ lệ chung 0,6; sai số nguồn 0,03; độ nghiêng 0,15.

### Bằng chứng

- Giải ngược bốn greek từng hợp đồng của mẫu, 12 phiên 09 tới 24/12/2026: sai số trung vị 0,05%. Lãi suất khớp nhất của từng kỳ nằm trong 4,45% tới 4,6%.
- Phiên trước đóng sớm lúc 13:00 vẫn tính từ 16:00. Đo ở 27/11 sang 30/11, 8 kỳ: sai số trung vị 0,0004 nếu tính từ 16:00, 0,0101 nếu tính từ 13:00. Mới có một lần đóng sớm để đo.
- **Đính chính:** trước đó có lúc kết luận mẫu dùng lãi suất 0. Kết luận này sai, do công thức CHEX lúc đó thiếu số hạng lãi suất r / (σ√T). Thêm vào thì cả bốn greek cùng ra 4,5%.

### Độ khớp và giới hạn

12 phiên, 548 mức mỗi greek: GEX 517 (94,3%), DEX 503 (91,8%), CHEX 495 (90,3%), VEX 489 (89,2%, **chưa đạt 90%**). Bảng theo nhóm kỳ và từng mức: [pham-vi.md](pham-vi.md) và [plan.md của spec 008](../specs/008-replay-nhu-mau/plan.md).

- **All của GEX chưa đạt:** 41/48 (85%). Ba phiên 09, 10, 11/12 thiếu phần kỳ xa vì nguồn đã bỏ phiên trước. Chín phiên có đủ thì 35/36.
- **Phiên dò và phiên chấm lẫn nhau.** Hằng số phần kỳ xa dò trên 5 phiên (14, 16, 18, 22, 24/12) và chấm trên 4 phiên (15, 17, 21, 23/12). Các tỉ lệ gộp ở trên có cả hai nhóm. Quy ước của mẫu cũng suy từ chính 12 phiên này.
- **Bước 4 có được có mất.** All trên 4 phiên để riêng: DEX từ 11 lên 16/16, VEX từ 15 xuống 13/16, GEX 15/16 và CHEX 14/16 giữ nguyên.
- **Bảng trước 09:31 vẫn dùng cách cũ.** Đó là bảng cuối phiên trước, GEX khớp 451/596 (75,7%). Thử công thức mới chỉ lên 462/596 (77,5%), nên không đổi. Giá trong bảng đó của mẫu khác giá cuối phiên của trtrade1, lệch trung vị 0,5 USD, lớn nhất 3,6 USD, còn trtrade1 chỉ có giá trong giờ chính. Đưa giá của mẫu vào để chẩn đoán cũng chỉ được 500/596 (83,9%), nên còn nguyên nhân khác chưa tìm ra.

Mã: `server/model.py`, `at_open` trong `server/exposure.py`, `far_whole` trong `server/gex.py`.
