# Trade plan theo luật và bảng điểm trigger

Bản chấm ngày 26/12/2026. Luật và cách chấm: `specs/007-trade-plan/spec.md`. Đây là công cụ thống kê để tự xem: không khuyên mua bán, không nói cỡ lệnh, không đặt lệnh.

## Kết quả

**Chưa trigger nào đạt 70%.** 96 trigger (tính riêng từng bộ mức) được chấm, nhiều cái không báo lần nào ở phiên để riêng. Phiên để riêng là 22, 23, 24/12 cho mức trtrade1 (QQQ, SPY, GLD),
thêm 20/11 tới 04/12 cho mức Quantdecay (chỉ QQQ). Luật khoá trước khi xem các phiên này và giữ nguyên qua cả hai lần chấm (mã luật `a4bcecbae964`).

Sáu trigger đủ 10 lần có kết quả, đều ở mức Quantdecay từng phút, 13 phiên QQQ:

| Trigger | Đúng | Sai | Hết giờ | Tỷ lệ (khoảng tin cậy 95%) | Mức giả | Số phiên có báo | Kết luận |
|---|---|---|---|---|---|---|---|
| `qd-phut PS-giu` chạm Put Support | 17 | 9 | 0 | 65% (46–81) | 52% | 6 | không đạt |
| `qd-phut CR-doi` Call Resistance dời xuống | 7 | 6 | 0 | 54% (29–77) | 50% | 10 | không đạt |
| `qd-phut FLIP-cat-xuong` cắt xuống Gamma Flip, giữa phiên | 8 | 7 | 1 | 53% (30–75) | 34% | 6 | không đạt |
| `qd-phut CR-giu` chạm Call Resistance | 11 | 11 | 2 | 50% (31–69) | 58% | 7 | không đạt |
| `qd-phut PS-doi` Put Support dời lên | 6 | 6 | 0 | 50% (25–75) | 50% | 7 | không đạt |
| `qd-phut FLIP-cat-len` cắt lên Gamma Flip | 14 | 16 | 0 | 47% (30–64) | 62% | 10 | không đạt |

- **Gần nhất là chạm Put Support của Quantdecay: 17 đúng, 9 sai (65%).** Mức giả ở cùng các phiên đó được 52%, và mức giả tự nhiên cũng ra từ 17 đúng trở lên khoảng 12% số lần.
  16 trong 26 lần rơi vào hai phiên 24 và 25/11, nên bằng chứng thật mỏng hơn con số 26. Chưa đạt, cũng chưa loại được.
- **Chạm Call Resistance và cắt lên Gamma Flip** loại được 70% ngay trên phiên để riêng: cả khoảng tin cậy nằm dưới 70%, và tỷ lệ còn thấp hơn mức giả.
- **Mức của tool vẫn chưa đủ mẫu.** Bộ `tr-chot` (bộ trade plan dùng) và `tr-phut` chỉ có ba phiên để riêng, nhiều nhất 7 lần có kết quả.
  Gộp mọi phiên thì chạm mức chốt của tool đúng 21, sai 28 (43%), mức giả 48%: cả khoảng tin cậy dưới 70%.
- **Các hướng còn để ngỏ ở lần chấm trước yếu đi.** Put Support từng phút dời lên: 11-3 ở mức trtrade1 nhưng 6-6 ở mức Quantdecay trên phiên để riêng.
  Cắt xuống flip: gộp mọi lần báo thì mức từng phút của Quantdecay chỉ 12-12 trên phiên để riêng. Thủng rồi lấy lại mức: 2-2 và 2-1, vẫn quá ít lần.

Lần chấm đầu (22/12) ghi Put Support được 69% trên 13 lần. Không dựng lại được đúng con số đó: cũng 11 phiên ấy, chỉ đổi cách định nghĩa "chạm" thì tỷ lệ đã chạy từ 53% tới 75%.

## Cách dùng

```powershell
python -m tools.trade_plan plan QQQ 2026-12-24
```

Tạo `data/trade-plan/QQQ-2026-12-24.md` và `.json`, mất khoảng 15 giây, không gọi mạng. Mã: QQQ, SPY, GLD. Phần trước giờ mở cửa chỉ dùng mức chốt phiên trước,
giá 09:00 nếu tool có ghi, và bảng điểm của các phiên trước ngày đó. Phiên đã đóng thì cuối file có thêm mục đối chiếu.
Ngày sắp tới cũng tạo được, miễn máy đã lưu đủ số của phiên liền trước (mở Option Desk trong phiên đó là có).

