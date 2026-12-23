"""Ghi số Heat Tracker của mình cuối mỗi phiên, để đối chiếu từng phút với Replay của Quantdecay."""
import datetime as dt
import json
from pathlib import Path

from . import gex
from .base import ET

OUT = Path(__file__).resolve().parent.parent / "data" / "ours" / "heat"
KEEP = ("ticker", "spot", "option_time", "gex_time", "volume_time", "source", "source_note", "expiries",
        "levels", "times", "flips", "gwaps", "walls", "est")


def save(ticker, heat=None, out=OUT):
    """Lưu Heat Tracker GEX mọi kỳ hạn của phiên vừa xong. Trả đường dẫn, hoặc None nếu kỳ gần nhất không phải 0DTE."""
    d = heat or gex.heat(ticker, "all", "live")
    day = dt.datetime.fromisoformat(d["option_time"]).astimezone(ET).date()
    if not d.get("expiries") or d["expiries"][0] != day.isoformat():
        return None
    f = out / ticker / f"{day.isoformat()}.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({k: d.get(k) for k in KEEP}, ensure_ascii=False), encoding="utf-8")
    return f
