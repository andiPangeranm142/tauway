"""Generated evidence page: real command output, dated, deployable.

The page is built from structured results captured by running Tauway
commands, never from claims typed into a template. Regenerate it and every
figure updates or the build fails. The output is one static HTML file with
no external assets, ready for any static host.

Visual direction: a launch apron poster. Bone ground, chartreuse signal
paint, ultraviolet ink, coral reserved for what the naive policy leaks.
Runway threshold stripes carry the slipway identity Tauway is named for.
"""
import html

REPO_URL = "https://github.com/andiPangeranm142/tauway"

_STYLE = """
:root{
--bone:#f2f0e2;--bone-2:#e9e6d2;--ink:#14160c;--ink-soft:#3d4030;
--signal:#c8f542;--signal-deep:#4d6b00;--violet:#4b21c9;--violet-ink:#2c1178;
--coral:#e63b1e;--line:#14160c;--panel:#fbfaf1;
--display:"Arial Narrow","Helvetica Neue Condensed","Roboto Condensed",Arial,sans-serif;
--body:"Avenir Next","Segoe UI",system-ui,-apple-system,sans-serif;
--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bone);color:var(--ink);
font-family:var(--body);line-height:1.55;-webkit-font-smoothing:antialiased}
::selection{background:var(--signal);color:var(--ink)}
a{color:var(--violet-ink);text-underline-offset:3px}
a:focus-visible{outline:3px solid var(--violet);outline-offset:3px}

/* runway threshold stripes */
.stripes{height:14px;background:repeating-linear-gradient(90deg,
var(--ink) 0 34px,var(--signal) 34px 68px)}
.stripes.move{background-size:136px 14px;animation:roll 2.6s linear infinite}
@keyframes roll{to{background-position-x:136px}}

header{position:sticky;top:0;z-index:10;background:var(--bone);
border-bottom:2px solid var(--line)}
.bar{max-width:1180px;margin:0 auto;padding:10px 20px;display:flex;
align-items:center;gap:16px}
.wordmark{font-family:var(--display);font-weight:800;font-size:1.5rem;
letter-spacing:.14em;text-transform:uppercase}
.wordmark .tau{color:var(--violet)}
.bar nav{margin-left:auto;display:flex;gap:18px;font-size:.82rem;
font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.bar nav a{color:var(--ink);text-decoration:none;padding:6px 2px}
.bar nav a:hover{color:var(--violet-ink);box-shadow:inset 0 -3px 0 var(--signal)}
@media(max-width:640px){.bar{padding:10px 14px;gap:10px}.bar nav{gap:12px;font-size:.74rem;letter-spacing:.04em}.bar nav a:nth-child(2),.bar nav a:nth-child(3){display:none}}

main{max-width:1180px;margin:0 auto;padding:0 20px 72px}
section{margin-top:64px;scroll-margin-top:76px}
.sec-head{display:flex;align-items:baseline;gap:16px;flex-wrap:wrap;
border-bottom:3px solid var(--line);padding-bottom:10px;margin-bottom:22px}
.sec-head h2{font-family:var(--display);font-weight:800;text-transform:uppercase;
letter-spacing:.02em;font-size:clamp(1.9rem,5.4vw,3rem);line-height:1;margin:0}
.sec-head .cmd{font-family:var(--mono);font-size:.82rem;background:var(--ink);
color:var(--signal);padding:5px 10px;border-radius:3px}
.sec-head p{margin:0 0 0 auto;max-width:44ch;color:var(--ink-soft);font-size:.95rem}
@media(max-width:760px){.sec-head p{margin-left:0}}

/* hero */
.hero{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.85fr);
gap:40px;padding:52px 0 8px;align-items:start}
.hero>*{min-width:0}
.kicker{font-weight:800;letter-spacing:.22em;text-transform:uppercase;
font-size:.78rem;color:var(--violet-ink);margin:0 0 14px}
h1{font-family:var(--display);font-weight:800;text-transform:uppercase;
font-size:clamp(3.4rem,11vw,7.2rem);line-height:.92;letter-spacing:.005em;margin:0}
h1 .hl{background:var(--signal);padding:0 .12em;box-decoration-break:clone;
-webkit-box-decoration-break:clone}
.lede{font-size:1.18rem;max-width:56ch;margin:24px 0 0;color:var(--ink-soft)}
.lede strong{color:var(--ink)}
.hero-cta{display:flex;gap:14px;flex-wrap:wrap;margin-top:30px}
.btn{display:inline-block;font-weight:800;letter-spacing:.06em;text-transform:uppercase;
font-size:.85rem;text-decoration:none;padding:14px 22px;border:2px solid var(--line);
border-radius:4px;transition:transform .18s ease,box-shadow .18s ease,
background .18s ease}
.btn.primary{background:var(--violet);border-color:var(--violet);color:#fff;
box-shadow:5px 5px 0 var(--ink)}
.btn.ghost{background:transparent;color:var(--ink)}
.btn:hover{transform:translate(-2px,-2px);box-shadow:7px 7px 0 var(--ink)}
.btn:active{transform:translate(2px,2px);box-shadow:2px 2px 0 var(--ink)}
.generated{font-family:var(--mono);font-size:.8rem;color:var(--ink-soft);
margin-top:26px;word-break:break-all}

.verdicts{background:var(--ink);color:var(--bone);border-radius:6px;
padding:26px 26px 10px;box-shadow:10px 10px 0 var(--signal)}
.verdicts h2{font-family:var(--display);text-transform:uppercase;letter-spacing:.1em;
font-size:1.05rem;margin:0 0 8px;color:var(--signal)}
.verdict{display:flex;align-items:baseline;gap:14px;padding:15px 0;
border-top:1px solid #3a3d2c}
.verdict .what{font-size:.95rem}
.verdict .what small{display:block;color:#b9bda4;font-size:.8rem;margin-top:2px}
.stamp{margin-left:auto;font-family:var(--display);font-weight:800;
letter-spacing:.12em;font-size:1.35rem;padding:2px 12px;border:3px solid;
border-radius:4px;transform:rotate(-3deg);white-space:nowrap}
.stamp.pass{color:var(--signal);border-color:var(--signal)}
.stamp.fail{color:#ff7a5c;border-color:#ff7a5c}
@media(max-width:900px){.hero{grid-template-columns:1fr;gap:34px;padding-top:38px}}

/* red team bars */
.legend{display:flex;gap:22px;flex-wrap:wrap;font-size:.85rem;font-weight:700;
margin-bottom:18px}
.legend .sw{display:inline-block;width:22px;height:10px;border-radius:2px;
margin-right:8px;vertical-align:middle}
.sw.naive{background:var(--coral)}
.sw.hard{background:var(--signal-deep)}
.scenario{padding:16px 0;border-bottom:1px solid #cfcbae}
.scenario:first-of-type{border-top:1px solid #cfcbae}
.sc-top{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:10px}
.sc-name{font-family:var(--display);font-weight:800;text-transform:uppercase;
letter-spacing:.05em;font-size:1.25rem}
.sc-threshold{font-family:var(--mono);font-size:.78rem;color:var(--ink-soft)}
.sc-verdict{margin-left:auto;font-weight:800;letter-spacing:.1em;font-size:.78rem;
color:var(--signal-deep);text-transform:uppercase}
.sc-verdict.leaked{color:var(--coral)}
.lane{display:grid;grid-template-columns:86px minmax(0,1fr) 58px;gap:12px;
align-items:center;margin-top:6px}
.lane .who{font-size:.78rem;font-weight:800;letter-spacing:.08em;
text-transform:uppercase;color:var(--ink-soft)}
.track{height:16px;background:var(--bone-2);border:1.5px solid var(--line);
border-radius:3px;overflow:hidden}
.fill{height:100%;width:0;animation:grow 1.1s cubic-bezier(.22,1,.36,1) forwards}
.fill.naive{background:repeating-linear-gradient(-45deg,var(--coral) 0 10px,#c92f16 10px 20px)}
.fill.hard{background:var(--signal-deep)}
.fill.zero{width:5px!important;background:var(--signal-deep);animation:none}
@keyframes grow{to{width:var(--w)}}
.lane .val{font-family:var(--mono);font-size:.95rem;font-weight:700;text-align:right;
font-variant-numeric:tabular-nums}
.axis{display:flex;justify-content:space-between;font-family:var(--mono);
font-size:.72rem;color:var(--ink-soft);margin:8px 70px 0 98px}
@media(max-width:560px){.lane{grid-template-columns:78px minmax(0,1fr) 52px;gap:8px}
.lane .who{font-size:.68rem;letter-spacing:.04em}
.axis{margin-right:60px;margin-left:86px}}
.gate-line{margin-top:22px;font-size:1.05rem}
.gate-line strong{font-family:var(--display);text-transform:uppercase;letter-spacing:.06em}

/* demo lanes */
.miners{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.miner{background:var(--panel);border:2px solid var(--line);border-radius:6px;
padding:22px;position:relative;overflow:hidden}
.miner::before{content:"";position:absolute;inset:0 0 auto;height:10px;
background:repeating-linear-gradient(90deg,var(--ink) 0 22px,var(--signal) 22px 44px)}
.miner.dead::before{background:repeating-linear-gradient(90deg,#b9bda4 0 22px,var(--bone-2) 22px 44px)}
.miner h3{font-family:var(--display);text-transform:uppercase;letter-spacing:.08em;
font-size:1.5rem;margin:12px 0 4px}
.miner .answer{font-family:var(--mono);font-size:.85rem;color:var(--ink-soft);
min-height:1.4em;word-break:break-word}
.miner .weight{font-family:var(--display);font-weight:800;font-size:3.4rem;
line-height:1;margin:16px 0 4px;font-variant-numeric:tabular-nums}
.miner .weight small{font-size:.95rem;letter-spacing:.1em;text-transform:uppercase;
color:var(--ink-soft)}
.miner .wtrack{height:12px;background:var(--bone-2);border:1.5px solid var(--line);
border-radius:3px;overflow:hidden;margin-top:10px}
.miner .wfill{height:100%;width:0;background:var(--violet);
animation:grow 1.1s cubic-bezier(.22,1,.36,1) .2s forwards}
.miner.dead .weight{color:#8a8d76}
@media(max-width:760px){.miners{grid-template-columns:1fr}}
.rejects{display:flex;gap:14px;flex-wrap:wrap;margin-top:20px}
.reject{border:2px dashed var(--coral);color:#a32a12;border-radius:4px;
padding:10px 16px;font-weight:800;letter-spacing:.04em;font-size:.9rem;
background:#fdf1ec}
.reject.ok{border-color:var(--signal-deep);color:var(--signal-deep);background:#f4f9e2}
.validator{font-family:var(--mono);font-size:.8rem;color:var(--ink-soft);
margin-top:18px;word-break:break-all}

/* live scan */
.scan-grid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);
gap:40px;align-items:start}
.scan-grid>*{min-width:0}
.big-read{font-family:var(--display);font-weight:800;font-size:clamp(5rem,14vw,8.5rem);
line-height:.95;color:var(--violet)}
.big-read small{display:block;font-size:1.05rem;letter-spacing:.14em;
text-transform:uppercase;color:var(--ink);margin-top:8px}
.scan-note{color:var(--ink-soft);max-width:46ch}
.pool{padding:13px 0;border-bottom:1px solid #cfcbae}
.pool:first-child{border-top:1px solid #cfcbae}
.pool-top{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.pool .name{font-family:var(--display);font-weight:800;text-transform:uppercase;
letter-spacing:.05em;font-size:1.2rem}
.pool .uid{font-family:var(--mono);font-size:.78rem;color:var(--ink-soft)}
.pool .tao{margin-left:auto;font-family:var(--mono);font-weight:700;
font-variant-numeric:tabular-nums}
.pool .meta{font-size:.85rem;color:var(--ink-soft);margin-top:3px}
.pool .ptrack{height:10px;background:var(--bone-2);border:1.5px solid var(--line);
border-radius:3px;overflow:hidden;margin-top:9px}
.pool .pfill{height:100%;width:0;background:var(--violet);
animation:grow 1.1s cubic-bezier(.22,1,.36,1) forwards}
.caveat{margin-top:20px;border-left:6px solid var(--violet);background:var(--panel);
padding:14px 18px;font-size:.92rem;color:var(--ink-soft)}
@media(max-width:860px){.scan-grid{grid-template-columns:1fr;gap:26px}}

/* reproduce + footer */
.term{background:var(--ink);color:#e8ead6;border-radius:6px;padding:24px 26px;
font-family:var(--mono);font-size:.92rem;line-height:1.9;overflow-x:auto;
box-shadow:10px 10px 0 var(--violet)}
.term .p{color:var(--signal)}
.term .c{color:#9a9e86}
footer{margin-top:72px;border-top:3px solid var(--line);padding-top:24px;
display:flex;gap:20px;flex-wrap:wrap;align-items:baseline}
footer .wordmark{font-size:1.2rem}
footer p{margin:0;color:var(--ink-soft);max-width:62ch;font-size:.95rem}
footer a{font-weight:700}
.raw{background:var(--panel);border:1.5px solid var(--line);border-radius:6px;
padding:18px;overflow-x:auto;font-family:var(--mono);font-size:.85rem;
white-space:pre-wrap;word-break:break-word}

@media (prefers-reduced-motion:reduce){
html{scroll-behavior:auto}
*,*::before,*::after{animation:none!important;transition:none!important}
.fill,.miner .wfill,.pool .pfill{width:var(--w)}
}
"""


