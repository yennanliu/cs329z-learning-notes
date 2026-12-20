"""Write the website's "What's new" page from the repository's git history.

    python3 site/whats_new.py DOCS_DIR

writes DOCS_DIR/WHATS_NEW.md and its translation DOCS_DIR/WHATS_NEW.zh-TW.md
(site/build.sh runs it). They list the pages added most recently and the pages
changed most recently, newest first. The page exists only on the website.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUFFIX = ".zh-TW.md"
SECTIONS = ("lectures/", "concepts/", "field-notes/", "examples/")
LIMIT = 20

TEXT = {
    "en": {
        "title": "What's new",
        "intro": "The pages added and changed most recently, newest first, from the repository's history. "
                 "Each page also shows, at its end, when it last changed.",
        "added": "New pages",
        "changed": "Recently changed",
        "date": "Date",
        "page": "Page",
        "section": "Section",
        "sections": {"lectures/": "Lecture", "concepts/": "Concept", "field-notes/": "Field note",
                     "examples/": "Example", "": "Guide"},
        "none": "Nothing yet.",
    },
    "zh-TW": {
        "title": "最近更新",
        "intro": "根據 repo 的歷史，列出最近新增與修改的頁面，最新的在前。每個頁面的結尾也會顯示它最後修改的日期。",
        "added": "新頁面",
        "changed": "最近修改",
        "date": "日期",
        "page": "頁面",
        "section": "類別",
        "sections": {"lectures/": "課堂導讀", "concepts/": "概念", "field-notes/": "實務筆記",
                     "examples/": "範例", "": "指南"},
        "none": "目前沒有。",
    },
}


def published(path: str) -> bool:
    """English pages of the website (site/build.sh), not the sections' own READMEs."""
    if not path.endswith(".md") or path.endswith(SUFFIX) or path in ("README.md",) or (
            path.count("/") == 1 and path.endswith("/README.md")):
        return False
    if "/" not in path:
        return path not in {"AGENTS.md", "CLAUDE.md"}
    return path.startswith(SECTIONS)


def history(root: Path = ROOT) -> list[tuple[str, str, str]]:
    """(date, status, path) of each change to a page, newest first."""
    out = subprocess.run(
        ["git", "log", "--no-merges", "--no-renames", "--format=%x00%cs", "--name-status", "--", "*.md"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    changes, date = [], ""
    for line in out.splitlines():
        if line.startswith("\0"):
            date = line[1:]
        elif "\t" in line:
            status, path = line.split("\t", 1)
            changes.append((date, status[0], path))
    return changes


def recent(changes: list[tuple[str, str, str]], root: Path = ROOT,
           limit: int = LIMIT) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """The newest added pages and the newest changed ones, as (date, path)."""
    added: dict[str, str] = {}
    changed: dict[str, str] = {}
    for date, status, path in changes:  # newest first
        if not published(path) or not (root / path).exists():
            continue
        if status == "A":
            added.setdefault(path, date)
        elif status == "M":
            changed.setdefault(path, date)
    new = sorted(added.items(), key=lambda item: item[1], reverse=True)[:limit]
    # A page counts as changed when it changed after it was added.
    edited = [(p, d) for p, d in changed.items() if d > added.get(p, "")]
    edited = sorted(edited, key=lambda item: item[1], reverse=True)[:limit]
    return [(d, p) for p, d in new], [(d, p) for p, d in edited]


H1 = re.compile(r"^# +(.+?)\s*#*\s*$", re.M)


def title(path: str, lang: str, root: Path = ROOT) -> str:
    file = root / path
    if lang == "zh-TW" and (root / (path[: -len(".md")] + SUFFIX)).exists():
        file = root / (path[: -len(".md")] + SUFFIX)
    m = H1.search(file.read_text(encoding="utf-8"))
    text = m.group(1) if m else path
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[`*_]", "", text).replace("|", "\\|").strip()


def section(path: str, lang: str) -> str:
    names = TEXT[lang]["sections"]
    return next((names[s] for s in SECTIONS if path.startswith(s)), names[""])


def render(new, edited, lang: str, root: Path = ROOT) -> str:
    t = TEXT[lang]
    lines = []
    if lang == "zh-TW":
        lines += ["<!-- translated-from: WHATS_NEW.md @ unknown -->", '<a id="whats-new"></a>', ""]
    lines += [f"# {t['title']}", "", t["intro"], ""]
    for key, rows in (("added", new), ("changed", edited)):
        if lang == "zh-TW":
            lines += [f'<a id="{ "new-pages" if key == "added" else "recently-changed" }"></a>', ""]
        lines += [f"## {t[key]}", ""]
        if not rows:
            lines += [t["none"], ""]
            continue
        lines += ['<div class="whats-new" markdown>', ""]
        lines += [f"| {t['date']} | {t['page']} | {t['section']} |", "| --- | --- | --- |"]
        lines += [f"| {d} | [{title(p, lang, root)}]({p}) | {section(p, lang)} |" for d, p in rows]
        lines += ["", "</div>", ""]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    docs = Path(argv[0])
    new, edited = recent(history())
    (docs / "WHATS_NEW.md").write_text(render(new, edited, "en"), encoding="utf-8")
    (docs / "WHATS_NEW.zh-TW.md").write_text(render(new, edited, "zh-TW"), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
