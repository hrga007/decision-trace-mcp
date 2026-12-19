"""Build a self-contained, script-free case study directly from dated engine traces."""
from datetime import date
from html import escape
from pathlib import Path
import sys

from decisions import Ledger
from demo import SCENARIOS
from governance import topic_history

DEST = Path(__file__).with_name("Decision-Trace.html")
STEPS = [
    ("Pilot approval", "Yes, at Harbour.", "The board authorised one branch. Scanner tests show the equipment works. The board record establishes permission."),
    ("Wider rollout", "No network approval on record.", "The project team wants to expand. Harbour's approval covers one branch. Ask for the network decision before promising a launch."),
    ("Review correction", "The reviewer corrected a label.", "A reviewer checked the meeting minutes and changed a working agreement to a proposal. Both versions remain visible in the history."),
    ("Future start", "Approved for 1 April.", "The board has published its decision. Staff still need to wait until the effective date."),
    ("Effective date", "Yes, across the network.", "The new rule is in force. The end of the pilot leaves a single network decision in effect."),
    ("Conflicting rules", "Escalate to the policy owner.", "One authority permits mobile passes and another requires a physical card. A later date alone cannot resolve the conflict."),
    ("Withdrawal", "Mobile passes are permitted again.", "The committee withdrew the conflicting instruction. The earlier board approval remains in effect."),
    ("Separate issue", "No, portraits cannot be stored.", "Permission to accept a mobile pass does not extend to keeping data from it. Check the separate retention policy."),
]
CASES = SCENARIOS[:2] + [("mobile", "network", "2026-03-17")] + SCENARIOS[2:]
CSS = """
*{box-sizing:border-box}body{margin:0;color:#142e39;background:#f3f5f4;font:16px/1.5 system-ui,sans-serif}
main{width:min(1110px,93%);margin:0 auto;padding:36px 0}
header,footer,.row{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{border-bottom:1px solid #c7d4d1;padding-bottom:18px}header b{font-size:21px;letter-spacing:-.7px}
small,.tag,.stamp{font-size:12px;letter-spacing:1.1px;font-weight:650;text-transform:uppercase}
small,.stamp,footer{color:#48656b}h1{font-size:clamp(26px,4vw,40px);line-height:1.12;letter-spacing:-1.3px;margin:32px 0 8px}
p{margin:0 0 18px}.intro{color:#425d63;max-width:770px}
.layout{display:grid;grid-template-columns:280px 1fr;gap:24px;margin-top:27px;align-items:start}
nav{display:grid;gap:5px}label{cursor:pointer;display:flex;align-items:center;gap:16px;border:1px solid #d5dfdd;padding:12px;background:white;border-radius:8px;font-size:15px;font-weight:600}
label span{font:13px monospace;color:#547276}label:hover{border-color:#126958}
input{position:absolute;width:1px;height:1px;opacity:0}
article{display:none;background:white;border:1px solid #d5dfdd;border-radius:14px;padding:clamp(18px,3vw,34px)}
h2{font-size:24px;line-height:1.22;margin:23px 0 12px;letter-spacing:-.5px}
h3{margin:0 0 7px;font-size:18px}.tag{border-radius:5px;padding:5px 10px}
.unknown{background:#e8eff3;color:#214c69}.allow{background:#d9f4e8;color:#0b5b40}
.conflict{background:#fff0d6;color:#894504}.deny{background:#ffdfdf;color:#8f2121}
.finding{border-left:3px solid #148064;padding:2px 0 2px 15px;margin-bottom:26px}
.finding p,blockquote{margin:0}.finding p{color:#435b63}
section{padding:15px 0;border-top:1px solid #e3e8e7}
section .stamp{color:#416269;letter-spacing:.5px}blockquote{margin-top:5px;font:18px/1.42 Georgia,serif}
summary{cursor:pointer;font-size:14px;font-weight:650;color:#0b6155;padding:11px 0}
.review{font-size:14px;margin:8px 0;background:#f1f5f2;padding:10px}
footer{padding-top:20px;font-size:13px}a{color:inherit}
@media(max-width:750px){.layout{grid-template-columns:1fr;gap:15px}nav{grid-template-columns:repeat(2,1fr)}label{padding:9px;gap:8px;font-size:13px}main{padding-top:20px}}
"""


def item(row):
    x = escape
    text = (f'<section><div class="stamp">{x(row["id"])} / {x(row["source"])} &nbsp; '
            f'{x(row["kind"].replace("_"," "))} &middot; {x(row["reason"].replace("_"," "))}</div>'
            f'<blockquote>“{x(row["quote"])}”</blockquote>')
    if "review" in row:
        r = row["review"]
        text += (f'<div class="review">Reviewed {r["reviewed"]} &middot; '
                 f'{x(r["from"].replace("_"," "))} &rarr; {x(r["to"])}. {x(r["reason"])}</div>')
    return text + "</section>"