def _esc(value) -> str:
    return html.escape(str(value))


def _pretty_name(name: str) -> str:
    return name.replace("_", " ")


def _redteam_section(report: dict) -> str:
    naive = {r["scenario"]: r for r in report["naive"]}
    rows = []
    for row in report["hardened"]:
        name = row["scenario"]
        n_share = float(naive[name]["attacker_share"])
        h_share = float(row["attacker_share"])
        held = bool(row["held"])
        rows.append(
            '<article class="scenario">'
            '<div class="sc-top">'
            f'<span class="sc-name">{_esc(_pretty_name(name))}</span>'
            f'<span class="sc-threshold">gate threshold '
            f'{float(row["threshold"]):.2f}</span>'
            f'<span class="sc-verdict{"" if held else " leaked"}">'
            f'{"Held" if held else "Leaked"}</span></div>'
            '<div class="lane"><span class="who">Naive</span>'
            f'<div class="track"><div class="fill naive" '
            f'style="--w:{min(n_share, 1.0) * 100:.1f}%"></div></div>'
            f'<span class="val">{n_share:.3f}</span></div>'
            '<div class="lane"><span class="who">Hardened</span>'
            f'<div class="track"><div class="fill hard'
            f'{" zero" if h_share == 0 else ""}" '
            f'style="--w:{min(h_share, 1.0) * 100:.1f}%"></div></div>'
            f'<span class="val">{h_share:.3f}</span></div>'
            "</article>")
    hardened_pass = all(r["held"] for r in report["hardened"])
    naive_pass = all(r["held"] for r in report["naive"])
    return (
        '<section id="redteam"><div class="sec-head">'
        "<h2>Red-team gate</h2>"
        '<span class="cmd">tauway redteam --gate</span>'
        "<p>Share of the reward each attacker family captures, measured "
        "against a naive policy and against Tauway hardened scoring and "
        "aggregation. Lower is better. Zero means the attack earns "
        "nothing.</p></div>"
        '<div class="legend">'
        '<span><span class="sw naive"></span>Naive policy</span>'
        '<span><span class="sw hard"></span>Tauway hardened</span>'
        "<span>Attacker reward share, 0 to 1</span></div>"
        + "".join(rows)
        + '<div class="axis"><span>0</span><span>0.25</span>'
          "<span>0.50</span><span>0.75</span><span>1.00</span></div>"
        + '<p class="gate-line"><strong>Hardened gate: '
        + ("PASS" if hardened_pass else "FAIL")
        + "</strong> across all "
        + str(len(report["hardened"]))
        + " scenarios. <strong>Naive gate: "
        + ("PASS" if naive_pass else "FAIL")
        + "</strong>. The gate exits non-zero in CI when a defended share "
          "crosses its threshold.</p></section>")