```powershell
python -m tools.trade_plan cham
```

Chấm lại mọi trigger bằng luật đã khoá, ghi `data/trade-plan/diem.md`, `diem.json` và một dòng vào `nhat-ky-cham.jsonl` (giờ chấm, mã băm của luật, trigger đạt).
Phiên mới tự được thêm vào nhóm để riêng. Bản đọc Replay mới đặt vào `data/quantdecay/replay/` cũng vậy.

`python -m tools.trade_plan chon` chọn lại luật. Lệnh này bị chặn khi đã có `luat.json`, vì khoá lại sau khi xem kết quả thì các phiên để riêng hết giá trị.

## Bảng điểm theo kiểu trigger

Ô ghi đúng-sai-hết giờ, tỷ lệ, trong ngoặc là khoảng tin cậy 95%. `tr-chot` là mức tool tính lúc đóng cửa phiên trước (trade plan dùng bộ này), `tr-phut` là mức trtrade1 từng phút,
`qd-chot` và `qd-phut` là mức của Quantdecay lúc đóng cửa và từng phút. Dòng gộp tính mọi lần báo với ngưỡng gốc; hai mức cùng strike báo cùng lúc thì tính một lần.

| Bộ mức | Kiểu trigger | Phiên để riêng | Mọi phiên | Mức giả | 70% còn khả năng? |
|---|---|---|---|---|---|
| `tr-chot` | chạm mức | 1-1-4, 50% (9–91) | 21-28-7, 43% (30–57) | 48% | không, cả khoảng tin cậy dưới 70% |
| `tr-chot` | chạm rồi quay lại | 1-1-1, 50% (9–91) | 8-15-3, 35% (19–55) | 46% | không, cả khoảng tin cậy dưới 70% |
| `tr-chot` | thủng | 2-1-1, 67% (21–94) | 15-12-2, 56% (37–72) | 51% | còn, chưa đạt |
| `tr-chot` | thủng rồi lấy lại | 1-0-0, 100% (21–100) | 8-2-0, 80% (49–94) | 53% | còn, chưa đạt |
| `tr-chot` | thủng, thử lại hụt | chưa báo | 6-2-1, 75% (41–93) | 59% | chưa đủ mẫu để nói |
| `tr-chot` | cắt lên flip | 2-0-0, 100% (34–100) | 8-4-0, 67% (39–86) | 51% | còn, chưa đạt |
| `tr-chot` | cắt xuống flip | chưa báo | 9-2-0, 82% (52–95) | 65% | còn, chưa đạt |
| `tr-chot` | hút về Gamma Wall | 3-4-2, 43% (16–75) | 18-16-5, 53% (37–69) | 50% | không, cả khoảng tin cậy dưới 70% |
| `tr-phut` | chạm mức | 1-1-2, 50% (9–91) | 18-18-4, 50% (34–66) | 46% | không, cả khoảng tin cậy dưới 70% |
| `tr-phut` | chạm rồi quay lại | 0-0-1 | 8-7-4, 53% (30–75) | 40% | còn, chưa đạt |
| `tr-phut` | thủng | 2-0-0, 100% (34–100) | 10-5-0, 67% (42–85) | 49% | còn, chưa đạt |
| `tr-phut` | thủng rồi lấy lại | chưa báo | 1-0-0, 100% (21–100) | 52% | chưa đủ mẫu để nói |
| `tr-phut` | thủng, thử lại hụt | chưa báo | 2-0-2, 100% (34–100) | 61% | chưa đủ mẫu để nói |
| `tr-phut` | cắt lên flip | 1-2-1, 33% (6–79) | 4-3-3, 57% (25–84) | 56% | chưa đủ mẫu để nói |
| `tr-phut` | cắt xuống flip | 1-2-0, 33% (6–79) | 4-3-1, 57% (25–84) | 50% | chưa đủ mẫu để nói |
| `tr-phut` | mức dời | 6-1-3, 86% (49–97) | 24-22-4, 52% (38–66) | 50% | không, cả khoảng tin cậy dưới 70% |
| `tr-phut` | trôi theo charm | 2-3-4, 40% (12–77) | 15-17-8, 47% (31–64) | 50% | không, cả khoảng tin cậy dưới 70% |
| `qd-chot` | chạm mức | 7-5-4, 58% (32–81) | 28-31-6, 47% (35–60) | 49% | không, cả khoảng tin cậy dưới 70% |
| `qd-chot` | chạm rồi quay lại | 3-4-1, 43% (16–75) | 12-15-2, 44% (28–63) | 47% | không, cả khoảng tin cậy dưới 70% |
| `qd-chot` | thủng | 2-3-1, 40% (12–77) | 13-17-1, 43% (27–61) | 49% | không, cả khoảng tin cậy dưới 70% |
| `qd-chot` | thủng rồi lấy lại | 2-1-0, 67% (21–94) | 10-4-1, 71% (45–88) | 47% | còn, chưa đạt |
| `qd-chot` | thủng, thử lại hụt | 1-0-1, 100% (21–100) | 4-3-2, 57% (25–84) | 58% | chưa đủ mẫu để nói |
| `qd-chot` | cắt lên flip | 3-0-1, 100% (44–100) | 11-5-1, 69% (44–86) | 52% | còn, chưa đạt |
| `qd-chot` | cắt xuống flip | 1-0-0, 100% (21–100) | 13-3-0, 81% (57–93) | 56% | còn, chưa đạt |
| `qd-chot` | hút về Gamma Wall | 3-3-2, 50% (19–81) | 19-19-5, 50% (35–65) | 49% | không, cả khoảng tin cậy dưới 70% |
| `qd-phut` | chạm mức | 25-18-2, 58% (43–72) | 39-28-4, 58% (46–69) | 51% | không, cả khoảng tin cậy dưới 70% |
| `qd-phut` | chạm rồi quay lại | 10-11-1, 48% (28–68) | 17-16-2, 52% (35–67) | 49% | không, cả khoảng tin cậy dưới 70% |
| `qd-phut` | thủng | 7-8-0, 47% (25–70) | 11-9-0, 55% (34–74) | 47% | còn, chưa đạt |
| `qd-phut` | thủng rồi lấy lại | 2-2-0, 50% (15–85) | 3-2-0, 60% (23–88) | 39% | chưa đủ mẫu để nói |
| `qd-phut` | thủng, thử lại hụt | 1-1-0, 50% (9–91) | 1-1-0, 50% (9–91) | 54% | chưa đủ mẫu để nói |
| `qd-phut` | cắt lên flip | 14-16-0, 47% (30–64) | 30-26-3, 54% (41–66) | 51% | không, cả khoảng tin cậy dưới 70% |
| `qd-phut` | cắt xuống flip | 12-12-2, 50% (31–69) | 25-24-4, 51% (37–64) | 38% | không, cả khoảng tin cậy dưới 70% |
| `qd-phut` | mức dời | 13-12-0, 52% (33–70) | 17-24-1, 41% (28–57) | 50% | không, cả khoảng tin cậy dưới 70% |

