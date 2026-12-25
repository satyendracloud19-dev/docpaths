import tempfile
import unittest
from pathlib import Path

from docpaths import check


class LinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()

    def scan(self, text):
        (self.docs / "index.md").write_text(text, encoding="utf-8")
        return list(check(self.root))

    def test_suggestion(self):
        (self.docs / "guide.md").touch()
        issue, = self.scan("# Start\n[Guide](gude.md)")
        self.assertEqual((issue["line"], issue["suggestion"]), (2, "guide.md"))

    def test_spaces_and_fragment(self):
        (self.root / "a b.md").touch()
        self.assertFalse(self.scan("[A](../a%20b.md#top) [B](<../a b.md>)"))

    def test_examples_and_remote(self):
        self.assertFalse(self.scan("~~~\n[x](demo)\n~~~\n`[x](demo)` [a](https://example.org) [b](#id)"))

    def test_missing_image(self):
        self.assertEqual(self.scan("![Logo](img/logo.png)")[0]["reason"], "missing")

    def test_escape(self):
        self.assertEqual(self.scan("[x](../../other)")[0]["reason"], "outside root")
