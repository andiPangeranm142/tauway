"""Tauway command line: init, doctor, redteam, demo, conformance, facts, mcp."""
import argparse
import json
import sys
from pathlib import Path

from . import (btauth, chaincheck, doctor, dryrun, ed25519, evidence,
               history, live,
               mcp_server, migrate, quickstart, redteam, scaffold, ss58,
               statuscheck)
from .demo import render as render_demo
from .demo import run_demo
from .facts import V11_FACTS

# Official test vector, Bittensor docs, Signed requests page, checked 21 Dec 2026.
VECTOR = {
    "sender": "5FA9nQDVg267DEd8m1ZypXLBnvN7SFxYwV7ndqSYGiN9TTpu",
    "receiver": "5FHneW46xGXgs5mUiveU4sbTyGBzmstUspZC92UhjJM694ty",
    "nonce": 1752076800000000000,
    "body": b'{"prompt": "hello"}',
    "target": "/generate?stream=false",
    "signature": ("0x1a6b631988bf1f7ea093ab9d5acf61f05c316d0b0e428b24b487b75a5f6ee0e1a"
                  "56a26918fdf871b6cf09437e6588023a4ce423cf622621b2a7feee17612f704"),
}


def conformance() -> bool:
    payload = btauth.build_payload(
        scheme="ed25519", method="POST", target=VECTOR["target"],
        body=VECTOR["body"], nonce=VECTOR["nonce"],
        sender=VECTOR["sender"], receiver=VECTOR["receiver"])
    return ed25519.verify(ss58.decode(VECTOR["sender"]), payload,
                          bytes.fromhex(VECTOR["signature"][2:]))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="tauway",
        description="Launch kit for Bittensor v11 subnets: scaffold, sign, score, gate.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_init = sub.add_parser("init", help="scaffold a new v11 subnet project")
    p_init.add_argument("path")
    p_init.add_argument("--name", default=None)
    p_doctor = sub.add_parser("doctor", help="preflight-check a subnet project")
    p_doctor.add_argument("path", nargs="?", default=".")
    p_doctor.add_argument("--json", action="store_true")
    p_red = sub.add_parser("redteam", help="run incentive attack scenarios")
    p_red.add_argument("--gate", action="store_true",
                       help="exit 1 when hardened scoring leaks past a threshold")
    p_red.add_argument("--json", action="store_true")
    p_red.add_argument("--scenarios", action="append", default=[],
                       help="JSON scenario file extending the suite")
    p_red.add_argument("--html", default=None,
                       help="write a self-contained HTML report to this path")
    p_mig = sub.add_parser("migrate", help="scan or codemod a v10 subnet to v11")
    p_mig.add_argument("path", nargs="?", default=".")
    p_mig.add_argument("--apply", action="store_true",
                       help="apply mechanical rewrites (default: scan and diff)")
    p_scan = sub.add_parser("scan", help="live read-only structural scan of subnets")
    p_scan.add_argument("--history", default=None,
                        help="append this read to a JSONL history and show the delta")
    sub.add_parser("quickstart",
                   help="run the whole first path and print one verdict")
    p_status = sub.add_parser(
        "status-check", help="fail when README numbers drift from the code")
    p_status.add_argument("--readme", default="README.md")
    p_status.add_argument("--tests", default="tests")
    p_chain = sub.add_parser(
        "chaincheck", help="read-only subtensor endpoint check, no transaction")
    p_chain.add_argument("--network", default="test",
                         choices=["local", "test", "finney"])
    p_chain.add_argument("--endpoint", default=None)
    p_dry = sub.add_parser(
        "dryrun", help="dry-run verdict: localnet probe, testnet read, "
                       "signed round trip, honest receipt")
    p_dry.add_argument("--out", default=None,
                       help="write the JSON receipt to this path")
    p_dry.add_argument("--strict", action="store_true",
                       help="exit 1 unless a localnet answers")
    p_dry.add_argument("--local-endpoint", default=None)
    p_dry.add_argument("--test-endpoint", default=None)
    p_dry.add_argument("--timeout", type=float, default=20.0)
    p_ev = sub.add_parser("evidence", help="generate the evidence page from real output")
    p_ev.add_argument("--out", default="docs/index.html")
    sub.add_parser("demo", help="run the local miner/validator demo end to end")
    sub.add_parser("conformance", help="verify against the official btauth/1 test vector")
    sub.add_parser("facts", help="print verified Bittensor v11 facts")
    sub.add_parser("mcp", help="serve the MCP stdio server for coding agents")
    args = parser.parse_args(argv)

    if args.command == "init":
        root = Path(args.path)
        try:
            scaffold.create(root, name=args.name or root.name)
        except FileExistsError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        print(f"created {root}")
        print("next: tauway doctor " + str(root) + " && tauway redteam --gate")
        return 0
    if args.command == "doctor":
        result = doctor.check(args.path)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            for check in result["checks"]:
                print(f"{'ok  ' if check['ok'] else 'FAIL'} {check['check']}")
            for finding in result["findings"]:
                print(f"finding: {finding}")
            print("doctor: PASS" if result["ok"] else "doctor: FAIL")
        return 0 if result["ok"] else 1
    if args.command == "redteam":
        report = redteam.run(scenario_files=args.scenarios)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(redteam.render_markdown(report))
            print("hardened gate:", "PASS" if redteam.gate(report["hardened"]) else "FAIL")
            print("naive gate:", "PASS" if redteam.gate(report["naive"]) else "FAIL")
        if args.html:
            Path(args.html).write_text(redteam.render_html(report),
                                       encoding="utf-8")
            print(f"report written to {args.html}")
        if args.gate and not redteam.gate(report["hardened"]):
            return 1
        return 0
    if args.command == "migrate":
        findings = migrate.scan(args.path)
        for finding in findings:
            print(f"{finding['file']}:{finding['line']} {finding['pattern']}"
                  f" -> {finding['replacement']}")
        diff = migrate.apply(args.path, dry_run=not args.apply)
        if diff:
            print(diff)
            print("warning: mechanical rewrites become TODO placeholders "
                  "(tauway_miner_server / tauway_validator_client). The "
                  "migrated file does not run until you replace each "
                  "placeholder with a real HTTP miner or signed HTTP "
                  "client, for example from tauway init. A rescan "
                  "reporting 0 findings only means no removed v10 "
                  "patterns remain, not that the file runs.")
        print(f"migrate: {len(findings)} finding(s), "
              + ("applied" if args.apply else "dry run, nothing written"))
        return 0
    if args.command == "scan":
        try:
            summary = live.summarize(live.fetch())
        except Exception as exc:
            print(f"scan failed: {exc}", file=sys.stderr)
            return 1
        print(live.render(summary))
        if args.history:
            print(history.render(history.append(args.history, summary)))
        return 0
    if args.command == "quickstart":
        result = quickstart.run(conformance_fn=conformance)
        print(quickstart.render(result))
        return 0 if result["ok"] else 1
    if args.command == "status-check":
        scenarios = len(redteam.run()["hardened"])
        try:
            result = statuscheck.check(args.readme, args.tests, scenarios)
        except OSError as exc:
            print(f"status-check failed: {exc}", file=sys.stderr)
            return 2
        for failure in result["failures"]:
            print(f"drift: {failure}")
        print(f"status-check: {'PASS' if result['ok'] else 'FAIL'} "
              f"({result['tests']} tests, {result['scenarios']} scenarios)")
        return 0 if result["ok"] else 1
    if args.command == "chaincheck":
        try:
            result = chaincheck.check(args.network, args.endpoint)
        except Exception as exc:
            print(f"chaincheck failed: {exc}", file=sys.stderr)
            return 1
        print(chaincheck.render(result))
        return 0
    if args.command == "dryrun":
        result = dryrun.run(timeout=args.timeout,
                            local_endpoint=args.local_endpoint,
                            test_endpoint=args.test_endpoint)
        print(dryrun.render(result))
        if args.out:
            dryrun.write_receipt(args.out, result)
            print(f"receipt written to {args.out}")
        if result["verdict"] == "FAIL":
            return 1
        if args.strict and result["verdict"] != "LOCALNET REACHABLE":
            return 1
        return 0
    if args.command == "evidence":
        import datetime
        conformance_ok = conformance()
        report = redteam.run()
        demo = run_demo()
        outputs = {
            "Conformance": "official btauth/1 ed25519 vector: "
                           + ("PASS" if conformance_ok else "FAIL"),
            "Red-team gate": redteam.render_markdown(report),
            "Demo": render_demo(demo),
        }
        data = {"conformance": conformance_ok, "redteam": report,
                "demo": demo}
        incomplete = []
        try:
            chain = chaincheck.check("test")
            outputs["Chain check"] = chaincheck.render(chain)
            data["chaincheck"] = chain
        except Exception as exc:
            outputs["Chain check"] = f"chaincheck unavailable at generation: {exc}"
            data["chaincheck"] = outputs["Chain check"]
            incomplete.append("chaincheck")
        try:
            scan = live.summarize(live.fetch())
            outputs["Live subnet scan"] = live.render(scan)
            data["scan"] = scan
        except Exception as exc:
            outputs["Live subnet scan"] = f"scan unavailable at generation: {exc}"
            data["scan"] = outputs["Live subnet scan"]
            incomplete.append("scan")
        try:
            dry = dryrun.run()
            outputs["Dry run"] = dryrun.render(dry)
            data["dryrun"] = dry
            if dry["verdict"] == "FAIL":
                incomplete.append("dryrun")
        except Exception as exc:
            outputs["Dry run"] = f"dryrun unavailable at generation: {exc}"
            data["dryrun"] = outputs["Dry run"]
            incomplete.append("dryrun")
        page = evidence.build_page(
            outputs=outputs, data=data,
            generated_at=datetime.datetime.now(
                datetime.timezone.utc).isoformat())
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        print(f"evidence page written to {out}")
        if incomplete:
            print("evidence incomplete: " + ", ".join(incomplete)
                  + " unavailable at generation; the page marks the "
                    "missing sections and this command exits non-zero "
                    "so CI cannot ship it as complete evidence.",
                  file=sys.stderr)
            return 1
        return 0
    if args.command == "demo":
        print(render_demo(run_demo()))
        return 0
    if args.command == "conformance":
        ok = conformance()
        print("official btauth/1 ed25519 vector:", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    if args.command == "facts":
        for fact in V11_FACTS:
            print(f"- {fact}")
        return 0
    if args.command == "mcp":
        mcp_server.serve()
        return 0
    return 2
