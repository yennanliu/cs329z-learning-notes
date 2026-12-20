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


def on_config(config, **kwargs):
    _LAST_CHANGED.clear()
    _LAST_CHANGED.update(last_changed_dates())
    return config


def on_page_content(html: str, **kwargs) -> str:
    # Load images when they scroll into view.
    return re.sub(r"<img (?![^>]*\bloading=)", '<img loading="lazy" decoding="async" ', html)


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
