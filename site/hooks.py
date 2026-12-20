"""MkDocs hooks for the wiki site (see mkdocs.yml).

The home page (README.md) gets the landing-page template, site/overrides/home.html,
and the counts of lectures, concepts and field notes it shows.

The notes use $...$ for math and also write prices such as US$0.75 or $20,000.
Without help, "US$0.75 ... US$0.045" renders as one math span. This escapes a
dollar sign followed by a digit as a literal dollar, unless the text up to the
next dollar on the line looks like LaTeX (a backslash, ^, _ or =), as in
$0 \\le r < 0.50$. Code blocks and inline code are left alone.
"""

import re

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


def on_page_markdown(markdown: str, page, **kwargs) -> str:
    markdown = _escape_currency(markdown)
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
