"""Dựng trade plan của một phiên từ mức chốt lúc đóng cửa phiên trước (bộ tr-chot) và bảng điểm của các phiên trước đó.

Mọi thứ ngoài mục đối chiếu sau phiên đều có trước giờ mở cửa. Đây là bảng thống kê theo luật, không phải lời khuyên mua bán.
"""
import datetime as dt
import json

from . import data as D, score as S, triggers as T

SET = "tr-chot"
FAR = 2      # mức cách giá quá 2 lần biên Expected Move thì chỉ nằm trong bảng mức, không viết kịch bản
LIMITS = [
    "Giá trtrade1 là một giá mỗi phút: cú quét qua mức trong lòng một phút thì không thấy.",
    "Mức là ước tính GEX từ trtrade1, lệch với Quantdecay ở nhiều phiên (docs/doi-chieu-quantdecay.md).",
    "Mức 0DTE là của kỳ hạn vừa hết hạn ở phiên trước, không phải của kỳ hết hạn trong phiên này.",
    "QQQ và SPY chạy gần như cùng nhau, và các lần trong một phiên dính nhau, nên số mẫu thật ít hơn số lần ghi, khoảng tin cậy thật rộng hơn.",
    "Mốc đúng và mốc sai cách đều giá vào 0,15%, chưa trừ phí và chênh lệch mua bán.",
    "Tỷ lệ đã qua không phải xác suất của lần tới.",
]


def _usd(x):
    return None if x is None else round(x, 2)


def _far(a, b):
    return (a - b) / b


# ---------- Kịch bản ----------
def _step(kind, when, start, way):
    """Một dòng kịch bản: báo khi nào, giá vào ước chừng, mốc đúng và mốc sai tính từ giá đó."""
    return {"kieu": kind, "bao_khi": when, "huong": "lên" if way > 0 else "xuống", "gia_vao_uoc": _usd(start),
            "moc_dung": _usd(start * (1 + way * T.MOVE)), "moc_sai": _usd(start * (1 - way * T.MOVE))}


def edge(at, side):
    """Kịch bản giữ và thủng của một mức hỗ trợ (side=1) hoặc kháng cự (side=-1)."""
    p = lambda x: at * (1 + side * x)
    off, back = ("từ", "xuống") if side > 0 else ("tới", "lên")
    ok, bad = (">=", "<=") if side > 0 else ("<=", ">=")
    hold = [
        _step("giu", f"đã ở {ok} {p(T.ARM):.2f}, rồi {back} {bad} {p(T.NEAR):.2f}", p(T.NEAR), side),
        _step("bat", f"sau khi chạm, trong {T.TURN_WAIT} phút quay về {ok} {p(T.TURN):.2f} mà chưa qua {p(-T.PAST):.2f}", p(T.TURN), side),
        _step("lay-lai", f"sau khi thủng, quay về {ok} {p(T.PAST):.2f} trong {T.HOLD} phút liền", p(T.PAST), side)]
    lose = [
        _step("thung", f"nằm {bad} {p(-T.PAST):.2f} trong {T.HOLD} phút liền", p(-T.PAST), -side),
        _step("hoi-lai", f"sau khi thủng không quá {T.BACK_WAIT} phút, về lại {ok} {p(-T.NEAR):.2f} rồi quay đi {bad} {p(-T.TURN):.2f}", p(-T.TURN), -side)]
    return hold, lose


def cross(at):
    p = lambda x: at * (1 + x)
    say = lambda s, x: f"đang ở bên kia, rồi nằm {s} {p(x):.2f} trong {T.CROSS_HOLD} phút liền"
    return ([_step("cat-len", say(">=", T.CROSS), p(T.CROSS), 1)], [_step("cat-xuong", say("<=", -T.CROSS), p(-T.CROSS), -1)])


def pulls(at, close):
    """Giờ xét lực hút về Gamma Wall và dải giá để xét, chỉ các giờ nằm trong phiên."""
    end = D._minute(close)
    times = [f"{(end - x) // 60:02d}:{(end - x) % 60:02d}" for x in T.LEFT if end - x >= 570]
    a, b = T.PULL
    band = f"{at / (1 + b):.2f} tới {at / (1 + a):.2f} thì hướng lên; {at / (1 - a):.2f} tới {at / (1 - b):.2f} thì hướng xuống"
    return {"kieu": "hut", "bao_khi": f"lúc {', '.join(times)}, nếu giá đang ở {band}", "huong": "về phía mức", "gia_vao_uoc": None, "moc_dung": None, "moc_sai": None}