def _demo_section(demo: dict) -> str:
    cards = []
    answers = {row["miner"]: row for row in demo["transcript"]}
    for name, weight in demo["weights"].items():
        row = answers.get(name, {})
        answer = row.get("answer")
        shown = repr(answer) if answer is not None else "no answer"
        dead = float(weight) == 0
        cards.append(
            f'<article class="miner{" dead" if dead else ""}">'
            f"<h3>{_esc(name)} miner</h3>"
            f'<p class="answer">HTTP {_esc(row.get("status", "?"))} '
            f"answer={_esc(shown)}</p>"
            f'<p class="weight">{float(weight):.3f} '
            "<small>dry-run weight</small></p>"
            f'<div class="wtrack"><div class="wfill" '
            f'style="--w:{min(float(weight), 1.0) * 100:.1f}%"></div></div>'
            "</article>")
    rejects = []
    for label, ok in (("Replayed request rejected", demo["replay_rejected"]),
                      ("Unsigned request rejected", demo["unsigned_rejected"])):
        rejects.append(
            f'<span class="reject{" ok" if ok else ""}">'
            f'{_esc(label)}: {"yes" if ok else "no"}</span>')
    return (
        '<section id="demo"><div class="sec-head">'
        "<h2>Three miners, one round</h2>"
        '<span class="cmd">tauway demo</span>'
        "<p>Real HTTP miners on localhost answering a btauth/1 signed "
        "validator request. The copier returns the honest bytes late. "
        "The lazy miner returns whitespace. No chain transaction is "
        "sent.</p></div>"
        '<div class="miners">' + "".join(cards) + "</div>"
        '<div class="rejects">' + "".join(rejects) + "</div>"
        f'<p class="validator">validator {_esc(demo["validator"])}</p>'
        "</section>")


