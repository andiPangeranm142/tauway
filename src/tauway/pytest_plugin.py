"""Pytest fixtures for subnet code, plus plain factories for any runner.

Install Tauway and three fixtures appear in your test suite:
tauway_hotkey (a fresh ed25519 hotkey), tauway_signed_request (a factory
for btauth/1 headers), and tauway_nonce_store. The factories underneath
are plain functions, so unittest and other runners can use them too.
"""
import os

from . import btauth, ed25519, ss58


def make_hotkey(seed: bytes | None = None) -> dict:
    seed = seed or os.urandom(32)
    return {"seed": seed, "address": ss58.encode(ed25519.public_key(seed))}


def signed_request(hotkey: dict, *, receiver: str, body: bytes,
                   method: str = "POST", target: str = "/task",
                   nonce: int | None = None) -> dict:
    return btauth.sign_headers(
        seed=hotkey["seed"], sender=hotkey["address"], receiver=receiver,
        method=method, target=target, body=body, nonce=nonce)


try:
    import pytest

    @pytest.fixture
    def tauway_hotkey():
        return make_hotkey()

    @pytest.fixture
    def tauway_signed_request():
        return signed_request

    @pytest.fixture
    def tauway_nonce_store():
        return btauth.NonceStore()
except ImportError:  # pytest is optional; factories above still work
    pass
