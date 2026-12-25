# Field teardown, Track 2 Developer Tools

Written 21 Dec 2026 from public sources only. Patterns are adopted as ideas
with original Tauway code, names, text, and design. No rival code, copy, or
visual identity is reused. Licenses noted where verified; where a license was
not verified, nothing is copied and only the public feature pattern is judged.

Scoring lens, official Track 2 criteria verified live on HackQuest
25 Dec 2026, Prizes and Judging tab: technical implementation and code
quality 30, Bittensor integration depth 25, usefulness and developer
experience 20, documentation and usability 15, innovation and
originality 10. Prizes Track 2: $2,000 / $1,000 / $500. The Overview tab
lists generic weights 25/25/25/25 and names community voting as a
factor, an unresolved inconsistency on the official page. Demo video
maximum 3 minutes.

## assay (MIT, on PyPI)

Public proof: seven scripted adversaries against a scoring adapter, one exit
code for CI, composite GitHub Action, live subnet scan and history series,
dated evidence reports, conformance checks, hundreds of tests.
Perfect patterns: adversary measurement instead of claims, evidence trail that
a judge can re-run, CI gate with regression failure, honest limits section.
Verdict for Tauway: adopt the measurement and evidence discipline, extend our
red-team to validator-side attacks, ship a GitHub Action and a generated
evidence page. Reject copying its scan ranking product: a subnet health
ranking is saturated and would make Tauway a clone on the axis assay owns.

## simnet (Apache-2.0) and localnet-lite (MIT)

Public proof: in-process simulated chain for SDK v11, pytest fixtures, chain
error names, adversarial scenarios, mainnet epoch replay matching consensus,
incentive, and dividends on 107 of 107 subnets for simnet and 133 of 133 for
localnet-lite.
Perfect patterns: pytest fixtures as the adoption surface, replay against
real chain state as fidelity proof, scenario files a team can extend.
Verdict for Tauway: adopt pytest fixtures and scenario files. Reject building
another simulated chain or Yuma epoch engine: two rivals already prove that
axis better than a late copy could, and it would burn the remaining window.

## TaoWire (Apache-2.0, alpha, pre-existing since Oct 2026)

Public proof: networking kit in four languages, signed answers bound to the
request nonce and sender, replay store, rate limits, caller policy, MCP
server, v10 to v11 migration scan and codemod.
Perfect patterns: signed answers so a validator never trusts an unsigned
miner reply, persistent replay protection, migration tooling for the v10
fleet that v11 stranded.
Verdict for Tauway: adopt signed answers with our own wire format, a
persistent replay store, and a migrate scan plus safe codemod. Reject the
multi-language matrix and streaming layer: breadth without depth, and the
alpha warning shows the risk. Note TaoWire predates the hackathon, so its
existence also proves demand for exactly this layer.

## Starter and template repos

Public proof: a v11 master repo with template, example subnet, docs, and
agent prompts; the official v10 template is archived and does not run on v11.
Perfect pattern: time to first working subnet measured in minutes.
Verdict for Tauway: keep scaffold as the front door, but a template alone is
now table stakes. Tauway must win on what happens after scaffolding: signing,
scoring defense, migration, and evidence in one install.

## TensorSim, Subnet Red Team Kit, YumaSim, SubnetLab

Public proof: Yuma simulators with adversarial scenarios, A/B defense
comparison, parameter sweeps, audit scores, HTML and Markdown reports,
GitHub Action gates.
Perfect patterns: A/B comparison that quantifies a defense, self-contained
report files, sweep tables instead of single numbers.
Verdict for Tauway: adopt A/B naive versus hardened reporting, HTML report,
and scenario files. Reject another consensus simulator dashboard: at least
four rivals occupy it and judges have seen the shape.

## SubtensorGuard, Cost Observatory, TaoPulse, dashboards

Public proof: live RPC reads, MCP servers for coding agents, zero dependency
toolkits, subnet economics and anomaly panels.
Perfect patterns: MCP as a distribution channel to coding agents, live data
with no key and no cost, zero dependency install.
Verdict for Tauway: adopt a live read-only scan command with dated output and
honest caveats, keep zero runtime dependencies, keep MCP. Reject a health
dashboard or price panel: saturated, and it repeats a pattern that has not
brought rewards before.

## What Tauway becomes

