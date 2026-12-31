# Tauway pitch and go-to-market summary

Tauway is the slipway a Bittensor subnet launches from. It is an open
source launch kit for builders moving to Bittensor v11, where the old
networking stack no longer exists and the familiar starting template no
longer runs.

## The problem

Bittensor v11 removed Axon, Dendrite, and Synapse. Signed HTTP requests
under the btauth/1 scheme replaced them, and the official subnet template
that builders used to copy is archived. A team starting a subnet today
must rebuild the launch path by hand: request signing, replay defense,
miner and validator wiring, scoring that resists gaming, and a way to
prove the whole thing registers and sets weights before real funds are
involved. Each piece is small. Getting all of them right, in the right
order, is where launches stall or ship with holes an attacker finds
first.

## The product

One install, `pip install tauway`, gives a subnet builder:

- A one-command scaffold that creates a miner, a validator, scoring,
  tests, and a CI workflow that run against each other locally.
- btauth/1 signing and verification with replay, freshness, receiver
  binding, trusted-scheme, and caller policy checks, plus signed miner
  answers bound to the request nonce and a persistent SQLite replay
  store.
- Hardened incentive scoring with a red-team gate that measures what
  attacker families capture before a mechanism ships.
- A doctor preflight that rejects removed v10 APIs, a migration scan and
  codemod for v10 code, and MCP tools so coding agents stop writing
  APIs that no longer exist.
- A read-only chaincheck over WebSocket JSON-RPC with no wallet, and a
  dry-run receipt that previews weight intent without sending a
  transaction.

## Proof, not claims

- Conformance: the btauth/1 implementation passes the official
  signed-requests ed25519 test vector.
- Red-team gate: under quality-only scoring, a copier captures 0.200 of
  the reward and a Sybil fan-out captures 0.667. Under the hardened
  policy both capture 0.000. Replay, lazy, noise, colluding validator,
  stake majority, lazy validator, and weight copying scenarios also
  drop to 0.000, and the gate passes the hardened policy while failing
  the naive one.
- Localnet registration: a full registration ran against the official
  subtensor localnet image. Subnet netuid 2 registered, validator and
  miner joined, weights were set, and miner weight 1.0 was read back
  from chain storage. The dated receipt ships in the repository as
  `localnet-receipt.json` and reruns from
  `scripts/localnet_receipt.py`.
- Distribution: Tauway is published on PyPI as version 0.2.2, and a
  clean install passes the one-command quickstart.
- Outside operation: an outside operator, maskur ramadhan, installed
  Tauway from scratch and ran the quickstart, conformance, demo,
  red-team gate, scaffold, migration, and MCP checks. That is outside
  operation evidence. It is not adoption by an external subnet team,
  and Tauway does not claim it as such.

## Who it serves

The first user is a subnet builder migrating from v10 to v11, or
starting a new subnet on v11 with no working template to copy. The
second user is the coding agent assisting that builder: the MCP tools
give the agent verified v11 facts, a code check against removed APIs, a
red-team gate, and a scaffold plan, so generated code targets the SDK
that exists.

## Go to market

Tauway ships where subnet builders already work. PyPI is the install
path, one command with no build step. GitHub is the source, the issue
tracker, and the rerunnable proof: CI, the localnet receipt workflow,
and the test suite. The MCP server puts Tauway inside the coding agent
workflow, which is where v10 habits get written into new code. The
evidence page and demo video carry the proof for anyone evaluating
before installing.

The honest limit is adoption. No external subnet team has adopted
Tauway yet. The next step is builder outreach to teams migrating to
v11, with adoption counted only when an external team builds on Tauway
in its own repository or says so in writing.

## Business model

Tauway is an open source launch kit. It has no revenue and no claimed
user count. The value it creates is launch time saved and incentive
holes closed before they cost a subnet real rewards. Any future paid
layer, such as hosted conformance checks or migration support, would
build on the open core rather than replace it. Nothing in that sentence
is a promise; it is the direction the proof points.

## Links

- Evidence: https://tauway.pages.dev
- Demo video: https://www.youtube.com/watch?v=aeaNWf2JcNo
- PyPI: https://pypi.org/project/tauway/
- Repository: https://github.com/andiPangeranm142/tauway