## Trigger có tỷ lệ từ 70% khi gộp mọi phiên

Chỉ để theo dõi. Cột phiên để chỉnh đã dùng để chọn điều kiện nên không phải bằng chứng.

| Bộ mức | Trigger | Phiên để chỉnh | Phiên để riêng | Mọi phiên | Mức giả |
|---|---|---|---|---|---|
| `tr-chot` | `EML-giu` | 6-2-1, 75% (41–93) | chưa báo | 7-3-2, 70% (40–89) | 48% |
| `tr-chot` | `FLIP0-cat-xuong` | 8-2-0, 80% (49–94) | chưa báo | 8-2-0, 80% (49–94) | 66% |
| `tr-phut` | `PS-doi` | 6-3-0, 67% (35–88) | 5-0-0, 100% (57–100) | 11-3-0, 79% (52–92) | 50% |
| `qd-chot` | `EMU-giu` | 1-0-1, 100% (21–100) | 6-3-1, 67% (35–88) | 7-3-2, 70% (40–89) | 52% |
| `qd-chot` | `FLIP-cat-len` | 6-2-0, 75% (41–93) | 2-1-1, 67% (21–94) | 8-3-1, 73% (43–90) | 58% |
| `qd-chot` | `FLIP-cat-xuong` | 7-1-0, 88% (53–98) | 1-0-0, 100% (21–100) | 9-2-0, 82% (52–95) | 54% |

