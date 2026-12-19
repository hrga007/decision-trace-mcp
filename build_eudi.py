"""Build the offline EUDI walkthrough and the GitHub reading edition from the same cases."""
from datetime import date
from html import escape as h
from pathlib import Path
import sys

from eudi import CASES, CUT, review

ROOT = Path(__file__).resolve().parent
SECTIONS = [
    ("01", "An amendment", "When an earlier answer was right", ["registration"]),
    ("02", "Registration", "Who can require a suspension?", ["excess", "order"]),
    ("03", "Revocation", "Which object changed status?", ["card", "attestation"]),
    ("04", "Matching", "Can we link this person to a record?", ["collision", "unique", "central"]),
    ("05", "Certification", "What did the tests actually establish?", ["release", "conformance"]),
]
STEPS = [
    ("2026-07-21", "Original wording", "The earlier memo reflected the discretion in Article 8. Keep its original date and scope."),
    ("2026-07-22", "Amendment published", "The new wording is public. Reopen the launch checklist and identify the affected provider role."),
    ("2026-08-11", "Change in force", "The amended text requires authorisation. The underlying regulation has a separate application date."),
    ("2026-12-24", "Application · simulation", "Assuming no further changes, test the obligation for this date. Seek the national designation and operating evidence."),
]
CSS = """
*{box-sizing:border-box}html{scroll-padding-top:18px}body{margin:0;background:#f4f6f4;color:#142e40;font:17px/1.53 system-ui,-apple-system,'Segoe UI',sans-serif}
main,header>div,footer{max-width:1100px;margin:auto;padding:0 4%}header{background:#102e41;color:#fafbf8;padding:38px 0 42px;border-top:6px solid #53cfbc}
.bar,.tag,.meta,nav a,.label,summary span,.timeline time{font-weight:680;letter-spacing:.08em;font-size:.75rem;text-transform:uppercase}
.bar{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;color:#99e5d6}h1,h2,.question{font-family:Georgia,serif;font-weight:400;line-height:1.13;text-wrap:balance}
h1{font-size:clamp(2.3rem,5vw,3.8rem);letter-spacing:-.03em;max-width:900px;margin:36px 0 18px}
header p{max-width:780px;margin:0;color:#d4e5e9;font-size:1.12rem}a{color:#00645e;text-underline-offset:3px;overflow-wrap:anywhere}
nav{display:flex;flex-wrap:wrap;gap:10px 24px;padding:22px 0;border-bottom:1px solid #c6d5d5}nav a{text-decoration:none;letter-spacing:.02em;font-size:.85rem}
h2{font-size:clamp(1.7rem,3.5vw,2.38rem);margin:.3rem 0 1.15rem}section{margin:40px 0 48px}.tag,.label,summary span,.timeline time{color:#00655f}
.timeline{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:18px}.timeline div{padding:14px 14px 17px;border-top:3px solid #098477;background:#e1f1ee}
.timeline div:last-child{background:#fbf0d8;border-color:#a5680f}.timeline div:last-child time{color:#804a00}.timeline b{display:block;font-size:.98rem;margin:.5rem 0 .45rem}
.timeline p,.views p,.sources{font-size:.92rem;margin:0}.timeline p{line-height:1.45}details{background:#fff;border:1px solid #cddbdc;border-radius:10px;margin:12px 0;overflow:hidden}
summary{cursor:pointer;padding:18px 22px;font-size:1.09rem;font-weight:650}summary span{margin:0 12px 0 6px}
summary:hover,summary:focus-visible,nav a:hover{color:#005a56;background:#e9f4f1}summary:focus-visible,a:focus-visible{outline:3px solid #d27b20;outline-offset:-3px}
details[open] summary{border-bottom:1px solid #dae2e3}.body{padding:18px 24px 24px}.question{font-size:clamp(1.25rem,2.4vw,1.63rem);margin:0 0 14px;max-width:870px;line-height:1.26}
.views{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin:14px 0 20px}.views div{padding-left:14px;border-left:3px solid #b5cdcd}.views p{margin:.28rem 0 0}
.meta{color:#576d78;letter-spacing:.025em;margin-bottom:18px;font-size:.72rem}.action{background:#e8f4f1;padding:14px 17px;border-radius:4px;margin:15px 0 19px}
.body p{margin:.22rem 0 .8rem}.action p{margin-bottom:0}.sources ul{padding-left:20px;margin:.4rem 0 0}.sources li{padding:.12rem 0}
footer{padding-bottom:38px;font-size:.93rem;color:#48616b}footer div{border-top:1px solid #bfcdce;padding-top:20px}footer a{float:right;padding-left:1rem}
@media(max-width:850px){.timeline{grid-template-columns:1fr 1fr}}@media(max-width:550px){body{font-size:16px}header{padding:26px 0}
h1{margin-top:24px}.timeline,.views{grid-template-columns:1fr;gap:10px}summary,.body{padding:15px}summary span{display:inline-block}section{margin:30px 0}}
@media print{body{font-size:11pt;background:white}header{background:white;color:#102e41;padding:12px 0}header p,.bar{color:#102e41}nav,footer a{display:none}details{break-inside:avoid}h2{break-after:avoid}}
"""


