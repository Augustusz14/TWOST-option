# Nghiên cứu: suy ngược công thức CR, PS, flip của Heat Tracker

Dữ liệu: Replay Quantdecay từng phút (QQQ), GEX/DEX trtrade1 cùng phút. Đo ngày 22/12/2026.

## Kết quả: chưa đạt 95%

10 phiên 08 đến 21/12, 3.890 phút, công thức cộng dồn từ 09:30:

| | CR | PS | Flip |
|---|---|---|---|
| Cột hiện tại, chỉ OI (bản trước) | 65,6% | 64,4% | 48,2% |
| Cộng dồn, chỉ OI, quy tắc flip mới | 69,7% | 71,7% | 49,7% |
| Như trên, thêm kỳ xa từ `expiry=all` | 69,9% | 62,9% | 48,0% |
| Cộng dồn, thêm khối lượng ước lượng, phiên để riêng | 76,6% | 76,7% | 64,2% |
| Như trên, không tính 21/12 | 77,0% | 76,1% | 61,4% |

## Đính chính

Bản trước ghi "flip bị chặn ở 59%" và "ước lượng khối lượng từ đường giá không giúp gì". **Cả hai sai**, vì chấm trên cột hiện tại thay
vì GEX cộng dồn. Với quy tắc đúng, ước lượng có tác dụng, và trần flip của bản có ước lượng là 78%.

## Quy tắc cộng dồn (phiên "Clone option" tìm ra, đã kiểm độc lập)

- CR, PS, flip tính trên GEX cộng dồn từ 09:30 tới lúc đang xem. Trên chính lưới của mẫu, 21/12, 78 mốc: CR 97%, PS 100%, flip 99%;
  dùng cột hiện tại chỉ 72%, 67%, 37%. Mới có lưới mẫu của một phiên.
- Wall 2, 3: hạng kế tiếp, bỏ strike sát ±1 của mức đã chọn. Mới là giả thuyết.
- Phần thiếu đo từ lưới mẫu 21/12: chỉ ở phía ngoài tiền, tăng dần trong ngày, ở strike chia hết 10 lớn gấp khoảng 3 đến 5 lần strike kề.
- Ước lượng tốt nhất: mỗi phút cộng 30 × exp(−|K − S| / 10) hợp đồng, × 4 ở strike chia hết 10, × 2,5 ở strike lẻ 5, chỉ phía ngoài tiền.

## Kiểm trên lưới mẫu thứ hai (18/12)

- Cộng dồn khớp CR 94%, PS 91%, flip 92%; cột hiện tại CR 62%, PS 26%. Vậy quy tắc cộng dồn đúng ở cả hai phiên có lưới.
- Cửa sổ flip khoảng 0,75% giá: rộng 1,5% thì 18/12 chỉ còn 53%. Trên lưới, 0,6 đến 0,7% cho 94%, 0,75% cho 92%.
- Lưới đọc ở khung 5m, CSV là số khung 1m. Phiên "Clone option" thấy hai khung cho mức khác nhau (18/12 lúc 16:00: PS 664 ở 1m, 630 ở 5m),
  nên một phần chỗ lệch 18/12 có thể do khác khung.
- Giả thuyết "kỳ xa của trtrade1 bị cộng thừa": **không được ủng hộ**. Ở strike cách giá trên 2,5%, tổng ô mẫu lớn hơn số của mình
  1,56 lần (18/12) và 1,15 lần (21/12), không nhỏ hơn. Nhân kỳ xa với 0,75 chỉ đổi CR 69,7 → 71,5%, PS 71,7 → 74,3%, flip 49,1 → 48,4%.
  Từng ô tản rộng (21/12: tứ phân vị 0,14 đến 1,04), nên chuyện ô rơi số theo cột vẫn chưa giải thích được.

## Quy tắc mức đã khớp trên lưới của mẫu (16, 18, 21/12)