## Từng trigger ở phiên để riêng

<details><summary>Các trigger có báo</summary>

| Bộ mức | Trigger | Phiên để riêng | Mức giả | Kết luận |
|---|---|---|---|---|
| `tr-chot` | `CR-thung` | 1-0-0, 100% (21–100) | 75% | chưa đủ mẫu |
| `tr-chot` | `CR0-giu` | 0-0-1 | 60% | chưa đủ mẫu |
| `tr-chot` | `CR0-thung` | 1-0-1, 100% (21–100) | 49% | chưa đủ mẫu |
| `tr-chot` | `EMU-giu` | 0-0-1 | 45% | chưa đủ mẫu |
| `tr-chot` | `FLIP-cat-len` | 1-0-0, 100% (21–100) | 59% | chưa đủ mẫu |
| `tr-chot` | `FLIP0-cat-len` | 1-0-0, 100% (21–100) | 51% | chưa đủ mẫu |
| `tr-chot` | `GW-hut` | 1-0-0, 100% (21–100) | 46% | chưa đủ mẫu |
| `tr-chot` | `GW0-hut` | 3-4-2, 43% (16–75) | 41% | chưa đủ mẫu |
| `tr-chot` | `PS0-bat` | 1-1-1, 50% (9–91) | 51% | chưa đủ mẫu |
| `tr-chot` | `PS0-giu` | 0-0-1 | 50% | chưa đủ mẫu |
| `tr-chot` | `PS0-lay-lai` | 1-0-0, 100% (21–100) | 70% | chưa đủ mẫu |
| `tr-chot` | `PS0-thung` | 1-1-0, 50% (9–91) | 31% | chưa đủ mẫu |
| `tr-phut` | `CHEX-troi` | 2-3-4, 40% (12–77) | 50% | chưa đủ mẫu |
| `tr-phut` | `CR-bat` | 0-0-1 | 35% | chưa đủ mẫu |
| `tr-phut` | `CR-doi` | 0-0-2 | 50% | chưa đủ mẫu |
| `tr-phut` | `CR-giu` | 0-0-2 | 59% | chưa đủ mẫu |
| `tr-phut` | `CR-thung` | 1-0-0, 100% (21–100) | 56% | chưa đủ mẫu |
| `tr-phut` | `FLIP-cat-len` | 0-1-0, 0% (0–79) | 77% | chưa đủ mẫu |
| `tr-phut` | `FLIP-cat-xuong` | 0-1-1, 0% (0–79) | 31% | chưa đủ mẫu |
| `tr-phut` | `PS-doi` | 5-0-0, 100% (57–100) | 50% | chưa đủ mẫu |
| `tr-phut` | `PS-giu` | 1-1-0, 50% (9–91) | 25% | chưa đủ mẫu |
| `tr-phut` | `PS-thung` | 1-0-0, 100% (21–100) | 72% | chưa đủ mẫu |
| `tr-phut` | `ZERO-cat-len` | 1-1-1, 50% (9–91) | 75% | chưa đủ mẫu |
| `tr-phut` | `ZERO-cat-xuong` | 1-2-0, 33% (6–79) | 61% | chưa đủ mẫu |
| `qd-chot` | `CR-bat` | 0-1-0, 0% (0–79) | 35% | chưa đủ mẫu |
| `qd-chot` | `CR-giu` | 0-1-0, 0% (0–79) | 41% | chưa đủ mẫu |
| `qd-chot` | `CR-hoi-lai` | 0-0-1 | 44% | chưa đủ mẫu |
| `qd-chot` | `CR-thung` | 1-1-0, 50% (9–91) | 62% | chưa đủ mẫu |
| `qd-chot` | `CR0-bat` | 0-1-0, 0% (0–79) | 31% | chưa đủ mẫu |
| `qd-chot` | `CR0-giu` | 0-1-1, 0% (0–79) | 43% | chưa đủ mẫu |
| `qd-chot` | `CR0-hoi-lai` | 0-0-1 | 36% | chưa đủ mẫu |
| `qd-chot` | `CR0-thung` | 1-1-1, 50% (9–91) | 56% | chưa đủ mẫu |
| `qd-chot` | `EMU-bat` | 2-2-0, 50% (15–85) | 51% | chưa đủ mẫu |
| `qd-chot` | `EMU-giu` | 6-3-1, 67% (35–88) | 53% | chưa đủ mẫu |
| `qd-chot` | `EMU-lay-lai` | 0-1-0, 0% (0–79) | 18% | chưa đủ mẫu |
| `qd-chot` | `EMU-thung` | 0-1-0, 0% (0–79) | 37% | chưa đủ mẫu |
| `qd-chot` | `FLIP-cat-len` | 2-1-1, 67% (21–94) | 65% | chưa đủ mẫu |
| `qd-chot` | `FLIP-cat-xuong` | 1-0-0, 100% (21–100) | 47% | chưa đủ mẫu |
| `qd-chot` | `FLIP0-cat-len` | 2-0-0, 100% (34–100) | 55% | chưa đủ mẫu |
| `qd-chot` | `GW-hut` | 2-0-0, 100% (34–100) | 33% | chưa đủ mẫu |
| `qd-chot` | `GW0-hut` | 3-3-2, 50% (19–81) | 39% | chưa đủ mẫu |
| `qd-chot` | `PS-hoi-lai` | 1-0-0, 100% (21–100) | 33% | chưa đủ mẫu |
| `qd-chot` | `PS-lay-lai` | 1-0-0, 100% (21–100) | 100% | chưa đủ mẫu |
| `qd-chot` | `PS-thung` | 1-0-0, 100% (21–100) | 55% | chưa đủ mẫu |
| `qd-chot` | `PS0-bat` | 1-0-1, 100% (21–100) | 54% | chưa đủ mẫu |
| `qd-chot` | `PS0-giu` | 1-1-2, 50% (9–91) | 54% | chưa đủ mẫu |
| `qd-chot` | `PS0-hoi-lai` | 1-0-0, 100% (21–100) | 43% | chưa đủ mẫu |
| `qd-chot` | `PS0-lay-lai` | 2-0-0, 100% (34–100) | 80% | chưa đủ mẫu |
| `qd-chot` | `PS0-thung` | 1-1-0, 50% (9–91) | 35% | chưa đủ mẫu |
| `qd-phut` | `CR-bat` | 4-5-1, 44% (19–73) | 56% | chưa đủ mẫu |
| `qd-phut` | `CR-doi` | 7-6-0, 54% (29–77) | 50% | không đạt |
| `qd-phut` | `CR-giu` | 11-11-2, 50% (31–69) | 58% | không đạt |
| `qd-phut` | `CR-lay-lai` | 1-1-0, 50% (9–91) | 24% | chưa đủ mẫu |
| `qd-phut` | `CR-thung` | 4-5-0, 44% (19–73) | 60% | chưa đủ mẫu |
| `qd-phut` | `FLIP-cat-len` | 14-16-0, 47% (30–64) | 62% | không đạt |
| `qd-phut` | `FLIP-cat-xuong` | 8-7-1, 53% (30–75) | 34% | không đạt |
| `qd-phut` | `PS-bat` | 4-3-0, 57% (25–84) | 55% | chưa đủ mẫu |
| `qd-phut` | `PS-doi` | 6-6-0, 50% (25–75) | 50% | không đạt |
| `qd-phut` | `PS-giu` | 17-9-0, 65% (46–81) | 52% | không đạt |
| `qd-phut` | `PS-hoi-lai` | 1-1-0, 50% (9–91) | 48% | chưa đủ mẫu |
| `qd-phut` | `PS-lay-lai` | 1-1-0, 50% (9–91) | 48% | chưa đủ mẫu |
| `qd-phut` | `PS-thung` | 3-3-0, 50% (19–81) | 45% | chưa đủ mẫu |

