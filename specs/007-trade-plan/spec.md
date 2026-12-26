# Feature Specification: Trade plan theo luật và bảng điểm từng trigger

**Feature Branch**: `indicator-exposure` (chưa tách nhánh riêng)

**Created**: 2026-12-26

**Status**: Đã làm 26/12/2026. Luật chấm khoá trước khi chấm các phiên để riêng. Chưa trigger nào đạt 70%, kết quả ở `docs/trade-plan.md`

**Input**: "đọc hết toàn bộ knowledge rồi tạo 1 trade plan giống nền tảng dựa trên những gì có sẵn, loop đến khi trade đều phản ứng đúng với trigger khoảng 70%"

## Vì sao cần

- Người dùng muốn mở phiên với một bản kế hoạch viết sẵn: hôm nay các mức ở đâu, giá tới mức thì chờ gì, sai thì sai ở chỗ nào.
- Mức tự nó không nói lên gì nếu không biết nó đã đúng bao nhiêu lần. Mỗi kịch bản trong plan phải kèm bảng điểm của chính trigger đó.
- Đây là công cụ thống kê theo luật để người dùng tự xem. Không khuyên mua bán, không nói cỡ lệnh, không đặt lệnh (hiến chương, mục Giới hạn).

## Trade plan của một phiên gồm gì

1. **Nguồn và giờ**: số lấy từ phiên nào, lúc mấy giờ, còn thiếu gì. Chỉ dùng số có trước giờ mở cửa.
2. **Bối cảnh**: GEX ròng dương hay âm, giá so với Gamma Flip, IV30, biên Expected Move.
3. **Bảng mức**: xếp từ cao xuống thấp, kèm khoảng cách tới giá.
4. **Kịch bản cho từng mức**, luôn có cả hai phía: giữ mức và thủng mức. Mỗi kịch bản có điều kiện báo, hướng kỳ vọng, mốc đúng, mốc sai, thời gian chờ, mức kế tiếp và bảng điểm của trigger.
5. **Khi nào đứng ngoài** và **giới hạn**.
6. **Đối chiếu sau phiên**: khi đã có giá của phiên đó, các trigger đã báo lúc nào và kết quả ra sao.

## Cách chấm (khoá, dùng chung cho mọi trigger)

- Vào tính từ giá ở phút trigger báo.
- **Đúng**: giá đi 0,15% theo hướng kỳ vọng trước khi đi 0,15% ngược lại, trong 60 phút.
- **Sai**: đi 0,15% ngược lại trước.
- **Hết giờ**: 60 phút hoặc hết phiên mà chưa bên nào tới.
- Tỷ lệ = đúng / (đúng + sai). Số hết giờ luôn ghi kèm.
- Cùng một trigger báo lại khi lần trước chưa có kết quả thì không đếm, để một cú chạy không thành nhiều lần đúng.
- Mốc đúng và mốc sai cách đều giá vào, nên đoán bừa cũng được khoảng 50%.

Số nguồn có một giá mỗi phút, không có cao và thấp của phút. Vì vậy "chạm" cho lệch 0,03%, và cú quét mức trong lòng một phút thì không thấy.

## Trigger

Ký hiệu mức: PS là Put Support, CR là Call Resistance, FLIP là Gamma Flip, GW là Gamma Wall, đuôi 0 là bản 0DTE,
ZERO là Zero Gamma từng phút, EMU và EML là biên trên và biên dưới Expected Move (giá mở cửa ± giá × IV × √(1/252)).
"Đúng phía" là trên mức hỗ trợ, dưới mức kháng cự.

