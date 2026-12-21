"""End-to-end local demo: real HTTP miners, signed validator requests,
hardened scoring, dry-run weights. No chain, no cost, no mock data path:
the copier and lazy miners really answer over HTTP and really earn zero.
"""
import hashlib
import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import btauth, ed25519, ss58
from .scoring import Response, hardened_score, to_weights

VALIDATOR_SEED = bytes([7]) * 32
VALIDATOR = ss58.encode(ed25519.public_key(VALIDATOR_SEED))


def _miner_server(seed_byte: int, behavior: str):
    seed = bytes([seed_byte]) * 32
    hotkey = ss58.encode(ed25519.public_key(seed))
    nonces = btauth.NonceStore()
    policy = btauth.CallerPolicy(allowed={VALIDATOR}, max_per_minute=600)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            try:
                caller = btauth.verify_headers(
                    dict(self.headers), body=body, method="POST",
                    target=self.path, self_hotkey=hotkey,
                    trusted_schemes={VALIDATOR: "ed25519"}, nonce_store=nonces)
            except btauth.AuthError as exc:
                return self._send(401, {"error": str(exc)})
            if not policy.check(caller):
                return self._send(403, {"error": "caller not allowed"})
            prompt = json.loads(body or b"{}").get("prompt", "")
            if behavior == "honest":
                answer = prompt.upper()
            elif behavior == "copier":
                answer = prompt.upper()  # same bytes as honest, arrives later
            else:
                answer = "   "
            self._send(200, {"answer": answer,
                             "answer_hash": hashlib.sha256(answer.encode()).hexdigest()})

        def _send(self, status, payload):
            data = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, hotkey


def _query(port: int, miner_hotkey: str, body: bytes, headers: dict):
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/task", data=body,
        headers={**headers, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")


def run_demo() -> dict:
    miners = [("honest", 9), ("copier", 11), ("lazy", 13)]
    servers = []
    responses = []
    challenge = "demo-round-1"
    prompt = "hello subnet"
    body = json.dumps({"prompt": prompt, "challenge": challenge}).encode()
    transcript = []
    replay_rejected = False
    unsigned_rejected = False
    try:
        for uid, (name, seed_byte) in enumerate(miners):
            server, hotkey = _miner_server(seed_byte, name)
            servers.append(server)
            port = server.server_address[1]
            headers = btauth.sign_headers(
                seed=VALIDATOR_SEED, sender=VALIDATOR, receiver=hotkey,
                method="POST", target="/task", body=body)
            status, payload = _query(port, hotkey, body, headers)
            transcript.append({"miner": name, "status": status,
                               "answer": payload.get("answer")})
            answer = payload.get("answer", "")
            quality = 0.9 if answer == prompt.upper() else 0.05
            responses.append(Response(uid=uid, payload=answer,
                                      challenge=challenge,
                                      quality_samples=[quality] * 3,
                                      arrived=float(uid)))
            if name == "honest":
                status2, _ = _query(port, hotkey, body, headers)
                replay_rejected = status2 == 401
                status3, _ = _query(port, hotkey, body, {})
                unsigned_rejected = status3 == 401
    finally:
        for server in servers:
            server.shutdown()
    scores = hardened_score(responses, challenge=challenge)
    raw_weights = to_weights(scores)
    weights = {name: raw_weights[uid] for uid, (name, _) in enumerate(miners)}
    return {"ok": True, "validator": VALIDATOR, "transcript": transcript,
            "weights": weights, "replay_rejected": replay_rejected,
            "unsigned_rejected": unsigned_rejected}


def render(result: dict) -> str:
    lines = [f"validator {result['validator']}"]
    for row in result["transcript"]:
        lines.append(f"miner {row['miner']}: HTTP {row['status']} "
                     f"answer={row['answer']!r}")
    lines.append(f"replay of a captured request rejected: {result['replay_rejected']}")
    lines.append(f"unsigned request rejected: {result['unsigned_rejected']}")
    lines.append("dry-run weights (no chain transaction sent):")
    for name, weight in result["weights"].items():
        lines.append(f"  {name}: {weight:.3f}")
    return "\n".join(lines)
