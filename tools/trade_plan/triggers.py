"""Các trigger của trade plan, định nghĩa bằng số. Mỗi trigger chỉ dùng số đã biết tới phút đó.

Cách chấm khoá từ 26/12/2026, dùng chung cho mọi trigger và không đổi theo kết quả (specs/007-trade-plan/spec.md):
  vào tính từ giá ở phút trigger báo; đúng khi giá đi MOVE theo hướng kỳ vọng trước khi đi MOVE ngược lại, trong WAIT phút.
  Chưa bên nào tới thì là hết giờ. Hết phiên cũng là hết giờ.
"""
from .data import _minute

MOVE = .0015   # 0,15%: mốc đúng và mốc sai bằng nhau
WAIT = 60      # phút
NEAR = .0003   # chạm: cách mức không quá 0,03%, vì mỗi phút chỉ có một giá, không có cao và thấp
ARM = .0015    # phải đứng cách mức từ 0,15% ở đúng phía rồi mới tính lần chạm tiếp theo
PAST = .001    # thủng: nằm quá mức 0,10%
HOLD = 5       # ... trong 5 phút liền
CROSS, CROSS_HOLD = .0005, 3  # cắt gamma flip: quá 0,05% trong 3 phút liền
TURN, TURN_WAIT = .0005, 15   # xác nhận bật: trong 15 phút sau khi chạm, giá quay về đúng phía 0,05%
BACK_WAIT = 120               # thử lại: trong 120 phút sau khi thủng
PULL = (.0015, .0075)         # hút: Gamma Wall cách giá từ 0,15% tới 0,75%
LEFT = (330, 240, 120)        # hút: xét ba lần, khi còn ngần này phút tới giờ đóng cửa
DRIFT_LEFT = 120              # trôi theo charm: xét một lần, khi còn 2 giờ

SUPPORT, RESIST = ("PS", "PS0", "EML"), ("CR", "CR0", "EMU")
NAMES = {"PS": "Put Support", "PS0": "Put Support 0DTE", "CR": "Call Resistance", "CR0": "Call Resistance 0DTE", "FLIP": "Gamma Flip",
         "FLIP0": "Gamma Flip 0DTE", "ZERO": "Zero Gamma", "GW": "Gamma Wall", "GW0": "Gamma Wall 0DTE", "EMU": "biên trên Expected Move",
         "EML": "biên dưới Expected Move"}
KINDS = {"giu": "chạm mức", "bat": "chạm rồi đã quay lại đúng phía", "thung": "nằm hẳn qua mức", "lay-lai": "qua mức rồi lấy lại được",
         "hoi-lai": "qua mức, thử lại mà không lấy lại được", "cat-len": "cắt lên", "cat-xuong": "cắt xuống", "doi": "mức dời theo hướng giá",
         "hut": "giá bị hút về mức", "troi": "trôi theo dấu charm 0DTE"}
# Loại ngày mà Knowledge Base cho là hợp với từng kiểu trigger: 1 là GEX ròng dương (giá hay quay về), -1 là GEX ròng âm (giá hay chạy tiếp)
REGIME = {"giu": 1, "bat": 1, "lay-lai": 1, "hut": 1, "thung": -1, "hoi-lai": -1, "doi": -1}
NO_LEVEL = ("doi", "troi")    # dời mức đi không đổi được trigger này, nên mức giả của nó là 50%: hai mốc cách đều giá vào


def outcomes(price, move=MOVE, wait=WAIT):
    """[(kết quả khi kỳ vọng lên, khi kỳ vọng xuống, phút có kết quả)] cho từng phút vào: 1 đúng, -1 sai, 0 hết giờ."""
    out, n = [], len(price)
    for i, p in enumerate(price):
        up, dn, end, got = p * (1 + move), p * (1 - move), min(n - 1, i + wait), None
        for j in range(i + 1, end + 1):
            if price[j] >= up:
                got = (1, -1, j)
                break
            if price[j] <= dn:
                got = (-1, 1, j)
                break
        out.append(got or (0, 0, end))
    return out


def _gaps(price, level, side):
    """Khoảng cách từ mức tới giá, dương là ở đúng phía (trên hỗ trợ, dưới kháng cự). None khi phút đó không có mức."""
    return [side * (p - m) / m if m else None for p, m in zip(price, level)]


def touches(price, level, side, near=NEAR, arm=ARM):
    """Các phút giá về chạm mức từ đúng phía. Mức nhảy sang strike khác thì bắt đầu lại."""
    armed, last, out = False, None, []
    for i, (g, m) in enumerate(zip(_gaps(price, level, side), level)):
        if m != last:
            armed, last = False, m
        if g is None:
            continue
        if g >= arm:
            armed = True
        elif armed and g <= near:
            out.append(i)
            armed = False
    return out


