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


class Links(unittest.TestCase):
    SITE = "https://example.org/wiki/"
    PUBLISHED = {"README.md", "INDEX.md", "lectures/04-tool-use.md", "examples/first-agent/README.md",
                 "LICENSE"}

    def target(self, link, src="INDEX.md", published=None):
        return hooks.link_target(link, src, published or self.PUBLISHED, self.SITE)

    def test_leaves_published_pages_and_external_links(self):
        for link in ["lectures/04-tool-use.md#tools", "LICENSE", "https://x.org/a.md",
                     "#section", "examples/first-agent/", "mailto:a@b.c"]:
            self.assertIsNone(self.target(link), link)

    def test_sends_unpublished_repository_files_to_github(self):
        self.assertEqual(self.target("AGENTS.md"),
                         "https://github.com/yennanliu/cs329z-learning-notes/blob/main/AGENTS.md")
        self.assertEqual(self.target("scripts"),
                         "https://github.com/yennanliu/cs329z-learning-notes/tree/main/scripts")
        self.assertEqual(self.target("../AGENTS.md#rules", src="lectures/04-tool-use.md"),
                         "https://github.com/yennanliu/cs329z-learning-notes/blob/main/AGENTS.md#rules")

    def test_language_links_go_to_the_page_in_the_other_language(self):
        self.assertEqual(self.target("README.zh-TW.md", src="README.md"), self.SITE + "zh-TW/")
        self.assertEqual(self.target("README.md", src="README.zh-TW.md"), self.SITE)
        self.assertEqual(self.target("04-tool-use.zh-TW.md", src="lectures/04-tool-use.md"),
                         self.SITE + "zh-TW/lectures/04-tool-use/")

    def test_a_translation_keeps_links_to_other_english_pages(self):
        # The i18n plugin points them at the translated pages itself.
        published = {"INDEX.zh-TW.md", "lectures/04-tool-use.zh-TW.md"}
        self.assertIsNone(self.target("lectures/04-tool-use.md", src="INDEX.zh-TW.md", published=published))

    def test_leaves_links_in_code(self):
        page = SimpleNamespace(file=SimpleNamespace(src_uri="INDEX.md"), meta={})
        md = "See `[a](AGENTS.md)`.\n```\n[b](AGENTS.md)\n```\n[c](AGENTS.md)"
        files = [SimpleNamespace(src_uri=u) for u in self.PUBLISHED]
        out = hooks.on_page_markdown(md, page=page, config={"site_url": self.SITE}, files=files)
        self.assertIn("`[a](AGENTS.md)`", out)
        self.assertIn("\n[b](AGENTS.md)\n", out)
        self.assertIn("[c](https://github.com/yennanliu/cs329z-learning-notes/blob/main/AGENTS.md)", out)


class SearchIndex(unittest.TestCase):
    def test_splits_the_merged_index_by_language(self):
        merged = {"config": {"lang": ["en", "zh"]}, "docs": [
            {"location": "lectures/04-tool-use/", "title": "Tool use"},
            {"location": "zh-TW/lectures/04-tool-use/#x", "title": "工具使用"},
        ]}
        en, zh = hooks.split_search_index(merged)
        self.assertEqual([d["location"] for d in en["docs"]], ["lectures/04-tool-use/"])
        self.assertEqual([d["location"] for d in zh["docs"]], ["lectures/04-tool-use/#x"])
        self.assertEqual(zh["config"], merged["config"])


class PageDetails(unittest.TestCase):
    def test_dates_in_each_language(self):
        self.assertEqual(hooks.format_date("2026-12-08", zh=False), "December 8, 2026")
        self.assertEqual(hooks.format_date("2026-12-08", zh=True), "2026 年 12 月 8 日")

    def test_last_changed_dates_come_from_git(self):
        dates = hooks.last_changed_dates()
        self.assertRegex(dates.get("README.md", ""), r"^\d{4}-\d{2}-\d{2}$")

    def test_description_is_the_first_plain_paragraph(self):
        md = ("# Title\n\n**Course material:** [slides](x.pdf)\n\n<a id=\"x\"></a>\n\n"
              "This note covers [five parts](y.md): why *tools* help, and how `models` call them.\n\n## Part")
        self.assertEqual(hooks.page_description(md),
                         "This note covers five parts: why tools help, and how models call them.")

    def test_long_descriptions_are_cut_at_a_word(self):
        text = hooks.page_description("# T\n\n" + "word " * 60)
        self.assertLessEqual(len(text), 161)
        self.assertTrue(text.endswith("word…"))

    def test_images_load_lazily(self):
        html = '<p><img src="a.png" alt="A"><img loading="eager" src="b.png"></p>'
        out = hooks.on_page_content(html)
        self.assertIn('<img loading="lazy" decoding="async" src="a.png"', out)
        self.assertIn('<img loading="eager" src="b.png">', out)

    def test_readme_drops_its_link_to_the_website_on_the_website(self):
        page = SimpleNamespace(file=SimpleNamespace(src_uri="README.md"), meta={})
        md = "**English** · [繁體中文](README.zh-TW.md) · [Read on the website](https://x.org/w/)\n"
        out = hooks.on_page_markdown(md, page=page, config={"site_url": "https://x.org/w/"},
                                     files=[SimpleNamespace(src_uri="README.md")])
        self.assertNotIn("Read on the website", out)
        self.assertIn("[繁體中文](https://x.org/w/zh-TW/)", out)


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
