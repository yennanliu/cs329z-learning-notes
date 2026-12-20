"""Tests for site/i18n.py: the rules a zh-TW translation must follow."""

import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import i18n  # noqa: E402

ENGLISH = textwrap.dedent("""\
    # Tool use

    Read [the loop](../lectures/01-intro.md#the-agent-loop) first.

    ## Picking a tool

    ```python
    # Not a heading: inside a code block.
    ```

    ## Picking a tool

    ![A diagram](../resources/tools.png)

    ### `call()` and *results*
    """)

CHINESE = textwrap.dedent("""\
    <!-- translated-from: concepts/tool-use.md @ unknown -->
    # 工具使用

    先讀[迴圈](../lectures/01-intro.md#the-agent-loop)。

    ## 選擇工具

    ```python
    # Not a heading: inside a code block.
    ```

    ## 選擇工具

    ![示意圖](../resources/tools.png)

    ### `call()` 與*結果*
    """)


class PageNames(unittest.TestCase):
    def test_translation_sits_next_to_its_english_page(self):
        self.assertEqual(i18n.translation_of(Path("lectures/04-tool-use.md")),
                         Path("lectures/04-tool-use.zh-TW.md"))
        self.assertEqual(i18n.source_of(Path("lectures/04-tool-use.zh-TW.md")),
                         Path("lectures/04-tool-use.md"))
        self.assertTrue(i18n.is_translation(Path("README.zh-TW.md")))
        self.assertFalse(i18n.is_translation(Path("README.md")))


class Headings(unittest.TestCase):
    def test_skips_code_blocks(self):
        found = i18n.headings(ENGLISH)
        self.assertEqual([h.level for h in found], [1, 2, 2, 3])
        self.assertEqual(found[1].text, "Picking a tool")

    def test_closing_hashes_are_not_part_of_the_text(self):
        self.assertEqual(i18n.headings("## Title ##")[0].text, "Title")

    def test_tilde_fences_and_longer_fences(self):
        text = "~~~\n# no\n~~~\n````\n```\n# no\n````\n# yes"
        self.assertEqual([h.text for h in i18n.headings(text)], ["yes"])

    def test_ids_match_github_style_slugs_and_are_unique(self):
        self.assertEqual(i18n.heading_ids(ENGLISH),
                         ["tool-use", "picking-a-tool", "picking-a-tool_1", "call-and-results"])

    def test_ids_keep_non_ascii_letters(self):
        self.assertEqual(i18n.heading_ids("## τ-bench: did it work?"), ["τ-bench-did-it-work"])


class Anchors(unittest.TestCase):
    def test_puts_the_english_id_before_each_translated_heading(self):
        out = i18n.add_anchors(ENGLISH, CHINESE)
        lines = out.split("\n")
        for anchor_id, text in [("tool-use", "# 工具使用"), ("picking-a-tool_1", "## 選擇工具"),
                                ("call-and-results", "### `call()` 與*結果*")]:
            self.assertIn(f'<a id="{anchor_id}"></a>', lines)
        # The marker stays the first line.
        self.assertTrue(lines[0].startswith("<!-- translated-from:"))
        # The anchor sits just above its heading, with one blank line.
        i = lines.index('<a id="call-and-results"></a>')
        self.assertEqual(lines[i + 2], "### `call()` 與*結果*")

    def test_running_twice_changes_nothing(self):
        once = i18n.add_anchors(ENGLISH, CHINESE)
        self.assertEqual(i18n.add_anchors(ENGLISH, once), once)

    def test_keeps_an_anchor_written_by_hand(self):
        by_hand = CHINESE.replace("# 工具使用", '<a id="start-here"></a>\n<a id="tool-use"></a>\n\n# 工具使用')
        out = i18n.add_anchors(ENGLISH, by_hand)
        self.assertEqual(out.count('<a id="tool-use"></a>'), 1)
        self.assertIn('<a id="start-here"></a>', out)

    def test_refuses_when_headings_differ(self):
        with self.assertRaises(ValueError):
            i18n.add_anchors(ENGLISH, CHINESE.replace("### `call()` 與*結果*", "結果"))


class Markers(unittest.TestCase):
    def test_reads_and_replaces_the_marker(self):
        self.assertEqual(i18n.read_marker(CHINESE), ("concepts/tool-use.md", "unknown"))
        stamped = i18n.set_marker(CHINESE, Path("concepts/tool-use.md"), "a" * 40)
        self.assertEqual(i18n.read_marker(stamped), ("concepts/tool-use.md", "a" * 40))
        self.assertEqual(stamped.split("\n")[1:], CHINESE.split("\n")[1:])

    def test_adds_a_marker_when_there_is_none(self):
        self.assertEqual(i18n.read_marker("# Title"), None)
        added = i18n.set_marker("# Title", Path("x.md"), "b" * 40)
        self.assertEqual(added, f"<!-- translated-from: x.md @ {'b' * 40} -->\n# Title")


