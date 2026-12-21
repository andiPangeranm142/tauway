"""Signed miner answers, bound to the request that asked for them.

btauth/1 authenticates the validator request. Nothing in the base protocol
authenticates the miner answer, so a validator can be fed a forged or
replayed response by anything on the path. Tauway answers carry their own
signature over the status, the body hash, the request nonce, and the
request sender. An answer captured from one round cannot be replayed into
another, and a tampered body fails verification.

Wire format, seven lines joined by newline, no trailing newline:
tauway-resp/1 / scheme / status / sha256(body) hex / request nonce /
request sender / responder
"""
import hashlib

from . import ed25519, ss58


def build_response_payload(*, scheme: str, status: int, body: bytes,
                           request_nonce: int, request_sender: str,
                           responder: str) -> bytes:
    lines = [
        "tauway-resp/1",
        scheme,
        str(status),
        hashlib.sha256(body).hexdigest(),
        str(request_nonce),
        request_sender,
        responder,
    ]
    return "\n".join(lines).encode("utf-8")


def sign_response(*, seed: bytes, responder: str, status: int, body: bytes,
                  request_nonce: int, request_sender: str) -> dict:
    """Sign a miner answer with an Ed25519 hotkey seed."""
    if ss58.decode(responder) != ed25519.public_key(seed):
        raise ValueError("responder address does not match the signing seed")
    payload = build_response_payload(
        scheme="ed25519", status=status, body=body,
        request_nonce=request_nonce, request_sender=request_sender,
        responder=responder)
    return {
        "X-Tauway-Resp-Version": "1",
        "X-Tauway-Resp-Hotkey": responder,
        "X-Tauway-Resp-Nonce": str(request_nonce),
        "X-Tauway-Resp-Crypto": "ed25519",
        "X-Tauway-Resp-Signature": "0x" + ed25519.sign(seed, payload).hex(),
    }


def verify_response(headers: dict, *, body: bytes, status: int,
                    responder: str, request_nonce: int,
                    request_sender: str) -> bool:
    """True only when the answer signature matches this exact request."""
    h = {k.lower(): v for k, v in headers.items()}
    if h.get("x-tauway-resp-version") != "1":
        return False
    if h.get("x-tauway-resp-hotkey") != responder:
        return False
    if h.get("x-tauway-resp-nonce") != str(request_nonce):
        return False
    if h.get("x-tauway-resp-crypto", "ed25519") != "ed25519":
        return False
    try:
        sig = bytes.fromhex(
            h.get("x-tauway-resp-signature", "").removeprefix("0x"))
        public = ss58.decode(responder)
    except ValueError:
        return False
    payload = build_response_payload(
        scheme="ed25519", status=status, body=body,
        request_nonce=request_nonce, request_sender=request_sender,
        responder=responder)
    return ed25519.verify(public, payload, sig)