def _score(rows, code):
    """Điểm gọn của một trigger, chỉ từ các phiên trước ngày của plan."""
    r = next((x for x in rows if x["ma"] == code), None)
    if not r:
        return {"ma": code, "chua_co": True}
    keep = ("dung", "sai", "het_gio", "ty_le", "khoang", "gia", "ket_luan")
    return {"ma": code, "dieu_kien": T.FILTERS[r["dieu_kien"]][0], **{k: {x: r[k][x] for x in keep} for k in ("rieng", "chinh")},
            "tat_ca": {x: r["tat_ca"][x] for x in keep}, "loai_70": r["loai_70"]}


def scenarios(marks, price, move, net, close, rows):
    """[{gia, ten, ...}] mỗi giá một kịch bản, gần giá trước xa giá sau. Mức cùng giá, cùng phía thì gộp."""
    groups = {}
    for k, at in marks.items():
        if at:
            side = 1 if k in T.SUPPORT else -1 if k in T.RESIST else 0
            groups.setdefault((at, "GW" if k.startswith("GW") else side), []).append(k)
    ladder, out = sorted({at for at, _ in groups}), []
    for (at, side), names in groups.items():
        gap = _far(at, price)
        if move and abs(at - price) > FAR * move:
            continue
        if side == "GW":
            hold, lose = [pulls(at, close)], []
        else:
            hold, lose = edge(at, side) if side else cross(at)
        for step in hold + lose:
            want = T.REGIME.get(step["kieu"])
            step["dung_loai_ngay"] = None if want is None or not net else want * (1 if net > 0 else -1) == 1
            step["diem"] = [_score(rows, f"{k}-{step['kieu']}") for k in names]
        up, dn = next((x for x in ladder if x > at), None), next((x for x in reversed(ladder) if x < at), None)
        state = None
        if side in (1, -1):
            g = side * _far(price, at)
            state = "sai phía" if g < 0 else "sát mức" if g < T.ARM else "đúng phía"
        out.append({"gia": at, "ma": names, "ten": [T.NAMES[k] for k in names], "cach": gap, "trang_thai": state,
                    "vai": {1: "hỗ trợ", -1: "kháng cự", 0: "đường đổi dấu gamma", "GW": "mức hút"}[side],
                    "giu": hold, "thung": lose, "muc_tren": up, "muc_duoi": dn})
    return sorted(out, key=lambda x: (abs(x["cach"]), x["vai"]))


# ---------- Đối chiếu sau phiên ----------
def after(ticker, day, law):
    """Các trigger đã báo trong phiên và kết quả; None khi chưa có giá của phiên đó."""
    s = D.session(SET, ticker, day)
    if not s:
        return None
    es = sorted((e for e in S.signals(s, law=law) if not e.get("chi_gop")), key=lambda e: e["minute"])
    f = lambda e: T.FILTERS[(law.get(e["code"]) or {}).get("dieu_kien", "moi-lan")][1](e)
    return {"tu": s["minutes"][0], "toi": s["minutes"][-1], "mo": s["price"][0], "cao": max(s["price"]), "thap": min(s["price"]), "cuoi": s["price"][-1],
            "bien": [s["levels"]["EML"][0], s["levels"]["EMU"][0]],
            "lan_bao": [{**{k: e[k] for k in ("minute", "code", "at", "price", "way", "result", "end")}, "dung_dieu_kien": bool(f(e))} for e in es]}