One install that takes a subnet from nothing to defensible: scaffold, signed
requests and signed answers, hardened scoring, miner-side and validator-side
red-team gate, v10 migration codemod, doctor preflight, pytest fixtures,
MCP facts, live structural scan, and a generated evidence page. No rival
covers that whole path; each rival owns one segment of it. The claim is
breadth with measured proof at every step, not depth on a single axis.

## Round 2, 22 Dec 2026

Field re-read from public sources. assay grew to 743 tests, 13 commands, a
reward model reproducing on-chain incentive across 17 mainnet subnets, dated
history reports that flag overturned directions, and a status-check that
fails the build when published numbers drift from the code. simnet plugs into
the SDK substrate seam with chain error names and no node, Docker, or test
TAO. Official Bittensor docs now ship a localnet Docker image with a
pre-funded dev account, and the testnet faucet is disabled, so a funded
testnet dry run is not freely available.

Adopted this round, original code: a status-check docs truth gate that
recounts README test and scenario claims from source; scan history JSONL
with dated deltas so direction changes are re-readable; a one-command
quickstart verdict so an outside builder gets the whole proof chain without
discovering five commands; and a read-only chaincheck over a stdlib
WebSocket JSON-RPC client that reads live testnet block height with no
wallet, no transaction, and proxy CONNECT support.

Rejected: chasing assay test count or its reward-model axis, a simulated
chain, and a funded testnet registration while the faucet is disabled and
no test TAO is available without asking the community. The full localnet
dry run remains open until Docker or a source build is available in this
environment; chaincheck proves the chain side answers and names the exact
endpoint a scaffold targets, and its caveat says so.

## Round 3, 25 Dec 2026

Field re-read from public sources the same day the outside retest
closed. The proof bar moved again. simnet replays 107 real mainnet
epochs to chain rounding, runs 72 differential steps against the
official localnet runtime, and runs three real mainnet subnet
codebases in CI. localnet-lite replays 133 of 133 mainnet subnet
epochs, ships on PyPI with trusted publishing, and tests fresh-user
docs on three operating systems. assay reached 1,149 tests, 20
commands, PyPI distribution, and a recorder reading 132 subnets
twice a day with dated findings on real subnets. TaoWire overlaps
Tauway almost one to one across four languages and predates the
hackathon, so its eligibility and December progress are the largest
unknown in the field. tensortape is the most original newcomer:
recorded validator to miner traffic with signatures redacted before
disk, offline replay, audit checks, and rescoring gates. Red Team
Kit shipped a 24 Dec update with a live testnet case study.
SubtensorGuard, YumaSim, and TensorSim present thinner public proof.

One-standard estimate this round under the earlier lens, since
corrected to technical 30, Bittensor integration 25, usefulness 20,
documentation 15, innovation 10 with the same ordering: simnet 95,
localnet-lite 92, assay 90, TaoWire 89 as an entry with the
eligibility unknown, tensortape 84, Tauway 81 before this round,
Red Team Kit 80. These are estimates from public proof, not judge
scores, and unread proof is scored as absent.

Adopted this round, original code: a dryrun verdict that probes the
official localnet endpoint, reads live testnet, runs a fresh
scaffold signed round trip, maps weights to a u16 intent simulation
labeled not sent, and writes a dated JSON receipt a judge can
re-run and compare. The receipt pattern adapts the recorded
evidence idea without copying any rival format. CI now runs
quickstart and status-check on every push, the composite action
runs conformance before the red-team gate, and Tauway is live on
PyPI through trusted publishing with no token in the repository,
pip install tauway verified in a clean venv on 25 Dec 2026.

Dry-run state, stated plainly: on 25 Dec 2026 the verdict was
PARTIAL. Testnet block 8735615 with 21 peers was read live, the
signed round trip answered HELLO SUBNET with the signature verified
and dry-run weight 1.0, and no localnet answered at
ws://127.0.0.1:9944 in this environment, where Docker and Podman
are not installed. Official docs ship the localnet image
ghcr.io/raofoundation/subtensor-localnet:devnet with a pre-funded
dev account, and the public testnet faucet is not self-service, so
funded registration still needs that image on a machine with
Docker, a source build, or community test TAO. No transaction was
built, signed, or sent, and no wallet was touched.

Rejected: building a simulated chain against simnet and
localnet-lite, and calling a read-only probe a registration. PyPI
is live. The next proof that matters is a full localnet
registration receipt, then one external subnet team.
