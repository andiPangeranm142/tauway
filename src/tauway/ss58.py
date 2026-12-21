"""SS58 address encoding (prefix 42, the Bittensor/Polkadot generic format)."""
import hashlib

_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58encode(data: bytes) -> str:
    n = int.from_bytes(data, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)
        out = _ALPHABET[r] + out
    pad = len(data) - len(data.lstrip(b"\x00"))
    return "1" * pad + out


def _b58decode(text: str) -> bytes:
    n = 0
    for ch in text:
        idx = _ALPHABET.find(ch)
        if idx < 0:
            raise ValueError(f"invalid base58 character: {ch!r}")
        n = n * 58 + idx
    pad = len(text) - len(text.lstrip("1"))
    body = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    return b"\x00" * pad + body


def encode(public_key: bytes, prefix: int = 42) -> str:
    if len(public_key) != 32:
        raise ValueError("public key must be 32 bytes")
    if not 0 <= prefix < 64:
        raise ValueError("only single-byte SS58 prefixes (0-63) are supported")
    payload = bytes([prefix]) + public_key
    checksum = hashlib.blake2b(b"SS58PRE" + payload, digest_size=64).digest()[:2]
    return _b58encode(payload + checksum)


def decode(address: str) -> bytes:
    raw = _b58decode(address.strip())
    if len(raw) != 35:
        raise ValueError("SS58 address must decode to 35 bytes (prefix, key, checksum)")
    payload, checksum = raw[:33], raw[33:]
    expected = hashlib.blake2b(b"SS58PRE" + payload, digest_size=64).digest()[:2]
    if checksum != expected:
        raise ValueError("SS58 checksum mismatch")
    return payload[1:]
