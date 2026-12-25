"""v10 to v11 migration scan and safe codemod.

Bittensor 11 removed Axon, Dendrite, and Synapse, and replaced the
Subtensor method zoo with typed reads and intents. Every v10 subnet is
stranded until someone rewrites that layer. `scan` names each removed
pattern with its v11 replacement. `apply` rewrites only the mechanical,
unambiguous cases, shows a unified diff first, and is idempotent. Anything
semantic is left as a named finding for a human, never guessed.
"""
import difflib
import re
from pathlib import Path

PATTERNS = [
    ("Axon", r"\bbt\.Axon\s*\(",
     "plain HTTP server guarded by tauway.btauth.verify_headers"),
    ("Dendrite", r"\bbt\.Dendrite\s*\(",
     "signed HTTP client using tauway.btauth.sign_headers"),
    ("Synapse", r"\bbt\.(?:Streaming)?Synapse\b",
     "plain request and response models over HTTP JSON"),
    ("set_weights", r"\.set_weights\s*\(",
     "bt.SetWeights intent through client.plan and client.execute"),
    ("serve_axon", r"\.serve_axon\s*\(",
     "bt.ServeAxon intent through client.plan and client.execute"),
    ("metagraph_call", r"\.metagraph\s*\(",
     "typed reads on client.subnets namespaces"),
    ("wallet_package", r"\bimport bittensor_wallet\b|\bfrom bittensor_wallet\b",
     "bittensor.wallet, included in the v11 package"),
]

_HEADER = (
    "# Migrated toward Bittensor v11 by tauway migrate. Review every change.\n"
    "# Removed v10 networking is replaced by signed HTTP: see tauway.btauth.\n"
    "# WARNING: TODO placeholders below are not runnable code. This file\n"
    "# does not run until you replace each placeholder with a real HTTP\n"
    "# miner or signed HTTP client, for example from tauway init.\n"
)


def _python_files(root) -> list:
    root = Path(root)
    if root.is_file():
        return [root]
    return sorted(p for p in root.rglob("*.py")
                  if "__pycache__" not in p.parts)


def scan(root) -> list:
    findings = []
    for path in _python_files(root):
        text = path.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for name, pattern, replacement in PATTERNS:
                if re.search(pattern, line):
                    findings.append({
                        "file": str(path), "line": line_no,
                        "pattern": name, "replacement": replacement,
                        "source": line.strip(),
                    })
    return findings


def _migrate_text(text: str) -> str:
    if "tauway migrate" in text:
        return text
    out = text
    # Mechanical rewrites only. Constructors of removed classes become
    # explicit TODO markers that fail loudly instead of silently breaking.
    out = re.sub(r"\bbt\.Axon\s*\([^)]*\)",
                 "tauway_miner_server()  # TODO v11: HTTP miner, see tauway scaffold",
                 out)
    out = re.sub(r"\bbt\.Dendrite\s*\([^)]*\)",
                 "tauway_validator_client()  # TODO v11: signed HTTP client",
                 out)
    out = re.sub(r"class\s+(\w+)\s*\(\s*bt\.(?:Streaming)?Synapse\s*\)\s*:",
                 r"class \1:  # TODO v11: plain model, was a Synapse", out)
    out = out.replace("import bittensor_wallet", "from bittensor import wallet as bittensor_wallet")
    if out != text:
        out = _HEADER + out
    return out


def apply(root, dry_run: bool = False) -> str:
    """Rewrite mechanical v10 patterns. Returns the unified diff."""
    diffs = []
    for path in _python_files(root):
        original = path.read_text(encoding="utf-8", errors="replace")
        migrated = _migrate_text(original)
        if migrated == original:
            continue
        diffs.append("".join(difflib.unified_diff(
            original.splitlines(keepends=True),
            migrated.splitlines(keepends=True),
            fromfile=str(path), tofile=str(path) + " (v11)")))
        if not dry_run:
            path.write_text(migrated, encoding="utf-8")
    return "".join(diffs)
