# Decision Trace MCP

**Can an experienced colleague be right about the original rule and still give the wrong advice for launch?**

A public service is preparing to use the European Digital Identity Wallet. An architect remembers that a Member State could choose whether to authorise an issuer of registration certificates. A regulatory specialist has found an amendment. The delivery team needs three answers. What changed? When does it matter? Which provider can we name?

[Read the ten cases](docs/eudi-cases.md) · [Inspect the skill](skills/eudi-governance/SKILL.md) · [Review the tool catalogue](skills/eudi-governance/references/tools.md) · [See the tests](tests)

## Start with the launch decision

Download [EUDI-Wallet.html](EUDI-Wallet.html) using **Download raw file** and open it locally. Select a case to compare two views and examine the evidence. The page runs offline without scripts or credentials. Public links open the source texts.

| Date | What the team could establish | What to do next |
| --- | --- | --- |
| 21 July 2026 | [The original Article 8(1)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ%3AL_202500848#page=6) allowed discretion. | Keep the dated reading on file. |
| 22 July | [Regulation 2026/1730](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A32026R1730#page=2) publishes a change to that provision. | Reopen the launch checklist and identify dependencies. |
| 11 August | The amendment enters into force. The [amended Article 8](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX%3A02025R0848-20260811#page=7) requires authorisation of at least one registration certificate authority. | Obtain the national designation and evidence of automated issuance. |
| 24 December · simulation | The base act's application date arrives, assuming no further changes. | Check the national decision and actual service behaviour before naming a provider. |

The expert remembered the earlier wording correctly. A dated amendment changes the launch plan. The identity of the national provider remains an open question. The example separates legal responsibility, an appointment and a working integration.

## What a reviewer can try

| Exercise | Change one fact | Why the answer matters |
| --- | --- | --- |
| Registration and supervision | A service asks for excess attributes. Then a qualifying supervisory request arrives. | Distinguish a proportionality assessment from a binding intervention. |
| Person identification data (PID) | A physical identity card expires. In the next case a linked wallet unit attestation is revoked. | Check which event the rule actually names. |
| Cross-border matching | Two records remain after a valid presentation. Now one exact match remains. | Protect the user from a false account link and test the alternative route. |
| National architecture | A team proposes using a central matching service. | Find the provision allowing a design and ask who selected it. |
| Certification | A certified build changes. The team has functional test results. | Identify the scheme decision and change evidence needed for a release claim. |

The EUDI cases are curated interpretations of [seven selected public source entries](skills/eudi-governance/references/sources.json), including original, amended and consolidated texts. All conversations, situations and views are fictional. The snapshot is **19 December 2026**. It does not determine legal compliance or describe any country's deployment.

## How a specialist's correction survives a handover

Open [Decision-Trace.html](Decision-Trace.html), the separate fictional library exercise. A mobile pass works at one branch. Can support staff promise it across the network?

1. Select **Review correction** and expand the topic history. An engineer, an operations lead and an experienced governance analyst interpret different evidence.
2. On 16 March the team treats a meeting record as a working agreement. On 17 March the analyst cites the precise sentence and corrects it to a proposal. The history preserves both views. The network rollout still lacks approval.
3. Compare 4 and 9 April. Two conflicting instructions require escalation. A documented withdrawal later resolves the conflict.

Inspect the [records](data/records.json), [review](data/reviews.json) and [time line](governance.py). This exercise executes general rules over labelled records. The EUDI exercise retrieves explicitly authored, date-bounded readings. Neither calls a language model.

## Run locally

Python 3.11 or later. These commands use the standard library from the repository root.

```sh
python eudi.py registration --date 2026-07-22
python eudi.py registration --date 2026-08-11
python eudi.py card
python eudi.py attestation
python demo.py --scope network --date 2026-03-17 --all
python evaluate.py
python build_eudi.py --check
python build_demo.py --check
```

Run either build script without `--check` to regenerate the corresponding pages. Review the authored captions whenever source material changes.

## Connect a local MCP client

Create a virtual environment using `python -m venv .venv` and activate it in your shell.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Use the absolute paths for your virtual environment and `server.py`. On Windows use the interpreter under `.venv/Scripts/python.exe`.

```json
{
  "mcpServers": {
    "decision-trace": {
      "command": "/absolute/path/decision-trace-mcp/.venv/bin/python",
      "args": ["/absolute/path/decision-trace-mcp/server.py"]
    }
  }
}
```

| Read-only tool | Example arguments |
| --- | --- |
| `review_eudi_case` | `{"case":"registration","as_of":"2026-08-11"}` |
| `review_topic` | `{"topic":"mobile","scope":"network","as_of":"2026-03-17"}` |
| `trace_decision` | `{"topic":"mobile","scope":"network","as_of":"2026-04-04"}` |
| `compare_decisions` | `{"topic":"mobile","scope":"network","before":"2026-04-04","after":"2026-04-09"}` |
| `verify_quote` | `{"source":"BOARD-1","quote":"Harbour only"}` |

The [anonymised EUDI skill](skills/eudi-governance/SKILL.md) can also be read on its own. It describes source verification, the roles of subject experts, decision history, dispute handling and how a correction becomes a test. Its [57-operation interface index](skills/eudi-governance/references/tool-index.json) documents the broader connected workflow. Only the five tools above run in this repository. No private systems are required or connected.

## Evaluation and limits

The [scenario suite](evaluate.py) checks 20 predefined service questions against both the verdict and the exact list of supporting record IDs. All 20 pass. [EUDI checks](tests/test_eudi.py) cover all ten readings, expected source IDs, time boundaries and missing evidence. The [protocol test](tests/test_mcp.py) starts a real MCP client and server over stdio. It is skipped if the SDK is missing.

These checks verify behaviour on fixed examples. They cannot establish legal accuracy, model quality, production readiness or real-world time savings. A customer pilot would need independent expert judgements, holdout cases and separate measures for incorrect approvals, missed evidence, unnecessary escalations and review time.

## Design and authorship

Ivan Hrgović designed the workflow around a public-service delivery problem. Teams need to retain the experience behind a decision when the people, rules and software change. AI coding tools assisted with implementation, documentation and tests. The project is an independent demonstration with no employer code, mail or operational documents. No institution endorses it.

The longer-term goal is an assistant that identifies competing interpretations and proposes evidence-backed corrections. Human reviewers decide which corrections become reusable knowledge. The demo replays a reviewed correction and keeps the original history. It cannot change its own instructions or train a model.

[Architecture and deployment limits](docs/architecture.md) · [Discussion and decision method](skills/eudi-governance/references/deliberation.md) · [Evaluation and change control](skills/eudi-governance/references/learning.md)
