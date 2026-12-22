"""One-command first path for an outside subnet builder.

Runs the whole proof chain in order and prints one verdict, so a first-time
user does not have to discover five commands from a guide: conformance
against the official vector, the three-miner demo, the red-team gate, and a
fresh scaffold checked by doctor. Every step is the real command path, not a
summary of it.
"""
import tempfile
from pathlib import Path

from . import doctor, redteam, scaffold
from .demo import run_demo


def run(workdir=None, conformance_fn=None) -> dict:
    if conformance_fn is None:
        from .cli import conformance as conformance_fn
    conformance_ok = bool(conformance_fn())
    demo = run_demo()
    weights = demo["weights"]
    report = redteam.run()
    gate_ok = redteam.gate(report["hardened"])
    base = Path(workdir) if workdir else Path(tempfile.mkdtemp())
    project = base / "quickstart-subnet"
    if not project.exists():
        scaffold.create(project, name="quickstart-subnet")
    doctor_ok = bool(doctor.check(project)["ok"])
    ok = (conformance_ok and gate_ok and doctor_ok
          and weights["honest"] == 1.0 and weights["copier"] == 0.0
          and weights["lazy"] == 0.0 and demo["replay_rejected"]
          and demo["unsigned_rejected"])
    return {
        "conformance": conformance_ok,
        "demo": {"honest": weights["honest"], "copier": weights["copier"],
                 "lazy": weights["lazy"],
                 "replay_rejected": demo["replay_rejected"],
                 "unsigned_rejected": demo["unsigned_rejected"]},
        "redteam_gate": gate_ok,
        "doctor": doctor_ok,
        "scaffold": str(project),
        "ok": ok,
    }


def render(result: dict) -> str:
    mark = lambda ok: "PASS" if ok else "FAIL"
    demo = result["demo"]
    lines = [
        f"conformance (official btauth/1 vector): {mark(result['conformance'])}",
        f"demo weights honest {demo['honest']:.3f} copier {demo['copier']:.3f} "
        f"lazy {demo['lazy']:.3f}, replay rejected {demo['replay_rejected']}, "
        f"unsigned rejected {demo['unsigned_rejected']}",
        f"red-team gate (10 scenarios): {mark(result['redteam_gate'])}",
        f"scaffold + doctor: {mark(result['doctor'])} ({result['scaffold']})",
        "QUICKSTART " + mark(result["ok"]),
        "next: tauway init my-subnet && tauway doctor my-subnet "
        "&& tauway redteam --gate",
    ]
    return "\n".join(lines)
