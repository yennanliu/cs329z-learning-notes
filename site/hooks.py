"""MkDocs hooks for the wiki site (see mkdocs.yml).

The home page (README.md) gets the landing-page template, site/overrides/home.html,
and the counts of lectures, concepts and field notes it shows.

The notes use $...$ for math and also write prices such as US$0.75 or $20,000.
Without help, "US$0.75 ... US$0.045" renders as one math span. This escapes a
dollar sign followed by a digit as a literal dollar, unless the text up to the
next dollar on the line looks like LaTeX (a backslash, ^, _ or =), as in
$0 \\le r < 0.50$. Code blocks and inline code are left alone.
"""

import posixpath
import re
from pathlib import Path

from mkdocs.plugins import event_priority

FENCE = re.compile(r"^\s*(```|~~~)")
CODE_SPAN = re.compile(r"(`+)(?:.+?)\1")
CURRENCY = re.compile(r"(?<![\\$])\$(?=\d)")
LATEX_HINT = re.compile(r"[\\^_=]")


def _escape_prose(text: str) -> str:
    out, pos = [], 0
    while m := CURRENCY.search(text, pos):
        out.append(text[pos:m.start()])
        close = text.find("$", m.start() + 1)
        if close != -1 and LATEX_HINT.search(text[m.start() + 1:close]):
            out.append(text[m.start():close + 1])  # math: keep it whole
            pos = close + 1
        else:
            out.append(r"\$")
            pos = m.start() + 1
    out.append(text[pos:])
    return "".join(out)


def _escape_line(line: str) -> str:
    out, pos = [], 0
    for m in CODE_SPAN.finditer(line):
        out.append(_escape_prose(line[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_escape_prose(line[pos:]))
    return "".join(out)


# Home-page counts: which pages each one counts. Lecture guides are the
# numbered lectures (01-...); companions such as 01a-... are not counted.
COUNTED = {
    "lectures": re.compile(r"lectures/\d+-[^/]+\.md"),
    "concepts": re.compile(r"concepts/(?!README\.md)[^/]+\.md"),
    "field_notes": re.compile(r"field-notes/(?!README\.md)[^/]+\.md"),
}


TRANSLATION = re.compile(r"\.zh-TW\.md$")


def on_files(files, config):
    # Count each page once, whichever language's file the build is using.
    uris = {TRANSLATION.sub(".md", f.src_uri) for f in files.documentation_pages()}
    config.extra["counts"] = {
        key: sum(1 for uri in uris if pattern.fullmatch(uri))
        for key, pattern in COUNTED.items()
    }
    return files


H1 = re.compile(r"^# +(.+?)\s*#*\s*$", re.M)


def page_title(markdown: str) -> str | None:
    """The text of the page's first level-1 heading, without Markdown."""
    in_fence = False
    for line in markdown.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        m = None if in_fence else H1.match(line)
        if m:
            text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", m.group(1))  # links
            return re.sub(r"[`*_]", "", text).strip()
    return None


def _escape_currency(markdown: str) -> str:
    lines, in_fence = [], False
    for line in markdown.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            lines.append(line)
        elif in_fence:
            lines.append(line)
        else:
            lines.append(_escape_line(line))
    return "\n".join(lines)


# ---------- Links that only work on GitHub ----------
#
# Pages link to files the site does not publish (AGENTS.md, scripts/) and to
# their own translation (README.md <-> README.zh-TW.md). On GitHub these work;
# on the site, send the first to GitHub and the second to the page in the
# other language.

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/yennanliu/cs329z-learning-notes"
SUFFIX = ".zh-TW.md"
MD_LINK = re.compile(r"(\]\()(<?)([^)\s>]+)(>?)((?:\s+\"[^\"]*\")?\))")


def page_path(src_uri: str) -> str:
    """The site path of an English page (directory URLs)."""
    stem = src_uri[: -len(".md")]
    if stem == "README":
        return ""
    if stem.endswith("/README"):
        return stem[: -len("README")]
    return stem + "/"


def link_target(target: str, src_uri: str, published: set[str], site_url: str) -> str | None:
    """Where a link should point on the site, or None to leave it."""
    if re.match(r"^([a-z][a-z0-9+.-]*:|#|/)", target, re.I):
        return None
    path, _, fragment = target.partition("#")
    if not path:
        return None
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(src_uri), path))
    if resolved.startswith(".."):
        return None
    translation = src_uri.endswith(SUFFIX)
    own_source = src_uri[: -len(SUFFIX)] + ".md" if translation else None
    new = None
    if resolved.endswith(SUFFIX) and not translation:
        new = site_url + "zh-TW/" + page_path(resolved[: -len(SUFFIX)] + ".md")
    elif translation and resolved == own_source:
        new = site_url + page_path(resolved)
    else:
        local = ROOT / resolved
        as_page = resolved[:-3] + SUFFIX if resolved.endswith(".md") else None
        on_site = (resolved in published or as_page in published
                   or (local.is_dir() and f"{resolved}/README.md" in published))
        if not on_site and local.exists():
            new = f"{REPO}/{'tree' if local.is_dir() else 'blob'}/main/{resolved}"
    if new is None:
        return None
    return new + ("#" + fragment if fragment else "")


