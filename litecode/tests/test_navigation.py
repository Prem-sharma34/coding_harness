import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools import navigation


class ListDirTests(unittest.TestCase):
    def test_lists_files_and_dirs_in_one_folder(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "hello.py").write_text("print(1)\n")
            (root / "pkg").mkdir()

            result = navigation.list_dir(str(root), ".")

            self.assertIn("hello.py", result)
            self.assertIn("pkg", result)

    def test_rejects_path_outside_working_directory(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "work"
            root.mkdir()

            result = navigation.list_dir(str(root), "..")

            self.assertTrue(result.startswith("Error:"))


class GlobSearchTests(unittest.TestCase):
    def test_finds_paths_matching_pattern(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "a.py").write_text("a\n")
            (root / "b.txt").write_text("b\n")
            (root / "sub").mkdir()
            (root / "sub" / "c.py").write_text("c\n")

            result = navigation.glob_search(str(root), "*.py")

            self.assertIn("a.py", result)
            self.assertIn("c.py", result)
            self.assertNotIn("b.txt", result)

    def test_truncates_when_over_limit(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for i in range(5):
                (root / f"f{i}.py").write_text("x\n")
            original = navigation.LIMIT
            navigation.LIMIT = 2
            try:
                result = navigation.glob_search(str(root), "*.py")
            finally:
                navigation.LIMIT = original

            self.assertIn("truncated", result.lower())


class GrepSearchTests(unittest.TestCase):
    def test_returns_path_line_and_matching_text(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "app.py").write_text("def add(a, b):\n    return a + b\n")

            result = navigation.grep_search(str(root), "def add")

            self.assertIn("app.py", result)
            self.assertIn("1", result)
            self.assertIn("def add", result)

    def test_include_limits_which_files_are_searched(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "keep.py").write_text("token_xyz\n")
            (root / "skip.txt").write_text("token_xyz\n")

            result = navigation.grep_search(str(root), "token_xyz", include="*.py")

            self.assertIn("keep.py", result)
            self.assertNotIn("skip.txt", result)


if __name__ == "__main__":
    unittest.main()
