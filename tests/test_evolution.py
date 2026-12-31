"""Evolution upgrade tests, written before the implementation."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tauway import btauth, ed25519, ss58  # noqa: E402


def keypair(seed_byte=7):
    seed = bytes([seed_byte]) * 32
    return seed, ss58.encode(ed25519.public_key(seed))


class SignedAnswerTest(unittest.TestCase):
    def test_signed_answer_verifies_and_binds_nonce(self):
        from tauway import responses
        seed, miner = keypair(11)
        _, validator = keypair(12)
        body = b'{"answer": "HELLO"}'
        headers = responses.sign_response(
            seed=seed, responder=miner, status=200, body=body,
            request_nonce=424242, request_sender=validator)
        self.assertTrue(responses.verify_response(
            headers, body=body, status=200, responder=miner,
            request_nonce=424242, request_sender=validator))
        # Same answer replayed against a different request must fail.
        self.assertFalse(responses.verify_response(
            headers, body=body, status=200, responder=miner,
            request_nonce=999, request_sender=validator))
        # Tampered body must fail.
        self.assertFalse(responses.verify_response(
            headers, body=b'{"answer": "FORGED"}', status=200,
            responder=miner, request_nonce=424242,
            request_sender=validator))


class PersistentReplayStoreTest(unittest.TestCase):
    def test_replay_survives_restart(self):
        from tauway.store import SqliteNonceStore
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "nonces.db")
            first = SqliteNonceStore(path)
            self.assertTrue(first.check_and_add("hotkey-a", 1001))
            self.assertFalse(first.check_and_add("hotkey-a", 1001))
            first.close()
            second = SqliteNonceStore(path)
            self.assertFalse(second.check_and_add("hotkey-a", 1001))
            self.assertTrue(second.check_and_add("hotkey-a", 1002))
            second.close()


class MigrateTest(unittest.TestCase):
    V10 = (
        "import bittensor as bt\n"
        "axon = bt.Axon(wallet=wallet)\n"
        "dendrite = bt.Dendrite(wallet=wallet)\n"
        "class Task(bt.Synapse):\n"
        "    prompt: str\n"
        "sub = bt.Subtensor(network='finney')\n"
        "sub.set_weights(netuid=1, uids=[0], weights=[1.0])\n"
    )

    def test_scan_names_every_v10_pattern(self):
        from tauway import migrate
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "miner.py").write_text(self.V10)
            findings = migrate.scan(tmp)
            patterns = {f["pattern"] for f in findings}
            self.assertTrue({"Axon", "Dendrite", "Synapse",
                             "set_weights"} <= patterns)
            for finding in findings:
                self.assertTrue(finding["replacement"])

    def test_apply_is_safe_diff_and_idempotent(self):
        from tauway import migrate
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp, "miner.py")
            target.write_text(self.V10)
            diff = migrate.apply(tmp, dry_run=True)
            self.assertIn("bt.Axon", diff)
            self.assertEqual(target.read_text(), self.V10)
            migrate.apply(tmp)
            migrated = target.read_text()
            self.assertIn("tauway", migrated)
            self.assertNotIn("bt.Axon(", migrated)
            # Second apply changes nothing.
            self.assertEqual(migrate.apply(tmp, dry_run=True), "")


class ValidatorRedTeamTest(unittest.TestCase):
    def test_validator_attacks_measured_naive_vs_hardened(self):
        from tauway import redteam
        report = redteam.run()
        names = {row["scenario"] for row in report["hardened"]}
        self.assertTrue({"colluding_validators", "stake_majority",
                         "lazy_validator", "weight_copying_validator"}
                        <= names)
        hardened = {r["scenario"]: r for r in report["hardened"]}
        naive = {r["scenario"]: r for r in report["naive"]}
        for name in ("colluding_validators", "lazy_validator",
                     "weight_copying_validator"):
            self.assertLess(hardened[name]["attacker_share"],
                            naive[name]["attacker_share"], name)
            self.assertTrue(hardened[name]["held"], name)
        self.assertTrue(redteam.gate(report["hardened"]))

    def test_scenario_file_extends_suite(self):
        from tauway import redteam
        scenario = {
            "name": "custom_sybil_wave",
            "challenge": "round-42-challenge",
            "threshold": 0.05,
            "responses": [
                {"uid": 0, "payload": "work-a", "quality": 0.8,
                 "arrived": 0},
                {"uid": 1, "payload": "work-b", "quality": 0.8,
                 "arrived": 1},
                {"uid": 9, "payload": "work-a", "quality": 0.8,
                 "arrived": 2, "attacker": True},
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "scenarios.json")
            path.write_text(json.dumps([scenario]))
            report = redteam.run(scenario_files=[str(path)])
        rows = {r["scenario"]: r for r in report["hardened"]}
        self.assertIn("custom_sybil_wave", rows)
        self.assertEqual(rows["custom_sybil_wave"]["attacker_share"], 0.0)

    def test_html_report_is_self_contained(self):
        from tauway import redteam
        html = redteam.render_html(redteam.run())
        self.assertIn("colluding_validators", html)
        self.assertNotIn("http://", html.replace("https://www.w3.org", ""))
        self.assertNotIn("<script src", html)


class LiveScanTest(unittest.TestCase):
    SAMPLE = {"results": [
        {"id": 64, "symbol": "SN64", "tao_in": 1000.0, "alpha_in": 500.0,
         "emission": 0.02, "active": True},
        {"id": 6, "symbol": "SN6", "tao_in": 10.0, "alpha_in": 5.0,
         "emission": 0.001, "active": True},
        {"id": 0, "symbol": "root", "tao_in": 0.0, "alpha_in": 0.0,
         "emission": 0.0, "active": True},
    ]}

    def test_scan_summarizes_structure_with_caveats(self):
        from tauway import live
        summary = live.summarize(self.SAMPLE, source="fixture")
        self.assertEqual(summary["subnets_read"], 2)
        self.assertEqual(summary["thin_liquidity"], 1)
        self.assertIn("caveat", summary)
        text = live.render(summary)
        self.assertIn("SN64", text)


class PytestPluginTest(unittest.TestCase):
    def test_fixtures_are_plain_factories(self):
        from tauway import pytest_plugin
        pair = pytest_plugin.make_hotkey()
        self.assertIn("seed", pair)
        self.assertTrue(pair["address"].startswith("5"))
        headers = pytest_plugin.signed_request(
            pair, receiver=pair["address"], body=b"{}")
        sender = btauth.verify_headers(
            headers, body=b"{}", method="POST", target="/task",
            self_hotkey=pair["address"],
            trusted_schemes={pair["address"]: "ed25519"},
            nonce_store=btauth.NonceStore())
        self.assertEqual(sender, pair["address"])


class EvidenceTest(unittest.TestCase):
    def test_evidence_page_contains_real_outputs(self):
        from tauway import evidence
        html = evidence.build_page(
            outputs={"conformance": "official btauth/1 ed25519 vector: PASS"},
            generated_at="2026-12-21T12:00:00+07:00")
        self.assertIn("PASS", html)
        self.assertIn("2026-12-21", html)
        self.assertIn('name="viewport"', html)

    def test_evidence_page_renders_bars_not_raw_markdown(self):
        from tauway import evidence, redteam
        report = redteam.run()
        html = evidence.build_page(
            outputs={"Conformance": "official btauth/1 ed25519 vector: PASS",
                     "Red-team gate": redteam.render_markdown(report)},
            data={"conformance": True, "redteam": report},
            generated_at="2026-12-21T12:00:00+07:00")
        self.assertNotIn("| scenario |", html)
        self.assertNotIn("colluding_validators", html)
        self.assertIn("colluding validators", html)
        self.assertIn('class="fill naive"', html)
        self.assertIn('class="fill hard zero"', html)
        self.assertIn("0.711", html)
        self.assertIn("prefers-reduced-motion", html)
        self.assertIn("https://github.com/andiPangeranm142/tauway", html)
        self.assertNotIn("\u2014", html)

    def test_evidence_page_views_and_links(self):
        from tauway import evidence
        html = evidence.build_page(
            outputs={"Conformance": "official btauth/1 ed25519 vector: PASS"},
            data={"conformance": True},
            generated_at="2026-12-31T01:00:00+07:00")
        for view in ("overview", "gate", "demo", "field", "start"):
            self.assertIn(f'id="view-{view}"', html)
            self.assertIn(f'href="#{view}"', html)
        self.assertIn("https://www.youtube.com/watch?v=aeaNWf2JcNo", html)
        self.assertIn("https://pypi.org/project/tauway/", html)
        self.assertIn("pip install tauway", html)
        self.assertEqual(html.count("Open the repository"), 0)

    def test_field_card_separates_proven_registration_from_dryrun(self):
        from tauway import evidence
        dry = {"verdict": "PARTIAL",
               "observed_at": "2026-12-31T00:00:00+00:00",
               "localnet": {"ok": False,
                            "endpoint": "ws://127.0.0.1:9944"},
               "testnet": {"ok": True, "block_number": 1, "peers": 2},
               "roundtrip": {"answer": "HELLO SUBNET",
                             "answer_signature_verified": True,
                             "weights_dry_run": {"0": 1.0}}}
        html = evidence.build_page(
            outputs={}, data={"dryrun": dry},
            generated_at="2026-12-31T12:00:00+07:00")
        self.assertIn("Localnet registration:", html)
        self.assertIn("Proven", html)
        self.assertIn("netuid 2", html)
        self.assertIn("miner weight 1.0", html)
        self.assertIn("sends no transaction by design", html)
        self.assertIn("Dry run command receipt: PARTIAL", html)
        self.assertNotIn("Dry run: <span", html)
        self.assertLess(html.index("Localnet registration:"),
                        html.index("Dry run command receipt:"))


if __name__ == "__main__":
    unittest.main()


class Sr25519Test(unittest.TestCase):
    def test_sr25519_sign_and_verify_end_to_end(self):
        try:
            import bittensor  # noqa: F401
        except ImportError:
            self.skipTest("official bittensor SDK not installed")
        seed = bytes([3]) * 32
        _, receiver = keypair(21)
        headers = btauth.sign_headers_sr25519(
            seed=seed, receiver=receiver, method="POST", target="/task",
            body=b"{}")
        sender = headers["X-Bittensor-Hotkey"]
        verified = btauth.verify_headers(
            headers, body=b"{}", method="POST", target="/task",
            self_hotkey=receiver, trusted_schemes={sender: "sr25519"},
            nonce_store=btauth.NonceStore())
        self.assertEqual(verified, sender)
