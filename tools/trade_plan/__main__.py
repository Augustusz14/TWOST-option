"""python -m tools.trade_plan <lệnh>. Không lệnh nào gọi mạng.

  plan QQQ 2026-12-24   tạo trade plan của một phiên
  cham                  chấm lại mọi trigger bằng luật đã khoá trong luat.json
  chon                  chọn điều kiện và ngưỡng trên phiên để chỉnh, ghi luat.json (hơn một phút). Đã có luat.json thì phải gõ "chon lai"
"""
import datetime as dt
import hashlib
import json
import sys

from . import data as D, loop, plan, score as S, triggers as T


def chon():
    tried = loop.run()
    law = {"khoa": dt.date.today().isoformat(), "phien_de_chinh": list(S.TUNE), "bo": S.choose(tried)}
    S.RULES.write_text(json.dumps(law, ensure_ascii=False, indent=1), encoding="utf-8")
    D.OUT.mkdir(parents=True, exist_ok=True)
    (D.OUT / "vong3.json").write_text(json.dumps(tried, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Đã khoá luật vào {S.RULES.name}, {sum(map(len, law['bo'].values()))} trigger")


def _pct(x):
    return "–" if x is None else f"{x * 100:.0f}%"


def _cell(x):
    """'5-3-1 · 62% (31–86) · giả 49%': đúng-sai-hết giờ, tỷ lệ, khoảng tin cậy, mức giả."""
    if not x["lan"]:
        return "không có lần nào"
    k = x["khoang"]
    return f"{x['dung']}-{x['sai']}-{x['het_gio']} · {_pct(x['ty_le'])}" + (f" ({k[0] * 100:.0f}–{k[1] * 100:.0f})" if k else "") + f" · giả {_pct(x['gia'])}"


def table(rows, name):
    """Bảng điểm một bộ mức, dạng markdown."""
    out = ["| Trigger | Điều kiện vào thêm | Phiên để riêng | Kết luận | Phiên để chỉnh (tham khảo) | Mọi phiên, mọi lần báo | Loại được 70%? |",
           "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["bo"] == name:
            code = f"**{r['ma'][2:]}, gộp mọi mức**" if r["ma"][0] == "*" else f"`{r['ma']}`"
            out.append(f"| {code} | {T.FILTERS[r['dieu_kien']][0]}{', ngưỡng riêng' if r['nguong'] else ''} | {_cell(r['rieng'])} | {r['rieng']['ket_luan']} | {_cell(r['chinh'])} | "
                       f"{_cell(r['tat_ca'])} | {'loại được' if r['loai_70'] else 'chưa'} |")
    return "\n".join(out)


def cham():
    law = S.rules()
    got = S.collect(True, law=law["bo"])
    rows = S.board(got, law["bo"])
    seen = {n: {k: [f"{t} {d}" for t, d in ss if S.tuning(d) == (k == "chinh")] for k in ("chinh", "rieng")} for n, (_, _, ss) in got.items()}
    code = hashlib.sha256(b"".join((S.RULES.parent / f).read_bytes().replace(b"\r\n", b"\n") for f in ("luat.json", "triggers.py", "score.py"))).hexdigest()[:12]
    now = dt.datetime.now().astimezone().isoformat(timespec="minutes")
    out = {"luc": now, "luat": code, "khoa": law["khoa"], "phien": seen, "bang": rows}
    (D.OUT / "diem.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Bảng điểm trigger\n\nChấm lúc {now}, luật khoá {law['khoa']}, mã luật `{code}`. Mỗi ô: đúng-sai-hết giờ · tỷ lệ (khoảng tin cậy 95%) · tỷ lệ mức giả.\n"]
    for n in D.SETS:
        md.append(f"## {n}\n\nPhiên để riêng ({len(seen[n]['rieng'])}): {', '.join(seen[n]['rieng']) or 'không có'}. Phiên để chỉnh: {len(seen[n]['chinh'])}.\n\n{table(rows, n)}\n")
    (D.OUT / "diem.md").write_text("\n".join(md), encoding="utf-8")
    with (D.OUT / "nhat-ky-cham.jsonl").open("a", encoding="utf-8") as h:
        h.write(json.dumps({"luc": now, "luat": code, "phien_rieng": {n: len(x["rieng"]) for n, x in seen.items()},
                            "dat": [f"{r['bo']} {r['ma']}" for r in rows if r["rieng"]["ket_luan"] == "đạt"]}, ensure_ascii=False) + "\n")
    print("\n".join(md))


def main(argv):
    if argv in (["chon"], ["chon", "lai"]):
        if S.RULES.exists() and argv[1:] != ["lai"]:
            print("Luật đã khoá. Khoá lại sau khi đã xem phiên để riêng thì các phiên đó không còn là phiên để riêng nữa: "
                  "phải dời TUNE trong score.py trước (specs/007-trade-plan/spec.md).")
            return 1
        chon()
    elif argv == ["cham"]:
        cham()
    elif len(argv) == 3 and argv[0] == "plan" and argv[1].upper() in D.TICKERS:
        dt.date.fromisoformat(argv[2])
        f, text = plan.write(argv[1].upper(), argv[2])
        print(text)
        print(f"Đã ghi {f.relative_to(D.ROOT).as_posix()} và .json")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