def review_panel(history, expanded):
    cards = []
    for p in history["perspectives"]:
        cards.append(f"""<section><div class="stamp">{escape(p["role"])} / {p["source"]}</div>
            <b>{escape(p["question"])}</b><div>{escape(p["takeaway"])}</div></section>""")
    events = []
    for e in history["timeline"]:
        change = ""
        if "correction" in e:
            change = "<br>" + escape(e["correction"]["reason"])
        if "withdraws" in e:
            change += " / withdraws " + e["withdraws"]
        events.append(f"""<section><div class="stamp">{e["date"]} / {e["source"]} / {e["scope"]}</div>
            <b>{e["record"]}</b> {e["event"]} &middot; {e["classification"].replace("_"," ")}{change}
            <br>End of day &middot; {e["end_of_day"]} &middot; {", ".join(e["basis"]) or "no active record"}</section>""")
    state = " open" if expanded else ""
    return (f'<details{state}><summary>Compare staff perspectives ({len(cards)})</summary>'
            f'<small>Curated interpretations</small>{"".join(cards)}</details>'
            f'<details><summary>Follow this topic through {len(events)} changes</summary>'
            f'{"".join(events)}</details>')


def build():
    ledger = Ledger.load()
    buttons, labels, panels, selectors = [], [], [], []
    for i, (args, captions) in enumerate(zip(CASES, STEPS, strict=True), 1):
        trace = ledger.trace(*args)
        title, result, note = captions
        checked = "checked" if i == 2 else ""
        buttons.append(f'<input type="radio" name="step" id="s{i}" {checked}>')
        labels.append(f'<label for="s{i}"><span>0{i}</span>{escape(title)}</label>')
        selectors.append(f'#s{i}:checked~.layout #p{i}{{display:block}}'
                         f'#s{i}:checked~.layout label[for=s{i}]{{color:white;background:#143d42}}'
                         f'#s{i}:checked~.layout label[for=s{i}] span{{color:#8fdfc7}}'
                         f'#s{i}:focus-visible~.layout label[for=s{i}]{{outline:3px solid #d69a19}}')
        question = ("Can a mobile pass replace a physical library card?" if args[0] == "mobile"
                    else "Can staff store the portrait on a mobile pass?")
        scope = "Harbour branch" if args[1] == "harbour" else "All branches"
        stamp = date.fromisoformat(args[2]).strftime("%d %b %Y")
        why = trace["verdict"]
        featured = {1:["R05"], 2:["R05","R07"], 3:["R14"], 4:["R08"], 5:["R08"],
                    6:["R08","R09"], 7:["R08","R10"], 8:["R12","R13"]}[i]
        highlights = "".join(item(r) for r in trace["evidence"] if r["id"] in featured)
        rest = [item(r) for r in trace["evidence"] if r["id"] not in featured]
        extra = (f'<details><summary>Inspect {len(rest)} other records</summary>{"".join(rest)}</details>'
                 if rest else "")
        history = review_panel(topic_history(ledger, *args), i == 3)
        panels.append(f"""<article id="p{i}"><div class="row"><small>{scope} / {stamp}</small>
        <span class="tag {why}">{why}</span></div><h2>{question}</h2>
        <div class="finding"><h3>{escape(result)}</h3><p>{escape(note)}</p></div>
        {highlights}{history}{extra}</article>""")
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Decision Trace MCP | A library rollout</title><style>{CSS}{"".join(selectors)}</style>
<main><header><b>Decision Trace MCP</b><small>Field example / Synthetic data</small></header>
<h1>What did the library actually approve?</h1>
<p class="intro">Follow a mobile library pass from a single branch to a wider rollout. Select a step to see the decision, the evidence and what staff should do next.</p>
{"".join(buttons)}<div class="layout"><nav aria-label="Case steps">{"".join(labels)}</nav>
<div aria-live="polite">{"".join(panels)}</div></div>
<footer><span>Eight snapshots from the Python resolver. Explanations written for this demonstration.</span>
<span>Offline &middot; No account required</span></footer></main></html>
"""


if __name__ == "__main__":
    page = build().encode("utf-8")
    if "--check" in sys.argv:
        if not DEST.exists() or DEST.read_bytes() != page:
            raise SystemExit("Rebuild with python build_demo.py")
    else:
        DEST.write_bytes(page)
