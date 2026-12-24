# Số đo layout mẫu (Quantdecay, đo ngày 21/12/2026)

Đo bằng trình duyệt ở khung 1440 px (vùng trang 1425 px). Chỉ ghi kích thước, font, màu và vị trí nhìn thấy được.
Mã nguồn, logo và tên thương hiệu của họ không được chép. Đơn vị là px nếu không ghi khác.

## Font (đều có trên Google Fonts, giấy phép OFL)

| Dùng cho | Font | Cỡ / đậm / giãn chữ |
|---|---|---|
| Tiêu đề trang | Cormorant Garamond | 49.6 / 500 / -0.248 |
| Tiêu đề thẻ | Cormorant Garamond | 23.2 / 500 / 0.07 |
| Chữ thường, nút | Hanken Grotesk | 14.4 mô tả, 12 nút, 11 (600) nút GEX/DEX |
| Số, trục, nhãn | Fragment Mono | 9 đến 9.5 trục, 11 dòng phụ, 17 (700) Key Levels |

## Màu

| Vai trò | Giá trị |
|---|---|
| Nền trang | #000 phía trên lớp #0b0d12 |
| Thẻ | gradient dọc #0e1015 → #0a0b0f tại 180 px, viền sáng 1 px rgba(255,255,255,.08), bo 18 |
| Call, dương, IV | #00d4ff |
| Put, âm, RV | #ffb347 |
| Gamma flip | #a78bfa |
| Gamma wall | #7c6bc4 |
| Chữ chính / phụ / trục | #e8ecf4 / #c0c7d4 / #5d6577 |
| Lưới | rgba(232,236,244,.06), hoặc #262e3f nét 0.6 ở thẻ nhỏ |
| Nến | tăng #26a69a, giảm #ef5350 |

## Khung trang

- Thanh trên cao 56, nền đen 80%. Nội dung cách trên 88, trái phải 32, dưới 112.
- Mô tả cách tiêu đề 12. Thẻ đầu tiên cách mô tả 26. Khoảng cách thẻ 18 (Exposure: 16 ở hàng trên).
- Thẻ: viền 1, đệm 18 / 20. Đầu thẻ cao 32, cách nội dung 14. Hàng nút cách nhau 6, khi xuống dòng cách 10.
- Dòng phụ cao 17.6, cách đầu thẻ 8, cách biểu đồ 10.
- Thanh menu nổi ở giữa dưới: bo 16, nút đang chọn nền trắng.

## Volatility: 2 thẻ rộng 1361, rồi lưới 2 cột 671.5

| Thẻ | SVG | Vùng vẽ (trái, phải, trên, dưới) | Ghi chú |
|---|---|---|---|
| Volatility Flow | 1319×510 | 66, 1257, 10, 358 và ngăn dưới 370, 486 | trục trái IV/ARV, trục phải giá, nhãn giá cuối 52×14 |
| Flow Tracker | 1319×480 | 66, 1257, 10, 456 | cột call và put rộng 4.4, hai đường luỹ kế, "P/C" góc dưới trái |
| IV Rank | 630×450 | 44, 617.5, 14.2, 427.9 | dải 80–100 cam và 0–20 xanh mờ 7%; giá và HRV co vào 10–90% |
| Skew | 630×450 | 46, 615.5, 14.2, 419.9 | call nét liền, put nét đứt 6-3, kỳ đang chọn dày 2.4 |
| Smile | 630×450 | 46, 613.5, 16.2, 421.9 | trục delta 5 đến 95, nét đứt khi khớp kém |
| RR / BF | 630×450 | 48, 613.6, 16.2, 421.8 | cột rộng 18, mờ 18% khi khớp kém |
| Term Structure | 630×450 | 46, 615.5, 21.1, 412.8 | trục ngang theo căn bậc hai số ngày |
| Expected Move | 630×450 | 56, 615.6, mốc giữa 219 | biên trên, dưới cách mốc 89 |
| VRP | 630×450 | 44, 615.5, 16.1, 423.8 | vùng giữa IV và RV cam 10% |
| Surface | canvas 590×340 | | thanh màu 10×290 bên phải |

## Exposure

- Cột trái 1005, cột phải 340, cách 16. Dưới là 2 mặt 3D, canvas cao 645.
- Thanh theo strike: SVG 963×743, 51 strike, mỗi hàng 14.25, thanh cao 9.3, trục 0 tại x = 442, thanh dài nhất 378.
- Key Levels: lưới 2 cột ô 144, cách 10, vạch màu 2 px bên trái, đệm 10 / 12, bo 12.
- Dealer balance: thanh cao 8, chia theo tỉ lệ dương / âm.
- Bảng IV Rank: 7 phiên, hàng cao 34. Màu thanh theo chiều so với phiên trước: tăng xanh, giảm cam, phiên cuối bảng tím.

## Chart

- Khung 1376×700, bo 18. Trái 683.8 là chart, phải 691.2 là panel, cách 1.
- Hàng công cụ trên 48, hàng khung giờ 38, cột vẽ 46, trục giá 73, trục giờ 24.
- Chú giải indicator bắt đầu cách mép trên chart 30, mỗi dòng 18.
- Các lớp: lưới Heat Tracker theo strike và thời gian, nét gamma flip tím, GWAP trắng đứt, thanh Exposure và OI × IV
  theo strike, đường EOD levels chạy hết chiều ngang, nhãn mức ngoài khung dồn về mép trên hoặc dưới.
- Hộp cài đặt Exposure (đọc 24/12/2026): Metric, Session (ô chọn ngày, trống là mới nhất), Expiry, Width 40 đến 320 bước 10, mặc định 140; Style có bốn màu và Output values.
  Chú giải: "Exposure peak 680.00", chọn một kỳ thì "Exposure expiry 2026-12-23 · 0DTE peak 660.00"; không ghi tên Metric. Mục "Levels" là phần thêm của tool, mặc định tắt.
- Hộp cài đặt EOD levels: Metric, Most lines 4 đến 24 (mặc định 20), Box height 0,01 đến 0,5 (mặc định 0,04), bốn nút 0DTE levels, Ranked strikes, Lines, Boxes; Style có năm màu.
  Chú giải cũng không ghi tên Metric.
