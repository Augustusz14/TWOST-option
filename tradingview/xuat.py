"""Xuất số option của Heat Tracker thành một chuỗi để dán vào indicator TradingView (heat_tracker.pine).

Pine Script không gọi được trtrade1 hay server trên máy, nên phải dán. Chuỗi không chứa lưới đã tính sẵn mà chứa thứ để tính lại:
số hợp đồng RÒNG (call trừ put) theo strike và kỳ hạn, IV, và độ rộng 0DTE từng phút. Pine tự tính GEX ở mọi khung 1m đến 3h, và
sau giờ xuất thì tính tiếp theo giá đóng của chính chart. Nguồn vẫn chỉ là trtrade1, cùng hàm với server/gex.py.

Chạy:  python -m tradingview.xuat QQQ     (chuỗi vào clipboard và data/tradingview/QQQ.txt)
"""
import datetime as dt
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

from server import gex, trtrade
from server.base import EARLY, ET, SourceError, et

OUT = Path(__file__).resolve().parent.parent / "data" / "tradingview"
ABC = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
LIMIT = 40960      # số ký tự tối đa của một chuỗi Pine
ROWS = 170         # số strike gần giá nhất được gửi
FAR_X = (-6, -4, -3, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3, 4, 6)  # nút IV kỳ xa, theo độ lệch chuẩn quanh giá
ZERO_X = (-0.04, -0.025, -0.015, -0.01, -0.005, -0.0025, 0, 0.0025, 0.005, 0.01, 0.015, 0.025, 0.04)  # nút độ rộng 0DTE, theo ln(K/S)
SD_LO, SD_HI = 1e-4, 1.5    # khoảng của sigma x căn T
IV_LO, IV_HI = 0.02, 5.0


# ---------- Mã hoá: mỗi số 2 hoặc 3 ký tự, hệ 64 ----------
def _put(q, width):
    return "".join("".join(ABC[int(v) >> 6 * i & 63] for i in range(width - 1, -1, -1)) for v in np.ravel(q))


def _logs(v, lo, hi):
    """Số dương, bước đều theo log; 2 ký tự."""
    return _put(np.rint(np.log(np.clip(v, lo, hi) / lo) / math.log(hi / lo) * 4095), 2)


def _signed(v, top):
    """Số có dấu, bước đều theo căn bậc hai nên số nhỏ vẫn đủ mịn; 3 ký tự."""
    return _put(np.rint(np.sign(v) * np.sqrt(np.minimum(np.abs(v) / top, 1)) * 131071) + 131072, 3)


# ---------- Gom số ----------
def _gamma_usd(s, k, sd):
    """GEX USD của một hợp đồng khi giá đổi 1%, từ sigma x căn T. Pine dùng đúng công thức này."""
    d1 = np.log(s / k) / sd + 0.5 * sd
    return np.exp(-0.5 * d1 * d1) / (math.sqrt(2 * math.pi) * sd) * s


def _minutes(frames, start, last):
    """Khung của từng phút từ 09:30 (chỉ số 0). Phút nguồn không chụp thì giữ khung liền trước, như web."""
    out, i = [], 0
    for m in range(last + 1):
        while i + 1 < len(frames) and frames[i + 1][0] <= start + 60 * m:
            i += 1
        out.append(frames[i])
    return out


def _widths(frames):
    """sigma x căn T của từng phút ở các nút ZERO_X; phút không suy được thì lấy phút gần nhất có số."""
    x, rows = np.array(ZERO_X), []
    for at, s, k, tab, *_ in frames:
        pick = lambda n: tuple(np.abs(np.where(k >= s, *tab[n])))
        got = gex._frame_sd(at, s, tuple(k), pick("gex"), pick("dex"))
        rows.append(np.interp(s * np.exp(x), *got) if got else None)
    good = [i for i, r in enumerate(rows) if r is not None]
    if not good:
        raise SourceError("Không suy được IV của kỳ 0DTE")
    return np.array([rows[min(good, key=lambda g: abs(g - i))] for i in range(len(rows))])