</details>

Không báo lần nào ở phiên để riêng:

- `tr-chot`: `CR-bat`, `CR-giu`, `CR-hoi-lai`, `CR0-bat`, `CR0-hoi-lai`, `CR0-lay-lai`, `EML-bat`, `EML-giu`, `EML-hoi-lai`, `EML-thung`, `EMU-bat`, `EMU-hoi-lai`, `EMU-thung`, `FLIP-cat-xuong`, `FLIP0-cat-xuong`, `PS-bat`, `PS-giu`, `PS-hoi-lai`, `PS-lay-lai`, `PS-thung`, `PS0-hoi-lai`.
- `tr-phut`: `CR-hoi-lai`, `PS-bat`, `PS-hoi-lai`, `PS-lay-lai`.
- `qd-chot`: `CR0-lay-lai`, `EML-bat`, `EML-giu`, `EML-hoi-lai`, `EML-lay-lai`, `EML-thung`, `FLIP0-cat-xuong`, `PS-bat`, `PS-giu`.

## Đã thử những gì

1. **Vòng 1:** chạm, quay lại, thủng, lấy lại, cắt flip, trên bốn bộ mức.
2. **Vòng 2:** thêm ý đọc được ở Knowledge Base của mẫu: thử lại sau khi thủng, mức dời, hút về Gamma Wall, trôi theo charm; và lọc theo dấu GEX, lần đầu, giờ trong phiên, mức trùng nhau.
3. **Vòng 3:** dò 9 cặp ngưỡng cho mỗi trigger trên phiên để chỉnh, rồi dò y như vậy trên 60 lượt mức giả. Trong 49 trigger đủ mẫu để dò, chỉ 3 cái hơn được mức giả ở ngưỡng 5%
   (không kể một cái chỉ có 1 lượt giả để so); thử 49 cái thì may rủi cũng cho ra 2 tới 3 cái. Ngưỡng mới chỉ nhận ở hai trigger: `tr-phut FLIP-cat-xuong` và `qd-phut PS-giu`.

