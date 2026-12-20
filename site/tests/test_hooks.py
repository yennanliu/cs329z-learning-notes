"""Tests for site/hooks.py: dollar signs, the home page, and note counts."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import hooks  # noqa: E402


def render(markdown, src_uri="concepts/x.md"):
    page = SimpleNamespace(file=SimpleNamespace(src_uri=src_uri), meta={})
    return hooks.on_page_markdown(markdown, page=page), page


class Currency(unittest.TestCase):
    def test_escapes_prices(self):
        out, _ = render("about US$0.75, and US$0.045 per scan; $20,000 total")
        self.assertEqual(out, r"about US\$0.75, and US\$0.045 per scan; \$20,000 total")

    def test_keeps_math(self):
        for math in ["$z_i$ and $p_i$", r"| $0 \le r < 0.50$ |", "$$\np_i = 1\n$$", "$x^2$"]:
            self.assertEqual(render(math)[0], math)

    def test_keeps_code(self):
        for code in ["`$80 * 1.25` costs", "```\necho $1\n```", "~~~\n$5\n~~~"]:
            self.assertEqual(render(code)[0], code)
        self.assertEqual(render("`$1` costs $2")[0], r"`$1` costs \$2")

    def test_leaves_escaped_dollars(self):
        self.assertEqual(render(r"\$5")[0], r"\$5")

    def test_works_the_same_in_chinese(self):
        self.assertEqual(render("約 US$0.75，另一次約 US$0.045")[0], r"約 US\$0.75，另一次約 US\$0.045")


class HomePage(unittest.TestCase):
    def test_both_readmes_get_the_landing_page(self):
        for uri in ["README.md", "README.zh-TW.md"]:
            self.assertEqual(render("# Home", uri)[1].meta.get("template"), "home.html")

    def test_other_pages_keep_the_default_template(self):
        for uri in ["lectures/README.md", "INDEX.md", "concepts/README.zh-TW.md"]:
            self.assertNotIn("template", render("# Page", uri)[1].meta)


class Titles(unittest.TestCase):
    def test_title_comes_from_the_first_h1_even_after_a_marker_and_anchor(self):
        md = '<!-- translated-from: a.md @ x -->\n<a id="tool-use"></a>\n\n# 第 4 講：工具使用\n\n## 小節'
        self.assertEqual(render(md)[1].meta["title"], "第 4 講：工具使用")

    def test_title_drops_markdown(self):
        self.assertEqual(hooks.page_title("# Use `grep` with [care](x.md) and *speed*"),
                         "Use grep with care and speed")

    def test_ignores_code_blocks_and_keeps_a_given_title(self):
        self.assertEqual(hooks.page_title("```\n# comment\n```\n# Real"), "Real")
        page = SimpleNamespace(file=SimpleNamespace(src_uri="x.md"), meta={"title": "Given"})
        hooks.on_page_markdown("# Other", page=page)
        self.assertEqual(page.meta["title"], "Given")


class Counts(unittest.TestCase):
    def count(self, uris):
        files = SimpleNamespace(documentation_pages=lambda: [SimpleNamespace(src_uri=u) for u in uris])
        config = SimpleNamespace(extra={})
        hooks.on_files(files, config)
        return config.extra["counts"]

    def test_counts_numbered_lectures_concepts_and_field_notes(self):
        counts = self.count([
            "lectures/README.md", "lectures/01-intro.md", "lectures/01a-companion.md",
            "lectures/02-llms.md", "concepts/README.md", "concepts/a.md",
            "field-notes/README.md", "field-notes/b.md", "field-notes/c.md", "INDEX.md",
        ])
        self.assertEqual(counts, {"lectures": 2, "concepts": 1, "field_notes": 2})

    def test_a_translated_page_counts_once(self):
        counts = self.count(["concepts/a.md", "concepts/a.zh-TW.md", "lectures/01-intro.zh-TW.md"])
        self.assertEqual(counts, {"lectures": 1, "concepts": 1, "field_notes": 0})


if __name__ == "__main__":
    unittest.main()
