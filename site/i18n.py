"""Traditional Chinese (zh-TW) translations of the wiki pages.

A translation sits next to its English page: lectures/04-tool-use.md is
translated in lectures/04-tool-use.zh-TW.md. The website shows it under /zh-TW/
with a language switch (mkdocs.yml, i18n plugin).

A translation keeps the English page's structure, so links between pages keep
working in both languages:

- the same headings, at the same levels and in the same order;
- before each heading, an anchor with the English heading's id
  (<a id="the-agent-loop-and-its-components"></a>), so a link such as
  lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components
  lands on the translated section too;
- a first-line marker naming the English page and the git blob of the version
  it was translated from, which tells when the English page has changed since.

Commands (python3 site/i18n.py <command>):
  anchors FILE...  insert the English heading anchors into translations, and
                   space out bold text that GitHub would not render
  stamp FILE...    record the current English version in translations' markers
  check [FILE...]  list structural problems of the translations named, or of
                   all up-to-date ones; exits 1 if there are any
  status [--markdown]
                   list English pages without a translation, and stale ones
                   (never fails: the site shows English for a missing page)

The markdown package (a MkDocs dependency) is needed for anchors and check.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUFFIX = ".zh-TW.md"

# Pages that are not translated: instructions for coding agents, and pages
# outside the wiki's content.
UNTRANSLATED = {"AGENTS.md", "CLAUDE.md"}
UNTRANSLATED_DIRS = {".github", ".git", ".site-docs", "_site", "site", "node_modules"}

MARKER = re.compile(r"^<!-- translated-from: (?P<source>\S+) @ (?P<blob>[0-9a-f]{7,40}|unknown) -->$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
ANCHOR = re.compile(r'^<a id="(?P<id>[^"]+)"></a>\s*$')


# ---------- Pages ----------

def is_translation(path: Path) -> bool:
    return path.name.endswith(SUFFIX)


def translation_of(source: Path) -> Path:
    return source.with_name(source.name[: -len(".md")] + SUFFIX)


def source_of(translation: Path) -> Path:
    return translation.with_name(translation.name[: -len(SUFFIX)] + ".md")


def source_pages(root: Path = ROOT) -> list[Path]:
    """English pages that should have a translation, relative to root."""
    pages = []
    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root)
        if rel.parts[0] in UNTRANSLATED_DIRS or is_translation(rel) or rel.name in UNTRANSLATED:
            continue
        pages.append(rel)
    return pages


def translations(root: Path = ROOT) -> list[Path]:
    return sorted(
        p.relative_to(root)
        for p in root.rglob("*" + SUFFIX)
        if p.relative_to(root).parts[0] not in UNTRANSLATED_DIRS
    )


# ---------- Headings ----------

@dataclass
class Heading:
    line: int  # index into the page's lines
    level: int
    text: str


def headings(text: str) -> list[Heading]:
    """ATX headings outside fenced code blocks, in order."""
    found, fence = [], None
    for i, line in enumerate(text.split("\n")):
        m = FENCE.match(line)
        if m:
            marker = m.group(1)
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        m = HEADING.match(line)
        if m:
            found.append(Heading(i, len(m.group(1)), m.group(2)))
    return found


def heading_ids(text: str) -> list[str]:
    """The id MkDocs gives each heading of a page (mkdocs.yml's toc settings)."""
    import markdown
    from markdown.extensions.toc import TocExtension, unique
    from pymdownx.slugs import slugify

    slug = slugify(case="lower")
    ids: list[str] = []
    used: set[str] = set()
    for h in headings(text):
        md = markdown.Markdown(extensions=[TocExtension(slugify=slug)])
        md.convert("#" * h.level + " " + h.text)
        token = md.toc_tokens[0] if md.toc_tokens else {"id": slug(h.text, "-")}
        # The id comes from the heading alone; make it unique within the page.
        ids.append(unique(token["id"], used))
    return ids


def add_anchors(source_text: str, translated_text: str) -> str:
    """Put the English heading ids before the translated headings.

    The headings must match one for one (see check). An anchor already in
    place is left alone, so this can run again after a re-translation.
    """
    src, dst = headings(source_text), headings(translated_text)
    if [h.level for h in src] != [h.level for h in dst]:
        raise ValueError("headings differ from the English page's; run check")
    ids = heading_ids(source_text)
    lines = translated_text.split("\n")
    for h, anchor_id in reversed(list(zip(dst, ids))):
        if _has_anchor(lines, h.line, anchor_id):
            continue
        lines[h.line:h.line] = [f'<a id="{anchor_id}"></a>', ""]
    return "\n".join(lines)


# ---------- Markers ----------

def blob(path: Path, root: Path = ROOT) -> str:
    """The git blob id of a file's current content."""
    out = subprocess.run(
        ["git", "hash-object", str(root / path)], capture_output=True, text=True, check=True
    )
    return out.stdout.strip()


def marker_line(source: Path, blob_id: str) -> str:
    return f"<!-- translated-from: {source.as_posix()} @ {blob_id} -->"


def read_marker(text: str) -> tuple[str, str] | None:
    first = text.split("\n", 1)[0]
    m = MARKER.match(first)
    return (m.group("source"), m.group("blob")) if m else None


def set_marker(text: str, source: Path, blob_id: str) -> str:
    line = marker_line(source, blob_id)
    if read_marker(text):
        return line + "\n" + text.split("\n", 1)[1]
    return line + "\n" + text


# ---------- Links ----------

LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def link_targets(text: str) -> list[str]:
    """Targets of Markdown links and images, outside code."""
    out, fence = [], None
    for line in text.split("\n"):
        m = FENCE.match(line)
        if m:
            fence = None if fence else m.group(1)
            continue
        if fence:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        out.extend(LINK.findall(line))
    return out


# ---------- Bold text next to Chinese ----------
#
# CommonMark (GitHub) only treats ** as bold when the delimiter "flanks" the
# text. In Chinese a label often ends in full-width punctuation with a
# character right after it: **閱讀時間：**約 20 分鐘. The closing ** there sits
# between punctuation and a letter, so GitHub shows the asterisks instead of
# bold. A space after it (as README.zh-TW.md writes it) fixes that; the same
# holds for an opening ** between a letter and punctuation.

import unicodedata

CODE_SPAN = re.compile(r"(`+).+?\1")


def _punct(c: str) -> bool:
    return bool(c) and unicodedata.category(c)[0] in "PS"


def _space(c: str) -> bool:
    return not c or c.isspace()


def _bold_spans(line: str):
    """(start, end) of each ** delimiter pair outside inline code."""
    masked = CODE_SPAN.sub(lambda m: "\0" * len(m.group(0)), line)
    marks = [m.start() for m in re.finditer(r"(?<!\*)\*\*(?!\*)", masked)]
    return list(zip(marks[0::2], marks[1::2]))


def _bold_fixes(line: str) -> list[int]:
    """Positions where a space makes a ** pair render as bold."""
    fixes = []
    for start, end in _bold_spans(line):
        before, first = line[start - 1] if start else "", line[start + 2: start + 3]
        if not _space(first) and _punct(first) and not (_space(before) or _punct(before)):
            fixes.append(start)  # opening ** after a letter, before punctuation
        last, after = line[end - 1], line[end + 2: end + 3]
        if not _space(last) and _punct(last) and not (_space(after) or _punct(after)):
            fixes.append(end + 2)  # closing ** after punctuation, before a letter
    return fixes


def _lines_outside_code(text: str):
    fence = None
    for i, line in enumerate(text.split("\n")):
        m = FENCE.match(line)
        if m:
            fence = None if fence else m.group(1)
            continue
        if not fence:
            yield i, line


def unrendered_bold(text: str) -> list[int]:
    """Line numbers (1-based) with bold text GitHub would not render."""
    return [i + 1 for i, line in _lines_outside_code(text) if _bold_fixes(line)]


def fix_bold(text: str) -> str:
    lines = text.split("\n")
    for i, line in _lines_outside_code(text):
        for pos in sorted(_bold_fixes(line), reverse=True):
            line = line[:pos] + " " + line[pos:]
        lines[i] = line
    return "\n".join(lines)


# ---------- Checks ----------

def check_translation(rel: Path, root: Path = ROOT) -> list[str]:
    """Problems with one translation, each as a message."""
    problems = []
    source = source_of(rel)
    if not (root / source).exists():
        return [f"{rel}: no English page {source}"]
    src_text = (root / source).read_text(encoding="utf-8")
    text = (root / rel).read_text(encoding="utf-8")

    marker = read_marker(text)
    if not marker:
        problems.append(f"{rel}: first line must be {marker_line(source, '<blob>')}")
    elif marker[0] != source.as_posix():
        problems.append(f"{rel}: marker names {marker[0]}, expected {source.as_posix()}")

    src_h, dst_h = headings(src_text), headings(text)
    if [h.level for h in src_h] != [h.level for h in dst_h]:
        problems.append(
            f"{rel}: {len(dst_h)} headings (levels {''.join(str(h.level) for h in dst_h)}), "
            f"English has {len(src_h)} (levels {''.join(str(h.level) for h in src_h)})"
        )
    else:
        lines = text.split("\n")
        ids = heading_ids(src_text)
        missing = [i for h, i in zip(dst_h, ids) if not _has_anchor(lines, h.line, i)]
        if missing:
            problems.append(f"{rel}: missing heading anchors {missing[:3]}; run anchors")

    bad_bold = unrendered_bold(text)
    if bad_bold:
        problems.append(f"{rel}: bold that GitHub would not render on lines {bad_bold[:5]}; run anchors")

    # Every page, image and section the English page links to is still linked,
    # except the language links between the page and its translation.
    own = {rel.name, source.name}
    gone = sorted(set(link_targets(src_text)) - set(link_targets(text)) - own)
    if gone:
        problems.append(f"{rel}: links dropped from the English page: {gone[:5]}")
    return problems


def _has_anchor(lines: list[str], index: int, anchor_id: str) -> bool:
    i = index - 1
    while i >= 0 and not lines[i].strip():
        i -= 1
    while i >= 0:
        m = ANCHOR.match(lines[i])
        if not m:
            return False
        if m.group("id") == anchor_id:
            return True
        i -= 1
        while i >= 0 and not lines[i].strip():
            i -= 1
    return False


def is_stale(rel: Path, root: Path = ROOT) -> bool:
    """Whether the English page changed after this translation was made."""
    marker = read_marker((root / rel).read_text(encoding="utf-8"))
    source = source_of(rel)
    return bool(marker and marker[1] != "unknown" and (root / source).exists()
                and marker[1] != blob(source, root))


def check(root: Path = ROOT) -> list[str]:
    """Problems in translations that are up to date with their English page.

    A stale translation is compared with an English page it was not made from,
    so its differences are expected: status lists it for updating instead. An
    English edit therefore never fails this check.
    """
    problems = []
    for rel in translations(root):
        if not is_stale(rel, root):
            problems.extend(check_translation(rel, root))
    return problems


def status(root: Path = ROOT) -> tuple[list[Path], list[Path]]:
    """English pages with no translation, and translations made from an older version."""
    missing = [p for p in source_pages(root) if not (root / translation_of(p)).exists()]
    stale = [rel for rel in translations(root) if is_stale(rel, root)]
    return missing, stale


# ---------- Command line ----------

def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    command, args = argv[0], [Path(a) for a in argv[1:] if not a.startswith("--")]
    if command == "anchors":
        for rel in args:
            text = add_anchors((ROOT / source_of(rel)).read_text(encoding="utf-8"),
                               fix_bold((ROOT / rel).read_text(encoding="utf-8")))
            (ROOT / rel).write_text(text, encoding="utf-8")
        return 0
    if command == "stamp":
        for rel in args:
            path = ROOT / rel
            path.write_text(set_marker(path.read_text(encoding="utf-8"), source_of(rel),
                                       blob(source_of(rel))), encoding="utf-8")
        return 0
    if command == "check":
        if args:
            files, problems = args, [p for rel in args for p in check_translation(rel)]
        else:
            files, problems = translations(), check()
        for p in problems:
            print(p)
        print(f"{len(files)} translations, {len(problems)} problem(s).")
        return 1 if problems else 0
    if command == "status":
        missing, stale = status()
        if argv[1:] == ["--markdown"]:
            print("### zh-TW translations\n")
            print(f"{len(translations())} translated, {len(missing)} untranslated, {len(stale)} stale.\n")
            for p in missing:
                print(f"- untranslated: `{p}`")
            for p in stale:
                print(f"- stale: `{p}`")
            return 0
        for p in missing:
            print(f"untranslated: {p}")
        for p in stale:
            print(f"stale: {p} (the English page changed; update it, then run stamp)")
        print(f"{len(missing)} untranslated, {len(stale)} stale.")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