So với đúng số họ hiện ở khung 5m, 234 cột: CR 100%, PS 100%, flip 100% (sai số cho phép 0,25 điểm). Các tỉ lệ 91 đến 97% ở trên là do so lưới
5m với CSV khung 1m. Khung 1m chưa có lưới để kiểm.

- CR, PS: strike có GEX cộng dồn từ 09:30 dương nhất, âm nhất, theo cột của khung đang mở.
- Flip: chỗ đổi dấu gần giá nhất theo cả hai chiều, trung bình 3 cột theo trọng số 3-2-1, trống khi cách giá quá 0,684%.
  Mục 6 dưới đây (0,75%) và dòng "cả hai chiều" trong phần Đã loại được đo trước khi biết quy tắc này.

Vậy phần còn lệch nằm ở giá trị từng ô, không ở quy tắc mức.

## Kỳ hạn xa

- Bộ dữ liệu trtrade1 theo từng kỳ của phiên cũ chỉ có khoảng 10 kỳ gần nhất. `gex?expiry=all` trả GEX gộp mọi kỳ (có ở 9 trên 10 phiên, thiếu 08/12).
- 16/12, cột 09:30, triệu USD, mẫu / 10 kỳ / đủ kỳ: strike 600: −438 / −203 / −566; 620: −691 / −464 / −683; 630: −779 / −630 / −857.
- Put cách giá trên 5%: tổng mẫu bằng 1,34 đến 1,65 lần bản 10 kỳ, nhưng chỉ 0,69 đến 0,77 lần bản đủ kỳ.
- **Suy ra, chưa chứng minh:** Quantdecay lấy nhiều hơn 10 kỳ nhưng không lấy hết. GEX gộp không tách được từng kỳ nên chưa kiểm được.
- Điểm lẫn lộn (CR 15/12 từ 18 lên 47%, PS 09/12 từ 0 lên 39%, nhưng PS 14/12 từ 99 xuống 46%, PS 18/12 từ 74 xuống 0%), nên không dùng mặc định.

### Thử ngày cắt kỳ hạn (tools/parity/expiry_cut.py): chưa kết luận

Danh sách Expiry của Exposure (không phải của Heat Tracker) tới 29/01/2027 ở phiên 21/12, tới 31/03/2027 ở Replay 11/12.

- **16/12 ủng hộ:** cộng tới 15/01 (số hợp đồng mượn từ 18/12) thì put xa giá có tỉ lệ mẫu / mình 1,01. Hồi quy cho 18/12, 31/12, 08/01, 15/01
  trọng số 0,89 đến 1,06, phần sau 22/01 chỉ 0,02. Call xa vẫn thiếu, mẫu lớn hơn 1,38 lần.
- **18/12 không ủng hộ:** cộng tới 22/01 thì mẫu vẫn lớn hơn 1,46 lần (put) và 1,93 lần (call); phần sau 22/01 có trọng số 0,41. Ảnh kỳ 15/01 hôm
  đó chỉ có 54 strike; thay bằng số hợp đồng của 21/12 thì lệch tăng lên 96%, nên cách mượn OI khác ngày không đáng tin.
- **21/12 không rõ:** put 1,46 lần, call 1,04 lần, trọng số phần sau 22/01 là 0,28; ít ô xa giá (841).
- Điểm 10 phiên, chỉ OI, cộng tới 22/01 với hợp đồng 21/12: CR 66,9%, PS 67,0%, flip 48,0%, thấp hơn bản 10 kỳ (69,7 / 71,7 / 49,7%). Không áp dụng.
- `gex` không ghi `date` và `minute` thì bỏ qua `expiry` và luôn trả 0DTE. Có ghi ngày thì hôm nay cũng chỉ trả riêng tới 15/01; kỳ 29/01 trở đi là 404.

## Hiệu chỉnh strike bội số 5 của server là sai cho Heat Tracker QQQ (tools/parity/round_strike.py)

`ROUND_PEAK = 0,19` trong `server/gex.py` cộng gamma ở strike bội số 5, kỳ 3 đến 45 ngày. Sáng 22/12, triệu USD:

| Ô | Quantdecay | Tool, bật | Tool, tắt |
|---|---|---|---|
| 665 cột 09:30 | −175 | −972 | −361 |
| 665 cột 09:40 | −361 | −986 | −366 |
| 660 (họ: nhãn cột 09:55; tool: cột 09:50) | khoảng −392 đến −395 | −730 | −337 |

- Phần thừa ở 665 chủ yếu do kỳ 29/12 (−181 thành −716), ở 660 do 15/01 (−96 thành −302), ở 670 do 29/12 và 15/01.
- Lưới 16, 18, 21/12, ô cách giá tới 15 điểm ở bội số 5: bật lệch 91%, 119%, 98%; tắt lệch 43%, 38%, 61%.
- 10 phiên từng phút, chỉ OI: bật CR 65,8 / PS 54,7 / flip 39,6%; tắt 69,7 / 71,7 / 49,7%. Để riêng từng phiên: cả 10 lượt chọn tắt.
- Mức sáng 22/12, khung 5m cột đóng lúc 09:55: tắt thì CR 680 (đúng mẫu), PS 665 (mẫu 660), flip 669,77 (mẫu 670,93; bật là 669,19).
- Chưa kiểm: SPY, GLD, và bảng Exposure (hiệu chỉnh được đo ở đó ngày 21/12).
- **Gợi ý, chưa chứng minh:** 665 của mẫu thấp hẳn ở cột 09:30 (−175) và 09:45 (−218). Bỏ kỳ 29/12 (−181) khỏi số tắt còn khoảng −180, gần
  với hai cột đó. Hợp với giả thuyết ô chỉ cộng kỳ có khớp lệnh trong cột.

## Ô rơi rồi trở lại sau một cột (tools/parity/dips.py)

Lưới 5m ngày 16, 18, 21/12 có 409 ô lệch hẳn hai cột kề trong khi hai cột kề gần bằng nhau. Mức nhảy trung vị khoảng 70 triệu USD.

- **Có dấu hiệu thật, nhưng chỉ giải thích được phần nhỏ.** Mức nhảy bằng phần của đúng một hợp đồng (call hoặc put của một kỳ), sai số 10%:
  15,4% số ô, so với 9,0% khi xáo ngẫu nhiên (344 ô có giá trị nền trên 25 triệu). Chỉ xét 42 ô mà tổng của mình vốn khớp mẫu: 26,2% so với 8,9%.
  Cả kỳ hạn: 7,3% so với 4,5%; và 19,0% so với 5,0%. Phần lớn ô nhảy chưa giải thích được. Đã thử nhiều cách chia, nên p từng dòng chỉ để tham khảo.
- Ô bội số 5 nhảy nhiều hơn: 5,2 đến 6,2% số ô, strike khác 1,6 đến 4,2%.
- Không đoán được từ trtrade1: nguồn không cho biết hợp đồng nào có khớp lệnh. Đây là giới hạn dữ liệu.
- **Điểm mất do các ô nhảy một cột là nhỏ.** Lấp chúng ngay trên lưới mẫu rồi tính lại mức, trung bình ba phiên: CR mất 0, PS 0,4, flip 1,3 điểm phần trăm;
  làm phẳng 5 cột: 1,7 / 0,4 / 1,7. Phép này không đo được hợp đồng vắng mặt nhiều cột liền, và chưa có lưới 1m để đo ở khung 1m.
- Vậy phần thiếu chính vẫn là khối lượng 0DTE và các kỳ xa.

## Lưới 1m đầu tiên, 22/12 (28 cột chung) và phần trong tiền (tools/parity/itm.py)

- **Ô nhảy ở khung 1m hợp với việc một hợp đồng vắng mặt trong cột:** mức nhảy bằng phần của đúng một hợp đồng (sai số 10%) ở 40,4% của 47 ô, xáo ngẫu nhiên
  14,5%; sai số 5%: 29,8% so với 7,2%. Rõ hơn khung 5m. 5,9% số ô nhảy một cột.