Dừng ở đây vì dò tiếp trên cùng những phiên 07/12 tới 21/12 chỉ làm khớp quá khứ đẹp hơn. Muốn biết thêm thì cần phiên mới.

**Lần chấm thứ hai (26/12, 18:14)** thêm 13 bản đọc Replay của Quantdecay, không sửa luật, không dò lại. Hai bộ của trtrade1 ra đúng số cũ.

## Cần thêm bao nhiêu

Một trigger đúng 70% thật thì cần khoảng 24 lần có kết quả (17 đúng, 7 sai) để cận dưới vượt 50%. Mới 10 lần thì phải đúng 9.
Trigger lấy lại mức ra 10 lần có kết quả trong 13 phiên ba mã, tức là cần thêm chừng 30 phiên.

## Giới hạn

- Giá trtrade1 là một giá mỗi phút, không có cao thấp của phút. Cú quét qua mức rồi quay lại trong một phút thì không thấy.
- QQQ và SPY đi gần như cùng nhau, các lần trong một phiên cũng dính nhau. Khoảng tin cậy thật rộng hơn con số ghi ở đây.
- Mức của tool lệch với Quantdecay ở nhiều phiên (`docs/doi-chieu-quantdecay.md`). QQQ và SPY thiếu mức mọi kỳ hạn của hai lần chốt 08 và 09/12; GLD chỉ có mức 0DTE.
- Phiên để riêng 20/11 tới 04/12 chỉ có QQQ và chỉ có mức Quantdecay. `qd-chot` ở đoạn đó chỉ có biên Expected Move, vì chưa ai ghi Key Levels lúc đóng cửa của các phiên ấy.
- 20/11 tới 24/12 là một đoạn thị trường ngắn, chưa có đủ loại phiên.
- Mốc 0,15% hai phía chưa trừ phí và chênh lệch mua bán.
- Mẫu có quảng cáo Daily Trade Plan nhưng tài khoản không thấy mục này trong menu, nên chưa đối chiếu được khung plan. Khung hiện tại là tự thiết kế.

## Đề xuất đưa vào giao diện (chưa làm)

- Thêm khung **Trade plan** ở Option Desk: đọc file `.json` của phiên, hiện bối cảnh, bảng mức và kịch bản gần giá nhất. Server chỉ cần một đường đọc file, không tính lại.
- Mỗi kịch bản hiện số đúng, sai, hết giờ và mức giả ngay cạnh, không chỉ hiện phần trăm.
- Trigger chưa đạt thì để màu xám. Không tô xanh đỏ như tín hiệu mua bán.
