import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tauway import btauth, doctor, ed25519, mcp_server, redteam, scaffold, scoring, ss58
from tauway.demo import run_demo

ALICE_ED = "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu"
BOB_SR = "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty"
VECTOR_SIG = (
    "0x1a6b631988bf1f7ea093ab9d5acf61f05c316d0b0e428b24b487b75a5f6ee0e1a"
    "56a26918fdf871b6cf09437e6588023a4ce423cf622621b2a7feee17612f704"
)


class Ss58Tests(unittest.TestCase):
    def test_round_trip(self):
        pub = bytes(range(32))
        addr = ss58.encode(pub)
        self.assertEqual(ss58.decode(addr), pub)

    def test_official_alice_address_decodes(self):
        self.assertEqual(len(ss58.decode(ALICE_ED)), 32)

    def test_bad_checksum_rejected(self):
        addr = ss58.encode(bytes(32))
        bad = addr[:-1] + ("1" if addr[-1] != "1" else "2")
        with self.assertRaises(ValueError):
            ss58.decode(bad)


class Ed25519Tests(unittest.TestCase):
    def test_sign_verify_round_trip(self):
        seed = bytes(range(32))
        pub = ed25519.public_key(seed)
        sig = ed25519.sign(seed, b"hello subnet")
        self.assertTrue(ed25519.verify(pub, b"hello subnet", sig))
        self.assertFalse(ed25519.verify(pub, b"hello subneu", sig))

    def test_official_conformance_vector_verifies(self):
        payload = btauth.build_payload(
            scheme="ed25519", method="POST", target="/generate?stream=false",
            body=b'{"prompt": "hello"}', nonce=1752076800000000000,
            sender=ALICE_ED, receiver=BOB_SR,
        )
        self.assertIn(b"341c57448e531310fbbe83f44cea2a5e838bd9e8a6b82b269f01d0dbbc23c3cc", payload)
        pub = ss58.decode(ALICE_ED)
        self.assertTrue(ed25519.verify(pub, payload, bytes.fromhex(VECTOR_SIG[2:])))


class BtauthTests(unittest.TestCase):
    def setUp(self):
        self.seed = bytes([7]) * 32
        self.sender = ss58.encode(ed25519.public_key(self.seed))
        self.receiver = ss58.encode(ed25519.public_key(bytes([9]) * 32))
        self.body = b'{"prompt":"hi"}'

    def headers(self, **kw):
        return btauth.sign_headers(
            seed=self.seed, sender=self.sender, receiver=self.receiver,
            method="POST", target="/task", body=self.body, **kw)

    def verify(self, headers, store=None, **kw):
        return btauth.verify_headers(
            headers, body=self.body, method="POST", target="/task",
            self_hotkey=self.receiver,
            trusted_schemes={self.sender: "ed25519"},
            nonce_store=store if store is not None else btauth.NonceStore(), **kw)

    def test_valid_request_accepted(self):
        caller = self.verify(self.headers())
        self.assertEqual(caller, self.sender)

    def test_tampered_body_rejected(self):
        h = self.headers()
        with self.assertRaises(btauth.AuthError):
            btauth.verify_headers(
                h, body=b'{"prompt":"evil"}', method="POST", target="/task",
                self_hotkey=self.receiver,
                trusted_schemes={self.sender: "ed25519"},
                nonce_store=btauth.NonceStore())

    def test_replay_rejected(self):
        store = btauth.NonceStore()
        h = self.headers()
        self.verify(h, store)
        with self.assertRaises(btauth.ReplayedRequest):
            self.verify(h, store)

    def test_stale_rejected(self):
        old = int((time.time() - 3600) * 1_000_000_000)
        with self.assertRaises(btauth.StaleRequest):
            self.verify(self.headers(nonce=old))

    def test_wrong_receiver_rejected(self):
        h = self.headers()
        with self.assertRaises(btauth.WrongReceiver):
            btauth.verify_headers(
                h, body=self.body, method="POST", target="/task",
                self_hotkey=self.sender,
                trusted_schemes={self.sender: "ed25519"},
                nonce_store=btauth.NonceStore())

    def test_untrusted_sender_rejected(self):
        h = self.headers()
        with self.assertRaises(btauth.AuthError):
            btauth.verify_headers(
                h, body=self.body, method="POST", target="/task",
                self_hotkey=self.receiver, trusted_schemes={},
                nonce_store=btauth.NonceStore())

    def test_caller_policy(self):
        policy = btauth.CallerPolicy(allowed={self.sender}, max_per_minute=2)
        self.assertTrue(policy.check(self.sender))
        self.assertTrue(policy.check(self.sender))
        self.assertFalse(policy.check(self.sender))
        self.assertFalse(policy.check("5Unknown"))