# ---------- Dựng ----------
def build(ticker, day):
    old = D.previous(day)
    got = D.closing(ticker, old)
    if not got or "loi" in got:
        why = got["loi"] if got else f"máy chưa lưu số trtrade1 của phiên {old} ({ticker})"
        raise SystemExit(f"Chưa dựng được trade plan {ticker} {day}: {why}.")
    rule = S.rules()
    rows = S.board(S.collect(True, law=rule["bo"], sets=(SET,), before=day), rule["bo"])
    early = D.early_price(ticker, day)
    price, close = early or got["spot"], D.close_time(day)
    up, dn = D.band(price, got["iv"])
    marks = {k: got.get(k) for k in D.FIXED if not k.startswith("EM")} | {"EMU": up, "EML": dn}
    net = got["net"] if got["net"] is not None else got["net0"]
    flip = next((k for k in ("FLIP", "FLIP0") if got.get(k)), None)
    gap = (dt.date.fromisoformat(day) - dt.date.fromisoformat(old)).days
    missing = [f"{T.NAMES[k]}: " + ("tổng GEX không đổi dấu gần giá" if k.startswith("FLIP") and got.get(k.replace("FLIP", "CR")) else "máy không lưu đủ các kỳ hạn sau của mã này")
               for k in ("CR", "PS", "FLIP", "GW", "CR0", "PS0", "FLIP0", "GW0") if got.get(k) is None]
    if got.get("iv_rank") is None:
        missing.append("IV Rank: trtrade1 chỉ cho số của hôm nay, không cho lại số của phiên cũ")
    if not early:
        missing.append("Giá 09:00 trước giờ mở cửa: tool không ghi được, đang dùng giá đóng cửa phiên trước")
    done = [r["ma"] for r in rows if r["rieng"]["ket_luan"] == "đạt"]
    return {
        "ma": ticker, "phien": day, "gio_dong_cua": close, "viet_luc": dt.datetime.now().astimezone().isoformat(timespec="minutes"),
        "nguon": {"muc": f"trtrade1, ảnh chụp {got['gio']} giờ New York ngày {old}, {got['ky']} kỳ hạn, tool tự tính (server/eod.py)",
                  "gia": f"trtrade1, {'09:00 giờ New York ngày ' + day if early else got['gio'] + ' giờ New York ngày ' + old}", "luat_khoa": rule["khoa"], "thieu": missing},
        "boi_canh": {"gia": price, "dong_cua_truoc": got["spot"], "gex_rong": got["net"], "gex_rong_0dte": got["net0"], "loai_ngay": "dương" if net > 0 else "âm",
                     "flip": got.get(flip), "ten_flip": flip and T.NAMES[flip], "ngay_cach": gap, "iv_ky_gan": got["iv"], "ky_gan": got["iv_ky"], "iv30": got["iv30"], "bien_tren": up, "bien_duoi": dn},
        "muc": sorted(({"ma": k, "ten": T.NAMES[k], "gia": v, "cach": _far(v, price)} for k, v in marks.items() if v), key=lambda x: -x["gia"]),
        "kich_ban": scenarios(marks, price, up and up - price, net, close, rows),
        "dat_70": done, "so_trigger": sum(r["ma"][0] != "*" for r in rows),
        "gioi_han": LIMITS, "sau_phien": after(ticker, day, rule["bo"].get(SET) or {})}


# ---------- In ra markdown ----------
def _pc(x, sign=False):
    return "–" if x is None else f"{x * 100:{'+' if sign else ''}.2f}%".replace(".", ",")


def _one(x):
    """'5-3-1, 62%' = đúng-sai-hết giờ và tỷ lệ."""
    n = x["dung"] + x["sai"]
    return f"{x['dung']}-{x['sai']}-{x['het_gio']}" + (f", {x['ty_le'] * 100:.0f}%" if n else "") if n + x["het_gio"] else "chưa báo"


def _points(d):
    if d.get("chua_co"):
        return f"`{d['ma']}`", "chưa báo", "chưa báo", "–", "chưa đủ mẫu"
    say = "không đạt: gộp mọi phiên thì cả khoảng tin cậy dưới 70%" if d["loai_70"] else d["rieng"]["ket_luan"]
    extra = "" if d["dieu_kien"] == "mọi lần" else f" ({d['dieu_kien']})"
    fake = d["chinh"]["gia"] if d["chinh"]["gia"] is not None else d["rieng"]["gia"]
    return f"`{d['ma']}`{extra}", _one(d["rieng"]), _one(d["chinh"]), "–" if fake is None else f"{fake * 100:.0f}%", say


