"""Regression tests from the first outside run, 25 Dec 2026.

Each test names the finding it guards. They were written before the
fixes and watched failing against commit 298dcf1.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tauway  # noqa: E402
from tauway import cli, mcp_server, scaffold  # noqa: E402


def _run(args, cwd, env=None, timeout=60):
    full_env = dict(os.environ)
    full_env["PYTHONPATH"] = str(ROOT / "src")
    if env:
        full_env.update(env)
    return subprocess.run([sys.executable] + args, cwd=cwd, env=full_env,
                          capture_output=True, text=True, timeout=timeout)


class ScaffoldSignedAnswers(unittest.TestCase):
    """Finding 5: scaffold miner must sign answers, validator verify."""

    def _scaffold(self, tmp):
        root = Path(tmp) / "my-subnet"
        scaffold.create(root, name="my-subnet")
        return root

    def test_scaffold_sources_use_signed_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._scaffold(tmp)
            miner = (root / "miner.py").read_text()
            validator = (root / "validator.py").read_text()
            self.assertIn("sign_response", miner)
            self.assertIn("verify_response", validator)

    def test_validator_rejects_unsigned_answer(self):
        class FakeMiner(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                self.rfile.read(int(self.headers.get("Content-Length", 0)))
                data = json.dumps({"answer": "HELLO SUBNET",
                                   "miner": "x"}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeMiner)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                root = self._scaffold(tmp)
                hotkey = _run(["validator.py", "--print-hotkey"], root)
                miner_hotkey = hotkey.stdout.strip()
                port = server.server_address[1]
                result = _run(
                    ["validator.py", "--miner", f"http://127.0.0.1:{port}",
                     "--miner-hotkey", miner_hotkey], root)
                self.assertNotEqual(result.returncode, 0,
                                    result.stdout + result.stderr)
                self.assertIn("signature", (result.stdout + result.stderr)
                              .lower())
        finally:
            server.shutdown()

    def test_signed_round_trip_weight_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self._scaffold(tmp)
            validator_hotkey = _run(
                ["validator.py", "--print-hotkey"], root).stdout.strip()
            env = dict(os.environ)
            env["PYTHONPATH"] = str(ROOT / "src")
            env["TRUSTED_VALIDATORS"] = json.dumps(
                {validator_hotkey: "ed25519"})
            miner = subprocess.Popen(
                [sys.executable, "miner.py", "--port", "18091"], cwd=root,
                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True)
            try:
                banner = miner.stdout.readline()
                miner_hotkey = banner.split()[1]
                result = _run(["validator.py", "--miner",
                               "http://127.0.0.1:18091",
                               "--miner-hotkey", miner_hotkey], root)
                self.assertEqual(result.returncode, 0,
                                 result.stdout + result.stderr)
                payload = json.loads(result.stdout)
                self.assertEqual(payload["answer"], "HELLO SUBNET")
                self.assertEqual(payload["weights_dry_run"], {"0": 1.0})
                self.assertTrue(payload["answer_signature_verified"])
            finally:
                miner.terminate()
                miner.wait(timeout=10)


class VersionConsistency(unittest.TestCase):
    """Finding 3: MCP serverInfo version must match the package."""

    def test_mcp_version_matches_package(self):
        response = mcp_server.handle(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        version = response["result"]["serverInfo"]["version"]
        pyproject = (ROOT / "pyproject.toml").read_text()
        packaged = re.search(r'^version = "([^"]+)"', pyproject,
                             flags=re.M).group(1)
        self.assertEqual(version, packaged)
        self.assertEqual(tauway.__version__, packaged)


class MigrateWarning(unittest.TestCase):
    """Finding 6: migrate --apply must warn the result does not run."""

    def test_apply_warns_todo_placeholders_do_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "old.py"
            target.write_text("import bittensor as bt\n"
                              "axon = bt.Axon()\n"
                              "dendrite = bt.Dendrite()\n")
            import io
            from contextlib import redirect_stdout
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = cli.main(["migrate", str(target), "--apply"])
            out = buffer.getvalue().lower()
            self.assertEqual(code, 0)
            self.assertIn("todo", out)
            self.assertIn("does not run", out)


class EvidenceHonesty(unittest.TestCase):
    """Finding 4: evidence with a failed chaincheck must not exit 0."""

    def test_failed_chaincheck_exits_nonzero_and_marks_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "evidence.html"
            with mock.patch.object(
                    cli.chaincheck, "check",
                    side_effect=TimeoutError("handshake timed out")), \
                    mock.patch.object(
                    cli.live, "fetch", side_effect=OSError("offline")):
                import io
                from contextlib import redirect_stderr, redirect_stdout
                buffer, errors = io.StringIO(), io.StringIO()
                with redirect_stdout(buffer), redirect_stderr(errors):
                    code = cli.main(["evidence", "--out", str(out)])
            self.assertNotEqual(code, 0)
            page = out.read_text()
            self.assertIn("unavailable at generation", page)
            self.assertIn("incomplete", (buffer.getvalue()
                                          + errors.getvalue()).lower())


class GuideAndReadme(unittest.TestCase):
    """Findings 1, 2, 4, 6, 7, 8 and the outside-run record."""

    @classmethod
    def setUpClass(cls):
        cls.guide = (ROOT / "OUTSIDE_TESTER_GUIDE.md").read_text()
        cls.readme = (ROOT / "README.md").read_text()

    def test_install_comes_before_quickstart(self):
        install = self.guide.index("pip install tauway")
        quickstart = self.guide.index("tauway quickstart")
        self.assertLess(install, quickstart)

    def test_expected_help_lists_new_commands(self):
        for command in ("quickstart", "status-check", "chaincheck"):
            expected = self.guide.split("Expected output of the last command:")[1]
            self.assertIn(command, expected.split("```")[1])

    def test_guide_step10_mentions_chaincheck(self):
        step10 = self.guide.split("## Step 10")[1].split("## ")[0]
        self.assertIn("chaincheck", step10)

    def test_guide_migrate_warns_todo_does_not_run(self):
        step8 = self.guide.split("## Step 8")[1].split("## Step 9")[0]
        self.assertIn("does not run", step8)

    def test_scan_figures_are_dated(self):
        for text in (self.guide, self.readme):
            for match in re.finditer(r"\b14[123] subnets\b", text):
                window = text[max(0, match.start() - 120):
                              match.end() + 120]
                self.assertRegex(window, r"2[0-9] Dec(ember)? 2026",
                                 window)

    def test_guide_step6_states_fixed_development_hotkeys(self):
        step6 = self.guide.split("## Step 6")[1].split("## Step 7")[0]
        self.assertIn("fixed development", step6.lower())

    def test_outside_run_recorded_without_ai_mention(self):
        self.assertIn("maskur ramadhan", self.readme)
        self.assertIn("143 subnets", self.readme)
        self.assertNotIn("no external users", self.readme.lower())
        self.assertNotRegex(self.readme, r"\bAI agent\b")


if __name__ == "__main__":
    unittest.main()
