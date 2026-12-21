"""Preflight checks for a scaffolded (or hand-written) v11 subnet project."""
import py_compile
from pathlib import Path

from .facts import check_code

REQUIRED = ["miner.py", "validator.py", "scoring.py", "README.md"]


def check(root) -> dict:
    root = Path(root)
    findings = []
    checks = []
    for rel in REQUIRED:
        present = (root / rel).exists()
        checks.append({"check": f"{rel} present", "ok": present})
        if not present:
            findings.append(f"missing required file: {rel}")
    for path in sorted(root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        code = path.read_text(encoding="utf-8", errors="replace")
        for hit in check_code(code):
            findings.append(f"{path.relative_to(root)}: {hit['pattern']} - {hit['fix']}")
        try:
            py_compile.compile(str(path), doraise=True)
        except py_compile.PyCompileError as exc:
            findings.append(f"{path.relative_to(root)}: does not compile: {exc.msg}")
    miner = root / "miner.py"
    if miner.exists():
        code = miner.read_text(encoding="utf-8", errors="replace")
        for marker, label in [("verify_headers", "miner verifies btauth/1"),
                              ("NonceStore", "miner keeps a replay store"),
                              ("CallerPolicy", "miner enforces a caller policy")]:
            ok = marker in code
            checks.append({"check": label, "ok": ok})
            if not ok:
                findings.append(f"miner.py: {label} is missing ({marker} not found)")
    validator = root / "validator.py"
    if validator.exists():
        code = validator.read_text(encoding="utf-8", errors="replace")
        ok = "sign_headers" in code
        checks.append({"check": "validator signs btauth/1 requests", "ok": ok})
        if not ok:
            findings.append("validator.py: sign_headers not found")
    return {"ok": not findings, "checks": checks, "findings": findings}