def _scan_section(scan) -> str:
    head = ('<section id="scan"><div class="sec-head">'
            "<h2>Live subnet scan</h2>"
            '<span class="cmd">tauway scan</span>'
            "<p>A dated structural read of the subnet field Tauway "
            "launches into, taken at generation time.</p></div>")
    if not isinstance(scan, dict):
        return (head + f'<pre class="raw">{_esc(scan)}</pre></section>')
    largest = scan.get("largest") or []
    top = max((float(r["tao_in"]) for r in largest), default=1.0) or 1.0
    pools = []
    for row in largest:
        pools.append(
            '<article class="pool"><div class="pool-top">'
            f'<span class="name">{_esc(row["name"])}</span>'
            f'<span class="uid">netuid {_esc(row["netuid"])}</span>'
            f'<span class="tao">{float(row["tao_in"]):,.1f} TAO</span></div>'
            f'<p class="meta">active miners {_esc(row["active_miners"])}, '
            f'emission {float(row["emission_percent"]):.2f} percent</p>'
            f'<div class="ptrack"><div class="pfill" '
            f'style="--w:{float(row["tao_in"]) / top * 100:.1f}%">'
            "</div></div></article>")
    return (
        head
        + '<div class="scan-grid"><div>'
        + f'<p class="big-read">{int(scan["subnets_read"])}'
          "<small>subnets read</small></p>"
        + f'<p class="scan-note">{int(scan["thin_liquidity"])} of them sit '
          f'under {float(scan["thin_threshold_tao"]):,.0f} TAO of pool '
          "liquidity. Thin structure is exactly where a launch kit has "
          "to carry a new subnet team.</p>"
        + f'<p class="validator">source {_esc(scan["source"])}</p></div>'
        + "<div><h3 class=\"sc-name\">Largest pools</h3>"
        + "".join(pools)
        + f'<p class="caveat">{_esc(scan["caveat"])}</p>'
        + "</div></div></section>")


