"""Dry-run verdict tests, written before the command exists.

The verdict must never claim a chain dry run that did not happen: a
reachable testnet read plus a local signed round trip is PARTIAL while
no localnet answers, and the receipt labels the weight intent as a
simulation that was not sent.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from tauway import dryrun  # noqa: E402


def _probe_ok(network, endpoint=None, timeout=20.0):
    return {"network": network, "endpoint": endpoint or "ws://x",
            "block_number": 123, "peers": 4, "syncing": False,
            "caveat": "read only"}


def _probe_local_down(network, endpoint=None, timeout=20.0):
    if network == "local":
        raise ConnectionRefusedError("[Errno 111] Connection refused")
    return _probe_ok(network, endpoint, timeout)


def _roundtrip():
    return {"answer": "HELLO SUBNET", "answer_signature_verified": True,
            "weights_dry_run": {"0": 1.0}}


class DryRunVerdict(unittest.TestCase):
    def test_partial_when_localnet_unreachable(self):
        result = dryrun.run(probe=_probe_local_down,
                            roundtrip=_roundtrip,
                            when="2026-12-25T04:00:00+00:00")
        self.assertEqual(result["verdict"], "PARTIAL")
        self.assertTrue(result["testnet"]["ok"])
        self.assertFalse(result["localnet"]["ok"])
        self.assertIn("Connection refused", result["localnet"]["error"])
        self.assertTrue(any("localnet" in b for b in result["blockers"]))
        self.assertFalse(result["transaction_sent"])
        intent = result["weight_intent_simulation"]
        self.assertEqual(intent["uids"], [0])
        self.assertEqual(intent["weights_u16"], [65535])
        self.assertIn("not sent", intent["label"])

    def test_localnet_reachable_still_not_a_registration(self):
        result = dryrun.run(probe=_probe_ok, roundtrip=_roundtrip,
                            when="2026-12-25T04:00:00+00:00")
        self.assertEqual(result["verdict"], "LOCALNET REACHABLE")
        self.assertFalse(result["transaction_sent"])
        text = dryrun.render(result)
        self.assertIn("no transaction", text.lower())
        self.assertIn("register", text.lower())

    def test_render_names_exact_next_commands_and_faucet_state(self):
        result = dryrun.run(probe=_probe_local_down,
                            roundtrip=_roundtrip,
                            when="2026-12-25T04:00:00+00:00")
        text = dryrun.render(result)
        self.assertIn("ghcr.io/raofoundation/subtensor-localnet:devnet",
                      text)
        self.assertIn("faucet", text.lower())
        self.assertIn("PARTIAL", text)

    def test_receipt_is_json_with_dated_observations(self):
        result = dryrun.run(probe=_probe_local_down,
                            roundtrip=_roundtrip,
                            when="2026-12-25T04:00:00+00:00")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipt.json"
            dryrun.write_receipt(path, result)
            saved = json.loads(path.read_text())
        self.assertEqual(saved["observed_at"],
                         "2026-12-25T04:00:00+00:00")
        self.assertEqual(saved["testnet"]["block_number"], 123)
        self.assertEqual(saved["roundtrip"]["answer"], "HELLO SUBNET")

    def test_u16_weights_normalize_and_zero_out(self):
        self.assertEqual(dryrun.to_u16({"0": 0.75, "1": 0.25, "2": 0.0}),
                         ([0, 1, 2], [49151, 16384, 0]))


if __name__ == "__main__":
    unittest.main()
