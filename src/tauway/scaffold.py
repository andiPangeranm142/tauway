"""One-command subnet scaffold: miner, validator, scoring, tests, CI gate."""
from pathlib import Path

_MINER = '''"""Miner: plain HTTP, btauth/1 verified, caller policy enforced.

Run: python miner.py --port 8091
Replace transform() with your subnet task. Everything around it (signature
check, replay store, rate cap) is the part v11 makes you build yourself.
"""
import argparse
import hashlib
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from tauway import btauth, ed25519, responses, ss58

# Local development identity. On testnet/mainnet, load your real hotkey from
# the official SDK wallet and configure trusted validator schemes from the
# metagraph, never from request headers.
SEED = bytes.fromhex(os.environ.get("MINER_SEED_HEX", "09" * 32))
HOTKEY = ss58.encode(ed25519.public_key(SEED))
TRUSTED = json.loads(os.environ.get("TRUSTED_VALIDATORS", "{}"))
POLICY = btauth.CallerPolicy(max_per_minute=600)
NONCES = btauth.NonceStore()


def transform(prompt: str) -> str:
    return prompt.upper()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            caller = btauth.verify_headers(
                dict(self.headers), body=body, method="POST", target=self.path,
                self_hotkey=HOTKEY, trusted_schemes=TRUSTED, nonce_store=NONCES)
        except btauth.AuthError as exc:
            return self._send(401, {"error": str(exc)})
        if not POLICY.check(caller):
            return self._send(403, {"error": "caller not allowed or rate limited"})
        request = json.loads(body or b"{}")
        answer = transform(request.get("prompt", ""))
        payload = {"answer": answer,
                   "answer_hash": hashlib.sha256(answer.encode()).hexdigest(),
                   "miner": HOTKEY}
        data = json.dumps(payload).encode()
        # Sign the answer bound to this exact request: status, body hash,
        # request nonce, and request sender. A captured answer cannot be
        # replayed into another round or tampered with on the path.
        signature = responses.sign_response(
            seed=SEED, responder=HOTKEY, status=200, body=data,
            request_nonce=int(self.headers["X-Bittensor-Nonce"]),
            request_sender=caller)
        self._send(200, data, signature)

    def _send(self, status, payload, extra_headers=None):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for name, value in (extra_headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8091)
    args = parser.parse_args()
    print(f"miner {HOTKEY} listening on 127.0.0.1:{args.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
'''

_VALIDATOR = '''"""Validator: sign btauth/1 requests, score answers, print dry-run weights.

Run against a local miner: python validator.py --miner http://127.0.0.1:8091 --miner-hotkey <ss58>
On chain, replace the printed weights with the bt.SetWeights intent executed
through client.plan first, then client.execute. Tauway never signs chain
transactions for you.
"""
import argparse
import json
import os
import time
import urllib.request

from tauway import btauth, ed25519, responses, ss58
from scoring import hardened_score, to_weights, Response

SEED = bytes.fromhex(os.environ.get("VALIDATOR_SEED_HEX", "07" * 32))
HOTKEY = ss58.encode(ed25519.public_key(SEED))


def query_miner(url: str, miner_hotkey: str, prompt: str, challenge: str) -> dict:
    body = json.dumps({"prompt": prompt, "challenge": challenge}).encode()
    headers = btauth.sign_headers(seed=SEED, sender=HOTKEY, receiver=miner_hotkey,
                                  method="POST", target="/task", body=body)
    headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url + "/task", data=body, headers=headers,
                                     method="POST")
    with urllib.request.urlopen(request, timeout=10) as response:
        raw = response.read()
        status = response.status
        answer_headers = dict(response.headers)
    # Reject unsigned or wrongly signed answers before scoring anything.
    # The signature must bind this exact request nonce and sender.
    if not responses.verify_response(
            answer_headers, body=raw, status=status, responder=miner_hotkey,
            request_nonce=int(headers["X-Bittensor-Nonce"]),
            request_sender=HOTKEY):
        raise SystemExit(
            "error: miner answer signature missing or invalid; "
            "refusing to score an unsigned answer")
    result = json.loads(raw)
    result["answer_signature_verified"] = True
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--miner", default="http://127.0.0.1:8091")
    parser.add_argument("--prompt", default="hello subnet")
    parser.add_argument("--miner-hotkey")
    parser.add_argument("--print-hotkey", action="store_true",
                        help="print this validator hotkey and exit")
    args = parser.parse_args()
    if args.print_hotkey:
        print(HOTKEY)
        raise SystemExit(0)
    if not args.miner_hotkey:
        parser.error("--miner-hotkey is required unless --print-hotkey is used")
    challenge = f"round-{int(time.time())}"
    result = query_miner(args.miner, args.miner_hotkey, args.prompt, challenge)
    expected = args.prompt.upper()
    quality = 0.9 if result.get("answer") == expected else 0.0
    responses = [Response(uid=0, payload=result.get("answer", ""),
                          challenge=challenge,
                          quality_samples=[quality] * 3, arrived=0.0)]
    weights = to_weights(hardened_score(responses, challenge=challenge))
    print(json.dumps({"answer": result.get("answer"),
                      "answer_signature_verified":
                          result.get("answer_signature_verified", False),
                      "weights_dry_run": weights}, indent=2))
'''