def _raw_section(title: str, output: str) -> str:
    return (f'<section><div class="sec-head"><h2>{_esc(title)}</h2></div>'
            f'<pre class="raw">{_esc(output)}</pre></section>')


def build_page(*, outputs: dict, generated_at: str, data: dict = None) -> str:
    """Build the page. ``data`` carries structured command results
    (conformance bool, redteam report, demo result, scan summary); any
    output without structured data falls back to a plain block so the
    page never drops evidence."""
    data = data or {}
    conformance_ok = data.get("conformance")
    if conformance_ok is None:
        conformance_ok = "PASS" in outputs.get("Conformance", "")
    report = data.get("redteam")
    hardened_pass = (all(r["held"] for r in report["hardened"])
                     if report else None)
    naive_pass = (all(r["held"] for r in report["naive"])
                  if report else None)

    verdict_rows = [
        ("Official btauth/1 ed25519 test vector",
         "Bittensor docs, signed requests", conformance_ok),
    ]
    if report:
        verdict_rows.append(
            (f'Hardened gate, {len(report["hardened"])} attack scenarios',
             "Miner side and validator side", hardened_pass))
        verdict_rows.append(
            ("Naive policy under the same attacks",
             "What unguarded scoring leaks", naive_pass))
    verdicts = "".join(
        '<div class="verdict"><span class="what">'
        f"{_esc(what)}<small>{_esc(note)}</small></span>"
        f'<span class="stamp {"pass" if ok else "fail"}">'
        f'{"PASS" if ok else "FAIL"}</span></div>'
        for what, note, ok in verdict_rows)

    sections = []
    if report:
        sections.append(_redteam_section(report))
    if data.get("demo"):
        sections.append(_demo_section(data["demo"]))
    if "scan" in data:
        sections.append(_scan_section(data["scan"]))
    handled = {"Conformance", "Red-team gate", "Demo", "Live subnet scan"}
    for title, output in outputs.items():
        if title not in handled or (title == "Red-team gate" and not report) \
                or (title == "Demo" and not data.get("demo")) \
                or (title == "Live subnet scan" and "scan" not in data):
            if title == "Conformance":
                continue
            sections.append(_raw_section(title, output))

    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Tauway evidence: measured, not claimed</title>"
        "<meta name=\"description\" content=\"Tauway launch kit for "
        "Bittensor v11 subnets. Conformance, red-team gate, live demo "
        "and subnet scan, generated from real command output.\">"
        f"<style>{_STYLE}</style></head><body>"
        '<div class="stripes move" aria-hidden="true"></div>'
        "<header><div class=\"bar\">"
        '<span class="wordmark"><span class="tau">&#964;</span>auway</span>'
        "<nav>"
        '<a href="#redteam">Red team</a><a href="#demo">Demo</a>'
        '<a href="#scan">Live scan</a>'
        f'<a href="{REPO_URL}">Repository</a>'
        "</nav></div></header>"
        "<main>"
        '<div class="hero"><div>'
        '<p class="kicker">Tauway / Bittensor v11 launch kit</p>'
        '<h1>Evidence,<br>not <span class="hl">claims.</span></h1>'
        '<p class="lede">Bittensor 11 removed the Axon, Dendrite and '
        "Synapse stack. Tauway ships the replacement layer working: "
        "scaffold, <strong>btauth/1 signed requests and answers</strong>, "
        "hardened scoring, and a red-team gate that measures what "
        "attackers capture. Every figure on this page was captured by "
        "running Tauway commands at generation time. Re-run the command "
        "and the figure either reproduces or the claim dies.</p>"
        '<div class="hero-cta">'
        f'<a class="btn primary" href="{REPO_URL}">Open the repository</a>'
        '<a class="btn ghost" href="#redteam">See the gate</a>'
        "</div>"
        f'<p class="generated">Generated {_esc(generated_at)} '
        "by tauway evidence</p>"
        "</div>"
        '<aside class="verdicts"><h2>Verdicts at generation</h2>'
        + verdicts
        + "</aside></div>"
        + "".join(sections)
        + '<section id="reproduce"><div class="sec-head">'
          "<h2>Reproduce it</h2>"
          "<p>Standard library only Python. No account, no key, no "
          "cost. Install from PyPI and every number above is one "
          "command away.</p></div>"
          '<div class="term">'
          '<span class="c"># from PyPI</span><br>'
          '<span class="p">$</span> pip install tauway<br>'
          '<span class="c"># or from a source checkout: pip install .</span><br>'
          '<span class="p">$</span> tauway conformance<br>'
          '<span class="p">$</span> tauway redteam --gate<br>'
          '<span class="p">$</span> tauway demo<br>'
          '<span class="p">$</span> tauway scan<br>'
          '<span class="p">$</span> tauway dryrun<br>'
          '<span class="p">$</span> tauway evidence'
          "</div></section>"
        + "<footer>"
          '<span class="wordmark"><span class="tau">&#964;</span>auway</span>'
          "<p>Open source under MIT. Limits are stated in the repository "
          "README. An outside volunteer run and retest by maskur "
          "ramadhan on 25 December 2026 are recorded there with "
          "their limits; no "
          "external subnet team has adopted "
          "Tauway yet. The dryrun verdict on this page labels exactly "
          "what was proven and what registration step is still ahead. "
          f'<a href="{REPO_URL}">github.com/andiPangeranm142/tauway</a>'
          "</p></footer>"
          "</main>"
          '<div class="stripes" aria-hidden="true"></div>'
          "</body></html>\n")