def turns(price, level, side, near=NEAR, arm=ARM, past=PAST):
    """Chạm mức, rồi trong TURN_WAIT phút quay về đúng phía ít nhất TURN mà chưa thủng (quá mức `past`). Báo ở phút quay về."""
    out, gaps = [], _gaps(price, level, side)
    for i in touches(price, level, side, near, arm):
        for j in range(i, min(len(price), i + TURN_WAIT + 1)):
            if gaps[j] is None or level[j] != level[i] or gaps[j] <= -past:
                break
            if j > i and gaps[j] >= TURN:
                out.append(j)
                break
    return out


def breaks(price, level, side, past=PAST, hold=HOLD, need=0.):
    """(các phút thủng mức, các phút lấy lại mức). Thủng: đang ở đúng phía rồi nằm quá mức `past` trong `hold` phút liền.
    Lấy lại: sau khi thủng, quay về đúng phía quá `past` trong `hold` phút liền. Mức nhảy sang strike khác thì bắt đầu lại."""
    state, last, run, lost, back = 0, None, 0, [], []
    for i, (g, m) in enumerate(zip(_gaps(price, level, side), level)):
        if m != last:
            state, last, run = 0, m, 0
        if g is None:
            continue
        if state == 0:
            state = 1 if g > need else 0
        elif state == 1:
            run = run + 1 if g <= -past else 0
            if run == hold:
                lost.append(i)
                state, run = 2, 0
        else:
            run = run + 1 if g >= past else 0
            if run == hold:
                back.append(i)
                state, run = 1, 0
    return lost, back


def retests(price, level, side, lost, near=NEAR, past=PAST):
    """Sau khi thủng, giá về chạm lại mức từ phía sai rồi quay đi TURN trong TURN_WAIT phút, không lấy lại được. Báo ở phút quay đi."""
    out, gaps = [], _gaps(price, level, side)
    for i in lost:
        stop, seen = min(len(price), i + BACK_WAIT + 1), None
        for j in range(i + 1, stop):
            g = gaps[j]
            if g is None or level[j] != level[i] or g >= past:
                break
            if seen is None:
                seen = j if g >= -near else None
            elif g <= -TURN:
                out.append(j)
                break
            elif j - seen > TURN_WAIT:
                seen = j if g >= -near else None
    return out


def rolls(price, level, side, hold=HOLD):
    """Mức nhảy theo hướng giá (hỗ trợ lên, kháng cự xuống), vẫn ở đúng phía so với giá và đứng yên `hold` phút."""
    out, base, since = [], None, 0
    for i, (p, m) in enumerate(zip(price, level)):
        if not m:
            base, since = None, 0
            continue
        if base is None or m == base[1]:
            base = base or (m, m)
            since += 1
        else:
            base, since = (base[1], m), 1
        if since == hold and side * (base[1] - base[0]) > 0 and side * (p - m) > 0:
            out.append(i)
    return out


def _left(minutes, close):
    """Số phút còn lại tới giờ đóng cửa ở từng phút."""
    return [_minute(close) - _minute(m) for m in minutes]


def _at(left, want):
    """Phút đầu tiên mà thời gian còn lại không quá `want`, trễ tối đa 5 phút (nguồn có phút không chụp)."""
    return next((i for i, x in enumerate(left) if want - 5 <= x <= want), None)


def crossings(price, level, past=CROSS, hold=CROSS_HOLD):
    """(các phút cắt lên, các phút cắt xuống) một đường có thể trôi từng phút, như gamma flip. Trống phút nào thì bỏ phút đó."""
    side, run, up, dn = 0, 0, [], []
    for i, g in enumerate(_gaps(price, level, 1)):
        now = 0 if g is None or abs(g) < past else 1 if g > 0 else -1
        if g is not None and abs(g) > .01:  # nhảy sang chỗ đổi dấu khác cách xa giá thì không phải là giá cắt qua
            side, run = 0, 0
            continue
        if now == 0 or now == side:
            run = 0
            continue
        run += 1
        if run >= hold or side == 0:
            if side:
                (up if now > 0 else dn).append(i)
            side, run = now, 0
    return up, dn


def _near_other(levels, m, i):
    """Có mức khác tên nằm trong 0,10% của mức này ở phút đó."""
    a = levels[m][i]
    return any(k != m and v[i] and abs(v[i] - a) / a <= PAST for k, v in levels.items())


