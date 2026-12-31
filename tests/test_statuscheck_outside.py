"""Regression: status-check outside the repo root must not traceback."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from tauway import cli, statuscheck


class StatusCheckOutsideRoot(unittest.TestCase):
    def test_missing_readme_message_is_clear(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError) as ctx:
                statuscheck.check(Path(tmp) / "README.md", tmp, 10)
        self.assertIn("run status-check from the Tauway repository root",
                      str(ctx.exception))

    def test_cli_outside_root_exits_cleanly(self):
        old = os.getcwd()
        err = io.StringIO()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                os.chdir(tmp)
                with redirect_stderr(err):
                    code = cli.main(["status-check"])
        finally:
            os.chdir(old)
        self.assertEqual(code, 2)
        self.assertIn("status-check failed: README not found",
                      err.getvalue())
        self.assertNotIn("Traceback", err.getvalue())


if __name__ == "__main__":
    unittest.main()
