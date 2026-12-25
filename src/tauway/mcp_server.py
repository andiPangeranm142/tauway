"""MCP stdio server: gives coding agents verified v11 facts and rejects
v10 patterns before they reach a subnet codebase. JSON-RPC 2.0 over stdio,
standard library only.
"""
import json
import sys

from . import __version__, redteam
from .facts import V11_FACTS, check_code

TOOLS = [
    {"name": "v11_facts",
     "description": "Verified Bittensor v11 facts from the official docs. Call before writing subnet code.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "check_code",
     "description": "Check Python code for removed Bittensor v10 APIs and return the v11 replacement for each.",
     "inputSchema": {"type": "object",
                     "properties": {"code": {"type": "string"}},
                     "required": ["code"]}},
    {"name": "redteam_gate",
     "description": "Run the incentive red-team scenarios and report measured attacker share for naive vs hardened scoring.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "scaffold_plan",
     "description": "Return the exact commands to scaffold, check, and gate a new v11 subnet project.",
     "inputSchema": {"type": "object",
                     "properties": {"name": {"type": "string"}},
                     "required": ["name"]}},
]


def _call_tool(name: str, args: dict) -> str:
    if name == "v11_facts":
        return "\n".join(f"- {fact}" for fact in V11_FACTS)
    if name == "check_code":
        findings = check_code(args.get("code", ""))
        if not findings:
            return "No removed v10 APIs found. Code is clear on the patterns Tauway checks."
        return "\n".join(f"REJECT {f['pattern']}: {f['fix']}" for f in findings)
    if name == "redteam_gate":
        report = redteam.run()
        verdict = "PASS" if redteam.gate(report["hardened"]) else "FAIL"
        return f"Hardened gate: {verdict}\n\n" + redteam.render_markdown(report)
    if name == "scaffold_plan":
        project = args.get("name", "my-subnet")
        return (f"tauway init {project}\n"
                f"cd {project}\n"
                "tauway doctor .\n"
                "tauway redteam --gate\n"
                "python validator.py --print-hotkey\n"
                "TRUSTED_VALIDATORS='{\"<validator-hotkey>\": \"ed25519\"}' "
                "python miner.py --port 8091\n"
                "python validator.py --miner-hotkey <miner-hotkey>")
    raise ValueError(f"unknown tool: {name}")


def handle(request: dict) -> dict | None:
    method = request.get("method", "")
    req_id = request.get("id")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05",
                  "capabilities": {"tools": {}},
                  "serverInfo": {"name": "tauway", "version": __version__}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = request.get("params", {})
        try:
            text = _call_tool(params.get("name", ""), params.get("arguments", {}))
            result = {"content": [{"type": "text", "text": text}], "isError": False}
        except Exception as exc:
            result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    elif method == "ping":
        result = {}
    else:
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def serve(stdin=None, stdout=None) -> None:
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(request)
        if response is not None:
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()
