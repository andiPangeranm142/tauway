# Tauway hackathon tracker

Contest: 2026 Bittensor Global Hackathon, Track 2 Developer Tools and Infrastructure.
Final deadline: 19 Jan 2027 22:59 WIB (roster lock 23:59 UTC+8).
Checkpoint 2: 22 Dec 2026 22:59 WIB, Typeform progress, blockers, next steps.
Prizes Track 2: $2,000 / $1,000 / $500. Header pool $17,000, listed places sum
to $12,000, remaining $5,000 unexplained on the prizes tab.

Judging criteria Track 2: problem relevance and usefulness 25, technical
quality and reliability 25, Bittensor-specific value 20, usability and
documentation 15, innovation and ecosystem impact 15.

Deliverables: open-source repository, working prototype, demo video, short
pitch. No live presentation requirement found on the official page.

## Phases

- [x] Kickoff: rules, criteria, prizes, deadline verified live on HackQuest 20 Dec 2026
- [x] Idea check: field read, dashboard and simulator patterns saturated, launch kit chosen
- [x] Market check: v11 removed Axon/Dendrite/Synapse, template archived, docs verified 21 Dec 2026
- [x] MVP scope: scaffold, btauth/1, hardened scoring, red-team gate, doctor, MCP, demo
- [x] Brand: Tauway, the slipway a subnet launches from; no Bittensor or PyPI name collision found
- [x] UI direction: CLI first, terminal ledger identity, no web dashboard
- [x] Build: standard library only Python, 23 tests passing, demo end to end
- [x] Evolution upgrade: field teardown in TEARDOWN.md, signed answers, persistent replay store, sr25519 end to end, validator-side red team, migrate codemod, pytest fixtures, live scan, evidence page, wheel verified
- [ ] Polish and freeze: local node and testnet dry run, external user feedback
- [x] README: proof table, judging highlights, honest limits
- [ ] Pitch story and slides
- [ ] Demo video: MuxPort method, Andi voice clone at natural tempo, frame QA
- [x] Deployment: evidence page live at tauway.pages.dev on Cloudflare Pages
- [x] Repository: public at github.com/andiPangeranm142/tauway
- [ ] Submission: HackQuest form, only on explicit approval from Andi

## Evidence log

- 21 Dec 2026: official signed-requests docs read; ed25519 test vector verified by tauway conformance.
- 21 Dec 2026: 23 unit tests pass in about 1.6 seconds.
- 21 Dec 2026: demo run, honest weight 1.000, copier 0.000, lazy 0.000, replay and unsigned requests rejected with HTTP 401.
- 21 Dec 2026: scaffolded subnet miner and validator run against each other locally, answer HELLO SUBNET, dry-run weight 1.0.
- 21 Dec 2026: red-team gate, hardened PASS, naive FAIL, Sybil share 0.667 naive against 0.000 hardened.
- 21 Dec 2026: evolution upgrade after field teardown. 34 tests pass under
  pytest with the official SDK installed, 33 plus 1 skip without it.
  Validator-side red team: colluding 0.425 naive against 0.000 defended,
  stake majority 0.711 against 0.000. Live scan read 141 subnets, 25 under
  1000 TAO pool liquidity, third-party indexer caveat printed. Wheel
  tauway-0.2.0 built, installed, fixtures and console script verified.
  Evidence page generated and screenshot-checked at 390px.
- 22 Dec 2026: daily audit. Test count corrected to 35 passing plus 1 SDK-gated
  skip (36 collected); deployment and repository tracker items marked done.
  Checkpoint 2 was submitted on 21 Dec 2026 ahead of the 22 Dec 22:59 WIB limit.
