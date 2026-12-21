"""btauth/1 signed HTTP requests, implemented from the official Bittensor docs.

Wire format (normative, https://www.bittensor.com/docs/guides/signed-requests):
eight lines joined by newline, no trailing newline:
btauth/1 / scheme / METHOD / target / sha256(body) hex / nonce ns / sender / receiver or "-"

Ed25519 is implemented natively. Sr25519 payloads are built identically, but
signing and verifying sr25519 needs the official SDK (bittensor.sp_core);
Tauway refuses to guess a scheme, matching the docs rule that the trusted
scheme comes from server configuration, never from the request header.
"""
import hashlib
import threading
import time
from collections import defaultdict, deque

from . import ed25519, ss58

SCHEMES = ("sr25519", "ed25519", "hashed", "hashed-ed25519")


class AuthError(Exception):
    pass


class MalformedAuth(AuthError):
    pass


class WrongReceiver(AuthError):
    pass


class StaleRequest(AuthError):
    pass


class ReplayedRequest(AuthError):
    pass


class BadSignature(AuthError):
    pass


def build_payload(*, scheme: str, method: str, target: str, body: bytes,
                  nonce: int, sender: str, receiver: str | None) -> bytes:
    if scheme not in SCHEMES:
        raise ValueError(f"unknown scheme: {scheme}")
    lines = [
        "btauth/1",
        scheme,
        method.upper(),
        target,
        hashlib.sha256(body).hexdigest(),
        str(nonce),
        sender,
        receiver if receiver else "-",
    ]
    return "\n".join(lines).encode("utf-8")


def sign_headers(*, seed: bytes, sender: str, receiver: str | None,
                 method: str, target: str, body: bytes,
                 nonce: int | None = None) -> dict:
    """Sign a request with an Ed25519 hotkey seed. Returns btauth/1 headers."""
    if ss58.decode(sender) != ed25519.public_key(seed):
        raise ValueError("sender address does not match the signing seed")
    nonce = nonce if nonce is not None else time.time_ns()
    payload = build_payload(scheme="ed25519", method=method, target=target,
                            body=body, nonce=nonce, sender=sender,
                            receiver=receiver)
    headers = {
        "X-Bittensor-Version": "1",
        "X-Bittensor-Hotkey": sender,
        "X-Bittensor-Nonce": str(nonce),
        "X-Bittensor-Crypto": "ed25519",
        "X-Bittensor-Signature": "0x" + ed25519.sign(seed, payload).hex(),
    }
    if receiver:
        headers["X-Bittensor-Receiver"] = receiver
    return headers


class NonceStore:
    """In-process replay store. Multi-process servers need shared storage."""

    def __init__(self, window_seconds: float = 120.0):
        self.window = window_seconds
        self._seen: dict[tuple[str, int], float] = {}
        self._lock = threading.Lock()

    def check_and_add(self, hotkey: str, nonce: int) -> bool:
        now = time.time()
        with self._lock:
            self._seen = {k: v for k, v in self._seen.items()
                          if now - v < self.window}
            key = (hotkey, nonce)
            if key in self._seen:
                return False
            self._seen[key] = now
            return True


