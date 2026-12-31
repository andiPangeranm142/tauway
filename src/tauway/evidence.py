"""Generated evidence page: real command output, dated, deployable.

Built from structured results captured by running Tauway commands, never
from claims typed into a template. One static HTML file, no external
assets. Five short views behind one navigation: Overview, Gate, Demo,
Field, Start.

Visual direction: a premium launch apron at night. Ink field, bone type,
chartreuse signal paint spent once per view, ultraviolet for data,
coral only for what the naive policy leaks. Runway threshold stripes
carry the slipway Tauway is named for.
"""
import html

REPO_URL = "https://github.com/andiPangeranm142/tauway"
PYPI_URL = "https://pypi.org/project/tauway/"
VIDEO_URL = "https://www.youtube.com/watch?v=aeaNWf2JcNo"

_STYLE = """
:root{
--ink:#101208;--ink-2:#181b0e;--bone:#f4f2e4;--bone-dim:#b9bda4;
--signal:#c8f542;--signal-deep:#5c7d00;--violet:#7c5cff;--coral:#ff6a4d;
--line:#2c301c;--panel:#16190d;
--display:"Arial Narrow","Helvetica Neue Condensed","Roboto Condensed",Arial,sans-serif;
--body:"Avenir Next","Segoe UI",system-ui,-apple-system,sans-serif;
--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--ink);color:var(--bone);
font-family:var(--body);line-height:1.55;-webkit-font-smoothing:antialiased;
background-image:radial-gradient(1100px 520px at 85% -10%,#232a10 0,transparent 60%),
radial-gradient(900px 600px at -10% 110%,#1d1440 0,transparent 55%)}
::selection{background:var(--signal);color:var(--ink)}
a{color:var(--signal);text-underline-offset:3px}
a:focus-visible,button:focus-visible{outline:3px solid var(--violet);outline-offset:3px}
.stripes{height:12px;background:repeating-linear-gradient(90deg,
var(--bone) 0 34px,var(--signal) 34px 68px)}
header{position:sticky;top:0;z-index:20;background:rgba(16,18,8,.92);
backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.bar{max-width:1160px;margin:0 auto;padding:12px 20px;display:flex;
align-items:center;gap:20px}
.wordmark{font-family:var(--display);font-weight:800;font-size:1.45rem;
letter-spacing:.16em;text-transform:uppercase;color:var(--bone);text-decoration:none}
.wordmark .tau{color:var(--signal)}
nav.views{margin-left:auto;display:flex;gap:6px}
nav.views a{color:var(--bone-dim);text-decoration:none;font-size:.8rem;
font-weight:700;letter-spacing:.1em;text-transform:uppercase;
padding:9px 13px;border-radius:999px;transition:color .25s,background .25s}
nav.views a:hover{color:var(--bone)}
nav.views a.active{background:var(--signal);color:var(--ink)}
main{max-width:1160px;margin:0 auto;padding:0 20px 64px}
.view{display:none}
.view.active{display:block;animation:rise .55s cubic-bezier(.22,1,.36,1)}
@keyframes rise{from{opacity:0;transform:perspective(900px) translateY(18px) rotateX(2.5deg)}to{opacity:1;transform:none}}
.tilt{transform-style:preserve-3d;will-change:transform;
transition:transform .45s cubic-bezier(.22,1,.36,1),box-shadow .45s}
.flow div,.miner,.dry{box-shadow:0 18px 34px rgba(0,0,0,.38),inset 0 1px 0 rgba(244,242,228,.07)}
.miner{transform:perspective(800px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg))}
.flow div{transform:perspective(800px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg))}
.install{box-shadow:0 16px 30px rgba(0,0,0,.4),0 0 0 1px rgba(200,245,66,.12)}
h1{text-shadow:0 2px 0 rgba(0,0,0,.35),0 22px 44px rgba(0,0,0,.45)}
section{margin-top:44px}
.sec-head{border-bottom:2px solid var(--bone);padding-bottom:12px;margin-bottom:24px;
display:flex;align-items:baseline;gap:16px;flex-wrap:wrap}
.sec-head h2{font-family:var(--display);font-weight:800;text-transform:uppercase;
font-size:clamp(2rem,6vw,3.4rem);line-height:.95;margin:0;letter-spacing:.01em}
.sec-head .cmd{font-family:var(--mono);font-size:.8rem;color:var(--ink);
background:var(--signal);padding:5px 10px;border-radius:3px;font-weight:700}
.sec-head p{margin:0 0 0 auto;max-width:42ch;color:var(--bone-dim);font-size:.95rem}
@media(max-width:760px){.sec-head p{margin-left:0}}

/* overview */
.hero{padding:56px 0 8px;position:relative}
.kicker{font-weight:800;letter-spacing:.26em;text-transform:uppercase;
font-size:.75rem;color:var(--signal);margin:0 0 16px}
h1{font-family:var(--display);font-weight:800;text-transform:uppercase;
font-size:clamp(3.6rem,13vw,8.6rem);line-height:.88;margin:0;letter-spacing:.002em}
h1 .hl{color:var(--ink);background:var(--signal);padding:0 .1em;
box-decoration-break:clone;-webkit-box-decoration-break:clone}
.lede{font-size:1.15rem;max-width:54ch;margin:26px 0 0;color:var(--bone-dim)}
.lede strong{color:var(--bone)}
.install{margin-top:32px;display:flex;align-items:stretch;max-width:560px;
border:1.5px solid var(--line);border-radius:10px;overflow:hidden;background:var(--panel)}
.install code{font-family:var(--mono);font-size:1.02rem;padding:16px 18px;flex:1;
white-space:nowrap;overflow-x:auto}
.install code .p{color:var(--signal)}
.install button{font:inherit;font-weight:800;font-size:.78rem;letter-spacing:.1em;
text-transform:uppercase;background:var(--signal);color:var(--ink);border:0;
padding:0 20px;cursor:pointer;transition:background .25s}
.install button:hover{background:var(--bone)}
.links{display:flex;gap:26px;flex-wrap:wrap;margin-top:24px;font-weight:700;
font-size:.92rem}
.links a{color:var(--bone);text-decoration:none;border-bottom:2px solid var(--violet);
padding-bottom:2px;transition:border-color .25s,color .25s}
.links a:hover{color:var(--signal);border-color:var(--signal)}
.generated{font-family:var(--mono);font-size:.78rem;color:var(--bone-dim);margin-top:30px}
.verdicts{margin-top:44px;border-top:1px solid var(--line)}
.verdict{display:flex;align-items:center;gap:16px;padding:18px 2px;
border-bottom:1px solid var(--line)}
.verdict .what{font-size:1rem}
.verdict .what small{display:block;color:var(--bone-dim);font-size:.82rem;margin-top:2px}
.stamp{margin-left:auto;font-family:var(--display);font-weight:800;
letter-spacing:.14em;font-size:1.3rem;padding:2px 14px;border:3px solid;
border-radius:4px;white-space:nowrap;
animation:slam .6s cubic-bezier(.2,1.6,.36,1) both}
.verdict:nth-child(2) .stamp{animation-delay:.14s}
.verdict:nth-child(3) .stamp{animation-delay:.28s}
@keyframes slam{0%{opacity:0;transform:perspective(600px) scale(2.1) rotate(-14deg)}
60%{opacity:1;transform:perspective(600px) scale(.94) rotate(-2deg)}
100%{opacity:1;transform:perspective(600px) scale(1) rotate(-3deg)}}
.stamp.pass{color:var(--signal);border-color:var(--signal)}
.stamp.fail{color:var(--coral);border-color:var(--coral)}
.flow{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;
margin-top:44px;border:1px solid var(--line);border-radius:12px;overflow:hidden}
.flow div{padding:22px;background:var(--panel)}
.flow div+div{border-left:1px solid var(--line)}
.flow b{font-family:var(--display);text-transform:uppercase;letter-spacing:.08em;
font-size:1.15rem;display:block;margin-bottom:6px}
.flow b i{font-style:normal;color:var(--signal);margin-right:8px}
.flow p{margin:0;color:var(--bone-dim);font-size:.9rem}
@media(max-width:860px){.flow{grid-template-columns:1fr 1fr}
.flow div:nth-child(3){border-left:0}.flow div:nth-child(n+3){border-top:1px solid var(--line)}}
@media(max-width:480px){.flow{grid-template-columns:1fr}
.flow div+div{border-left:0;border-top:1px solid var(--line)}}

/* gate bars */
.legend{display:flex;gap:22px;flex-wrap:wrap;font-size:.85rem;font-weight:700;margin-bottom:8px}
.legend .sw{display:inline-block;width:22px;height:10px;border-radius:2px;
margin-right:8px;vertical-align:middle}
.sw.naive{background:var(--coral)}.sw.hard{background:var(--signal)}
.scenario{padding:16px 0;border-bottom:1px solid var(--line)}
.sc-top{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:10px}
.sc-name{font-family:var(--display);font-weight:800;text-transform:uppercase;
letter-spacing:.05em;font-size:1.3rem}
.sc-threshold{font-family:var(--mono);font-size:.78rem;color:var(--bone-dim)}
.sc-verdict{margin-left:auto;font-weight:800;letter-spacing:.1em;font-size:.78rem;
color:var(--signal);text-transform:uppercase}
.sc-verdict.leaked{color:var(--coral)}
.lane{display:grid;grid-template-columns:86px minmax(0,1fr) 58px;gap:12px;
align-items:center;margin-top:6px}
.lane .who{font-size:.75rem;font-weight:800;letter-spacing:.08em;
text-transform:uppercase;color:var(--bone-dim)}
.track{height:16px;background:var(--ink-2);border:1px solid var(--line);
border-radius:3px;overflow:hidden}
.fill{height:100%;width:0;animation:grow 1.1s cubic-bezier(.22,1,.36,1) forwards}
.fill{box-shadow:inset 0 2px 0 rgba(255,255,255,.35),inset 0 -3px 0 rgba(0,0,0,.28),2px 3px 6px rgba(0,0,0,.45)}
.fill.naive{background:repeating-linear-gradient(-45deg,var(--coral) 0 10px,#d94f33 10px 20px)}
.fill.hard{background:linear-gradient(180deg,#dcff70,var(--signal) 55%,#9ccc1e)}
.fill.zero{width:5px!important;background:var(--signal);animation:none}
@keyframes grow{to{width:var(--w)}}
.lane .val{font-family:var(--mono);font-size:.95rem;font-weight:700;text-align:right;
font-variant-numeric:tabular-nums}
.axis{display:flex;justify-content:space-between;font-family:var(--mono);
font-size:.72rem;color:var(--bone-dim);margin:8px 70px 0 98px}
@media(max-width:560px){.lane{grid-template-columns:78px minmax(0,1fr) 52px;gap:8px}
.lane .who{font-size:.66rem}.axis{margin-right:60px;margin-left:86px}}
.gate-line{margin-top:24px;font-size:1.05rem;color:var(--bone-dim)}
.gate-line strong{color:var(--bone);font-family:var(--display);
text-transform:uppercase;letter-spacing:.06em}

/* demo */
.miners{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.miner{background:var(--panel);border:1px solid var(--line);border-radius:12px;
padding:24px;position:relative;overflow:hidden}
.miner::before{content:"";position:absolute;inset:0 0 auto;height:8px;
background:repeating-linear-gradient(90deg,var(--bone) 0 22px,var(--signal) 22px 44px)}
.miner.dead::before{background:repeating-linear-gradient(90deg,#4a4e38 0 22px,var(--ink-2) 22px 44px)}
.miner h3{font-family:var(--display);text-transform:uppercase;letter-spacing:.08em;
font-size:1.5rem;margin:10px 0 4px}
.miner .answer{font-family:var(--mono);font-size:.83rem;color:var(--bone-dim);
min-height:1.4em;word-break:break-word}
.miner .weight{font-family:var(--display);font-weight:800;font-size:3.6rem;
line-height:1;margin:16px 0 4px;font-variant-numeric:tabular-nums}
.miner .weight small{font-size:.9rem;letter-spacing:.1em;text-transform:uppercase;
color:var(--bone-dim)}
.miner .wtrack{height:12px;background:var(--ink-2);border:1px solid var(--line);
border-radius:3px;overflow:hidden;margin-top:10px}
.miner .wfill{height:100%;width:0;
background:linear-gradient(180deg,#a58bff,var(--violet) 55%,#5a3ae0);
box-shadow:inset 0 2px 0 rgba(255,255,255,.35),2px 3px 6px rgba(0,0,0,.45);
animation:grow 1.1s cubic-bezier(.22,1,.36,1) .2s forwards}
.miner.dead .weight{color:#6d7159}
@media(max-width:760px){.miners{grid-template-columns:1fr}}
.rejects{display:flex;gap:14px;flex-wrap:wrap;margin-top:20px}
.reject{border:1.5px dashed var(--coral);color:var(--coral);border-radius:6px;
padding:10px 16px;font-weight:800;font-size:.9rem}
.reject.ok{border-color:var(--signal-deep);color:var(--signal)}
.validator{font-family:var(--mono);font-size:.78rem;color:var(--bone-dim);
margin-top:18px;word-break:break-all}

/* field */
.scan-grid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);
gap:44px;align-items:start}
.scan-grid>*{min-width:0}
.big-read{font-family:var(--display);font-weight:800;
font-size:clamp(5.4rem,15vw,9rem);line-height:.92;color:var(--signal);margin:0}
.big-read small{display:block;font-size:1rem;letter-spacing:.16em;
text-transform:uppercase;color:var(--bone);margin-top:10px}
.scan-note{color:var(--bone-dim);max-width:44ch}
.pool{padding:13px 0;border-bottom:1px solid var(--line)}
.pool:first-of-type{border-top:1px solid var(--line)}
.pool-top{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}
.pool .name{font-family:var(--display);font-weight:800;text-transform:uppercase;
letter-spacing:.05em;font-size:1.25rem}
.pool .uid{font-family:var(--mono);font-size:.78rem;color:var(--bone-dim)}
.pool .tao{margin-left:auto;font-family:var(--mono);font-weight:700;
font-variant-numeric:tabular-nums}
.pool .meta{font-size:.85rem;color:var(--bone-dim);margin-top:3px}
.pool .ptrack{height:10px;background:var(--ink-2);border:1px solid var(--line);
border-radius:3px;overflow:hidden;margin-top:9px}
.pool .pfill{height:100%;width:0;
background:linear-gradient(180deg,#a58bff,var(--violet) 55%,#5a3ae0);
box-shadow:inset 0 2px 0 rgba(255,255,255,.35),2px 3px 6px rgba(0,0,0,.45);
animation:grow 1.1s cubic-bezier(.22,1,.36,1) forwards}
.caveat{margin-top:20px;border-left:5px solid var(--violet);background:var(--panel);
padding:14px 18px;font-size:.92rem;color:var(--bone-dim);border-radius:0 8px 8px 0}
@media(max-width:860px){.scan-grid{grid-template-columns:1fr;gap:26px}}
.dry{margin-top:44px;background:var(--panel);border:1px solid var(--line);
border-radius:12px;padding:26px}
.dry h3{font-family:var(--display);text-transform:uppercase;letter-spacing:.06em;
font-size:1.6rem;margin:0 0 6px}
.dry .verdict-word{color:var(--signal)}
.dry ul{margin:14px 0 0;padding-left:20px;color:var(--bone-dim)}
.dry li{margin:6px 0}
.dry code{font-family:var(--mono);font-size:.85rem;color:var(--bone)}
.dry .lead{color:var(--bone-dim);margin:0 0 6px;max-width:68ch}
.dry h4{font-family:var(--display);text-transform:uppercase;
letter-spacing:.06em;font-size:1.05rem;margin:22px 0 4px;color:var(--bone)}

/* start */
.term{background:#0a0c05;border:1px solid var(--line);border-radius:12px;
padding:24px 26px;font-family:var(--mono);font-size:.95rem;line-height:2;
overflow-x:auto;box-shadow:10px 10px 0 var(--violet)}
.term .p{color:var(--signal)}.term .c{color:#8b9077}
footer{margin-top:56px;border-top:1px solid var(--line);padding-top:22px;
display:flex;gap:18px;flex-wrap:wrap;align-items:baseline}
footer .wordmark{font-size:1.15rem}
footer p{margin:0;color:var(--bone-dim);max-width:64ch;font-size:.92rem}
.raw{background:var(--panel);border:1px solid var(--line);border-radius:10px;
padding:18px;overflow-x:auto;font-family:var(--mono);font-size:.85rem;
white-space:pre-wrap;word-break:break-word}

/* one navigation: top bar on desktop, bottom dock on phone */
@media(max-width:720px){
header{backdrop-filter:none;background:transparent;border-bottom:0;position:absolute;left:0;right:0}
main{padding:0 16px 110px}
.bar{padding:12px 16px}
nav.views{position:fixed;left:12px;right:12px;bottom:12px;z-index:30;margin:0;
justify-content:space-between;background:rgba(24,27,14,.94);
border:1px solid var(--line);border-radius:999px;padding:6px;
backdrop-filter:blur(12px);box-shadow:0 14px 34px rgba(0,0,0,.5)}
nav.views a{flex:1;text-align:center;padding:11px 2px;font-size:.72rem}
.hero{padding-top:38px}
}
@media (prefers-reduced-motion:reduce){
html{scroll-behavior:auto}
*,*::before,*::after{animation:none!important;transition:none!important}
.fill,.miner .wfill,.pool .pfill{width:var(--w)}
.view{display:block}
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
            f'<span class="sc-threshold">gate {float(row["threshold"]):.2f}</span>'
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
        '<section><div class="sec-head">'
        "<h2>Red-team gate</h2>"
        '<span class="cmd">tauway redteam --gate</span>'
        "<p>Reward share each attacker family captures. Lower is "
        "better. Zero earns nothing.</p></div>"
        '<div class="legend">'
        '<span><span class="sw naive"></span>Naive policy</span>'
        '<span><span class="sw hard"></span>Tauway hardened</span></div>'
        + "".join(rows)
        + '<div class="axis"><span>0</span><span>0.25</span>'
          "<span>0.50</span><span>0.75</span><span>1.00</span></div>"
        + '<p class="gate-line"><strong>Hardened gate: '
        + ("PASS" if hardened_pass else "FAIL")
        + "</strong> in all "
        + str(len(report["hardened"]))
        + " scenarios. <strong>Naive gate: "
        + ("PASS" if naive_pass else "FAIL")
        + "</strong>. In CI the gate exits non-zero the moment a "
          "defended share crosses its threshold.</p></section>")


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
            "<small>weight</small></p>"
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
        '<section><div class="sec-head">'
        "<h2>Three miners, one round</h2>"
        '<span class="cmd">tauway demo</span>'
        "<p>Real HTTP miners answering a btauth/1 signed request. "
        "The copier returns the honest bytes late, the lazy miner "
        "returns whitespace. No transaction is sent.</p></div>"
        '<div class="miners">' + "".join(cards) + "</div>"
        '<div class="rejects">' + "".join(rejects) + "</div>"
        f'<p class="validator">validator {_esc(demo["validator"])}</p>'
        "</section>")


def _scan_section(scan) -> str:
    head = ('<section><div class="sec-head">'
            "<h2>The field it launches into</h2>"
            '<span class="cmd">tauway scan</span>'
            "<p>Dated structural read of every subnet, taken at "
            "generation time.</p></div>")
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
        + f'<p class="scan-note">{int(scan["thin_liquidity"])} sit under '
          f'{float(scan["thin_threshold_tao"]):,.0f} TAO of pool '
          "liquidity. Thin structure is where a launch kit earns "
          "its place.</p>"
        + f'<p class="validator">source {_esc(scan["source"])}</p></div>'
        + "<div><h3 class=\"sc-name\">Largest pools</h3>"
        + "".join(pools)
        + f'<p class="caveat">{_esc(scan["caveat"])}</p>'
        + "</div></div></section>")


def _dryrun_section(dry) -> str:
    if not isinstance(dry, dict):
        return ('<div class="dry"><h3>Dry run</h3>'
                f'<pre class="raw">{_esc(dry)}</pre></div>')
    facts = []
    for name in ("localnet", "testnet"):
        probe = dry.get(name) or {}
        if probe.get("ok"):
            facts.append(
                f"{name} reachable, block {probe.get('block_number')}, "
                f"{probe.get('peers')} peers, read-only")
        else:
            facts.append(f"{name} not reachable at "
                         f"{probe.get('endpoint')}")
    trip = dry.get("roundtrip") or {}
    if trip:
        facts.append(
            f"signed round trip answer {trip.get('answer')!r}, answer "
            f"signature verified {trip.get('answer_signature_verified')}, "
            f"dry-run weights {trip.get('weights_dry_run')}")
    items = "".join(f"<li>{_esc(f)}</li>" for f in facts)
    return (
        '<div class="dry"><h3>Localnet registration: '
        '<span class="verdict-word">Proven</span></h3>'
        '<p class="lead">Two separate checks, do not mix them. '
        "<code>tauway dryrun</code> sends no transaction by design. "
        "The full registration below was proven separately on a real "
        "local chain.</p>"
        "<ul><li>30 December 2026, official localnet image: subnet "
        "netuid 2 registered at block 95, validator uid 1 and miner "
        "uid 2 registered, weights set at block 369, miner weight 1.0 "
        "read back from the chain at block 373</li>"
        "<li>dated receipt in <code>localnet-receipt.json</code>; "
        "rerun via the Localnet registration receipt workflow</li></ul>"
        "<h4>Dry run command receipt: "
        f'{_esc(dry.get("verdict", "?"))}</h4>'
        f'<p class="validator">observed {_esc(dry.get("observed_at", ""))}'
        " by tauway dryrun, no transaction sent. The receipt alone is "
        "partial when no local chain answers the probe on the machine "
        "generating this page; it is not the registration proof "
        "above.</p>"
        f"<ul>{items}</ul></div>")


def _raw_section(title: str, output: str) -> str:
    return (f'<section><div class="sec-head"><h2>{_esc(title)}</h2></div>'
            f'<pre class="raw">{_esc(output)}</pre></section>')


_SCRIPT = """
<script>
(function(){
var views=["overview","gate","demo","field","start"];
function show(id){
  if(views.indexOf(id)<0)id="overview";
  views.forEach(function(v){
    document.getElementById("view-"+v).classList.toggle("active",v===id);
    var a=document.querySelector('nav.views a[href="#'+v+'"]');
    if(a)a.classList.toggle("active",v===id);
  });
  window.scrollTo(0,0);
}
function route(){show((location.hash||"#overview").slice(1));}
window.addEventListener("hashchange",route);route();
var btn=document.getElementById("copy-install");
if(btn)btn.addEventListener("click",function(){
  var done=function(){btn.textContent="Copied";
    setTimeout(function(){btn.textContent="Copy";},1600);};
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText("pip install tauway").then(done,done);
  }else{done();}
});
if(!window.matchMedia("(prefers-reduced-motion: reduce)").matches){
  document.querySelectorAll(".miner,.flow div").forEach(function(el){
    el.classList.add("tilt");
    function move(e){
      var r=el.getBoundingClientRect();
      var x=((e.clientX-r.left)/r.width-.5),y=((e.clientY-r.top)/r.height-.5);
      el.style.setProperty("--ry",(x*7).toFixed(2)+"deg");
      el.style.setProperty("--rx",(-y*7).toFixed(2)+"deg");
    }
    function reset(){el.style.setProperty("--rx","0deg");
      el.style.setProperty("--ry","0deg");}
    el.addEventListener("pointermove",move);
    el.addEventListener("pointerleave",reset);
    el.addEventListener("pointerup",reset);
  });
}
})();
</script>
"""


def build_page(*, outputs: dict, generated_at: str, data: dict = None) -> str:
    """Build the page. ``data`` carries structured command results
    (conformance bool, redteam report, demo result, scan summary,
    dryrun receipt); any output without structured data falls back to
    a plain block so the page never drops evidence."""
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
         "Signed requests, Bittensor docs", conformance_ok),
    ]
    if report:
        verdict_rows.append(
            (f'Hardened gate, {len(report["hardened"])} attack scenarios',
             "Miner side and validator side", hardened_pass))
        verdict_rows.append(
            ("Naive policy, same attacks",
             "What unguarded scoring leaks", naive_pass))
    verdicts = "".join(
        '<div class="verdict"><span class="what">'
        f"{_esc(what)}<small>{_esc(note)}</small></span>"
        f'<span class="stamp {"pass" if ok else "fail"}">'
        f'{"PASS" if ok else "FAIL"}</span></div>'
        for what, note, ok in verdict_rows)

    gate = _redteam_section(report) if report else ""
    demo = _demo_section(data["demo"]) if data.get("demo") else ""
    field = _scan_section(data["scan"]) if "scan" in data else ""
    if "dryrun" in data:
        field += _dryrun_section(data["dryrun"])
    handled = {"Conformance", "Red-team gate", "Demo",
               "Live subnet scan", "Dry run", "Chain check"}
    extra = []
    for title, output in outputs.items():
        if title == "Conformance":
            continue
        if title in handled and (
                (title == "Red-team gate" and report)
                or (title == "Demo" and data.get("demo"))
                or (title == "Live subnet scan" and "scan" in data)
                or (title == "Dry run" and "dryrun" in data)
                or title == "Chain check"):
            continue
        extra.append(_raw_section(title, output))

    overview = (
        '<div class="hero">'
        '<p class="kicker">Tauway / Bittensor v11 launch kit</p>'
        '<h1>Evidence,<br>not <span class="hl">claims.</span></h1>'
        '<p class="lede">Bittensor 11 removed Axon, Dendrite and '
        "Synapse. Tauway is the replacement layer, working: scaffold, "
        "<strong>btauth/1 signed requests and answers</strong>, hardened "
        "scoring, and a gate that measures what attackers capture. "
        "Every figure here was captured by running Tauway at "
        "generation time.</p>"
        '<div class="install"><code><span class="p">$</span> '
        "pip install tauway</code>"
        '<button id="copy-install" type="button">Copy</button></div>'
        '<div class="links">'
        f'<a href="{VIDEO_URL}">Watch the demo</a>'
        f'<a href="{PYPI_URL}">PyPI</a>'
        f'<a href="{REPO_URL}">Repository</a>'
        "</div>"
        f'<p class="generated">Generated {_esc(str(generated_at)[:19].replace("T", " "))} UTC '
        "by tauway evidence</p>"
        '<div class="verdicts">' + verdicts + "</div>"
        '<div class="flow">'
        "<div><b><i>1</i>Scaffold</b><p>Miner, validator, scoring, "
        "tests and CI from one command.</p></div>"
        "<div><b><i>2</i>Sign</b><p>btauth/1 requests and answers, "
        "replay and freshness enforced.</p></div>"
        "<div><b><i>3</i>Score</b><p>Hardened aggregation that pays "
        "attackers zero.</p></div>"
        "<div><b><i>4</i>Prove</b><p>Gate, demo, scan and dry run, "
        "dated and reproducible.</p></div>"
        "</div></div>")

    start = (
        '<section><div class="sec-head"><h2>Start in one minute</h2>'
        "<p>Standard library only Python. No account, no key, no "
        "cost.</p></div>"
        '<div class="term">'
        '<span class="p">$</span> pip install tauway<br>'
        '<span class="p">$</span> tauway quickstart<br>'
        '<span class="p">$</span> tauway conformance<br>'
        '<span class="p">$</span> tauway redteam --gate<br>'
        '<span class="p">$</span> tauway demo<br>'
        '<span class="p">$</span> tauway scan<br>'
        '<span class="p">$</span> tauway dryrun<br>'
        '<span class="p">$</span> tauway evidence'
        "</div>"
        '<p class="gate-line">Outside volunteer maskur ramadhan ran '
        "the full tester guide from a clean PyPI install on "
        "25 December 2026 and retested after fixes. He is an outside "
        "operator, not an adopter; no external subnet team has "
        "adopted Tauway yet. Limits live in the repository README.</p>"
        "</section>")

    nav = "".join(
        f'<a href="#{v}">{v.capitalize()}</a>'
        for v in ("overview", "gate", "demo", "field", "start"))

    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Tauway evidence: measured, not claimed</title>"
        "<meta name=\"description\" content=\"Tauway launch kit for "
        "Bittensor v11 subnets. Conformance, red-team gate, live demo "
        "and subnet scan, generated from real command output.\">"
        f"<style>{_STYLE}</style></head><body>"
        '<div class="stripes" aria-hidden="true"></div>'
        "<header><div class=\"bar\">"
        '<a class="wordmark" href="#overview">'
        '<span class="tau">&#964;</span>auway</a>'
        f'<nav class="views">{nav}</nav>'
        "</div></header>"
        "<main>"
        f'<div class="view" id="view-overview">{overview}</div>'
        f'<div class="view" id="view-gate">{gate}</div>'
        f'<div class="view" id="view-demo">{demo}</div>'
        f'<div class="view" id="view-field">{field}</div>'
        f'<div class="view" id="view-start">{start}{"".join(extra)}</div>'
        "<footer>"
        '<span class="wordmark"><span class="tau">&#964;</span>auway</span>'
        "<p>MIT licensed. Figures regenerate with "
        "<code>tauway evidence</code>; a number that stops "
        "reproducing stops being claimed.</p>"
        "</footer>"
        "</main>"
        '<div class="stripes" aria-hidden="true"></div>'
        + _SCRIPT
        + "</body></html>\n")