def _rewrite_links(markdown: str, src_uri: str, published: set[str], site_url: str) -> str:
    def fix(line: str) -> str:
        def repl(m: re.Match) -> str:
            new = link_target(m.group(3), src_uri, published, site_url)
            return m.group(0) if new is None else m.group(1) + new + m.group(5)
        # Leave inline code alone.
        parts = re.split(r"(`+[^`]*`+)", line)
        return "".join(p if p.startswith("`") else MD_LINK.sub(repl, p) for p in parts)

    lines, in_fence = [], False
    for line in markdown.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            lines.append(line)
        else:
            lines.append(line if in_fence else fix(line))
    return "\n".join(lines)


# ---------- Last updated, description ----------

_LAST_CHANGED: dict[str, str] = {}


def last_changed_dates(root: Path = ROOT) -> dict[str, str]:
    """{path: YYYY-MM-DD of the last commit that changed it}, from one git log."""
    import subprocess

    try:
        out = subprocess.run(["git", "log", "--format=%x00%cs", "--name-only", "--no-renames"],
                             cwd=root, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return {}
    dates: dict[str, str] = {}
    for entry in out.split("\0")[1:]:
        date, *names = entry.strip().split("\n")
        for name in names:
            dates.setdefault(name.strip(), date)  # newest commit comes first
    return dates


def format_date(iso: str, zh: bool) -> str:
    year, month, day = (int(x) for x in iso.split("-"))
    if zh:
        return f"{year} 年 {month} 月 {day} 日"
    months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"]
    return f"{months[month - 1]} {day}, {year}"


def page_description(markdown: str, limit: int = 160) -> str | None:
    """The page's first plain paragraph, without Markdown, for link previews."""
    in_fence = False
    for block in re.split(r"\n\s*\n", markdown):
        text = block.strip()
        if FENCE.match(text):
            in_fence = not in_fence if text.count("```") % 2 else in_fence
            continue
        if in_fence or not text or text[0] in "#<!|->[*`$" or text.startswith(("**", "<!--")):
            continue
        text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"\[([^\]]*)\]\[[^\]]*\]", r"\1", text)
        text = re.sub(r"[*_`]", "", " ".join(text.split()))
        if len(text) < 40:
            continue
        if len(text) <= limit:
            return text
        cut = text[:limit]
        cut = cut.rsplit(" ", 1)[0] if " " in cut[limit // 2:] else cut
        return cut.rstrip(" ,;:，、；：") + "…"
    return None


# ---------- Related field notes ----------
#
# Each field note names the lectures and concepts it connects to in its
# "Course connections" line. The site shows the reverse at the end of those
# lectures and concepts: the field notes that connect to them.

CONNECTIONS = re.compile(r"^\*\*(?:Course connections|課程連結)\s*[:：]\s*\*\*(.*)$", re.M)
LINK_PATH = re.compile(r"\]\(\s*<?([^)\s>#]+\.md)(?:#[^)\s>]*)?>?\s*\)")
RELATED_HEADING = {False: "Related field notes", True: "相關實務筆記"}
RELATED_INTRO = {
    False: "Field notes whose course connections include this page. They are contributors' "
           "experience and implementation studies, not course material.",
    True: "課程連結包含本頁的實務筆記。這些是貢獻者的經驗與實作研究，不是課程內容。",
}

_RELATED: dict[str, list[str]] = {}


def related_field_notes(root: Path = ROOT) -> dict[str, list[str]]:
    """{lecture or concept page: [field notes whose Course connections link to it]}."""
    related: dict[str, list[str]] = {}
    for path in sorted((root / "field-notes").glob("*.md")):
        if path.name == "README.md" or path.name.endswith(SUFFIX):
            continue
        m = CONNECTIONS.search(path.read_text(encoding="utf-8"))
        if not m:
            continue
        note = f"field-notes/{path.name}"
        for target in LINK_PATH.findall(m.group(1)):
            page = posixpath.normpath(posixpath.join("field-notes", target))
            if page.startswith(("lectures/", "concepts/")) and not page.endswith("README.md"):
                notes = related.setdefault(page, [])
                if note not in notes:
                    notes.append(note)
    return related


def related_section(src_uri: str, markdown: str, root: Path = ROOT) -> str:
    """Markdown for the related field notes of a page, or "" if it has none.

    Field notes the page already links to are left out.
    """
    zh = src_uri.endswith(SUFFIX)
    english = src_uri[: -len(SUFFIX)] + ".md" if zh else src_uri
    notes = [n for n in _RELATED.get(english, []) if posixpath.basename(n) not in markdown]
    if not notes:
        return ""
    cards = []
    for note in notes:
        path = root / note
        translated = root / (note[: -len(".md")] + SUFFIX)
        text = (translated if zh and translated.exists() else path).read_text(encoding="utf-8")
        title = page_title(text) or note
        link = posixpath.relpath(note, posixpath.dirname(english))
        card = f"-   [{title}]({link})"
        description = page_description(text, limit=80 if zh else 150)
        if description:
            card += f"\n\n    {description}"
        cards.append(card)
    return (f"\n\n## {RELATED_HEADING[zh]} {{#related-field-notes}}\n\n{RELATED_INTRO[zh]}\n\n"
            '<div class="grid cards related-notes" markdown>\n\n' + "\n\n".join(cards) + "\n\n</div>\n")


def on_config(config, **kwargs):
    _LAST_CHANGED.clear()
    _LAST_CHANGED.update(last_changed_dates())
    _RELATED.clear()
    _RELATED.update(related_field_notes())
    return config


# The labeled lines under a page's title (**Course material:**, **Reading
# time:**, **Contributor:** ...) are the page's details, not its text: group
# them in one box.
PAGE_META = re.compile(
    r"(</h1>\s*)((?:<p><strong>[^<]{1,40}?[:：]\s*</strong>(?:(?!</p>).)*</p>\s*)+)", re.S
)


def group_page_meta(html: str) -> str:
    return PAGE_META.sub(lambda m: f'{m.group(1)}<div class="page-meta">\n{m.group(2).rstrip()}\n</div>\n',
                         html, count=1)


def on_page_content(html: str, **kwargs) -> str:
    # Load images when they scroll into view.
    html = re.sub(r"<img (?![^>]*\bloading=)", '<img loading="lazy" decoding="async" ', html)
    return group_page_meta(html)


# ---------- Section catalogs ----------
#
# The README of lectures/, concepts/ and field-notes/ explains how to write
# for the section. On the site it is also where a reader lands from the tabs,
# so it opens with cards for the section's pages; the README follows.

SECTION_TITLES = {
    "lectures": {False: ("All lecture guides", "About this section"), True: ("全部課堂導讀", "關於本區")},
    "concepts": {False: ("All concepts", "About this section"), True: ("全部概念", "關於本區")},
    "field-notes": {False: ("All field notes", "About this section"), True: ("全部實務筆記", "關於本區")},
}
COMPANION_LABEL = {False: "Companion pages", True: "延伸導讀"}
READING_TIME = re.compile(r"\*\*(?:Reading time|閱讀時間)\s*[:：]\s*\*\*\s*([^.。*\n]+)")
LECTURE_FILE = re.compile(r"(\d\d)([a-z]?)-.+\.md$")


def _card(text: str, link: str, zh: bool, extra: str = "") -> str:
    title = page_title(text) or link
    card = f"-   [{title}]({link})"
    reading = READING_TIME.search(text)
    if reading:
        card += f"\n\n    <span class=\"card-meta\">{reading.group(1).strip().rstrip('，,；;')}</span>"
    description = page_description(text, limit=70 if zh else 140)
    if description:
        card += f"\n\n    {description}"
    return card + extra


def section_catalog(section: str, zh: bool, root: Path = ROOT) -> str:
    """Markdown cards for the pages of a section, in the page's language."""
    def read(name: str) -> str:
        translated = root / section / (name[: -len(".md")] + SUFFIX)
        return (translated if zh and translated.exists() else root / section / name).read_text(encoding="utf-8")

    names = sorted(p.name for p in (root / section).glob("*.md")
                   if p.name != "README.md" and not p.name.endswith(SUFFIX))
    cards = []
    if section == "lectures":
        main = [n for n in names if LECTURE_FILE.match(n) and not LECTURE_FILE.match(n).group(2)]
        for name in main:
            number = LECTURE_FILE.match(name).group(1)
            companions = [n for n in names if n.startswith(number) and n != name]
            extra = ""
            if companions:
                links = "、".join if zh else "; ".join
                extra = (f"\n\n    <span class=\"card-companions\">{COMPANION_LABEL[zh]}{'：' if zh else ':'}</span> "
                         + links(f"[{page_title(read(n)) or n}]({n})" for n in companions))
            cards.append(_card(read(name), name, zh, extra))
    else:
        cards = [_card(read(name), name, zh) for name in names]
    catalog, about = SECTION_TITLES[section][zh]
    return (f"## {catalog} {{#all-pages}}\n\n"
            '<div class="grid cards section-catalog" markdown>\n\n' + "\n\n".join(cards) + "\n\n</div>\n\n"
            f"## {about} {{#about-this-section}}\n\n")


def add_section_catalog(markdown: str, src_uri: str, root: Path = ROOT) -> str:
    section = src_uri.split("/", 1)[0]
    zh = src_uri.endswith(SUFFIX)
    m = re.search(r"^# .+\n+", markdown, re.M)
    if section not in SECTION_TITLES or not m:
        return markdown
    return markdown[: m.end()] + section_catalog(section, zh, root) + markdown[m.end():]


def on_page_markdown(markdown: str, page, config=None, files=None, **kwargs) -> str:
    markdown = _escape_currency(markdown)
    src_uri = page.file.src_uri
    zh = src_uri.endswith(SUFFIX)
    if src_uri in _LAST_CHANGED:
        page.meta.setdefault("revision_date", format_date(_LAST_CHANGED[src_uri], zh))
    if "description" not in page.meta:
        description = page_description(markdown)
        if description:
            page.meta["description"] = description
    if files is not None and config is not None:
        site_url = config["site_url"] or ""
        published = {f.src_uri for f in files}
        markdown = _rewrite_links(markdown, src_uri, published, site_url)
        if site_url and src_uri in ("README.md", "README.zh-TW.md"):
            # The README's link to the website leads back to this page on the site.
            markdown = re.sub(r" · \[[^\]]+\]\(" + re.escape(site_url) + r"\)", "", markdown, count=1)
    if src_uri.startswith(("lectures/", "concepts/")) and posixpath.basename(src_uri) not in ("README.md", "README" + SUFFIX):
        markdown = markdown.rstrip("\n") + related_section(src_uri, markdown)
    if posixpath.basename(src_uri) in ("README.md", "README" + SUFFIX) and src_uri.count("/") == 1:
        markdown = add_section_catalog(markdown, src_uri)
    if page.file.src_uri in ("README.md", "README.zh-TW.md"):
        page.meta["template"] = "home.html"
        return markdown  # the home page's title is the site name
    # MkDocs takes a page's title only from an H1 that opens the page. A
    # translation opens with its translated-from marker and the H1's English
    # anchor (site/i18n.py), so name the title here.
    if "title" not in page.meta:
        title = page_title(markdown)
        if title:
            page.meta["title"] = title
    return markdown


# ---------- One search index per language ----------
#
# The i18n plugin merges both languages into one search index, so the English
# site loads and searches the Chinese pages too (and the other way round).
# After the build, split it: English entries stay at search/, Chinese entries
# go to zh-TW/search/ with their paths relative to zh-TW/, where the Chinese
# pages look for them (site/overrides/main.html).

ZH_PREFIX = "zh-TW/"


def split_search_index(index: dict) -> tuple[dict, dict]:
    """(English index, Chinese index) from the merged one."""
    en = [d for d in index["docs"] if not d["location"].startswith(ZH_PREFIX)]
    zh = [dict(d, location=d["location"][len(ZH_PREFIX):])
          for d in index["docs"] if d["location"].startswith(ZH_PREFIX)]
    return dict(index, docs=en), dict(index, docs=zh)


@event_priority(-100)  # after the i18n plugin has written the merged index
def on_post_build(config, **kwargs):
    import json

    root = Path(config["site_dir"])
    if root.name == ZH_PREFIX.rstrip("/"):
        root = root.parent
    merged = root / "search" / "search_index.json"
    if not merged.exists():
        return
    en, zh = split_search_index(json.loads(merged.read_text(encoding="utf-8")))
    if not zh["docs"]:
        return  # not merged yet (the English build runs first)
    merged.write_text(json.dumps(en, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    target = root / ZH_PREFIX / "search" / "search_index.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(zh, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
