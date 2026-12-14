"""Check document heading and required metadata structure."""
from pathlib import Path
import re
import unittest


class DocumentationTests(unittest.TestCase):
    def test_tracked_document_structure(self):
        root = Path(__file__).resolve().parents[1]
        documents = list(root.glob("*.md")) + list(root.glob("*/*.md"))
        self.assertGreaterEqual(len(documents), 15)
        for path in documents:
            with self.subTest(document=path.relative_to(root)):
                content = path.read_text(encoding="utf-8")
                self.assertRegex(content.splitlines()[0], r"^# [^|]+$")
                self.assertEqual(len(re.findall(r"(?m)^\| Last edited \| [^\n]+ \|$", content)), 1)
                self.assertEqual(len(re.findall(r"(?m)^\| Internal document revision \| rev\.\d+ \|$", content)), 1)