| Trigger | Mức | Điều kiện báo | Hướng kỳ vọng |
|---|---|---|---|
| `giu` | hỗ trợ và kháng cự | đã đứng cách mức từ 0,15% ở đúng phía, rồi về còn không quá 0,03% | bật khỏi mức |
| `bat` | như trên | sau `giu`, trong 15 phút giá quay về đúng phía 0,05% mà chưa thủng | bật khỏi mức |
| `thung` | như trên | nằm quá mức 0,10% trong 5 phút liền | chạy tiếp qua mức |
| `lay-lai` | như trên | sau `thung`, quay về đúng phía quá 0,10% trong 5 phút liền | bật khỏi mức |
| `hoi-lai` | như trên | trong 120 phút sau `thung`, giá về chạm mức từ phía sai rồi quay đi 0,05% trong 15 phút | chạy tiếp qua mức |
| `doi` | mức từng phút | hỗ trợ nhảy lên strike cao hơn, hoặc kháng cự nhảy xuống, giữ 5 phút | hỗ trợ lên thì lên, kháng cự xuống thì xuống |
| `cat-len`, `cat-xuong` | FLIP, FLIP0, ZERO | sang bên kia quá 0,05% trong 3 phút liền | theo chiều cắt |
| `hut` | GW, GW0 | còn 330, 240 hoặc 120 phút tới giờ đóng cửa, mức cách giá 0,15% tới 0,75% | về phía mức |
| `troi` | không gắn mức | còn 120 phút tới giờ đóng cửa, xét dấu CHEX ròng 0DTE | dương thì lên, âm thì xuống |

`giu`, `bat`, `thung`, `lay-lai`, `cat` có từ vòng 1. `hoi-lai`, `doi`, `hut`, `troi` thêm ở vòng 2, sau khi đọc Knowledge Base của mẫu.
Mẫu nói Gamma Flip là ranh giới đổi tính cách thị trường, không phải tín hiệu hướng; `cat` vẫn chấm để kiểm chứ không phải vì họ gợi ý.

## Điều kiện vào thêm

Chỉ được chọn trong bảng `FILTERS` của `tools/trade_plan/triggers.py`: mọi lần, đúng loại ngày, lần đầu trong phiên, giữa phiên,
có mức khác nằm trong 0,10%, và từng cặp của ba cái đúng loại ngày, lần đầu, giữa phiên.
"Đúng loại ngày" theo ý của mẫu: GEX ròng dương thì chỉ xét `giu`, `bat`, `lay-lai`, `hut`; GEX ròng âm thì chỉ xét `thung`, `hoi-lai`, `doi`.
"Giữa phiên" là từ 10:00 tới trước giờ đóng cửa một giờ.

## Bốn bộ mức, chấm riêng

| Bộ | Mức lấy từ đâu |
|---|---|
| `tr-chot` | tool tính từ trtrade1 lúc đóng cửa phiên trước, đứng yên cả phiên. **Trade plan dùng bộ này** |
| `tr-phut` | trtrade1 ghi từng phút trong phiên |
| `qd-chot` | mẫu ghi lúc đóng cửa phiên trước |
| `qd-phut` | mẫu ghi từng phút, đọc qua Replay |

Giá để chấm là giá trtrade1; riêng QQQ trước 08/12 lấy giá trong bản đọc Replay vì trtrade1 không còn số.

## Chia phiên

- **Phiên để chỉnh**: 07/12 tới 21/12/2026. Được xem thoải mái, được chọn điều kiện vào thêm.
- **Phiên để riêng**: mọi phiên từ 22/12 trở đi, và mọi phiên trước 07/12. Chấm bằng luật đã khoá, không sửa luật sau khi xem.
- Luật chọn điều kiện, không chọn bằng mắt: với mỗi trigger của mỗi bộ, trong các điều kiện còn từ 6 lần có kết quả trở lên trên phiên để chỉnh,
  lấy cái có cận dưới khoảng tin cậy cao nhất; bằng nhau thì lấy cái đứng trước trong bảng. Không cái nào đủ 6 lần thì để "mọi lần".

## Vòng dò ngưỡng

Vòng 3 thử 9 cặp ngưỡng cho mỗi trigger (chạm 0,03/0,06/0,10%; đứng cách 0,10/0,15/0,25%; thủng 0,05/0,10/0,20% trong 3/5/10 phút;
cắt 0,05/0,10/0,20% trong 1/3/10 phút) nhân với các điều kiện vào thêm, chỉ trên phiên để chỉnh, rồi làm đúng việc đó trên 60 lượt mức giả.
Chỉ nhận ngưỡng mới khi dưới 5% lượt giả ra điểm bằng hoặc cao hơn, và có từ 20 lượt giả đủ mẫu để so. Còn lại giữ ngưỡng ở bảng trên.
Cách chấm (0,15% hai phía, 60 phút) không nằm trong vòng dò.