_SCORING = '''"""Hardened scoring for this subnet. Keep the four defenses intact:
freshness, deduplication, quality floor, median-of-k sampling.
Run the red-team gate before changing constants: tauway redteam --gate
"""
from tauway.scoring import Response, hardened_score, naive_score, to_weights

__all__ = ["Response", "hardened_score", "naive_score", "to_weights"]
'''

_TEST = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scoring import Response, hardened_score


def test_copier_earns_nothing():
    responses = [
        Response(0, "work", "c1", [0.9, 0.9, 0.9], 0.0),
        Response(1, "work", "c1", [0.9, 0.9, 0.9], 1.0),
    ]
    scores = hardened_score(responses, challenge="c1")
    assert scores[0] > 0 and scores[1] == 0.0
'''

_CI = '''name: tauway-gate
on: [push, pull_request]
jobs:
  gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install git+https://github.com/andiPangeranm142/tauway
      - run: tauway doctor .
      - run: tauway redteam --gate
'''

_README = '''# {name}

A Bittensor v11 subnet built with Tauway. The miner serves plain HTTP and
verifies btauth/1 signed requests and signs its answers bound to the
request nonce. The validator signs requests, verifies answer signatures,
scores answers with the hardened policy, and prints dry-run weights.

## Run locally

```bash
pip install git+https://github.com/andiPangeranm142/tauway
# 1. print the validator hotkey the miner must trust:
python validator.py --print-hotkey
# 2. start the miner trusting that hotkey (it prints its own hotkey):
TRUSTED_VALIDATORS='{{"<validator-hotkey>": "ed25519"}}' python miner.py --port 8091
# 3. in a second terminal, query it with the miner hotkey from step 2:
python validator.py --miner-hotkey <miner-hotkey>
tauway doctor .
tauway redteam --gate
```

## Before testnet

1. Replace the development seeds with real hotkeys from the official SDK wallet.
2. Populate trusted validator schemes from the metagraph, never from headers.
3. Replace transform() in miner.py with your task and the quality function in
   validator.py with your scoring signal.
4. Preview weights with client.plan(bt.SetWeights(...), wallet) before execute.
'''


def create(root: Path, *, name: str) -> Path:
    root = Path(root)
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"{root} already exists and is not empty")
    (root / "tests").mkdir(parents=True, exist_ok=True)
    (root / ".github" / "workflows").mkdir(parents=True, exist_ok=True)
    files = {
        "miner.py": _MINER,
        "validator.py": _VALIDATOR,
        "scoring.py": _SCORING,
        "tests/test_subnet.py": _TEST,
        ".github/workflows/tauway-gate.yml": _CI,
        "README.md": _README.format(name=name),
        "pyproject.toml": (
            "[build-system]\nrequires = [\"setuptools>=68\"]\n"
            "build-backend = \"setuptools.build_meta\"\n\n"
            f"[project]\nname = \"{name}\"\nversion = \"0.1.0\"\n"
            "requires-python = \">=3.10\"\ndependencies = [\"tauway\"]\n"),
        ".gitignore": "__pycache__/\n*.pyc\n.env\n",
    }
    for rel, content in files.items():
        (root / rel).write_text(content, encoding="utf-8")
    return root
