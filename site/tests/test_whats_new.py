"""Tests of site/whats_new.py, the website's "What's new" page."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import whats_new  # noqa: E402


class Pages(unittest.TestCase):
    def test_lists_pages_of_the_website_only(self):
        for path in ("STUDY_GUIDE.md", "lectures/04-tool-use.md", "field-notes/x.md", "concepts/y.md",
                     "examples/react-trace/README.md"):
            self.assertTrue(whats_new.published(path), path)
        for path in ("AGENTS.md", "README.md", "lectures/README.md", "lectures/04.zh-TW.md", "site/x.md",
                     ".github/x.md", "a.py"):
            self.assertFalse(whats_new.published(path), path)


class Recent(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        for path in ("lectures/04.md", "concepts/memory.md", "INDEX.md"):
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(f"# Title of {path}\n", encoding="utf-8")

    def test_new_and_changed_pages_newest_first(self):
        changes = [  # newest first, as git log gives them
            ("2026-12-09", "M", "lectures/04.md"),
            ("2026-12-08", "M", "lectures/04.zh-TW.md"),
            ("2026-12-07", "A", "concepts/memory.md"),
            ("2026-12-06", "M", "INDEX.md"),
            ("2026-12-05", "A", "lectures/04.md"),
            ("2026-12-04", "A", "INDEX.md"),
            ("2026-12-03", "A", "concepts/gone.md"),
        ]
        new, edited = whats_new.recent(changes, self.root)
        self.assertEqual(new, [("2026-12-07", "concepts/memory.md"), ("2026-12-05", "lectures/04.md"),
                               ("2026-12-04", "INDEX.md")])
        self.assertEqual(edited, [("2026-12-09", "lectures/04.md"), ("2026-12-06", "INDEX.md")])

    def test_render_in_both_languages(self):
        new, edited = [("2026-12-07", "concepts/memory.md")], []
        en = whats_new.render(new, edited, "en", self.root)
        self.assertIn("| 2026-12-07 | [Title of concepts/memory.md](concepts/memory.md) | Concept |", en)
        self.assertIn("Nothing yet.", en)
        zh = whats_new.render(new, edited, "zh-TW", self.root)
        self.assertTrue(zh.startswith("<!-- translated-from: WHATS_NEW.md @ unknown -->"))
        self.assertIn("## 新頁面", zh)
        self.assertIn("| 概念 |", zh)

    def test_reads_the_repository_history(self):
        root = Path(whats_new.ROOT)
        if subprocess.run(["git", "rev-parse"], cwd=root, capture_output=True).returncode:
            self.skipTest("not a git checkout")
        changes = whats_new.history(root)
        self.assertTrue(changes)
        self.assertTrue(all(len(date) == 10 and status in "ADMTCU" for date, status, _ in changes[:50]))


if __name__ == "__main__":
    unittest.main()
