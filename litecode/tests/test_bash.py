import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools import bash as bash_tool


class RunBashTests(unittest.TestCase):
    def test_captures_stdout_and_zero_exit(self):
        with tempfile.TemporaryDirectory() as raw:
            result = bash_tool.run_bash(
                raw, f"{sys.executable} -c \"print('hello')\""
            )

            self.assertIn("exit_code: 0", result)
            self.assertIn("timed_out: false", result)
            self.assertIn("hello", result)

    def test_nonzero_exit_is_a_result_not_an_error(self):
        with tempfile.TemporaryDirectory() as raw:
            result = bash_tool.run_bash(
                raw, f"{sys.executable} -c \"raise SystemExit(2)\""
            )

            self.assertFalse(result.startswith("Error:"))
            self.assertIn("exit_code: 2", result)

    def test_captures_stderr(self):
        with tempfile.TemporaryDirectory() as raw:
            result = bash_tool.run_bash(
                raw,
                f"{sys.executable} -c \"import sys; sys.stderr.write('boom\\n')\"",
            )

            self.assertIn("exit_code: 0", result)
            self.assertIn("boom", result)

    def test_runs_relative_to_cwd(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "sub").mkdir()
            (root / "sub" / "marker.txt").write_text("here\n")

            result = bash_tool.run_bash(str(root), "cat marker.txt", cwd="sub")

            self.assertIn("exit_code: 0", result)
            self.assertIn("here", result)

    def test_rejects_cwd_outside_working_directory(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "work"
            root.mkdir()

            result = bash_tool.run_bash(str(root), "echo hi", cwd="..")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("outside", result.lower())

    def test_cwd_must_be_a_directory(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "file.txt").write_text("x\n")

            result = bash_tool.run_bash(str(root), "echo hi", cwd="file.txt")

            self.assertTrue(result.startswith("Error:"))
            self.assertIn("directory", result.lower())

    def test_empty_command_is_an_error(self):
        with tempfile.TemporaryDirectory() as raw:
            result = bash_tool.run_bash(raw, "   ")

            self.assertTrue(result.startswith("Error:"))

    def test_timeout_kills_the_process_and_reports_timed_out(self):
        with tempfile.TemporaryDirectory() as raw:
            result = bash_tool.run_bash(
                raw,
                f"{sys.executable} -c \"import time; time.sleep(10)\"",
                timeout=0.3,
            )

            self.assertIn("timed_out: true", result)
            self.assertFalse(result.startswith("Error:"))

    def test_truncates_from_the_end(self):
        with tempfile.TemporaryDirectory() as raw:
            script = "print('HEAD_MARKER' + 'x' * 50000 + 'TAIL_MARKER')"
            result = bash_tool.run_bash(raw, f"{sys.executable} -c {script!r}")

            self.assertIn("truncated: true", result)
            self.assertIn("TAIL_MARKER", result)
            self.assertNotIn("HEAD_MARKER", result)


if __name__ == "__main__":
    unittest.main()