- **Phần lệch ở 650, 660, 675, 680, 700:** tool cộng đủ hợp đồng trong tiền của các kỳ sau, phần này trái dấu và triệt tiêu phần ngoài tiền. Ví dụ, trung bình
  mỗi cột, triệu USD: put 680 kỳ 15/01 −206, call 660 kỳ 15/01 +111, call 650 các kỳ sau +218. Hợp đồng trong tiền ít khớp lệnh nên có thể thường vắng.
  0DTE ở các strike này nhỏ (dưới 60 mỗi phía).
- Trọng số phần trong tiền a + (1 − a) exp(−độ sâu % / w), a = 0,4 và w = 2: lệch tổng theo strike hôm nay 29% còn 20%; 660: −328 thành −393 (mẫu −402),
  680: 451 thành 558 (mẫu 634), 675: 30 thành 116 (mẫu 98). PS vẫn ra 665 (−398) thay vì 660 (−393): gần hoà.
- 12 kỳ tới 22/01 hợp hơn mọi kỳ: thêm các kỳ sau 22/01 thì lệch tổng 20% thành 44%.
- **Để riêng 10 phiên, chưa thành công thức:** CR 69,6 / PS 71,3 / flip 52,4% (kỳ có sẵn); 65,5 / 75,9 / 54,7% (bù kỳ thiếu tới 22/01 bằng hợp đồng phiên sau);
  trước đó 69,7 / 71,7 / 49,7%. Độ lệch ô giảm ở cả ba lưới 5m, nhưng tham số tốt nhất mỗi phiên khác nhau và CR giảm khi bù kỳ.
- Áp tham số khớp hôm nay (0,4 và 2) cho 16, 18, 21/12, khung 1m, kỳ có sẵn: CR 51,4 → 58,1%, PS 91,2 → 85,9%, flip 52,4 → 53,8%. Không tăng đều.
- Phiên "Clone option" hồi quy riêng cũng thấy phần trong tiền cách giá trên 2,5% có trọng số phần lớn 0,0 đến 0,2, và 0DTE ngoài tiền 1,3 đến 2,0 lần OI
  (strike không chia hết 5). Mô hình xác suất khớp lệnh của họ trên 7 phiên để riêng: flip 48,5 → 65,5%, CR 77,6 → 66,7%, PS 63,3 → 66,1%.
- 665 thừa: trung bình mẫu −346, tool −371; mẫu dao động từ −94 đến −634 giữa các phút. Chưa có quy tắc cho từng phút.

## T051: chốt trọng số phần trong tiền (tools/parity/holdout_1m.py) - KHÔNG nhận làm công thức

Tham số 0,4 và 2 chọn trên 28 cột 09:30-10:04, chấm trên 45 cột mới 10:05-10:49 ngày 22/12, không chỉnh:

| 45 cột mới | Lệch ô | Lệch tổng theo strike | CR | PS | Flip |
|---|---|---|---|---|---|
| Hiện tại | 59,2% | 48,0% | 100% | 0% | 100% |
| Có trọng số | 53,9% | 40,9% | 100% | 8,9% | 100% |

- Tiêu chí đặt trước (không mức nào kém đi, ít nhất một mức tăng) về hình thức là đạt. Vẫn không nhận, vì 4 cột PS tăng thêm là do mẫu chuyển sang 665
  lúc 10:46 trong khi bản có trọng số ra 665 suốt. Cộng dồn 660 trừ 665 của mẫu đi từ −162 tới −2.798 rồi về 194 triệu; của mình tăng đều 23 tới 1.603.
- Cùng tham số trên 10 phiên, CR/PS/flip: kỳ có sẵn 69,7 / 71,7 / 49,7 thành 64,5 / 70,1 / 51,6%. Bù kỳ thiếu bằng hợp đồng phiên sau:
  59,6 / 71,7 / 48,4 thành 68,5 / 75,9 / 52,1%, nhưng CR và PS chỉ đổi ở vài phiên.
