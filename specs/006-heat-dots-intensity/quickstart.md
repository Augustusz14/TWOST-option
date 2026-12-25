# Quickstart: kiểm kiểu Dots

## Kiểm thử tự động

```powershell
python -m unittest tests.test_indicator
```

Cần node và `data/ours/live/QD-QQQ-2026-12-22-1m-grid120.json`. Các kiểm thử của bản này:

- cỡ chấm ở khoảng cách strike 15, 110, 214, 455 px (bảng ở research.md mục 1);
- Intensity "all" trùng bản cũ từng chấm; 50% và 90% chỉ bớt chấm, không đổi bậc;
- N = 5, Intensity 50%: số chấm giảm ít nhất 20%.

## Trên chart

1. Chạy server (`python -m server.app`, cổng 8765), mở Terminal, QQQ 1m.
2. Heat Tracker → Settings → Style → Type Dots. Kéo trục giá cho hai strike cách xa (trên 200 px): chấm bậc lớn nhất to khoảng 16% khoảng cách, có quầng sáng, vệt chấm của strike CR trùm lên hàng sáng của mức.
3. Kéo Intensity từ "all" lên 50% rồi 90%: chấm yếu mất dần, chấm còn lại không đổi cỡ.
4. Strength 50%: chấm và quầng sáng nhạt đi.
5. Inputs → tắt Wall 1, 2, 3: không còn dải ngang nào.