def verify_headers(headers: dict, *, body: bytes, method: str, target: str,
                   self_hotkey: str, trusted_schemes: dict,
                   nonce_store: NonceStore, max_age: float = 10.0,
                   allowed_skew: float = 2.0,
                   require_receiver: bool = True) -> str:
    """Verify btauth/1 headers. Returns the authenticated sender hotkey.

    Order follows the official docs: shape, receiver, freshness, signature,
    replay. The replay store is only consulted after the signature verifies,
    so unauthenticated traffic cannot poison it.
    """
    h = {k.lower(): v for k, v in headers.items()}
    sender = h.get("x-bittensor-hotkey")
    nonce_raw = h.get("x-bittensor-nonce")
    signature = h.get("x-bittensor-signature", "")
    if h.get("x-bittensor-version") != "1" or not sender or not nonce_raw:
        raise MalformedAuth("missing or invalid btauth/1 headers")
    try:
        nonce = int(nonce_raw)
        sig = bytes.fromhex(signature.removeprefix("0x"))
    except ValueError:
        raise MalformedAuth("nonce or signature is not parseable") from None

    trusted = trusted_schemes.get(sender)
    if trusted is None:
        raise BadSignature("no trusted scheme configured for sender")
    claimed = h.get("x-bittensor-crypto", "sr25519")
    if claimed != trusted:
        raise BadSignature("claimed scheme conflicts with trusted scheme")

    receiver = h.get("x-bittensor-receiver")
    if require_receiver and receiver != self_hotkey:
        raise WrongReceiver("request is not bound to this hotkey")

    age = time.time() - nonce / 1_000_000_000
    if age > max_age or age < -allowed_skew:
        raise StaleRequest("request nonce is outside the freshness window")

    payload = build_payload(scheme=trusted, method=method, target=target,
                            body=body, nonce=nonce, sender=sender,
                            receiver=receiver)
    if trusted == "ed25519":
        ok = ed25519.verify(ss58.decode(sender), payload, sig)
    else:
        ok = _verify_with_sdk(payload, sig, sender)
    if not ok:
        raise BadSignature("signature verification failed")

    if not nonce_store.check_and_add(sender, nonce):
        raise ReplayedRequest("nonce already accepted")
    return sender


def _verify_with_sdk(payload: bytes, sig: bytes, sender: str) -> bool:
    try:
        from bittensor import sp_core
    except ImportError:
        raise BadSignature(
            "sr25519 verification needs the official bittensor SDK; "
            "install bittensor>=11 or use an ed25519 hotkey") from None
    return bool(sp_core.verify(payload, sig, sender))


class CallerPolicy:
    """Authorization after authentication: allowlist plus per-hotkey rate cap."""

    def __init__(self, allowed: set | None = None, max_per_minute: int = 600):
        self.allowed = allowed
        self.max_per_minute = max_per_minute
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, hotkey: str) -> bool:
        if self.allowed is not None and hotkey not in self.allowed:
            return False
        now = time.time()
        with self._lock:
            hits = self._hits[hotkey]
            while hits and now - hits[0] > 60:
                hits.popleft()
            if len(hits) >= self.max_per_minute:
                return False
            hits.append(now)
            return True


def sign_headers_sr25519(*, seed: bytes, receiver: str | None,
                         method: str, target: str, body: bytes,
                         nonce: int | None = None) -> dict:
    """Sign a request with an sr25519 hotkey through the official SDK.

    Sr25519 is the default Bittensor hotkey scheme. Tauway core stays
    dependency free, so this path needs the optional chain extra:
    pip install 'tauway[chain]'. The sender address is derived from the
    seed by the SDK, never trusted from input.
    """
    try:
        from bittensor import sp_core
    except ImportError:
        raise AuthError(
            "sr25519 signing needs the official bittensor SDK; "
            "install tauway[chain] or use an ed25519 hotkey") from None
    keypair = sp_core.Keypair.create_from_seed(
        seed, crypto_type=sp_core.CRYPTO_SR25519)
    sender = keypair.ss58_address
    nonce = nonce if nonce is not None else time.time_ns()
    payload = build_payload(scheme="sr25519", method=method, target=target,
                            body=body, nonce=nonce, sender=sender,
                            receiver=receiver)
    headers = {
        "X-Bittensor-Version": "1",
        "X-Bittensor-Hotkey": sender,
        "X-Bittensor-Nonce": str(nonce),
        "X-Bittensor-Crypto": "sr25519",
        "X-Bittensor-Signature": "0x" + keypair.sign(payload).hex(),
    }
    if receiver:
        headers["X-Bittensor-Receiver"] = receiver
    return headers