- Giữ lại như bằng chứng: phần trong tiền kỳ xa bị mẫu cộng ít hơn OI. Nó không giải thích được PS từng phút.
- Phần lệch lớn nhất còn lại ở strike sát giá: 667 cộng dồn tới 10:49 của mẫu −12.346, của mình −2.837; 669: −21.554 so với −30.581.

## Quyết định

Ngày 22/12/2026 người dùng quyết định: chỉ dùng trtrade1, không lấy khối lượng 0DTE từ Yahoo hay nguồn khác.
Mốc 95% giữ nguyên, không hạ. Khối lượng ước lượng chỉ lấy từ đường giá của trtrade1; chưa được đưa vào sản phẩm.

## Đã xác nhận

1. **GEX = gamma × OI đúng với hợp đồng trong tiền.** 21/12 lúc 10:37, kỳ 0DTE: 12 trên 15 tỉ số mẫu / trtrade1 phía trong tiền
   nằm trong 0,98 đến 1,04. Ba ngoại lệ (put 683, put 686, call 666) là số rất nhỏ.
2. **Hợp đồng ngoài tiền được cộng thêm phần không có trong OI.** Cùng lúc đó, phía ngoài tiền của mẫu lớn hơn 1,15 đến 3,77 lần.
   Phép đo riêng với khối lượng trước đây cho 6% khối lượng (docs/suy-nguoc-cong-thuc.md). Mới đo ở một phiên.
3. **trtrade1 không chứa phần này.** Số hợp đồng suy ngược từ GEX và DEX đứng yên từ 09:45 tới 15:00 (put 674: 21.420 suốt ngày).
   Các endpoint đã xem không có khối lượng theo hợp đồng.
4. **CR, PS và cả flip của Heat Tracker cộng mọi kỳ hạn.** Flip để riêng: 0DTE 28,5%, mọi kỳ 44,6%.
5. **PS không bị giới hạn ở dưới giá.** 10/12: giá từ 657 xuống 632 mà PS vẫn 640; 21/12: giá 673 mà PS 674. PS = strike có GEX
   ròng âm nhất: khớp 99% đến 100% ở 5 phiên (10, 11, 14, 15, 16/12). Với CR, có hay không giới hạn phía chỉ chênh khoảng 2 điểm %.
6. **Cửa sổ flip khoảng 0,75% quanh giá**, không phải 1,5%. Flip của mẫu không bao giờ cách giá quá 0,9%. (Đính chính 26/12/2026: 24 phiên từng phút cho mốc khoảng 0,7%; server đang dùng 0,684%, đưa lưới của mẫu vào thì flip đúng 98,8% số phút của 13 phiên.)


## Suy ra, chưa chứng minh

- Phần lệch còn lại chủ yếu do thiếu khối lượng 0DTE. Dấu hiệu: tỉ lệ khớp giảm trong ngày (PS 84% lúc mở cửa, 55% lúc 15 giờ; flip 57%
  xuống 26%); 08/12 strike 650 âm nhất theo OI (−707 triệu) nhưng mẫu không chọn. Chưa có khối lượng nên chưa kiểm được rằng thêm vào
  sẽ qua 95%.

## Đã loại

- Hiệu chỉnh strike bội số 5 (`0,19 / (1 + |K − F| / 5)²`) cho CR, PS, flip: cấu hình thắng ở 8 đến 9 trên 10 lượt để riêng không dùng nó.
- Flip lấy chỗ đổi dấu đầu tiên, cuối cùng hoặc cả hai chiều trên 0DTE.
- Dùng `top_nodes` để bù kỳ xa: gần như không đổi điểm.

## Giới hạn dữ liệu

- Bản lưu phiên cũ của trtrade1 có khoảng 10 kỳ gần nhất, 4 ảnh chụp mỗi phiên trong bộ này.
- 0DTE của trtrade1 có khoảng 60 strike; lưới của mẫu có 120 hàng.
- Wall 2 và 3 của mẫu đọc từ ảnh, 12 đến 23 phút mỗi phiên.