def find(s, near=NEAR, arm=ARM, past=PAST, hold=HOLD, cross=CROSS, cross_hold=CROSS_HOLD):
    """[(mã trigger, kiểu, mức, hướng kỳ vọng, phút)] của một phiên, chưa bỏ lần nào chồng nhau. Ngưỡng khác mặc định chỉ dùng ở loop.py."""
    price, levels, out = s["price"], s["levels"], []
    for names, side in ((SUPPORT, 1), (RESIST, -1)):
        for m in names:
            lv = levels.get(m)
            if not lv or not any(lv):
                continue
            lost, back = breaks(price, lv, side, past, hold)
            for kind, way, at in (("giu", side, touches(price, lv, side, near, arm)), ("bat", side, turns(price, lv, side, near, arm, past)),
                                  ("thung", -side, lost), ("lay-lai", side, back), ("hoi-lai", -side, retests(price, lv, side, lost, near, past)),
                                  ("doi", side, rolls(price, lv, side, hold))):
                out += [(f"{m}-{kind}", kind, m, way, i) for i in at]
    for m in ("FLIP", "FLIP0", "ZERO"):
        lv = levels.get(m)
        if lv and any(lv):
            up, dn = crossings(price, lv, cross, cross_hold)
            out += [(f"{m}-cat-len", "cat-len", m, 1, i) for i in up] + [(f"{m}-cat-xuong", "cat-xuong", m, -1, i) for i in dn]
    left = _left(s["minutes"], s["close"])
    for m in ("GW", "GW0"):
        for want in LEFT:
            i = _at(left, want)
            goal = levels[m][i] if i is not None and levels.get(m) else None
            if goal and PULL[0] <= abs(goal - price[i]) / price[i] <= PULL[1]:
                out.append((f"{m}-hut", "hut", m, 1 if goal > price[i] else -1, i))
    i = _at(left, DRIFT_LEFT)
    if i is not None and s.get("chex") and s["chex"][i]:
        out.append(("CHEX-troi", "troi", None, 1 if s["chex"][i] > 0 else -1, i))
    return out


def events(s, table=None, **limits):
    """Các lần báo của một phiên kèm kết quả. Cùng một trigger thì lần sau chỉ tính khi lần trước đã có kết quả, để không đếm trùng."""
    price, minutes, busy, seen, out = s["price"], s["minutes"], {}, {}, []
    table, left = table or outcomes(price), _left(s["minutes"], s["close"])
    for code, kind, m, way, i in sorted(find(s, **limits), key=lambda e: e[4]):
        if i <= busy.get(code, -1) or i >= len(price) - 1:
            continue
        res, end, net = table[i][0 if way > 0 else 1], table[i][2], s["net"][i]
        busy[code], seen[code] = end, seen.get(code, 0) + 1
        want = REGIME.get(kind)
        out.append({"ticker": s["ticker"], "day": s["day"], "set": s["set"], "code": code, "kind": kind, "level": m,
                    "at": s["levels"][m][i] if m else None, "minute": minutes[i], "price": price[i], "way": way, "result": res,
                    "end": minutes[end], "nth": seen[code], "regime": want * (1 if net > 0 else -1) == 1 if want and net else None,
                    "middle": minutes[i] >= "10:00" and left[i] >= 60, "pair": bool(m and s["levels"][m][i] and _near_other(s["levels"], m, i))})
    return out


FILTERS = {  # điều kiện vào thêm. Chỉ được chọn trong bảng này, và chỉ chọn trên phiên dùng để chỉnh
    "moi-lan": ("mọi lần", lambda e: True),
    "che-do": ("đúng loại ngày theo dấu GEX", lambda e: e["regime"]),
    "lan-dau": ("lần đầu trong phiên", lambda e: e["nth"] == 1),
    "giua-phien": ("từ 10:00 tới trước giờ đóng cửa 1 giờ", lambda e: e["middle"]),
    "trung-muc": ("có mức khác nằm trong 0,10%", lambda e: e["pair"]),
    "che-do+lan-dau": ("đúng loại ngày, lần đầu trong phiên", lambda e: e["regime"] and e["nth"] == 1),
    "che-do+giua-phien": ("đúng loại ngày, từ 10:00 tới trước giờ đóng cửa 1 giờ", lambda e: e["regime"] and e["middle"]),
    "lan-dau+giua-phien": ("lần đầu trong phiên, từ 10:00 tới trước giờ đóng cửa 1 giờ", lambda e: e["nth"] == 1 and e["middle"]),
}


def keep(events, name):
    return [e for e in events if FILTERS[name][1](e)]