class Bold(unittest.TestCase):
    def test_finds_bold_that_github_would_not_render(self):
        self.assertEqual(i18n.unrendered_bold("**閱讀時間：**約 20 分鐘"), [1])
        self.assertEqual(i18n.unrendered_bold("見**「代理人」**一節"), [1])

    def test_accepts_bold_that_renders(self):
        for ok in ["**閱讀時間：** 約 20 分鐘", "**粗體**文字", "**Reading time:** about",
                   "`**x：**y` in code", "```\n**x：**y\n```", "（**粗體**）"]:
            self.assertEqual(i18n.unrendered_bold(ok), [], ok)

    def test_fix_adds_the_missing_spaces(self):
        self.assertEqual(i18n.fix_bold("**閱讀時間：**約；見**「代理人」**一節"),
                         "**閱讀時間：** 約；見 **「代理人」** 一節")
        fixed = i18n.fix_bold("**甲：**乙")
        self.assertEqual(i18n.fix_bold(fixed), fixed)


class Links(unittest.TestCase):
    def test_finds_links_and_images_but_not_code(self):
        text = "[a](x.md#s) ![b](img.png \"T\") `[c](code.md)`\n```\n[d](fenced.md)\n```"
        self.assertEqual(i18n.link_targets(text), ["x.md#s", "img.png"])


class Checks(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "concepts").mkdir()
        (self.root / "concepts/tool-use.md").write_text(ENGLISH, encoding="utf-8")

    def write(self, text, name="concepts/tool-use.zh-TW.md"):
        (self.root / name).write_text(text, encoding="utf-8")
        return Path(name)

    def problems(self, text):
        return i18n.check_translation(self.write(text), self.root)

    def test_a_faithful_translation_passes(self):
        self.assertEqual(self.problems(i18n.add_anchors(ENGLISH, CHINESE)), [])

    def test_reports_missing_anchors(self):
        self.assertIn("missing heading anchors", " ".join(self.problems(CHINESE)))

    def test_reports_a_dropped_heading(self):
        text = i18n.add_anchors(ENGLISH, CHINESE).replace("### `call()` 與*結果*", "結果")
        self.assertIn("headings", " ".join(self.problems(text)))

    def test_reports_a_changed_heading_level(self):
        text = i18n.add_anchors(ENGLISH, CHINESE).replace("### `call()`", "#### `call()`")
        self.assertIn("levels", " ".join(self.problems(text)))

    def test_reports_a_dropped_or_changed_link(self):
        text = i18n.add_anchors(ENGLISH, CHINESE).replace("01-intro.md#the-agent-loop", "01-intro.zh-TW.md")
        self.assertIn("../lectures/01-intro.md#the-agent-loop", " ".join(self.problems(text)))

    def test_allows_language_links_between_a_page_and_its_translation(self):
        english = ENGLISH + "\n[繁體中文](tool-use.zh-TW.md)\n"
        (self.root / "concepts/tool-use.md").write_text(english, encoding="utf-8")
        chinese = i18n.add_anchors(english, CHINESE) + "\n[English](tool-use.md)\n"
        self.assertEqual(self.problems(chinese), [])

    def test_reports_a_missing_or_wrong_marker(self):
        anchored = i18n.add_anchors(ENGLISH, CHINESE)
        self.assertIn("first line", " ".join(self.problems(anchored.split("\n", 1)[1])))
        wrong = anchored.replace("concepts/tool-use.md @", "concepts/other.md @")
        self.assertIn("marker names concepts/other.md", " ".join(self.problems(wrong)))

    def test_reports_a_translation_without_an_english_page(self):
        rel = self.write(CHINESE, "concepts/orphan.zh-TW.md")
        self.assertIn("no English page", " ".join(i18n.check_translation(rel, self.root)))


