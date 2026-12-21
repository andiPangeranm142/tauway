"""Pure-Python Ed25519 (RFC 8032), standard library only.

Deliberately dependency-free so Tauway runs anywhere Python 3.10+ runs.
This is a reference-speed implementation for signing requests and verifying
signatures, not a constant-time production signer for high-value keys.
For mainnet hotkeys, prefer the official Bittensor SDK signer.
"""
import hashlib

_Q = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _Q - 2, _Q)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _xrecover(y: int) -> int:
    xx = (y * y - 1) * pow(_D * y * y + 1, _Q - 2, _Q) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x % 2 != 0:
        x = _Q - x
    return x


_BY = (4 * pow(5, _Q - 2, _Q)) % _Q
_BX = _xrecover(_BY)
_B = (_BX, _BY)


# Extended coordinates (X, Y, Z, T) with x = X/Z, y = Y/Z, T = XY/Z.
# Avoids a modular inversion per addition; one inversion at the end.
_D2 = (2 * _D) % _Q


def _to_ext(P):
    x, y = P
    return (x, y, 1, x * y % _Q)


def _from_ext(P):
    x, y, z, _t = P
    zinv = pow(z, _Q - 2, _Q)
    return (x * zinv % _Q, y * zinv % _Q)


def _add_ext(P, Q):
    x1, y1, z1, t1 = P
    x2, y2, z2, t2 = Q
    a = (y1 - x1) * (y2 - x2) % _Q
    b = (y1 + x1) * (y2 + x2) % _Q
    c = _D2 * t1 * t2 % _Q
    d = 2 * z1 * z2 % _Q
    e = (b - a) % _Q
    f = (d - c) % _Q
    g = (d + c) % _Q
    h = (b + a) % _Q
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)


def _add(P, Q):
    return _from_ext(_add_ext(_to_ext(P), _to_ext(Q)))


def _mul(P, e: int):
    Q = (0, 1, 1, 0)
    base = _to_ext(P)
    while e > 0:
        if e & 1:
            Q = _add_ext(Q, base)
        base = _add_ext(base, base)
        e >>= 1
    return _from_ext(Q)


def _encode_point(P) -> bytes:
    x, y = P
    bits = [(y >> i) & 1 for i in range(255)] + [x & 1]
    return bytes(sum(bits[i * 8 + j] << j for j in range(8)) for i in range(32))


def _decode_point(data: bytes):
    if len(data) != 32:
        raise ValueError("encoded point must be 32 bytes")
    y = int.from_bytes(data, "little") & ((1 << 255) - 1)
    sign = (data[31] >> 7) & 1
    x = _xrecover(y)
    if x & 1 != sign:
        x = _Q - x
    return x, y


def _clamp(h: bytes) -> int:
    a = int.from_bytes(h[:32], "little")
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a


def public_key(seed: bytes) -> bytes:
    if len(seed) != 32:
        raise ValueError("seed must be 32 bytes")
    h = hashlib.sha512(seed).digest()
    return _encode_point(_mul(_B, _clamp(h)))


def sign(seed: bytes, message: bytes) -> bytes:
    h = hashlib.sha512(seed).digest()
    a = _clamp(h)
    pub = _encode_point(_mul(_B, a))
    r = int.from_bytes(hashlib.sha512(h[32:] + message).digest(), "little") % _L
    R = _encode_point(_mul(_B, r))
    k = int.from_bytes(hashlib.sha512(R + pub + message).digest(), "little") % _L
    s = (r + k * a) % _L
    return R + s.to_bytes(32, "little")


def verify(public: bytes, message: bytes, signature: bytes) -> bool:
    if len(public) != 32 or len(signature) != 64:
        return False
    try:
        R = _decode_point(signature[:32])
        A = _decode_point(public)
    except ValueError:
        return False
    s = int.from_bytes(signature[32:], "little")
    if s >= _L:
        return False
    k = int.from_bytes(
        hashlib.sha512(signature[:32] + public + message).digest(), "little") % _L
    return _mul(_B, s) == _add(R, _mul(A, k))