def pretty(day):
    d = date.fromisoformat(day)
    return f"{d.day} {d.strftime('%b')} {d.year}"


def timing(case):
    if case["mode"] == "planning":
        return "Planning for application on 24 December 2026"
    return "Selected sources as of 19 December 2026"


def html_case(key, n):
    item = review(key)
    views = "".join(f'<div><span class="label">View {i}</span><p>{h(v)}</p></div>'
                    for i, v in enumerate(item["viewpoints"], 1))
    refs = "".join(f'<li><a href="{h(e["url"])}" rel="noreferrer">{h(e["title"])}</a>'
                   f' · {h(e["locator"])} · {h(e["type"])}</li>' for e in item["evidence"].values())
    opened = " open" if n == 1 else ""
    return f"""<details id="case-{key}"{opened}>
<summary><span>Case {n:02d}</span>{h(CASES[key]["title"])}</summary>
<div class="body"><p class="question">{h(item["question"])}</p><div class="meta">{h(item["actors"])}</div>
<div class="views">{views}</div><div class="label">{timing(item)}</div><p>{h(item["finding"])}</p>
<div class="action"><div class="label">What to verify next</div><p>{h(item["next_check"])}</p></div>
<div class="sources"><strong>Inspect the evidence</strong><ul>{refs}</ul></div></div></details>"""


def html():
    nav = "".join(f'<a href="#group-{i}">{i} &nbsp;{h(name)}</a>' for i, name, _, _ in SECTIONS)
    timeline = "".join(f'<div><time datetime="{day}">{pretty(day)}</time><b>{h(title)}</b><p>{h(note)}</p></div>'
                       for day, title, note in STEPS)
    sections = []
    n = 0
    for i, name, question, keys in SECTIONS:
        block = [f'<section id="group-{i}"><div class="tag">{i} &nbsp; / &nbsp; {h(name)}</div><h2>{h(question)}</h2>']
        if i == "01":
            block.append(f'<div class="timeline">{timeline}</div>')
        for key in keys:
            n += 1
            block.append(html_case(key, n))
        sections.append("".join(block) + "</section>")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>EUDI Wallet | Decision Trace MCP</title><style>{CSS}</style></head>
<body id="top"><header><div><div class="bar"><span>Decision Trace MCP &nbsp; / &nbsp; EUDI Wallet</span><span>{pretty(CUT)} &nbsp; · &nbsp; 10 cases</span></div>
<h1>What changed since the team agreed on a launch plan?</h1>
<p>Explore ten European Digital Identity Wallet decisions. Open a case to compare two perspectives, inspect the public sources and see which evidence the team still needs.</p></div></header>
<main><nav aria-label="Case groups">{nav}</nav>{''.join(sections)}</main>
<footer><div><a href="#top">Back to top ↑</a>All situations and views are fictional. The readings are illustrative and limited to the editions linked here. The future application date is a simulation. This page works offline. Opening a source requires a connection. Verify current law and national decisions before acting.</div></footer></body></html>
"""


def markdown():
    parts = ["# EUDI Wallet decision review", "Ten fictional cases built around selected public texts. The snapshot is 19 December 2026. A later date simulates application, assuming no further changes. For a live decision, confirm the applicable texts and local evidence.",
             "Try "+chr(96)+"python eudi.py registration --date 2026-07-22"+chr(96)+" and repeat with 2026-08-11. The source set and the interpretation change together."]
    n = 0
    for i, name, question, keys in SECTIONS:
        parts.append(f"## {i} · {question}")
        if i == "01":
            rows = ["| Date | State | Effect on delivery |", "| --- | --- | --- |"]
            rows += [f"| {pretty(day)} | {state} | {note} |" for day, state, note in STEPS]
            parts.append("\n".join(rows))
        for key in keys:
            n += 1
            item = review(key)
            parts.extend([f"### {n:02d} · {CASES[key]['title']} ({key})", "**"+item["question"]+"**",
                          "_"+item["actors"]+"_", "\n".join("- "+v for v in item["viewpoints"]),
                          "**"+timing(item)+".** "+item["finding"], "**Next check.** "+item["next_check"],
                          "\n".join(f"- [{e['title']}]({e['url']}), {e['locator']} ({e['type'].lower()})"
                                    for e in item["evidence"].values())])
    return "\n\n".join(parts)+"\n"


if __name__ == "__main__":
    for relative, content in [("EUDI-Wallet.html", html()), ("docs/eudi-cases.md", markdown())]:
        path = ROOT / relative
        if "--check" in sys.argv:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {relative}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
        print(f"OK {relative}")
