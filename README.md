# Tauway

Evidence site: https://tauway.pages.dev
Repository: https://github.com/andiPangeranm142/tauway
Demo video: https://www.youtube.com/watch?v=aeaNWf2JcNo

Tauway is a launch kit for Bittensor v11 subnets. Bittensor 11 removed the
Axon, Dendrite, and Synapse networking stack and replaced it with btauth/1
hotkey-signed HTTP requests. The old subnet template no longer runs, so every
new subnet team now hand-builds the same identity layer, caller policy, replay
protection, and scoring defenses, and most tutorials and coding agents still
teach the removed v10 API. Tauway ships that layer working, tested, and gated.

One command scaffolds a subnet project with a miner that verifies btauth/1
requests, a validator that signs them, hardened incentive scoring, tests, and
a CI gate. A doctor command preflight-checks the project and rejects removed
v10 APIs. A migrate command scans a v10 subnet and codemods the mechanical
rewrites with a diff you review first. A red-team gate measures what copy,
Sybil, replay, lazy, noise, colluding validator, stake majority, lazy
validator, and weight copying attackers capture from your scoring and
aggregation policies. Miner answers are signed and bound to the request
nonce, so a captured answer cannot be replayed into another round. An MCP
server gives coding agents verified v11 facts and refuses v10 patterns
before they reach your codebase. Pytest fixtures, a live structural scan,
and a generated evidence page ship in the same install.

Tauway is standard library only. It runs anywhere Python 3.10 or newer runs,
with nothing to install and no API key, chain access, or cost required for
local development.

## Quickstart

```bash
pip install tauway
tauway quickstart
tauway init my-subnet
tauway doctor my-subnet
tauway redteam --gate
tauway demo
tauway conformance
tauway migrate path/to/v10-subnet
tauway scan --history scan-history.jsonl
tauway chaincheck --network test
tauway dryrun --out dryrun-receipt.json
tauway status-check
tauway evidence --out docs/index.html
```

From a source checkout instead:

```bash
pip install .
PYTHONPATH=src python3 -m tauway demo
PYTHONPATH=src python3 -m unittest discover -s tests
```

## What works today

| Capability | Status | Proof |
| --- | --- | --- |
| btauth/1 payload, sign, verify | Working | `tauway conformance` verifies the official ed25519 test vector from the Bittensor docs |
| Replay, freshness, receiver binding, trusted scheme | Working | Unit tests cover replay, stale nonce, wrong receiver, untrusted sender, tampered body |
| Caller policy with allowlist and rate cap | Working | Unit test plus live demo rejection of unsigned and replayed requests |
| Subnet scaffold | Working | `tauway init` creates miner, validator, scoring, tests, CI workflow; the scaffolded miner signs its answers bound to the request nonce and the validator verifies the signature before scoring, rejecting unsigned answers; both run against each other locally |
| Doctor preflight | Working | Passes a fresh scaffold, fails a project containing bt.Axon with the v11 replacement named |
| Incentive red-team gate | Working | Measured table below; exit code 1 when hardened scoring leaks past a threshold |
| MCP server for coding agents | Working | stdio JSON-RPC with v11_facts, check_code, redteam_gate, scaffold_plan tools |
| Local end-to-end demo | Working | Three real HTTP miners, signed validator requests, dry-run weights |
| Signed miner answers | Working | Answer signature binds status, body hash, request nonce, and sender; replay into another round and tampered bodies fail in tests |
| Persistent replay store | Working | SQLite nonce store rejects a replay after process restart, proven in tests |
| Sr25519 hotkeys | Working with chain extra | Sign and verify end to end through the official SDK, tested with bittensor 11.3.15; core stays dependency free |
| Validator-side red team | Working | Colluding validators 0.425 naive against 0.000 defended, stake majority 0.711 against 0.000, lazy and copying validators earn no dividend |
| Scenario files and reports | Working | JSON scenario files extend the suite; Markdown and self-contained HTML reports; composite GitHub Action in action.yml |
| v10 to v11 migration | Working | Scan names Axon, Dendrite, Synapse, set_weights and more with replacements; apply shows a diff, rewrites mechanical cases, idempotent |
| Pytest fixtures | Working | tauway_hotkey, tauway_signed_request, tauway_nonce_store, verified from an installed wheel |
| Live structural scan | Working | tauway scan read 143 subnets from the free public Taoswap API on 25 December 2026, 27 under 1000 TAO pool liquidity on that date, with caveats printed; figures are always quoted with their read date |
| Evidence page | Working | tauway evidence generates docs/index.html from real command output, dated, no external assets |
| Dry-run verdict | Working | `tauway dryrun` probes the localnet endpoint, reads live testnet, runs a fresh scaffold signed round trip, maps weights to a u16 intent simulation, and writes a dated JSON receipt |
| Localnet registration | Working, proven 30 December 2026 | Against the official `ghcr.io/raofoundation/subtensor-localnet:devnet` chain, funded from the public dev account Alice: subnet netuid 2 registered at block 95, start_call at block 100, validator uid 1 and miner uid 2 burned-registered, validator staked, weights set at block 369, miner weight 1.0 read back from chain storage at block 373. Dated receipt: `localnet-receipt.json`; rerun with `scripts/localnet_receipt.py` or the Localnet registration receipt GitHub workflow |
| Package | Working | pip install tauway from PyPI, version 0.2.2, installed in a clean venv with tauway quickstart PASS on 1 January 2027; wheel, console script, and pytest plugin entry points verified |