## 26/12/2026: trả lời T046 và T041

**T046, danh sách kỳ hạn.** Số đo nghiêng về việc không có danh sách cố định; chưa chứng minh trọn.
- Ô của Heat Tracker có vẻ chỉ cộng hợp đồng có khớp lệnh trong cột đó. Khung 1 phút ngày 22/12: 40,4% của 47 ô nhảy một cột có mức nhảy bằng đúng một hợp đồng, xáo ngẫu nhiên 14,5%. Khung 5 phút chỉ 15,4% so với 9,0%. Phần còn lại chưa giải thích được.
- Hợp với điều đó: ngày 24/12 phần kỳ xa chỉ hiện khoảng 5 phút một lần, không phải ở mọi cột.
- trtrade1 không cho biết hợp đồng nào khớp lệnh, nên không kiểm thêm được từ nguồn này.
- Trang Exposure thì có danh sách: khung All là tổng 17 kỳ nó liệt kê, tới 16/04/2027.
- trtrade1 chỉ trả riêng khoảng 11 tới 12 kỳ, trong vòng 35 ngày; kỳ xa hơn trả 404, kể cả lúc phiên đang mở. Nên không ghi riêng từng kỳ xa được.
- Cách thay thế đang chạy: lấy bản gộp mọi kỳ trừ các kỳ trả riêng, nhân 0,5, cộng vào CR và PS. Trên 8 phiên có bản gộp đúng giờ, PS từ 62% lên 90%, CR từ 49% lên 53%. Hệ số 0,5 chọn trên chính các phiên này nên phải chấm lại ở phiên mới, từ 28/12.

**T041, khối lượng 0DTE.** Còn chờ nguồn.
- Cách ghi "6% khối lượng" đo trên một buổi sáng 21/12. Các vòng đọc lưới 1 phút sau đó nghiêng về OI cộng cả khối lượng trong ngày, chỉ của hợp đồng có khớp lệnh trong phút đó. Có khối lượng thật thì thử cả hai cách.
- trtrade1 không có khối lượng từng hợp đồng. Ước lượng từ đường giá dừng ở CR 77%, PS 84%, flip 78% (13 phiên, khung 1 phút), nên là nút riêng, tên mức kèm "est."; bật sẵn cho Heat Tracker từ 26/12/2026 theo người dùng. Không ước lượng: 66%, 77%, 50%.

## 26/12/2026, vòng chỉnh cuối bằng số trtrade1: không có bản nào thay được bản đang chạy

Mốc mới: tool chạy bằng số trtrade1 khớp web trên 90%. Chia 7 phiên để chỉnh, 6 phiên chấm một lần; code và khoá ở `data/ours/nghiem-thu/`. Bảng số ở `docs/nghiem-thu-charts.md`.

Đã loại thêm, đừng thử lại:

- Hệ số riêng cho ngoài tiền và trong tiền ở từng nhóm kỳ hạn, tách cả call và put của kỳ xa (`quet.py`). Hồi quy ô xa giá cho phần ngoài tiền kỳ 6 tới 40 ngày khoảng 0,42 tới 0,86, trong tiền gần 0 ở 5 trên 7 phiên, nhưng đưa vào thì mức kém đi.
- Tốc độ khớp theo bảng độ tròn x khoảng cách (`toc_do.py`). Sát giá, strike chia hết 10 bị ước lượng thừa (0,64 lần), strike thường thiếu (2,1 lần). Để riêng trong nửa để chỉnh hơn 3 điểm trung bình, nhưng ở 6 phiên chấm thì PS từ 75,0 xuống 52,8%, flip từ 79,0 xuống 74,1%.
- Bỏ phiếu giữa nhiều bộ hệ số (`y_moi.py`, `ghep.py`), giới hạn 120 strike quanh giá, chỉ lấy kỳ xa ngoài tiền, dùng ước lượng cho PS khi đã có kỳ xa.
