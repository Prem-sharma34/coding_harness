import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools import read as read_tool


class ReadFileTests(unittest.TestCase):
    def test_prefixes_lines_and_marks_eof(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("alpha\nbeta\n")

            result = read_tool.read_file(str(root), "app.py")

            self.assertIn("1: alpha", result)
            self.assertIn("2: beta", result)
            self.assertIn("EOF", result)

    def test_limit_tells_the_model_the_next_offset(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("a\nb\nc\nd\n")

            result = read_tool.read_file(str(root), "app.py", offset=1, limit=2)

            self.assertIn("1: a", result)
            self.assertIn("2: b", result)
            self.assertNotIn("3: c", result)
            self.assertIn("Use offset=3", result)

    def test_offset_past_eof_reports_line_count(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("a\nb\nc\n")

            result = read_tool.read_file(str(root), "app.py", offset=10)

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("10", result)
            self.assertIn("3 lines", result)

    def test_refuses_directories(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "pkg").mkdir()

            result = read_tool.read_file(str(root), "pkg")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("directory", result.lower())

    def test_refuses_binary_files(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "blob.bin").write_bytes(b"hello\x00world")

            result = read_tool.read_file(str(root), "blob.bin")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("binary", result.lower())

    def test_missing_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as raw:
            result = read_tool.read_file(raw, "nope.py")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("not found", result.lower())

    def test_rejects_path_outside_working_directory(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "work"
            root.mkdir()

            result = read_tool.read_file(str(root), "..")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("outside", result.lower())


if __name__ == "__main__":
    unittest.main()
