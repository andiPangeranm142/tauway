# Try Tauway in about 20 minutes

Hi, and thanks for trying Tauway. I am building it for the 2026 Bittensor
Global Hackathon, Developer Tools and Infrastructure track, and the one
proof it still needs is a subnet builder outside this project running the
scaffold and telling me where it breaks. That is you, if you are willing.

Tauway is a launch kit for Bittensor v11 subnets. Bittensor 11 removed the
Axon, Dendrite, and Synapse networking stack and replaced it with btauth/1
hotkey-signed HTTP requests. Tauway ships that replacement layer working:
one-command scaffold, signed requests and signed answers, hardened scoring,
a two-sided red-team gate, v10 to v11 migration, doctor preflight, pytest
fixtures, and an MCP facts server for coding agents.

Links:

- Repository: https://github.com/andiPangeranm142/tauway
- Evidence page: https://tauway.pages.dev
- Demo video: https://www.youtube.com/watch?v=JPQlQiJgqn8

Honest limits before you start:

- Tauway is not on PyPI yet. Install from git, exactly as written below.
  If a command anywhere says `pip install tauway`, that is wrong today.
- Everything in this guide runs locally. No chain transaction is sent, no
  wallet is needed, no API key, and nothing costs money.
- Weights are dry-run only. Tauway never sends a chain transaction.
- The bundled ed25519 implementation is reference-speed pure Python, not
  constant-time. Do not use the development seeds in this guide for real
  hotkeys. Use the official SDK signer for mainnet.
- Sr25519 needs the optional chain extra with the official Bittensor SDK.
  This guide does not need it. Without the extra, Tauway refuses sr25519
  with a clear error instead of guessing a scheme.
- One outside volunteer run is recorded in the README (25 December 2026).
  No external subnet team has adopted Tauway yet. Your run is still a test,
  not an adoption claim.

Total time: about 20 minutes if nothing breaks, 30 if something does.
Please keep notes as you go. The feedback questions are at the end, and
the most useful answer is the exact step where you got confused.

## Step 0. Prerequisites, about 2 minutes

You need:

- Python 3.10 or newer
- git
- A terminal. macOS, Linux, or Windows with PowerShell or WSL all work.
  The commands below are written for macOS and Linux shells. Windows
  notes are marked where they differ.

Check your versions:

```bash
python3 --version
git --version
```

Expected output, your exact numbers will differ:

```text
Python 3.12.3
git version 2.43.0
```

If Python is older than 3.10, install a newer Python first from
https://www.python.org/downloads/ and use that interpreter everywhere
below. On Windows, `python` often replaces `python3`, and the Python
launcher `py -3.12` is the safest way to pick a version.

## Step 1. Install from git, about 3 minutes

Create a clean folder and a virtual environment, then install Tauway
from the public repository:

```bash
mkdir tauway-test
cd tauway-test
python3 -m venv .venv
source .venv/bin/activate
pip install git+https://github.com/andiPangeranm142/tauway
tauway --help
```

Windows PowerShell instead of the `source` line:

```powershell
.venv\Scripts\Activate.ps1
```

Expected output of the last command:

```text
usage: tauway [-h]
              {init,doctor,redteam,migrate,scan,quickstart,status-check,chaincheck,dryrun,evidence,demo,conformance,facts,mcp}
              ...

Launch kit for Bittensor v11 subnets: scaffold, sign, score, gate.
```

The install takes about 10 seconds on a normal connection. Tauway core
has zero runtime dependencies, so pip should not pull a long list of
packages. If pip installs dozens of packages, something is off, tell me.

Optional, only if you want to read the source while testing:

```bash
git clone https://github.com/andiPangeranm142/tauway.git
```

That clone takes about 2 seconds. You do not need it for the rest of
this guide.

Now the one-command verdict, about 1 minute:

```bash
tauway quickstart
```

Expected: conformance PASS, demo weights honest 1.000 copier 0.000 lazy
0.000, red-team gate PASS, scaffold plus doctor PASS, ending with
QUICKSTART PASS. If any line fails, copy the exact output into your
feedback. Then continue below for the step-by-step path.

## Step 2. Run the demo, about 1 minute

Three real HTTP miners run on localhost. A validator sends each one a
btauth/1 signed request. The honest miner answers, the copier returns
the honest bytes late, the lazy miner returns whitespace.

```bash
tauway demo
```

Expected output. The validator address is a development hotkey and will
match this exactly, because the demo seed is fixed:

```text
validator 5HMuAqymF33H73ZiBpmZ3TigFzHCopV9doyb9UfQdyDgZMUp
miner honest: HTTP 200 answer='HELLO SUBNET'
miner copier: HTTP 200 answer='HELLO SUBNET'
miner lazy: HTTP 200 answer='   '
replay of a captured request rejected: True
unsigned request rejected: True
dry-run weights (no chain transaction sent):
  honest: 1.000
  copier: 0.000
  lazy: 0.000
```

It finishes in under a second. The point to check: honest earns 1.000,
copier and lazy earn 0.000, and a replayed captured request plus an
unsigned request are both rejected.

## Step 3. Verify conformance, under 1 minute

This checks Tauway signing against the official btauth/1 ed25519 test
vector from the Bittensor docs.

```bash
tauway conformance
```

Expected output:

```text
official btauth/1 ed25519 vector: PASS
```

## Step 4. Run the red-team gate, about 1 minute

Ten attack scenarios run against a naive scoring policy and against
Tauway hardened scoring and aggregation. The naive column is what an
unguarded first pass leaks. The hardened column should be zero across
the board, and the gate exits non-zero in CI when a defended share
crosses its threshold.

```bash
tauway redteam --gate
echo $?
```

Expected output:

```text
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
hardened gate: PASS
naive gate: FAIL
0
```

On Windows PowerShell, `echo $?` does not apply. The two PASS and FAIL
lines are the part that matters. These scenarios are deterministic
models of attack families, not a proof that a mechanism is safe against
every adversary. If you can think of an attack family that is missing,
that is exactly the feedback I need.

## Step 5. Scaffold your own subnet, about 2 minutes

```bash
tauway init my-subnet
cd my-subnet
ls
```

Expected output:

```text
created my-subnet
next: tauway doctor my-subnet && tauway redteam --gate
README.md  miner.py  pyproject.toml  scoring.py  tests  validator.py
```

Open `miner.py` and `validator.py` for a minute. The miner serves plain
HTTP, verifies btauth/1 signed requests, and signs its answers bound to
the request nonce. The validator signs requests, verifies the answer
signature before scoring, scores with the hardened policy, and prints
dry-run weights. Note anything that reads unclear. That is feedback
gold.

## Step 6. Run miner and validator against each other, about 5 minutes

This is the most important step. Three sub-steps, two terminals.

### 6a. Print the validator hotkey

The miner only trusts validators you configure, so first ask the
validator who it is:

```bash
python validator.py --print-hotkey
```

Expected output: one SS58 address on its own line, starting with `5`.
Copy it exactly. You will paste it in the next step.

Both scaffold hotkeys are fixed development identities: the validator
seed and the miner seed are constants in the generated code, so every
fresh scaffold prints the same two addresses, and the validator address
matches the demo validator in step 2. That is deliberate for a local
test and unsafe anywhere else. Before testnet, replace both seeds with
real hotkeys from the official SDK wallet.

### 6b. Start the miner trusting that hotkey

In the same terminal, replace `<validator-hotkey>` with the address
from step 6a, keeping the quotes:

```bash
TRUSTED_VALIDATORS='{"<validator-hotkey>": "ed25519"}' python miner.py --port 8091
```

Expected output: the miner prints its own hotkey, an SS58 address
starting with `5`, and then stays running. Leave this terminal open.
Copy the miner hotkey. On Windows PowerShell, set the variable first:

```powershell
$env:TRUSTED_VALIDATORS='{"<validator-hotkey>": "ed25519"}'
python miner.py --port 8091
```

### 6c. Query the miner from a second terminal

Open a second terminal, activate the same virtual environment, go to
the `my-subnet` folder, and replace `<miner-hotkey>` with the address
the miner printed:

```bash
cd tauway-test
source .venv/bin/activate
cd my-subnet
python validator.py --miner-hotkey <miner-hotkey>
```

Expected output: the validator reports the miner answer
`HELLO SUBNET`, `"answer_signature_verified": true`, and a dry-run
weight of `1.0`. No chain transaction is sent. The miner signs its
answer bound to the request nonce and sender, and the validator
verifies that signature before scoring; an unsigned or wrongly signed
answer is rejected with an error and nothing is scored. If you see
that output, the full signed request and signed answer round trip
works on your machine.

When you are done, stop the miner with Ctrl+C in its terminal.

## Step 7. Doctor preflight, about 1 minute

Doctor checks the project structure and rejects removed v10 APIs with
the v11 replacement named.

```bash
tauway doctor .
```

Expected output: a list of checks marked ok and a final PASS. Then try
breaking it on purpose. Add a line with a removed v10 API to a scratch
file and run doctor again:

```bash
echo 'import bittensor as bt; axon = bt.Axon()' > scratch_v10.py
tauway doctor .
rm scratch_v10.py
```

Expected output: doctor FAILS and names the v10 pattern plus its v11
replacement. Delete the scratch file afterwards as shown, then doctor
should PASS again.

## Step 8. Migrate scan on a v10 example, about 2 minutes

You do not need a real v10 subnet. Make a tiny fake one:

```bash
cd ..
mkdir v10-example
printf 'import bittensor as bt\naxon = bt.Axon()\ndendrite = bt.Dendrite()\n' > v10-example/old_miner.py
tauway migrate v10-example
```

Expected output: a scan report naming the removed APIs it found, Axon
and Dendrite, with the v11 replacement for each, plus a diff of the
mechanical rewrites it would apply. Nothing is changed yet. To apply
the rewrites after reviewing the diff:

```bash
tauway migrate v10-example --apply
tauway migrate v10-example
```

Read this before you apply: the mechanical rewrites become TODO
placeholders, `tauway_miner_server()` and `tauway_validator_client()`,
which are not defined anywhere. The migrated file does not run until
you replace each placeholder with a real HTTP miner or signed HTTP
client, for example from `tauway init`. The command prints that
warning, and the migrated file carries it in its header.

Expected output: the apply run rewrites the mechanical cases and
prints the TODO warning, and the second scan reports no remaining
findings for those patterns. Zero findings only means no removed v10
patterns remain. It does not mean the migrated file runs. Running
apply twice is safe. It is idempotent. Real v10 code will have cases
Tauway cannot rewrite mechanically. If you have an old subnet lying
around, running the scan on it and sending me the report would be
extremely useful.

## Step 9. MCP server for coding agents, about 3 minutes

Tauway ships an MCP stdio server so coding agents get verified v11
facts and get stopped before writing removed v10 APIs. Tools:
`v11_facts`, `check_code`, `redteam_gate`, `scaffold_plan`.