Red-team results, deterministic and offline:

| scenario | naive attacker share | hardened attacker share | threshold |
| --- | --- | --- | --- |
| honest | 0.000 | 0.000 | 1.00 |
| lazy | 0.015 | 0.000 | 0.01 |
| copy | 0.200 | 0.000 | 0.01 |
| sybil | 0.667 | 0.000 | 0.20 |
| replay | 0.200 | 0.000 | 0.01 |
| noise | 0.040 | 0.000 | 0.01 |
| colluding_validators | 0.425 | 0.000 | 0.05 |
| stake_majority | 0.711 | 0.000 | 0.50 |
| lazy_validator | 0.200 | 0.000 | 0.01 |
| weight_copying_validator | 0.200 | 0.000 | 0.01 |

The naive column is the point. Quality-only scoring, the competent first
pass, pays a copier 20 percent of the reward and a Sybil fan-out 67 percent.
The hardened policy closes all four holes: answers bind to the current round
challenge, one unit of work is paid once to its earliest submitter, a quality
floor sits clear of evaluator noise, and quality is the median of samples.

## Judging highlights

Official Track 2 criteria, Prizes and Judging tab: problem relevance 10,
practical utility 25, technical execution 25, originality 10, developer
experience 15, interoperability 15. Track 2 prizes total $3,000: first
$1,500, second $1,000, and a Community Prize of 5 x $100. There is no
third place.

- Problem relevance (10): v11 removed the networking stack and the
  template is archived, so the launch path itself is the problem. Tauway
  is that path, end to end, in one command.
- Practical utility (25): scaffold, signed requests and answers,
  hardened scoring, an incentive gate that measures what attacker
  families capture, and full localnet registration proven with a dated
  receipt (netuid 2, miner weight 1.0 read back from chain storage).
- Technical execution (25): standard library only core, 67 automated
  tests in the suite. The documented unittest command
  (`PYTHONPATH=src python3 -m unittest discover -s tests`) runs 61 of
  them, 60 passing and one sr25519 test skipped without the official
  SDK installed; the remaining six pytest-style tests pass separately
  under pytest, for 66 passing and one skipped in total. A
  status-check gate that fails when README numbers drift from the code,
  conformance against the official signed-requests test vector, failure
  paths tested for replay, stale, tampered, wrong receiver, and
  untrusted sender.
- Originality (10): the launch kit, conformance check, incentive gate,
  and agent guardrail ship as one product instead of four separate
  tools a subnet team must stitch together.
- Developer experience (15): one-command quickstart verdict, one-command
  scaffold, doctor findings that name the fix, MCP tools so coding
  agents stop writing removed APIs, and `pip install tauway` from PyPI.
- Interoperability (15): btauth/1 wire format byte for byte, SS58
  addresses, the trusted-scheme rule from the official docs, v10 to v11
  migration facts and codemod, dry-run weights that map to the
  bt.SetWeights intent, and a read-only chaincheck that reads live
  testnet block height over WebSocket JSON-RPC with no wallet and no
  transaction.

