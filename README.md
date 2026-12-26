# Decision Trace MCP

**Can we tell every branch to accept mobile passes today?**

The board says yes. An audit instruction says no. The latest email says a test passed. Decision Trace shows which record governs on a given day, what changed and which question the evidence still leaves open.

[Run the example](#run-the-example) · [Explore ten EUDI cases](docs/eudi-cases.md) · [Read the skill](skills/eudi-governance/SKILL.md) · [Browse 65 operations](skills/eudi-governance/references/tools.md) · [Inspect the tests](tests)

## One decision, three checks

| Question on 9 April 2026 | Answer | Evidence |
| --- | --- | --- |
| May branches accept a mobile pass? | **Yes.** The conflict ended today. | [R08, R09 and R10](data/records.json) establish the rule, the conflicting instruction and its withdrawal. |
| Has every branch demonstrated readiness? | **Still open.** The report covers one pilot. | [The conversation](data/mail.json) identifies the test. The next review is 10 April. No deadline was confirmed. |
| May a branch store the portrait? | **No.** A separate restriction applies. | [POLICY-1](data/sources.json) governs retention. |

A recommendation to launch would need a production report for each branch. The approval, the missing test and the privacy restriction survive the same handover as separate findings.

## Run the example

Python 3.11 or later. The replay uses the standard library, fictional records and a fixed date. No credentials, account or model required.

```sh
git clone https://github.com/hrga007/decision-trace-mcp.git
cd decision-trace-mcp
python replay.py
```

```text
Mobile passes | Library network | 9 April 2026
Policy        conflict -> allow (R08)
Withdrawal    R09 withdrawn by R10
Inspection    Harbour test only. Production coverage is unverified.
Still open    Has a production test covered every branch?
Next review   2026-04-10 | Deadline unconfirmed
Store images  deny
```

Try `python demo.py --scope network --date 2026-04-08 --all`. The withdrawal has already been recorded on that date. It takes effect the next day. The [resolver](decisions.py) distinguishes when evidence became known from when it changed the decision.

For an offline walkthrough, download [Decision-Trace.html](Decision-Trace.html) or [EUDI-Wallet.html](EUDI-Wallet.html) using **Download raw file** and open the file locally. Both pages work without JavaScript.

## A second exercise with public sources

An architect and a regulatory specialist read different editions of a European Digital Identity Wallet requirement. Which assumption can the launch team still use? Compare the [registration case](docs/eudi-cases.md) before and after the amendment.

```sh
python eudi.py registration --date 2026-07-21
python eudi.py registration --date 2026-07-22
python eudi.py registration --date 2026-08-11
```

The [casebook](skills/eudi-governance/references/cases.json) contains ten authored readings of [seven selected source entries](skills/eudi-governance/references/sources.json) through **19 December 2026**. Later dates are simulations. The readings distinguish publication, entry into force, application and the evidence needed to name a provider. They cannot establish current law, compliance or any country's actual deployment.

## Connect an MCP client

Create and activate a virtual environment with Python 3.11 or later. Run `python -m pip install -r requirements.txt`. Configure the client with absolute paths. On Windows the virtual environment interpreter is under `.venv/Scripts/python.exe`.

```json
{
  "mcpServers": {
    "decision-trace": {
      "command": "/absolute/path/decision-trace-mcp/.venv/bin/python",
      "args": ["/absolute/path/decision-trace-mcp/server.py", "--workbench"]
    }
  }
}
```

| Profile | Available tools | What changes |
| --- | --- | --- |
| `python server.py` | Five read-only tools for dated decisions, comparisons, quotes, topic review and EUDI cases | Nothing |
| `python server.py --workbench` | The same five tools plus 65 runnable operations | One disposable in-memory workspace per server process |

Start with `compare_decisions` using `{"topic":"mobile","scope":"network","before":"2026-04-04","after":"2026-04-09"}`. Then call `review_open_questions` with `{"compact":true}` and `read_thread` with `{"entry_id":"M3"}` in the workbench.

The [complete replay](tests/workflow.py) connects search, attachment review, versioning, topic history, draft preparation and reversible instruction changes. The [skill map](skills/eudi-governance/references/index.md) routes 15 recurring decisions to specific procedures. The skill also works as a standalone guide.

**Isolation.** The workbench uses a fictional mailbox, plain text attachments, local examples and a disposable copy of the skill. It cannot send mail, access a live backend or change the checked-in evidence. Its [limits](skills/eudi-governance/references/workbench.md) include simplified search and approval semantics. Use fictional input only.

## Verify the result

```sh
python -m unittest discover -s tests -v
python evaluate.py
python build_demo.py --check
python build_eudi.py --check
```

The [evaluation](evaluate.py) checks 20 expected verdicts and their exact evidence IDs. The [protocol test](tests/test_workbench_protocol.py) calls every workbench tool through a real MCP client over stdio. Both protocol tests skip when the SDK is absent. The [behaviour tests](tests/test_workbench.py) cover stale approvals, rollback, coverage gaps, draft retries and mismatched quotes. These are deterministic examples. A deployment would need independent expert judgements and held-out cases.

## Design and authorship

Ivan Hrgović designed the workflow around a public-service delivery problem. How can a team keep the reasoning behind an important decision when people, rules and software change? AI coding tools assisted with implementation, documentation and tests. This is an independent demonstration. It contains no employer code, mail or operational documents. No institution endorses it.

[Architecture and limits](docs/architecture.md) · [Human corrections](skills/eudi-governance/references/deliberation.md) · [Evaluation method](skills/eudi-governance/references/learning.md)
