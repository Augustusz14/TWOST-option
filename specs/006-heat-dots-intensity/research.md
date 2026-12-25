# Research: kiểu Dots và Intensity

Đo trên Quantdecay ngày 25/12/2026 (12:45 tới 12:55 giờ New York ngày 24/12), QQQ 1m, phiên đang chạy.
Chỉ xem trước trong hộp Settings rồi bấm Cancel; kiểm lại sau đó: Type Line, Intensity 68,4%, Strength 65%, năm nút Inputs tắt, như lúc đầu.
Lớp mờ sau hộp được tạm ẩn trong tab của mình để nhìn chart (chỉ đổi giao diện trong tab, không gửi gì lên Quantdecay), sau đó trả lại.
Đo bằng điểm ảnh của canvas chart (912 px ngang, tỉ lệ điểm ảnh 1). Đổi chiều cao khung xem để có ba khoảng cách strike; bề ngang giữ nguyên nên cột không xê dịch.

## 1. Cỡ chấm theo khoảng cách strike

| Khoảng cách hai strike | Bậc lớn nhất, lõi (kênh xanh dương ≥ 245) | Bậc nhỏ nhất, nửa độ sáng | Tỉ số bậc nhỏ / bậc lớn |
|---|---|---|---|
| 110 px | 16 đến 17 px (0,15 khoảng cách) | chưa đo | |
| 214 px | 33 đến 34 px (0,157) | 8 px (0,037) | 0,24 |
| 455 px | 72 đến 73 px (0,159) | 18 px (0,040) | 0,25 |
| 3 đến 15 px (đo 22/12) | 7 px | 3,0 px | 0,435 |

- **Decision**: đường kính bậc `t` = số lớn hơn giữa cỡ cũ (`7 × DOT_SIZE[t]`, giới hạn bởi bề rộng cột như trước) và `0,16 × khoảng cách × Q[t]`, với `Q` = 0,25 cho bậc 1 và 1 cho bậc 6. Bốn bậc giữa nội suy theo mốc tỉ số của bậc (53,1%; 62,5%; 71,9%; 81,3%): `Q` = 0,571; 0,679; 0,786; 0,893.
- **Rationale**: 0,16 khớp ba lần đo bậc 6 tới 1 px (lõi đo bằng ngưỡng 245 hụt khoảng 1 px do khử răng cưa). Bậc 1 ra 0,0395 × khoảng cách, đúng hai lần đo. Khi strike sát nhau, cỡ cũ lớn hơn nên giữ nguyên độ khớp 1m đã đo (N = 10 là 99,0%, N = all là 99,6%). Chuyển sang cỡ mới ở bậc 6 khi khoảng cách quá khoảng 44 px, bậc 1 khi quá khoảng 76 px.
- **Alternatives considered**:
  - Giữ tỉ lệ cũ `DOT_SIZE` (0,435 cho bậc 1) rồi nhân theo khoảng cách: bậc 1 ra 15 px ở 214, mẫu 8 px. Loại.
  - Cỡ theo tỉ số thật của ô (liên tục): các chấm bậc 1 đo ở bảy cột đều 8 px (214) và 18 px (455), không trải ra như tỉ số 25 đến 53%. Loại.
  - `Q` = mốc dưới của bậc chia 0,906: bậc 1 ra 0,0436, cao hơn đo 10%. Không chọn.
- Chưa đo: bốn bậc giữa khi strike cách xa; cột hẹp hơn 7 px.

## 2. Quầng sáng