def markdown(p):
    b, out = p["boi_canh"], []
    add = out.append
    add(f"# Trade plan {p['ma']} phiên {p['phien']}\n")
    add("Bảng thống kê theo luật để tự xem. Không phải lời khuyên mua bán, không có cỡ lệnh, không đặt lệnh.\n")
    add(f"**Đọc trước:** " + (f"trigger đạt 70% trên phiên để riêng tính tới trước phiên này: {', '.join(f'`{x}`' for x in p['dat_70'])}." if p["dat_70"] else
        f"tính tới trước phiên này, chưa trigger nào trong {p['so_trigger']} trigger đạt 70% trên phiên để riêng. Các kịch bản dưới đây là chỗ để theo dõi, chưa phải quy luật đã kiểm được.") + "\n")
    add("## Nguồn\n")
    add(f"- Mức: {p['nguon']['muc']}.\n- Giá tham chiếu: {p['nguon']['gia']}.\n- Luật khoá ngày {p['nguon']['luat_khoa']}. Plan dựng lúc {p['viet_luc']}.")
    for x in p["nguon"]["thieu"]:
        add(f"- Để trống. {x}.")
    add("\n## Bối cảnh\n")
    money = lambda v: "không có" if v is None else f"{v / 1e9:+.2f} tỷ USD cho mỗi 1% giá".replace(".", ",")
    add(f"- Giá {b['gia']:.2f}, đóng cửa phiên trước {b['dong_cua_truoc']:.2f}. Phiên đóng cửa lúc {p['gio_dong_cua']} giờ New York.")
    add(f"- GEX ròng mọi kỳ: {money(b['gex_rong'])}; riêng 0DTE: {money(b['gex_rong_0dte'])}.")
    add("- GEX ròng dương: loại ngày mà giá hay quay về trong biên, nên phía giữ mức là đúng loại ngày." if b["loai_ngay"] == "dương" else
        "- GEX ròng âm: loại ngày mà giá dễ chạy tiếp, nên phía thủng mức là đúng loại ngày.")
    add(f"- {b['ten_flip']}: {b['flip']:.2f}, giá đang ở {'trên' if b['gia'] > b['flip'] else 'dưới'}." if b["flip"] else "- Gamma Flip: không có.")
    if b["bien_tren"]:
        add(f"- IV kỳ {b['ky_gan']}: {_pc(b['iv_ky_gan'])}; IV30: {_pc(b['iv30'])}. Biên Expected Move ước quanh giá tham chiếu: {b['bien_duoi']:.2f} tới {b['bien_tren']:.2f}. "
            "Lúc 09:30 tính lại quanh giá mở cửa.")
        if b["ngay_cach"] > 1:
            add(f"- Phiên trước cách {b['ngay_cach']} ngày lịch. IV này đã chia cho cả ngày nghỉ, còn biên chỉ tính một phiên, nên biên hẹp hơn ngày thường.")
    add("\n## Bảng mức\n\n| Mức | Giá | Cách giá tham chiếu |\n|---|---|---|")
    near = {k for s in p["kich_ban"] for k in s["ma"]}
    for m in p["muc"]:
        add(f"| {m['ten']} | {m['gia']:.2f} | {_pc(m['cach'], True)}{'' if m['ma'] in near else ', xa quá nên không viết kịch bản'} |")
    add(f"\n## Kịch bản\n\nMọi trigger chấm như nhau: đúng khi giá đi 0,15% theo hướng kỳ vọng trước khi đi 0,15% ngược lại, chờ tối đa {T.WAIT} phút. "
        "Giá vào, mốc đúng, mốc sai dưới đây là ước chừng; khi trigger báo thì tính lại từ giá của phút đó. Điểm ghi đúng-sai-hết giờ, chỉ từ các phiên trước phiên này.\n")
    for s in p["kich_ban"]:
        add(f"### {s['gia']:.2f} · {' + '.join(s['ten'])}\n")
        line = f"Vai trò: {s['vai']}, cách giá {_pc(s['cach'], True)}."
        if s["trang_thai"] == "sai phía":
            line += " Giá đang ở phía bên kia của mức, nên các trigger ở đây chưa chạy cho tới khi giá quay lại đúng phía."
        elif s["trang_thai"] == "sát mức":
            line += " Giá đang sát mức: phải rời ra 0,15% rồi quay lại mới tính là một lần chạm."
        line += "".join(f" Mức kế tiếp {w}: {v:.2f}." for w, v in (("phía trên", s["muc_tren"]), ("phía dưới", s["muc_duoi"])) if v)
        add(line + "\n")
        add("| Kịch bản | Báo khi | Hướng kỳ vọng | Vào khoảng | Mốc đúng | Mốc sai |\n|---|---|---|---|---|---|")
        for side, steps in (("Giữ" if s["vai"] in ("hỗ trợ", "kháng cự") else "Hút" if s["vai"] == "mức hút" else "Cắt", s["giu"]),
                            ("Thủng" if s["vai"] in ("hỗ trợ", "kháng cự") else "Cắt", s["thung"])):
            for x in steps:
                day = {True: ", đúng loại ngày", False: ", ngược loại ngày", None: ""}[x["dung_loai_ngay"]]
                v = lambda k: "theo giá lúc xét" if x[k] is None else f"{x[k]:.2f}"
                add(f"| {side}: {T.KINDS[x['kieu']]}{day} | {x['bao_khi']} | {x['huong']} | {v('gia_vao_uoc')} | {v('moc_dung')} | {v('moc_sai')} |")
        add("\n| Trigger | Phiên để riêng | Phiên để chỉnh | Mức giả | Kết luận |\n|---|---|---|---|---|")
        for x in s["giu"] + s["thung"]:
            for d in x["diem"]:
                add(f"| {' | '.join(_points(d))} |")
        add("")
    add("## Lúc plan không nói gì\n")
    add("- Giá ở giữa các mức và chưa trigger nào báo.")
    add(f"- Còn dưới {T.WAIT} phút tới giờ đóng cửa ({p['gio_dong_cua']}): trigger vẫn có thể báo nhưng không đủ thời gian chờ, dễ ra hết giờ.")
    add("- Giá mở cửa nhảy qua một mức: mức đó đang ở sai phía, phải chờ giá quay lại.")
    add("- Có tin lớn trong phiên: bảng điểm không tách phiên có tin và phiên không có tin.\n")
    add("## Giới hạn\n")
    out += [f"- {x}" for x in p["gioi_han"]]
    a = p["sau_phien"]
    add("\n## Đối chiếu sau phiên\n")
    if not a:
        add("Chưa có giá của phiên này. Chạy lại lệnh sau khi phiên đóng để điền mục này.")
        return "\n".join(out) + "\n"
    add("Phần này viết sau khi có giá của phiên, không dùng để sửa các mục trên.\n")
    add(f"- Giá trtrade1 từ {a['tu']} tới {a['toi']}: mở {a['mo']:.2f}, cao {a['cao']:.2f}, thấp {a['thap']:.2f}, cuối {a['cuoi']:.2f}.")
    if a["bien"][0]:
        inside = a["bien"][0] <= a["thap"] and a["cao"] <= a["bien"][1]
        add(f"- Biên Expected Move theo giá mở cửa: {a['bien'][0]:.2f} tới {a['bien'][1]:.2f}, cả phiên {'nằm trong' if inside else 'có lúc ra ngoài'} biên.")
    if not a["lan_bao"]:
        add("- Không trigger nào báo trong phiên.")
    else:
        add("\n| Giờ | Trigger | Mức | Giá lúc báo | Hướng kỳ vọng | Kết quả | Lúc |\n|---|---|---|---|---|---|---|")
        for e in a["lan_bao"]:
            what = {1: "đúng", -1: "sai", 0: "hết giờ"}[e["result"]] + ("" if e["dung_dieu_kien"] else ", không đủ điều kiện vào thêm")
            add(f"| {e['minute']} | `{e['code']}` | {e['at']:.2f} | {e['price']:.2f} | {'lên' if e['way'] > 0 else 'xuống'} | {what} | {e['end']} |")
    return "\n".join(out) + "\n"


def write(ticker, day):
    p = build(ticker, day)
    D.OUT.mkdir(parents=True, exist_ok=True)
    f = D.OUT / f"{ticker}-{day}"
    text = markdown(p)
    f.with_suffix(".json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
    f.with_suffix(".md").write_text(text, encoding="utf-8")
    return f.with_suffix(".md"), text