def _rest(ticker, day, exps, until, ks, spot):
    """Phần kỳ xa theo strike ở giá `spot`, đã nhân FAR_SHARE: Pine cộng nó vào CR, PS, wall 2 và 3 như gex.heat. Không có thì toàn số 0."""
    far, k, seen = None, (ticker, day), ()
    while ticker in gex.FAR_TICKERS and far is None and gex._far_at.get(k) != seen:  # mỗi lượt dò vài mốc; hết tiến thì thôi
        seen = gex._far_at.get(k)
        far = gex.far_part(ticker, day, exps, until)
    if not far:
        return np.zeros(len(ks))
    return gex.FAR_SHARE * np.interp(ks, far[1], far[2]) * np.isin(ks, far[1]) * (spot / far[0]) ** 2


def build(ticker, upto=None):
    """Chuỗi dữ liệu của phiên mới nhất. upto: chỉ dùng số tới phút thứ mấy của phiên (để kiểm thử)."""
    full, exps, _, q = gex._book(ticker, "all")
    full, day = gex._plain(full), q["day"]
    frames, why = gex._frames(ticker, day, day)
    if not frames:
        raise SourceError(f"{ticker} phiên {day}: {why}")
    start = dt.datetime.combine(day, trtrade.OPEN, ET).timestamp()
    close = 210 if day.isoformat() in EARLY else 390
    last = min(int(round((frames[-1][0] - start) / 60)), close)  # ngày đóng cửa sớm nguồn vẫn trả thêm vài phút sau giờ đóng
    last = last if upto is None else min(last, upto)
    frames = _minutes(frames, start, last)
    spot = frames[-1][1]

    ks = np.unique(np.concatenate([full["k"], *{tuple(f[2]) for f in frames}]))
    ks = gex.nearest_rows(ks, spot, ROWS)
    # Các kỳ sau 0DTE: đặt lại số hợp đồng ròng sao cho với IV đã làm thưa, GEX lúc xuất đúng bằng số của web.
    when, far = et(frames[-1][0]), []
    for e in np.unique(full["exp"][full["exp"] > day.toordinal()]):
        b = {n: v[full["exp"] == e] for n, v in full.items()}
        t = gex._years(b["exp"], when)[0]
        fwd = spot * b["ratio"][0]
        k1, i1 = np.unique(b["k"], return_index=True)
        iv1 = b["iv"][i1]
        atm = float(np.interp(fwd, k1, iv1))
        nodes = np.array(FAR_X) * atm * math.sqrt(t)
        iv = np.interp(fwd * np.exp(nodes), k1, iv1)
        net = gex._by_strike(b, gex.contract_gex(b, b["oi"], spot, t), ks)
        sd = np.interp(np.log(ks / fwd), nodes, iv) * math.sqrt(t)
        unit = _gamma_usd(fwd, ks, sd) * (spot / fwd) ** 2
        n = np.where(unit > 1e-3, net / np.maximum(unit, 1e-3), 0)
        # Strike rất xa có gamma gần 0, phép chia cho số lớn vô lý; chặn ở hai lần số hợp đồng của web tại strike đó.
        most = 2 * gex._by_strike(b, b["oi"], ks)
        n = np.clip(n, -most, most)
        far.append((int(e) - day.toordinal(), atm, iv, np.where(np.abs(net) > 1e3, n, 0)))
    # 0DTE: số hợp đồng ròng = tổng GEX cả phiên / tổng GEX của một hợp đồng, nên cộng dồn tới lúc xuất khớp đúng web.
    sd = _widths(frames)
    top, bottom = np.zeros(len(ks)), np.zeros(len(ks))
    front, fexp, *_ = gex._book(ticker, "0dte")
    front = gex._plain(front)
    for f, w in zip(frames[1:] or frames, sd[1:] if len(sd) > 1 else sd):
        at = np.searchsorted(ks, f[2])
        ok = (at < len(ks)) & (ks[np.minimum(at, len(ks) - 1)] == f[2])
        net = np.zeros(len(ks))
        net[at[ok]] = (f[3]["gex"][0] + f[3]["gex"][1])[ok]
        top += net
        bottom += _gamma_usd(f[1], ks, np.interp(np.log(ks / f[1]), ZERO_X, w))
    zero = np.where(bottom > 1, top / np.maximum(bottom, 1), 0)
    cap = 3e5  # nơi gamma gần 0 thì phép chia cho số rất lớn; chặn lại để lúc giá chạy tới không bị thổi phồng
    zero = np.clip(zero, -cap, cap)

    rest = _rest(ticker, day, exps, when, ks, spot)

    # Số nguyên, không ghi dạng 1e+06: str.tonumber của Pine không chắc đọc được dạng đó.
    big = math.ceil(max([1.0, *(np.abs(n).max() for *_, n in far)]))
    big0 = math.ceil(max(1.0, np.abs(zero).max()))
    big1 = math.ceil(np.abs(rest).max())  # 0: không có phần kỳ xa
    head = ["HT2", ticker, day.isoformat(), str(int(start)), str(close), str(last), str(big), str(big0),
            str(len(ks)), str(len(far)), f"{q['want'] - q['gone'] - q['wait']}/{q['want']}", str(big1)]
    parts = [",".join(head),
             _put(np.rint(ks * 100), 3),
             _put([f[1] * 100 for f in frames], 3),
             "".join(_logs(w, SD_LO, SD_HI) for w in sd),
             _signed(zero, big0),
             ",".join(f"{d}:{a:.5f}" for d, a, *_ in far),
             "".join(_logs(iv, IV_LO, IV_HI) for _, _, iv, _ in far),
             "".join(_signed(n, big) for *_, n in far),
             _signed(rest, max(big1, 1))]
    text = "|".join(parts)
    if len(text) > LIMIT:
        raise SourceError(f"Chuỗi dài {len(text)} ký tự, quá giới hạn {LIMIT} của Pine")
    return text


