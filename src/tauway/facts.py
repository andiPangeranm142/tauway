"""Verified Bittensor v11 facts, sourced from the official docs.

Sources checked 21 Dec 2026:
- https://www.bittensor.com/docs/guides/signed-requests
- https://www.bittensor.com/docs/migration
"""

V11_FACTS = [
    "Bittensor 11 is one package: SDK, btcli, and wallet together. Install with: pip install -U bittensor",
    "v11 has no miner/validator networking stack: bt.Axon, bt.Dendrite, bt.Synapse, bt.StreamingSynapse, bt.SubnetsAPI, and bt.Tensor do not exist.",
    "Miner and validator identity is btauth/1: hotkey-signed HTTP requests via bt.http_auth.sign and bt.http_auth.verify, with no server or client attached.",
    "The btauth/1 payload is eight lines: btauth/1, scheme, uppercase method, percent-encoded target, sha256 of raw body hex, nonce in nanoseconds, sender ss58, receiver ss58 or '-'.",
    "Publish a miner endpoint on chain with bt.ServeAxon and set weights with the bt.SetWeights intent through client.plan / client.execute.",
    "bt.Subtensor keeps its name but is a new client: typed reads on namespaces such as sub.subnets and sub.staking, mutations as intent dataclasses. AsyncSubtensor and MockSubtensor are gone; test against a local node.",
    "The wallet moved into the package: from bittensor.wallet import Wallet. Wallets on disk stay keyfile-compatible.",
    "Environment variables changed: BT_NETWORK replaces BT_SUBTENSOR_NETWORK, BT_WALLET replaces BT_WALLET_NAME, BT_AXON_* and BT_LOGGING_* are gone.",
    "bt.Config and SDK argparse are gone. Scripts own their argument parsing; the SDK reads nothing from sys.argv.",
    "The trusted crypto scheme for a sender comes from server configuration or the account registry, never from the X-Bittensor-Crypto header.",
    "Hash the raw received body bytes before parsing. Re-serializing JSON changes the hash and rejects valid requests.",
    "Discovery comes from the metagraph: each neuron endpoint is n.axon as ip:port, published via serve-axon.",
]

V10_PATTERNS = {
    "Axon": "bt.Axon is removed in v11. Serve plain HTTP and verify callers with btauth/1 (bt.http_auth.verify).",
    "Dendrite": "bt.Dendrite is removed in v11. Send signed HTTP requests with bt.http_auth.sign headers.",
    "Synapse": "bt.Synapse is removed in v11. Use your own request and response models; signing covers raw bytes.",
    "AsyncSubtensor": "AsyncSubtensor is gone. Use: async with bt.Subtensor() as client.",
    "MockSubtensor": "MockSubtensor is gone. Test against a local node or Tauway local demo miners.",
    "bt.Wallet": "Wallet moved: from bittensor.wallet import Wallet.",
    "add_stake": "Mutations are intents now: client.execute(bt.AddStake(...), wallet). Preview with client.plan first.",
    "get_balance": "Reads are typed namespaces now: sub.balances.get(address).",
    "bt.Config": "bt.Config is gone. Scripts own their argument parsing.",
    "bt.logging": "bt.logging is gone. Use the standard logging module under the bittensor namespace.",
    "BT_SUBTENSOR_NETWORK": "Renamed to BT_NETWORK.",
    "BT_AXON_": "BT_AXON_* variables are gone in v11.",
}


def check_code(code: str) -> list:
    findings = []
    for pattern, fix in V10_PATTERNS.items():
        if pattern in code:
            findings.append({"pattern": pattern, "fix": fix})
    return findings
