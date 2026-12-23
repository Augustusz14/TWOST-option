"""In top_nodes cạnh số mẫu, các mốc nửa giờ. Chạy: python -m tools.parity.look_nodes [ngày ...]"""
import sys
from tools.parity import model as M
for p in sorted((M.ROOT / "data/parity/levels/QQQ").glob("*.json")):
    if sys.argv[1:] and p.stem not in sys.argv[1:]:
        continue
    q = M.theirs(p.stem)
    for m, (s, nd) in sorted(M.nodes("QQQ", p.stem).items()):
        b = q.get(f"{m // 60:02d}:{m % 60:02d}")
        if b and b["cr"] and m % 60 in (0, 1, 30, 31, 29, 59):
            print(p.stem[-2:], f"{m // 60:02d}:{m % 60:02d}", s, " ".join(f"{k:g}:{g / 1e6:.0f}" for k, g in nd.items()), "| mẫu",
                  *(f"{b[c]:g}" if b[c] else "-" for c in ("cr", "cw2", "cw3")), "/", *(f"{b[c]:g}" if b[c] else "-" for c in ("ps", "pw2", "pw3")))
