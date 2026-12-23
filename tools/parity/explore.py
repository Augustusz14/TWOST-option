"""So nhanh nhiều cấu hình (lấy mẫu mỗi 5 phút). Chạy: python -m tools.parity.explore"""
import sys
from tools.parity import model as M


def show(name, cfg, **kw):
    r = M.score({**M.BASE, **cfg}, every=5, **kw)
    print(f"{name:34}", " ".join(f"{c}={M.total(r, c):.0%}" for c in M.LEVELS), flush=True)
    return r


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for name, c in {"goc": {}, "khong round": dict(round_peak=0), "0dte": dict(n_exp=0), "flip all": dict(flip_scope="all"),
                    "flip w none": dict(flip_window=None), "flip all none": dict(flip_scope="all", flip_window=None), "khong side": dict(side=False)}.items():
        r = show(name, c)
        if name == "goc":
            for d, v in r.items():
                print("  ", d, {k: f"{a}/{n}" for k, (a, n) in v.items()})
