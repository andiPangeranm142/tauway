# Tauway

Tauway is a launch kit for Bittensor v11 subnets. Bittensor 11 removed the
Axon, Dendrite, and Synapse networking stack and replaced it with btauth/1
hotkey-signed HTTP requests. The old subnet template no longer runs, so every
new subnet team now hand-builds the same identity layer, caller policy, replay
protection, and scoring defenses, and most tutorials and coding agents still
teach the removed v10 API. Tauway ships that layer working, tested, and gated.

One command scaffolds a subnet project with a miner that verifies btauth/1
requests, a validator that signs them, hardened incentive scoring, tests, and
a CI gate. A doctor command preflight-checks the project and rejects removed
v10 APIs. A red-team gate measures what copy, Sybil, replay, lazy, and noise
attackers capture from your scoring policy. An MCP server gives coding agents
verified v11 facts and refuses v10 patterns before they reach your codebase.

Tauway is standard library only. It runs anywhere Python 3.10 or newer runs,
with nothing to install and no API key, chain access, or cost required for
local development.

## Quickstart

```bash
pip install tauway
tauway init my-subnet
tauway doctor my-subnet
tauway redteam --gate
tauway demo
tauway conformance
```

From a source checkout instead:

```bash
PYTHONPATH=src python3 -m tauway demo
PYTHONPATH=src python3 -m unittest discover -s tests
```

## What works today

| Capability | Status | Proof |
| --- | --- | --- |
| btauth/1 payload, sign, verify | Working | `tauway conformance` verifies the official ed25519 test vector from the Bittensor docs |
| Replay, freshness, receiver binding, trusted scheme | Working | Unit tests cover replay, stale nonce, wrong receiver, untrusted sender, tampered body |
| Caller policy with allowlist and rate cap | Working | Unit test plus live demo rejection of unsigned and replayed requests |
| Subnet scaffold | Working | `tauway init` creates miner, validator, scoring, tests, CI workflow; the scaffolded miner and validator run against each other locally |
| Doctor preflight | Working | Passes a fresh scaffold, fails a project containing bt.Axon with the v11 replacement named |
| Incentive red-team gate | Working | Measured table below; exit code 1 when hardened scoring leaks past a threshold |
| MCP server for coding agents | Working | stdio JSON-RPC with v11_facts, check_code, redteam_gate, scaffold_plan tools |
| Local end-to-end demo | Working | Three real HTTP miners, signed validator requests, dry-run weights |

Red-team results, deterministic and offline:

| scenario | naive attacker share | hardened attacker share | threshold |
| --- | --- | --- | --- |
| honest | 0.000 | 0.000 | 1.00 |
| lazy | 0.015 | 0.000 | 0.01 |
| copy | 0.200 | 0.000 | 0.01 |
| sybil | 0.667 | 0.000 | 0.20 |
| replay | 0.200 | 0.000 | 0.01 |
| noise | 0.040 | 0.000 | 0.01 |

The naive column is the point. Quality-only scoring, the competent first
pass, pays a copier 20 percent of the reward and a Sybil fan-out 67 percent.
The hardened policy closes all four holes: answers bind to the current round
challenge, one unit of work is paid once to its earliest submitter, a quality
floor sits clear of evaluator noise, and quality is the median of samples.

## Judging highlights

- Problem relevance and usefulness (25): v11 removed the networking stack and
  the template is archived, so the launch path itself is the problem. Tauway
  is that path, end to end, in one command.
- Technical quality and reliability (25): standard library only, 23 automated
  tests, conformance against the official signed-requests test vector, failure
  paths tested for replay, stale, tampered, wrong receiver, and untrusted
  sender.
- Bittensor-specific value (20): btauth/1 wire format byte for byte, SS58
  addresses, trusted-scheme rule from the official docs, v10 to v11 migration
  facts, dry-run weights that map to the bt.SetWeights intent.
- Usability and documentation (15): one-command scaffold, doctor findings
  that name the fix, MCP tools so coding agents stop writing removed APIs.
- Innovation and ecosystem impact (15): the launch kit, conformance check,
  incentive gate, and agent guardrail ship as one product instead of four
  separate tools a subnet team must stitch together.

## Honest limits

- Ed25519 hotkeys sign and verify natively. Sr25519 payloads are built
  identically, but sr25519 signing and verification delegate to the official
  Bittensor SDK when installed, and Tauway refuses with a clear error when it
  is not. Tauway never guesses a crypto scheme.
- The bundled Ed25519 implementation is reference-speed pure Python, not
  constant-time. Use the official SDK signer for mainnet hotkeys.
- Weights are dry-run only. Tauway never sends a chain transaction. Preview
  with client.plan(bt.SetWeights(...), wallet), then execute yourself.
- The replay store is in-process. Multi-process miners need shared storage
  behind the same interface.
- The red-team scenarios are deterministic models of five attack families,
  not a proof that a mechanism is safe against every adversary.

## Architecture

```text
tauway init ──> miner.py (btauth/1 verify, caller policy, replay store)
            └─> validator.py (sign, score, dry-run weights)
            └─> scoring.py (hardened policy) + tests + CI gate
tauway doctor ──> required files, v10 pattern rejection, compile check
tauway redteam ──> naive vs hardened attacker share, CI exit code
tauway mcp ──> v11 facts and v10 rejection for coding agents
tauway demo ──> three live local miners, signed requests, weights
```

## License

MIT. Built for the 2026 Bittensor Global Hackathon, Developer Tools and
Infrastructure track.
