"""Gói trang GitHub (ô nhập key, số tính trong trình duyệt) vào data/pages/.

  python -m tools.build_pages          chỉ gói
  python -m tools.build_pages --push   gói rồi đưa lên nhánh gh-pages; không đụng nhánh và file đang mở
Chỉ có mã: giao diện trong panel/, công thức trong server/, trang trong pages/. Không có key và không có số của trtrade1.
"""
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pages"
LINK = "https://augustusz14.github.io/TWOST-option/"


def text(*path):
    return ROOT.joinpath(*path).read_text(encoding="utf-8")


def panel():
    """{tên: nội dung} của main.js, theme.css và mọi file được import."""
    out, todo = {}, ["main.js", "theme.css"]
    while todo:
        name = todo.pop()
        if name not in out:
            out[name] = text("panel", name)
            todo += [posixpath.normpath(posixpath.join(posixpath.dirname(name), used))
                     for used in re.findall(r'(?:from|import)\s*\(?\s*"(\.[^"]+)"', out[name])]
    return out


def stamp(files):
    """Gắn mã bản vào địa chỉ desk.js: tải lại trang là có bản mới, khỏi chờ GitHub hết hạn lưu 10 phút."""
    v = hashlib.sha256("".join(files[n] for n in ("desk.js", "worker.js", "files.json")).encode()).hexdigest()[:10]
    return files | {"index.html": re.sub(r'src="desk\.js[^"]*"', f'src="desk.js?v={v}"', files["index.html"])}


def site():
    """{đường dẫn trên link: nội dung}."""
    code = {f"server/{f.name}": text("server", f.name) for f in sorted((ROOT / "server").glob("*.py"))}
    code |= {"docs/trigger-volatility.json": text("docs", "trigger-volatility.json"), "desk.py": text("pages", "desk.py")}
    return stamp({**{n: text("pages", n) for n in ("index.html", "desk.js", "worker.js")}, **{f"panel/{n}": t for n, t in panel().items()},
            "files.json": json.dumps(code, ensure_ascii=False), ".nojekyll": ""})


def build(out=OUT):
    shutil.rmtree(out, ignore_errors=True)
    for name, body in site().items():
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        (out / name).write_text(body, encoding="utf-8", newline="\n")
    return out


def push(out=OUT):
    """Ghi một commit vào nhánh gh-pages bằng index tạm, nên thư mục làm việc và index thật không đổi."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}

        def git(*a, check=True):
            r = subprocess.run(["git", f"--git-dir={ROOT / '.git'}", f"--work-tree={out}", *a], cwd=out, env=env, capture_output=True, text=True, encoding="utf-8")
            if check and r.returncode:
                raise SystemExit(r.stderr)
            return r.stdout.strip()

        git("fetch", "origin", "gh-pages", check=False)
        old = git("rev-parse", "--verify", "--quiet", "refs/remotes/origin/gh-pages", check=False)
        git("add", "-A", "-f", ".")
        tree = git("write-tree")
        if old and git("rev-parse", f"{old}^{{tree}}") == tree:
            return print("Link đã đúng bản này")
        made = git("commit-tree", tree, *(["-p", old] if old else []), "-m", "Trang Option Desk: nhập key, số tính trong trình duyệt")
        git("push", "origin", f"{made}:refs/heads/gh-pages")
    print("Đã đưa lên, khoảng một phút sau thì đổi:", LINK)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(build())
    if "--push" in sys.argv:
        push()