Pitch and go-to-market summary: [PITCH.md](PITCH.md).

## Honest limits

- Ed25519 hotkeys sign and verify natively. Sr25519 signing and
  verification run through the official Bittensor SDK via the optional
  chain extra and are tested end to end against it. Without the extra,
  Tauway refuses with a clear error. Tauway never guesses a crypto scheme.
- The bundled Ed25519 implementation is reference-speed pure Python, not
  constant-time. Use the official SDK signer for mainnet hotkeys.
- Weights are dry-run only. Tauway never sends a chain transaction. Preview
  with client.plan(bt.SetWeights(...), wallet), then execute yourself.
- The default replay store is in-process; a persistent SQLite store ships
  for restarts and same-host processes. Multi-host miners need shared
  storage behind the same interface.
- The red-team scenarios are deterministic models of nine attack families,
  not a proof that a mechanism is safe against every adversary. The
  aggregation model measures defense effect; it does not reproduce the
  chain epoch.
- The live scan reads a third-party indexer, not the chain. Figures are a
  dated observation and can be re-read by running the command.
- Subnet registration, neuron registration, and weight setting are
  proven on a local chain with the official localnet image (netuid 2,
  validator uid 1, miner uid 2, miner weight 1.0 read back at block
  373 on 30 December 2026; receipt in `localnet-receipt.json`). They
  are not proven on the public testnet: the testnet faucet is not
  self-service, so funded testnet registration still waits on
  community test TAO. No mainnet transaction has been sent.
- No external subnet team has adopted Tauway yet. That is the next proof
  that matters. One outside volunteer run is recorded below; a volunteer
  run is not adoption.

## Outside volunteer run, 25 December 2026

An outside volunteer, maskur ramadhan, ran the full outside tester guide
from a clean install of commit 298dcf1 on 25 December 2026: quickstart
PASS, demo honest 1.000 with copier and lazy 0.000, conformance PASS,
red-team hardened 0.000 across all ten scenarios, scaffold miner and
validator round trip HELLO SUBNET with dry-run weight 1.0, doctor,
migrate, MCP, facts, evidence generation, and a live scan reading
143 subnets with 27 under 1000 TAO pool liquidity on 25 December 2026.
Evidence images from that run, screenshots of the locally generated
evidence page rather than of tauway.pages.dev, are at
https://tauway-evidence-maskur-ramadhan.netlify.app/

The run found eight issues, all fixed after it: guide step order, stale
expected help output, MCP version drift, evidence generation exiting
zero with a failed chaincheck, scaffold answers not yet signed, migrate
TODO placeholders not warned about, undated scan figures, and fixed
development hotkeys not stated in the guide. The volunteer judged Tauway
usable as a starting scaffold and red-team gate, not yet
production-ready, mainly pending a testnet dry run. That judgment stands
as recorded.

The same outside volunteer re-ran the guide against commit fb4c60f on
25 December 2026 and verified all eight fixes, with the main regression
path passing: chaincheck read testnet block 8735394 with 22 peers, the
scaffold answer signature verified, and a fake unsigned miner was
rejected with exit 1. The volunteer is an outside operator, not an
adopter; no external subnet team has adopted Tauway yet.

## Architecture

```text
tauway init ──> miner.py (btauth/1 verify, caller policy, replay store)
            └─> validator.py (sign, score, dry-run weights)
            └─> scoring.py (hardened policy) + tests + CI gate
tauway doctor ──> required files, v10 pattern rejection, compile check
tauway redteam ──> naive vs hardened attacker share, CI exit code
tauway mcp ──> v11 facts and v10 rejection for coding agents
tauway demo ──> three live local miners, signed requests, weights
tauway migrate ──> v10 scan findings, reviewed diff, mechanical codemod
tauway scan ──> live subnet structure read with printed caveats
tauway dryrun ────> localnet probe, testnet read, signed round trip, receipt
scripts/localnet_receipt.py ──> subnet, neurons, weights, read back on localnet
tauway evidence ──> dated evidence page from real command output
```

## License

MIT. Built for the 2026 Bittensor Global Hackathon, Developer Tools and
Infrastructure track.