class ScoringRedteamTests(unittest.TestCase):
    def test_hardened_pays_copier_and_lazy_zero(self):
        report = redteam.run()
        hardened = {r["scenario"]: r for r in report["hardened"]}
        self.assertEqual(hardened["copy"]["attacker_share"], 0.0)
        self.assertEqual(hardened["lazy"]["attacker_share"], 0.0)
        self.assertEqual(hardened["replay"]["attacker_share"], 0.0)
        self.assertLess(hardened["sybil"]["attacker_share"], 0.2)

    def test_naive_leaks_so_gate_is_not_vacuous(self):
        report = redteam.run()
        naive = {r["scenario"]: r for r in report["naive"]}
        self.assertGreaterEqual(naive["copy"]["attacker_share"], 0.2)
        self.assertGreater(naive["lazy"]["attacker_share"], 0.0)

    def test_gate_passes_hardened_fails_naive(self):
        self.assertTrue(redteam.gate(redteam.run()["hardened"]))
        self.assertFalse(redteam.gate(redteam.run()["naive"]))

    def test_weights_normalized(self):
        w = scoring.to_weights({1: 2.0, 2: 1.0, 3: 0.0})
        self.assertAlmostEqual(sum(w.values()), 1.0)
        self.assertEqual(w[3], 0.0)


class ScaffoldDoctorTests(unittest.TestCase):
    def test_scaffold_then_doctor_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = scaffold.create(Path(tmp) / "my-subnet", name="my-subnet")
            for rel in ["miner.py", "validator.py", "scoring.py", "README.md",
                        "pyproject.toml", "tests/test_subnet.py"]:
                self.assertTrue((root / rel).exists(), rel)
            result = doctor.check(root)
            self.assertTrue(result["ok"], result)

    def test_doctor_flags_v10_patterns(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = scaffold.create(Path(tmp) / "s", name="s")
            (root / "miner.py").write_text("import bittensor as bt\naxon = bt.Axon()\n")
            result = doctor.check(root)
            self.assertFalse(result["ok"])
            self.assertTrue(any("Axon" in f for f in result["findings"]))

    def test_scaffold_first_run_path_is_honest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = scaffold.create(Path(tmp) / "s", name="s")
            readme = (root / "README.md").read_text()
            validator = (root / "validator.py").read_text()
            ci = (root / ".github/workflows/tauway-gate.yml").read_text()
            # PyPI release is pending, so no surface may claim pip install tauway.
            self.assertNotIn("pip install tauway", readme)
            self.assertNotIn("pip install tauway", ci)
            # The miner only trusts configured validators, so the user must be
            # able to learn the validator hotkey before starting it.
            self.assertIn("--print-hotkey", validator)
            self.assertIn("--print-hotkey", readme)

    def test_scaffold_refuses_nonempty_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x"
            p.mkdir()
            (p / "a.txt").write_text("hi")
            with self.assertRaises(FileExistsError):
                scaffold.create(p, name="x")


class McpTests(unittest.TestCase):
    def call(self, method, params=None):
        req = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
        return mcp_server.handle(req)

    def test_initialize_and_tools(self):
        init = self.call("initialize")
        self.assertIn("serverInfo", init["result"])
        tools = self.call("tools/list")["result"]["tools"]
        names = {t["name"] for t in tools}
        self.assertTrue({"v11_facts", "check_code", "redteam_gate"} <= names)

    def test_check_code_rejects_v10(self):
        out = self.call("tools/call", {
            "name": "check_code",
            "arguments": {"code": "axon = bt.Axon(); d = bt.Dendrite()"},
        })
        text = out["result"]["content"][0]["text"]
        self.assertIn("Axon", text)
        self.assertIn("btauth/1", text)

    def test_stdio_round_trip(self):
        proc = subprocess.run(
            [sys.executable, "-m", "tauway", "mcp"],
            input=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n",
            capture_output=True, text=True, timeout=30,
            cwd=str(Path(__file__).resolve().parents[1]),
            env={"PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src"),
                 "PATH": "/usr/bin:/bin"},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("v11_facts", proc.stdout)


class DemoTests(unittest.TestCase):
    def test_demo_end_to_end(self):
        result = run_demo()
        self.assertTrue(result["ok"])
        weights = result["weights"]
        self.assertAlmostEqual(sum(weights.values()), 1.0, places=6)
        self.assertEqual(weights["copier"], 0.0)
        self.assertEqual(weights["lazy"], 0.0)
        self.assertGreater(weights["honest"], 0.9)
        self.assertTrue(result["replay_rejected"])
        self.assertTrue(result["unsigned_rejected"])


if __name__ == "__main__":
    unittest.main()
