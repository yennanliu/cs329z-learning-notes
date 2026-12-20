"""Tests of the built website: both languages, the language toggle, anchors.

They read a site already built by site/build.sh, named by SITE_DIR:
    site/build.sh && SITE_DIR=_site python3 -m unittest discover -s site/tests
Without SITE_DIR they are skipped. CI runs them after the build.
"""

import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import i18n  # noqa: E402

# The site's address and its path (/cs329z-learning-notes/), from mkdocs.yml.
SITE_URL = re.search(r"^site_url:\s*(\S+)", (i18n.ROOT / "mkdocs.yml").read_text(), re.M).group(1)
SITE_PATH = "/" + SITE_URL.split("://", 1)[1].split("/", 1)[1]

SITE = Path(os.environ["SITE_DIR"]) if os.environ.get("SITE_DIR") else None
CJK = re.compile(r"[\u4e00-\u9fff]")


def page(path: str) -> str:
    return (SITE / path / "index.html").read_text(encoding="utf-8")


def toggle(html: str) -> tuple[str, str]:
    """The language toggle's link and target language."""
    m = re.search(r'class="lang-toggle__link" href="([^"]+)" hreflang="([^"]+)"', html)
    assert m, "no language toggle on the page"
    return m.group(1), m.group(2)


@unittest.skipUnless(SITE, "set SITE_DIR to a site built by site/build.sh")
class BuiltSite(unittest.TestCase):
    def test_both_languages_are_built(self):
        self.assertIn('<html lang="en"', page("."))
        self.assertIn('<html lang="zh-TW"', page("zh-TW"))

    def test_toggle_goes_to_the_same_page_in_the_other_language(self):
        self.assertEqual(toggle(page("lectures/04-tool-use")),
                         ("../../zh-TW/lectures/04-tool-use/", "zh-TW"))
        self.assertEqual(toggle(page("zh-TW/lectures/04-tool-use")),
                         ("../../../lectures/04-tool-use/", "en"))

    def test_toggle_on_every_page_leads_to_a_built_page(self):
        for html_file in list(SITE.glob("lectures/*/index.html")) + list(SITE.glob("zh-TW/concepts/*/index.html")):
            link, _ = toggle(html_file.read_text(encoding="utf-8"))
            target = (html_file.parent / link).resolve() / "index.html"
            self.assertTrue(target.exists(), f"{html_file}: toggle points to missing {link}")

    def test_translated_pages_are_shown_in_chinese(self):
        for rel in i18n.translations():
            if rel.name.startswith("README") and rel.parent == Path("."):
                url = Path("zh-TW")
            elif rel.name == "README.zh-TW.md":
                url = Path("zh-TW") / rel.parent
            else:
                url = Path("zh-TW") / str(i18n.source_of(rel))[: -len(".md")]
            text = re.sub(r"<[^>]+>", "", page(str(url)))
            self.assertGreater(len(CJK.findall(text)), 20, f"{url} is not in Chinese")

    def test_english_section_links_land_on_translated_pages(self):
        # README links to this section of Lecture 1; the anchor must exist in both languages.
        anchor = 'id="the-agent-loop-and-its-components"'
        self.assertIn(anchor, page("lectures/01-introduction-to-agentic-systems"))
        self.assertIn(anchor, page("zh-TW/lectures/01-introduction-to-agentic-systems"))

    def test_chinese_pages_link_to_chinese_pages(self):
        html = page("zh-TW")
        self.assertIn('href="lectures/01-introduction-to-agentic-systems/#the-agent-loop-and-its-components"', html)

    def test_translated_pages_have_their_chinese_title(self):
        self.assertIn("<title>第 4 講", page("zh-TW/lectures/04-tool-use"))

    def test_home_page_is_localized(self):
        self.assertIn("Unofficial community notes", page("."))
        self.assertIn("非官方社群筆記", page("zh-TW"))
        self.assertIn("份課堂導讀", page("zh-TW"))

    def test_internal_links_lead_to_built_pages(self):
        broken = []
        for html_file in SITE.rglob("*.html"):
            html = html_file.read_text(encoding="utf-8")
            for href in re.findall(r'href="([^"#?]+)[^"]*"', html):
                if re.match(r"^[a-z][a-z0-9+.-]*:|^//", href, re.I) and not href.startswith(SITE_URL):
                    continue
                if href.startswith(SITE_URL):
                    href = SITE_PATH + href[len(SITE_URL):]
                if href.startswith("/"):
                    if not href.startswith(SITE_PATH):
                        continue
                    target = SITE / href[len(SITE_PATH):]
                else:
                    target = (html_file.parent / href).resolve()
                if not (target.is_file() or (target / "index.html").is_file()):
                    broken.append(f"{html_file.relative_to(SITE)} -> {href}")
        self.assertEqual(broken[:20], [], f"{len(broken)} broken internal links")

    def test_mermaid_diagrams_are_drawn(self):
        html = page("field-notes/pdf-document-extraction")
        self.assertIn('<pre class="mermaid">', html)
        self.assertNotIn("language-mermaid", html)

    def test_not_found_page_speaks_both_languages(self):
        html = (SITE / "404.html").read_text(encoding="utf-8")
        self.assertIn("Page not found", html)
        self.assertIn("找不到頁面", html)

    def test_language_links_in_readme_go_to_the_other_site(self):
        self.assertRegex(page("."), r'href="https://[^"]+/zh-TW/"[^>]*>繁體中文')
        self.assertRegex(page("zh-TW"), r'href="https://[^"]+/cs329z-learning-notes/"[^>]*>English')

    def test_each_language_has_its_own_search_index(self):
        import json
        en = json.loads((SITE / "search/search_index.json").read_text(encoding="utf-8"))["docs"]
        zh = json.loads((SITE / "zh-TW/search/search_index.json").read_text(encoding="utf-8"))["docs"]
        self.assertTrue(en and zh)
        self.assertFalse([d for d in en if d["location"].startswith("zh-TW/")])
        self.assertTrue(all(CJK.search(d["title"] + d["text"]) for d in zh[:50]))
        # Chinese pages load the Chinese index, through their base.
        self.assertIn('"/zh-TW/"', page("zh-TW/lectures/04-tool-use"))
        self.assertNotIn('"/zh-TW/"', page("lectures/04-tool-use"))
        # Chinese words are split with zero-width spaces; search splits on them.
        self.assertIn("\\u200b", (SITE / "zh-TW/search/search_index.json").read_text(encoding="utf-8")[:300])

    def test_link_previews(self):
        html = page("zh-TW/lectures/04-tool-use")
        self.assertIn('<meta property="og:title" content="第 4 講', html)
        self.assertRegex(html, r'<meta property="og:url" content="https://[^"]+/zh-TW/lectures/04-tool-use/"')
        self.assertIn('<meta property="og:locale" content="zh_TW"', html)
        self.assertTrue((SITE / "assets/social.png").exists())
        self.assertRegex(page("lectures/04-tool-use"), r'<meta name="description" content="This note covers')

    def test_pages_show_when_they_last_changed(self):
        self.assertRegex(page("lectures/04-tool-use"), r'class="md-source-file"')
        self.assertRegex(page("zh-TW/lectures/04-tool-use"), r"\d{4} 年 \d{1,2} 月 \d{1,2} 日")

    def test_images_load_lazily(self):
        html = page("lectures/18-coding-and-software-agents")
        figures = re.findall(r"<img [^>]*>", html.split('class="md-content"', 1)[1])
        self.assertTrue(figures)
        self.assertTrue(all('loading="lazy"' in img for img in figures))

    def test_home_page_has_no_link_to_itself(self):
        self.assertNotIn("Read on the website", page("."))
        self.assertNotIn("網站版", page("zh-TW"))

    def test_section_pages_open_with_their_catalog(self):
        html = page("zh-TW/lectures")
        self.assertIn('id="all-pages"', html)
        self.assertIn("section-catalog", html)
        self.assertIn('href="04-tool-use/"', html)
        self.assertIn('id="all-pages"', page("concepts"))
        self.assertIn('id="all-pages"', page("field-notes"))

    def test_page_details_are_grouped(self):
        self.assertIn('<div class="page-meta">', page("lectures/04-tool-use"))
        self.assertIn('<div class="page-meta">', page("zh-TW/field-notes/agent-built-code-cost-case-study"))

    def test_whats_new_in_both_languages(self):
        self.assertIn("New pages", page("WHATS_NEW"))
        self.assertIn("新頁面", page("zh-TW/WHATS_NEW"))

    def test_lectures_and_concepts_show_related_field_notes(self):
        html = page("zh-TW/concepts/context-engineering")
        self.assertIn('id="related-field-notes"', html)
        self.assertIn('href="../../field-notes/', html.split('id="related-field-notes"', 1)[1])
        self.assertIn('id="related-field-notes"', page("lectures/06-agent-design-patterns-and-scaffolds"))

    def test_reader_script_is_loaded(self):
        self.assertIn("javascripts/reader.js", page("lectures/04-tool-use"))
        self.assertTrue((SITE / "javascripts/reader.js").exists())

    def test_agent_instructions_are_not_published(self):
        for name in ["AGENTS", "CLAUDE"]:
            self.assertFalse((SITE / name).exists())
            self.assertFalse((SITE / "zh-TW" / name).exists())


if __name__ == "__main__":
    unittest.main()