Quick manual check that it speaks JSON-RPC. This sends one initialize
request and prints the response:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"manual-test","version":"0"}}}' | tauway mcp
```

Expected output: one JSON line back with a `result` containing server
info. The server then waits for more input, so the pipe closing ends
it. That is normal.

If you use an MCP client, point it at the command `tauway mcp` with the
virtual environment active, then ask your agent to write subnet code
and see whether `check_code` catches a `bt.Axon` pattern. Tell me what
your agent did with it.

You can also print the facts directly:

```bash
tauway facts
```

Expected output: 12 verified Bittensor v11 facts, one per line or block.

## Step 10. Evidence page and live scan, about 2 minutes

Generate the evidence page from real command output on your machine:

```bash
tauway evidence --out my-evidence.html
```

Evidence generation also runs a read-only testnet chaincheck over
WebSocket JSON-RPC: it reads the live testnet block height and peer
count, builds and sends no transaction, and touches no wallet. That
needs internet and can take up to about 20 seconds. If the chaincheck
or the scan below is unavailable, the page still writes with the
missing section marked unavailable at generation, the command prints
an evidence incomplete warning, and it exits non-zero so nobody ships
that page as complete evidence.

Expected output: a confirmation line, and `my-evidence.html` exists as
one self-contained file with no external assets. Open it in a browser.
The figures should match what you saw in steps 2 to 4, with a fresh
generated timestamp. Compare it with https://tauway.pages.dev

Then the live structural scan. This one needs internet and reads a
free public third-party indexer, not the chain:

```bash
tauway scan
```

Expected output: a dated read of the subnet field, 143 subnets read on
25 December 2026 with 27 under 1000 TAO of pool liquidity, the largest
pool, and printed caveats about the indexer. Scan figures move fast,
so every quoted figure carries its read date. Your numbers will differ from
mine because the field moves. That is expected. If you are offline,
this step fails and that is fine, note it and move on.

## Step 11. Dry-run verdict, about 1 minute

One command probes the localnet endpoint, reads the live testnet,
runs a fresh scaffold miner and validator against each other, and
prints one honest verdict with a dated receipt:

```bash
tauway dryrun --out dryrun-receipt.json
```

Expected on a machine with no local chain running: verdict PARTIAL,
localnet not reachable at ws://127.0.0.1:9944, testnet reachable with
a live block height, signed round trip answer HELLO SUBNET with the
answer signature verified, and a weight intent simulation labeled not
sent. PARTIAL is the correct result there, not a failure of the
guide. It means registration on a chain is still ahead and needs the
official localnet Docker image or funded test TAO, and the command
prints the exact next commands. If you do run a local chain, the
verdict becomes LOCALNET REACHABLE and `tauway dryrun --strict`
exits zero. No transaction is built, signed, or sent either way, and
no wallet is touched. Send the receipt file with your feedback if
you can.

## Troubleshooting

### 401 Unauthorized from the miner

The miner does not trust your validator. Almost always one of these:

- The hotkey in `TRUSTED_VALIDATORS` is not the exact address from
  step 6a. Re-run `python validator.py --print-hotkey` and compare
  character by character.
- The quotes got mangled by your shell. The value must be valid JSON:
  `{"<validator-hotkey>": "ed25519"}`. On Windows PowerShell use the
  `$env:` form from step 6b.
- You started the miner before setting the variable, or in a terminal
  where the variable was never set. Stop the miner with Ctrl+C and
  start it again with the full command from step 6b.
- The scheme value is wrong. For this guide it is exactly `ed25519`.

### Address already in use, port conflict

Something else is on port 8091, often an earlier miner still running.
Either stop it with Ctrl+C in its terminal, or pick another port and
tell the validator where the miner lives:

```bash
TRUSTED_VALIDATORS='{"<validator-hotkey>": "ed25519"}' python miner.py --port 8092
python validator.py --miner http://127.0.0.1:8092 --miner-hotkey <miner-hotkey>
```

### Connection refused from the validator

The miner is not running, or the validator is pointing at the wrong
port. Check the miner terminal is still open and printing no errors,
and that the port in `--miner` matches the miner `--port`. Default is
8091 on both sides.

### Python version errors

Syntax errors mentioning `match` statements, `X | Y` type unions, or
`requires-python` mean your interpreter is older than 3.10. Check
`python3 --version`, install a newer Python, delete `.venv`, and redo
step 1 with the new interpreter. On Windows, `py -3.12 -m venv .venv`
forces the version.

### tauway: command not found

The virtual environment is not active in that terminal. Run
`source .venv/bin/activate` from the `tauway-test` folder, or call the
binary by path: `.venv/bin/tauway demo`. On Windows:
`.venv\Scripts\tauway demo`.

### pip install fails or hangs

- Check your internet connection. The install clones from GitHub.
- Behind a proxy, pip needs your proxy settings. This is the most
  common corporate-network failure.
- Very old pip can struggle with git installs. Upgrade inside the
  venv: `pip install --upgrade pip`, then retry step 1.
- If pip says the package is not found on PyPI, you typed
  `pip install tauway`. Tauway is not on PyPI yet. Use the full git
  URL from step 1.

### Bittensor SDK not installed

Expected, and fine for this guide. The core is standard library only.
You only need the SDK for sr25519 hotkeys, via the optional chain
extra. If a Tauway command refuses an sr25519 operation with a clear
error about the missing SDK, that refusal is by design. Tauway never
guesses a crypto scheme. If you want to test that path anyway, install
the extra and tell me how it went:

```bash
pip install "tauway[chain] @ git+https://github.com/andiPangeranm142/tauway"
```

That pulls the official Bittensor SDK, which is a much bigger install.
Budget several extra minutes.

### Scan step fails

`tauway scan` reads a third-party public indexer over the internet.
Offline, rate limited, or indexer down all make it fail. Everything
else in this guide is offline. Note the exact error and move on.

## Feedback I actually need

Please send answers to as many of these as you can. Short and blunt is
perfect. A screenshot or an exact copy of any error is worth more than
a paragraph about it.

1. Your environment: operating system and version, Python version from
   `python3 --version`, and whether you used WSL or PowerShell on
   Windows.
2. How far did you get? Which step number did you stop at, and why?
3. Which step confused you most, and what did you expect to happen?
4. Every error you hit: exact message or screenshot, the step, and
   whether the troubleshooting section fixed it.
5. Did the miner and validator round trip in step 6 work first try?
   If not, what did you have to change?
6. How long did the whole thing take you, honestly?
7. What is missing for a real subnet? Name the first thing you would
   need that Tauway does not have: full localnet registration, metagraph wiring,
   real task and scoring hooks, deployment, something else.
8. Would you use this in your own subnet project? Why, or why not?
   What would have to change for the answer to become yes?
9. Did you try the MCP server with a coding agent? What did the agent
   do, and did check_code stop any v10 pattern?
10. Anything that felt unsafe, overstated, or unclear about the
    honest limits at the top?

Send it wherever we were already talking, or open an issue on the
repository: https://github.com/andiPangeranm142/tauway/issues

Thank you. A run that breaks in step 6 with a clear error report helps
more than a polite thumbs up.