class Status(unittest.TestCase):
    def test_lists_untranslated_and_stale_pages(self):
        root = Path(tempfile.mkdtemp())
        for name in ["a.md", "b.md", "AGENTS.md"]:
            (root / name).write_text(f"# {name}\n", encoding="utf-8")
        (root / ".github").mkdir()
        (root / ".github/template.md").write_text("# Not a page\n", encoding="utf-8")
        blob = i18n.blob(Path("a.md"), root)
        (root / "a.zh-TW.md").write_text(i18n.marker_line(Path("a.md"), blob) + "\n# 甲\n", encoding="utf-8")

        self.assertEqual(i18n.source_pages(root), [Path("a.md"), Path("b.md")])
        missing, stale = i18n.status(root)
        self.assertEqual((missing, stale), ([Path("b.md")], []))

        (root / "a.md").write_text("# a.md, changed\n", encoding="utf-8")
        self.assertEqual(i18n.status(root)[1], [Path("a.zh-TW.md")])

    def test_blob_is_the_git_blob_id(self):
        root = Path(tempfile.mkdtemp())
        (root / "a.md").write_text("hello\n", encoding="utf-8")
        expected = subprocess.run(["git", "hash-object", str(root / "a.md")],
                                  capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(i18n.blob(Path("a.md"), root), expected)


class StaleTranslations(unittest.TestCase):
    def test_a_stale_translation_is_reported_not_failed(self):
        root = Path(tempfile.mkdtemp())
        (root / "a.md").write_text(ENGLISH, encoding="utf-8")
        text = i18n.set_marker(i18n.add_anchors(ENGLISH, CHINESE), Path("a.md"), i18n.blob(Path("a.md"), root))
        (root / "a.zh-TW.md").write_text(text, encoding="utf-8")
        self.assertEqual(i18n.check(root), [])

        # An English edit that adds a heading: the translation is now stale.
        (root / "a.md").write_text(ENGLISH + "\n## New section\n", encoding="utf-8")
        self.assertEqual(i18n.check(root), [])
        self.assertEqual(i18n.status(root)[1], [Path("a.zh-TW.md")])
        # Checked by name, its differences still show.
        self.assertTrue(i18n.check_translation(Path("a.zh-TW.md"), root))


class LinkTitles(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "concepts").mkdir()
        (self.root / "lectures").mkdir()
        pages = {
            "concepts/memory.md": "# Agent memory\n",
            "concepts/memory.zh-TW.md": "<!-- translated-from: concepts/memory.md @ unknown -->\n# 代理人記憶\n",
            "lectures/07.md": ("# Lecture 7\n\nSee [Agent memory](../concepts/memory.md#types), "
                               "or [what memory is](../concepts/memory.md). `[Agent memory](x.md)`\n"),
            "lectures/07.zh-TW.md": ("<!-- translated-from: lectures/07.md @ unknown -->\n# 第 7 講\n\n"
                                     "見[代理的記憶](../concepts/memory.md#types)，"
                                     "或[記憶是什麼](../concepts/memory.md)。`[Agent memory](x.md)`\n"),
        }
        for name, text in pages.items():
            (self.root / name).write_text(text, encoding="utf-8")
        self.rel = Path("lectures/07.zh-TW.md")

    def test_finds_a_link_by_title_with_another_title(self):
        fixes = i18n.title_link_fixes(self.rel, self.root)
        self.assertEqual([(f.text, f.target, title) for f, title in fixes],
                         [("代理的記憶", "concepts/memory.md", "代理人記憶")])
        self.assertIn("run link-titles", " ".join(i18n.check_translation(self.rel, self.root)))

    def test_fix_uses_the_linked_page_title_and_keeps_the_rest(self):
        self.assertEqual(i18n.fix_title_links(self.rel, self.root), 1)
        text = (self.root / self.rel).read_text(encoding="utf-8")
        self.assertIn("見[代理人記憶](../concepts/memory.md#types)，或[記憶是什麼](../concepts/memory.md)", text)
        self.assertEqual(i18n.title_link_fixes(self.rel, self.root), [])

    def test_leaves_links_alone_when_the_pages_link_a_different_number_of_times(self):
        path = self.root / self.rel
        path.write_text(path.read_text(encoding="utf-8").replace("，或[記憶是什麼](../concepts/memory.md)", ""),
                        encoding="utf-8")
        self.assertEqual(i18n.title_link_fixes(self.rel, self.root), [])


class Terms(unittest.TestCase):
    TERMS = [i18n.Term("artifact", "產出物", ["成品", "產物"], allow=["副產物"]),
             i18n.Term("workflow", "工作流程", ["工作流"], allow=["工作流程"])]

    def variants(self, english, chinese):
        return [(line, variant) for line, variant, _ in i18n.term_variants(english, chinese, self.TERMS)]

    def test_reports_variants_where_the_english_page_uses_the_term(self):
        self.assertEqual(self.variants("Save the artifacts.", "# 標題\n存下成品與產物。"),
                         [(2, "成品"), (2, "產物")])

    def test_ignores_pages_without_the_term(self):
        self.assertEqual(self.variants("Save the file.", "存下成品。"), [])
        self.assertEqual(self.variants("artifactual", "成品"), [])

    def test_ignores_allowed_words_and_code(self):
        self.assertEqual(self.variants("An artifact and a workflow.", "副產物，工作流程，`成品`"), [])
        self.assertEqual(self.variants("A workflow.", "工作流與工作流程"), [(1, "工作流")])

    def test_the_term_list_loads(self):
        terms = {t.en: t for t in i18n.load_terms()}
        self.assertEqual(terms["artifact"].zh, "產出物")
        for term in terms.values():
            self.assertNotIn(term.zh, term.variants)


class Repository(unittest.TestCase):
    """The repository's own translations."""

    def test_translations_keep_their_english_page_structure(self):
        self.assertEqual(i18n.check(), [], "run: python3 site/i18n.py check")


if __name__ == "__main__":
    unittest.main()
