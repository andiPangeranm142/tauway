"""Generated evidence page: real command output, dated, deployable.

The page is built from outputs captured by running Tauway commands, never
from claims typed into a template. Regenerate it and every figure updates
or the build fails. The output is one static HTML file with no external
assets, ready for any static host.
"""
import html

_STYLE = """
:root{--paper:#f6f1e7;--ink:#1c2a26;--teal:#0f4c4c;--rust:#b3402a;
--rule:#c9bfa8}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);
font-family:Georgia,'Times New Roman',serif;line-height:1.55}
main{max-width:880px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:2.6rem;line-height:1.05;margin:0 0 8px;color:var(--teal)}
.lede{font-size:1.15rem;max-width:62ch}
.meta{font-family:ui-monospace,monospace;font-size:.85rem;color:var(--rust)}
section{border-top:2px solid var(--ink);margin-top:36px;padding-top:16px}
h2{font-size:1.4rem;margin:0 0 10px}
pre{background:#fffdf7;border:1px solid var(--rule);padding:16px;
overflow-x:auto;font-family:ui-monospace,monospace;font-size:.85rem;
line-height:1.5;white-space:pre-wrap;word-break:break-word}
footer{margin-top:48px;border-top:1px solid var(--rule);padding-top:16px;
font-size:.95rem}
@media (max-width:480px){h1{font-size:2rem}main{padding:24px 16px 48px}}
"""


def build_page(*, outputs: dict, generated_at: str) -> str:
    sections = []
    for title, output in outputs.items():
        sections.append(
            f"<section><h2>{html.escape(title)}</h2>"
            f"<pre>{html.escape(output)}</pre></section>")
    return (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>Tauway evidence</title>"
        f"<style>{_STYLE}</style></head><body><main>"
        "<p class=\"meta\">TAUWAY / BITTENSOR V11 LAUNCH KIT</p>"
        "<h1>Evidence, not claims.</h1>"
        "<p class=\"lede\">Every block below is output captured by running "
        "Tauway commands at generation time. Re-run the command and the "
        "figure either reproduces or the claim dies.</p>"
        f"<p class=\"meta\">Generated {html.escape(generated_at)}</p>"
        + "".join(sections)
        + "<footer>Tauway is open source under MIT. Limits are stated in "
          "the repository README, including what is not proven yet.</footer>"
          "</main></body></html>\n")
