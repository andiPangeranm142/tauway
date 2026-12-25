# Checkpoint 2 draft

Historical draft as submitted in December 2026. Figures below are dated
to that submission. Current state, including the outside volunteer run
of 25 December 2026, is in README.md.

Project: Tauway, a launch kit for Bittensor v11 subnets.
Track: Developer Tools and Infrastructure.

## Progress

Tauway is built and running locally. Bittensor 11 removed the Axon, Dendrite,
and Synapse networking stack, and the old subnet template no longer runs, so
Tauway ships the replacement layer as one product:

- One-command scaffold that creates a subnet project with a miner serving
  plain HTTP, a validator that signs btauth/1 requests, hardened scoring,
  tests, and a CI workflow.
- A btauth/1 library implementing the official wire format, verified against
  the official ed25519 test vector from the Bittensor docs. Replay, freshness,
  receiver binding, trusted-scheme, and caller policy checks are implemented
  and unit tested.
- Hardened incentive scoring with an incentive red-team gate. Measured
  attacker share: copy 0.200 naive against 0.000 hardened, Sybil 0.667
  against 0.000, replay 0.200 against 0.000. The gate exits non-zero in CI
  when a policy leaks past its threshold.
- A doctor preflight command that checks a subnet project and rejects removed
  v10 APIs with the v11 replacement named.
- An MCP server that gives coding agents verified v11 facts and rejects v10
  patterns before they reach a subnet codebase.
- A local end-to-end demo with three real HTTP miners. The honest miner earns
  weight 1.000, the copier and lazy miners earn 0.000, and replayed and
  unsigned requests are rejected.

The package core is standard library only Python with 35 automated tests
passing, plus one more when the official SDK is installed. Since the first
checkpoint draft, Tauway also gained signed miner
answers bound to the request nonce, a persistent replay store, sr25519 sign
and verify end to end through the official SDK, validator-side red-team
scenarios (colluding validators, stake majority, lazy validator, weight
copying validator) with scenario files and HTML reports, a v10 to v11
migration scan and codemod, pytest fixtures, a live structural scan reading
141 subnets, a generated evidence page, and a verified installable wheel.
The scaffolded miner and validator have been run against each other locally.

## Blockers

- Sr25519 now signs and verifies end to end through the official SDK.
  Testing the scaffolded subnet against a local node and a testnet dry run
  is the remaining chain-side blocker.
- No external users yet. The tool needs subnet builders outside this project
  to run the scaffold and report where it breaks.
- The demo video is not recorded yet. The public repository is live at
  https://github.com/andiPangeranm142/tauway and the evidence site at
  https://tauway.pages.dev.

## Next steps

1. Wire and test the sr25519 path with the official SDK against a local node,
   then a testnet dry run of the scaffolded subnet.
2. Add more red-team scenarios, including colluding validators and stake
   majority cases, and a scenario file format teams can extend.
3. Get the scaffold in front of subnet builders for feedback, and publish the
   Python package so teams can install it directly.
4. Record the demo video and write the pitch before the 19 Jan 2027 final
   submission deadline.
