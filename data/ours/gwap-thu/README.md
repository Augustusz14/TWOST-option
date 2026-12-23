# Thử dựng GWAP chỉ từ trtrade1 (22/12/2026)

Mốc: đường GWAP của Quantdecay, đọc từng phút trong Replay, 11 phiên 07–21/12 (`data/quantdecay/gwap/`), cùng 60 phút đầu 22/12.
Khớp = lệch tối đa 0,25 điểm (ngưỡng đang dùng cho flip). Học: 08, 10, 14, 16, 18. Để riêng: 09, 11, 15, 17, 21, 22.

- Giá trung bình đều: học 0,7%, để riêng 15,6% (riêng 22/12 là 84%; các phiên đủ ngày 0–5%).
- 64 công thức bình quân strike theo gamma, số hợp đồng, mức đổi số hợp đồng: tốt nhất trên tập học 6%, để riêng 8%.
- Hồi quy tuyến tính, bỏ từng phiên: trung bình 5,6%. Thêm đặc trưng thì tập học tốt lên, phiên để riêng tệ đi.
- Số hợp đồng suy từ GEX/DEX đứng gần yên trong ngày (đổi 5–11% ở 8/10 phiên; 10/12 và 14/12 đổi nhiều hơn, có thể do phép suy) nên nhiều khả năng là OI, không chứa khối lượng.

Kết luận: chưa dựng được GWAP. Công thức cần khối lượng từng hợp đồng.
Script chạy từ thư mục dự án, cần đặt chung một thư mục và trỏ TEMP về đó.