def _far_file(ticker, save=False):
    """Phần kỳ xa đứng yên cả phiên mà hỏi lại mất nửa phút, nên giữ bản của phiên gần nhất trên đĩa cho lần xuất sau."""
    f = OUT / f"ky-xa-{ticker}.json"
    if save:
        for (t, day), (s, ks, net) in gex._far.items():
            if t == ticker:
                f.write_text(json.dumps([day.isoformat(), s, ks.tolist(), net.tolist()]), encoding="ascii")
    elif f.exists():
        try:
            day, s, ks, net = json.loads(f.read_text(encoding="ascii"))
            gex._far[ticker, dt.date.fromisoformat(day)] = s, np.array(ks), np.array(net)
        except (ValueError, TypeError):  # file hỏng: bỏ qua, hỏi lại nguồn
            pass


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ticker = (sys.argv[1] if len(sys.argv) > 1 else "QQQ").upper()
    _far_file(ticker)
    try:
        text = build(ticker)
    except SourceError as e:
        sys.exit(f"Chưa xuất được: {e}")
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f"{ticker}.txt"
    f.write_text(text, encoding="ascii")
    _far_file(ticker, save=True)
    h = text.split("|", 1)[0].split(",")
    done = dt.datetime.fromtimestamp(int(h[3]) + 60 * int(h[5]), ET)
    print(f"{ticker} phiên {h[2]}, số tới {done:%H:%M} giờ New York, {h[10]} kỳ hạn, {len(text)} ký tự. Đã lưu {f}")
    if ticker in gex.FAR_TICKERS and h[11] == "0":
        print(gex.NO_FAR)
    if sys.platform == "win32" and subprocess.run("clip", input=text.encode("ascii"), check=False).returncode == 0:
        print("Đã chép vào clipboard. Trong TradingView: Settings của indicator, ô 'Dữ liệu option', Ctrl+A rồi Ctrl+V.")


if __name__ == "__main__":
    main()