## Mức giả

Dời mọi mức của một phiên đi cùng một khoảng ngẫu nhiên từ 0,25% tới 1,25%, lên hoặc xuống, rồi chạy y nguyên trigger và điều kiện, 60 lượt mỗi phiên.
Mức giả đi qua cùng giá, cùng giờ, cùng cách chấm, chỉ khác là ở đó không có gì. Trigger không gắn mức (`doi`, `troi`) thì so với 50%.
Hạt giống ngẫu nhiên cố định để chạy lại ra y số cũ.

## Thế nào là đạt

Cả ba điều, tính trên **phiên để riêng**:

1. từ 10 lần có kết quả trở lên;
2. tỷ lệ từ 70%;
3. cận dưới khoảng tin cậy 95% (Wilson) cao hơn tỷ lệ của mức giả.

Thiếu điều 1 thì ghi "chưa đủ mẫu", không gọi là đạt dù tỷ lệ bao nhiêu. Kết quả trên phiên để chỉnh chỉ để tham khảo và phải ghi rõ như vậy.

Để phiên để riêng còn dùng được, mỗi lần đổi luật sau khi đã xem kết quả của chúng thì các phiên đó chuyển sang nhóm để chỉnh, và phải chờ phiên mới.

## Đã sửa sau lần chấm đầu trên phiên để riêng (26/12/2026)

Chỉ sửa cách trình bày, không sửa định nghĩa trigger, điều kiện, ngưỡng, mốc đúng sai hay cách tính đạt; trước và sau đều không có trigger nào đạt.

- Dòng gộp nhiều mức: hai mức cùng strike báo cùng lúc chỉ tính một lần, và luôn dùng ngưỡng gốc.
- Thêm cột "mọi phiên, mọi lần báo" để biết trigger nào đã loại được khả năng 70% (từ 10 lần có kết quả và cả khoảng tin cậy dưới 70%). Cột này không dùng để gọi là đạt.

Lần chấm thứ hai cùng ngày thêm 13 bản đọc Replay (20/11 tới 04/12 và 22 tới 24/12). Luật, ngưỡng và mã chấm giữ nguyên, vẫn không có trigger nào đạt.

## Yêu cầu

- **FR-001**: `python -m tools.trade_plan plan QQQ 2026-12-24` tạo trade plan của một phiên, ghi `.md` và `.json` vào `data/trade-plan/`.
- **FR-002**: Plan chỉ dùng số có trước giờ mở cửa của phiên đó. Số nào thiếu thì để trống kèm lý do.
- **FR-003**: Mỗi kịch bản có đủ phía giữ và phía thủng, kèm bảng điểm phiên để riêng, phiên để chỉnh và mức giả.
- **FR-004**: `python -m tools.trade_plan cham` chấm lại mọi trigger từ số đã lưu, không gọi mạng, ghi bảng điểm vào `data/trade-plan/`.
- **FR-005**: Điều kiện đã chọn được ghi vào `tools/trade_plan/luat.json`. Lệnh `cham` đọc file này, chỉ lệnh `chon` mới ghi, và `chon` chỉ nhìn phiên để chỉnh.
- **FR-006**: Không có câu khuyên mua bán, cỡ lệnh hay lời lỗ bằng tiền trong kết quả.

## Tiêu chí hoàn thành

- **SC-001**: Tạo được trade plan phiên 24/12 bằng một lệnh.
- **SC-002**: Có bảng điểm từng trigger ở phiên để riêng, nêu thẳng cái nào đạt, cái nào không, trên bao nhiêu lần.
- **SC-003**: `python -m unittest` qua hết.

## Ngoài phạm vi

- Đưa trade plan vào giao diện Option Desk (chỉ ghi đề xuất ở `docs/trade-plan.md`).
- Vanna, OI, max pain, dark pool: tool không có số để chấm.