- Quanh chấm bậc 6: 8 px quanh chấm 16 px (khoảng cách 110), 15 px quanh chấm 33 px (214). Mép quầng sáng khoảng 0,2 đến 0,38 màu gốc (đo giữa một vệt nhiều chấm chồng nhau), nhạt dần gần như thẳng về nền.
- Quanh chấm bậc 1 ở 455: khoảng 7 px, mép 0,07 màu gốc trên lõi 0,22 đến 0,4.
- **Decision**: mỗi chấm có bóng cùng màu, độ mờ bằng 0,9 bán kính, độ đậm bóng 0,4 lần độ đậm chấm. Dò 24 cặp (độ mờ 0,6 tới 0,9; độ đậm 0,3 tới 0,6) trên phần sáng ngoài lõi của vệt bậc 6 ở 110 và 214 px; cặp này sai số nhỏ nhất. Vẽ bằng hàm của tool, cột điểm ảnh ngoài lõi (kênh xanh dương, nền 17): 110 px là 66, 56, 43, 33 (mẫu 66, 56, 47, 40); 214 px là 119, 108, 97, 89 (mẫu 108, 96, 92, 82). Lõi 17 và 34 px như mẫu. Vẽ sẵn chấm kèm bóng thành ảnh nhỏ theo (màu, bán kính, tỉ lệ điểm ảnh), mỗi chấm một lần `drawImage` với độ đậm của bậc nhân Strength.
- **Rationale**: chart vẽ lại mỗi lần rê chuột; bóng mờ của canvas tính lại cho từng chấm thì chậm khi N = all. Ảnh vẽ sẵn chỉ tính một lần cho mỗi cỡ. Khi bán kính dưới 3 px quầng sáng không thấy được, vẽ chấm thường như trước.
- **Alternatives considered**: `shadowBlur` trực tiếp mỗi chấm (chậm khi nhiều chấm, phải nhân tỉ lệ điểm ảnh bằng tay); vòng gradient riêng (thêm một lần vẽ mỗi chấm, khó khớp dáng mép).

## 3. Hàng của mức ở kiểu Dots

- Bật Wall 1 ở kiểu Dots: hàng CR dày 11 px ở khoảng cách 110, 21 px ở 214, 46 px ở 455, tức 10% khoảng cách như kiểu Line. Hàng cộng sáng lên trên chấm (giữa chấm thành 0,255,255 trong khi viền chấm 0,211,255), kéo tới mép phải.
- **Decision**: giữ nguyên `wallRows` (đã đúng 10%, cộng sáng, tới mép phải).
- **Rationale**: mẫu vẽ y như vậy. Cái người dùng thấy là "line" vì chấm quá nhỏ so với hàng, sửa ở mục 1.
- **Alternatives considered**: bỏ hàng của mức ở kiểu Dots. Khác mẫu. Loại; người dùng muốn bỏ thì tắt Wall 1, 2, 3 ở Inputs.

## 4. Intensity của Dots

- Mẫu không có thanh này. Tool thêm ngày 23/12 theo yêu cầu người dùng, cắt theo hạng của ô trên cả lưới (cùng thang với kiểu Line).
- Vì sao không thấy tác dụng: chấm chỉ lấy từ ô ít nhất 25% ô lớn nhất cột và chỉ N ô lớn nhất, nên hạng của chúng hầu như luôn cao. Đếm trên lưới 1m của mẫu ngày 22/12 (35 cột), cách cũ:

  | Number of strikes | "all" | 0,504 | 0,684 | 0,9 |
  |---|---|---|---|---|
  | 5 | 175 chấm | 175 | 175 | 170 |
  | 10 | 348 | 348 | 348 | 305 |
  | All | 491 | 491 | 491 | 323 |

  Ảnh người dùng gửi là N = 5, Intensity 50,4%: đúng ô "không mất chấm nào".
- **Decision**: Intensity của Dots là ngưỡng tỉ số so với ô lớn nhất của cùng cột: chấm có tỉ số dưới `max(25%, Intensity)` bị ẩn, áp trước bước chọn N strike. Bậc, cỡ và độ đậm vẫn tính theo thang 25% tới 100% của mẫu. Thanh giữ khoá `dotCut`, thang 0 tới 0,97, 0 ghi "all"; từ 0 tới 25% ghi "all" vì trùng mốc của mẫu.
- **Rationale**: người dùng đọc "50%" là bỏ phần yếu hơn một nửa; tỉ số so với chấm lớn nhất cùng phút là cách đọc đó, và đúng là thứ quyết định cỡ chấm. Mặc định 0 vẫn trùng mẫu từng chấm.
- **Alternatives considered**:
  - Giữ cắt theo hạng nhưng xếp hạng trên lưới đã bỏ strike xa (như kiểu Line ở 1m): vẫn ít tác dụng ở mức dưới 0,8.
  - Đổi thang thành 25% + 0,75 × thanh: mọi vị trí đều có tác dụng nhưng số ghi trên thanh không còn là ngưỡng thật.
  - Bỏ hai thanh cho giống mẫu: trái với yêu cầu 23/12 của người dùng; để người dùng quyết nếu muốn.
