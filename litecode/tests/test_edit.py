import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools import edit as edit_tool


class EditFileTests(unittest.TestCase):
    def test_replaces_a_unique_string(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("def add(a, b):\n    return a - b\n")

            result = edit_tool.edit_file(
                str(root),
                "app.py",
                old_string="return a - b",
                new_string="return a + b",
            )

            self.assertIn("updated", result.lower())
            self.assertEqual(
                (root / "app.py").read_text(),
                "def add(a, b):\n    return a + b\n",
            )

    def test_errors_when_old_string_is_missing(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("hello\n")

            result = edit_tool.edit_file(
                str(root), "app.py", old_string="nope", new_string="yes"
            )

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("not found", result.lower())
            self.assertEqual((root / "app.py").read_text(), "hello\n")

    def test_errors_when_old_string_is_not_unique(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("foo\nfoo\n")

            result = edit_tool.edit_file(
                str(root), "app.py", old_string="foo", new_string="bar"
            )

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("2 times", result)
            self.assertIn("replace_all", result)
            self.assertEqual((root / "app.py").read_text(), "foo\nfoo\n")

    def test_replace_all_updates_every_occurrence(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("foo\nfoo\n")

            result = edit_tool.edit_file(
                str(root),
                "app.py",
                old_string="foo",
                new_string="bar",
                replace_all=True,
            )

            self.assertIn("updated", result.lower())
            self.assertEqual((root / "app.py").read_text(), "bar\nbar\n")

    def test_empty_old_string_creates_a_new_file(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)

            result = edit_tool.edit_file(
                str(root), "app.py", old_string="", new_string="print(1)\n"
            )

            self.assertIn("created", result.lower())
            self.assertEqual((root / "app.py").read_text(), "print(1)\n")

    def test_create_fails_if_file_already_exists(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("keep\n")

            result = edit_tool.edit_file(
                str(root), "app.py", old_string="", new_string="new\n"
            )

            self.assertTrue(result.startswith("Error:"))
            self.assertEqual((root / "app.py").read_text(), "keep\n")

    def test_rejects_identical_old_and_new(self):
        with tempfile.TemporaryDirectory() as raw:
            result = edit_tool.edit_file(
                raw, "app.py", old_string="x", new_string="x"
            )

            self.assertTrue(result.startswith("Error:"))

    def test_rejects_path_outside_working_directory(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "work"
            root.mkdir()

            result = edit_tool.edit_file(
                str(root), "../escape.py", old_string="", new_string="nope\n"
            )

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("outside", result.lower())
            self.assertFalse((Path(raw) / "escape.py").exists())


if __name__ == "__main__":
    unittest.main()
