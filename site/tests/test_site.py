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

    def test_agent_instructions_are_not_published(self):
        for name in ["AGENTS", "CLAUDE"]:
            self.assertFalse((SITE / name).exists())
            self.assertFalse((SITE / "zh-TW" / name).exists())


if __name__ == "__main__":
    unittest.main()
