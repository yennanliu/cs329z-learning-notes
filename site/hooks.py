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


def on_files(files, config):
    uris = [f.src_uri for f in files.documentation_pages()]
    config.extra["counts"] = {
        key: sum(1 for uri in uris if pattern.fullmatch(uri))
        for key, pattern in COUNTED.items()
    }
    return files


def on_page_markdown(markdown: str, page, **kwargs) -> str:
    if page.file.src_uri == "README.md":
        page.meta["template"] = "home.html"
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
