# How the answer is built

The default profile exposes two exercises over MCP. The EUDI casebook retrieves a reviewed interpretation of a specific scenario at a chosen date. The library ledger computes a result from human-labelled records. Both use bundled files and run without a model.

```mermaid
flowchart TD
  A["MCP client"] --> B["Five read-only tools"]
  B --> C["Service decision resolver"]
  B --> L["EUDI case review"]
  M["Case versions and public sources"] --> L
  L --> N["Publication and application checks"]
  N --> O["Two perspectives, finding and next check"]
  D["Synthetic source text"] --> E["Validate records and reviews"]
  F["Human labels and corrections"] --> E
  E --> C
  G["CLI and offline walkthrough"] --> C
  C --> H["Filter by topic and publication date"]
  H --> I["Apply scope and effective dates"]
  I --> J["Trace withdrawals and compare active effects"]
  J --> K["Outcome, evidence IDs and quotations"]
```

## How to inspect an EUDI reading

The [casebook](../skills/eudi-governance/references/cases.json) stores an invented question, two views, dated readings and the next evidence needed. [Public source records](../skills/eudi-governance/references/sources.json) have stable IDs, versions, locators, URLs and availability dates. The [reader](../eudi.py) selects the latest visible interpretation, checks source visibility and returns its history. It makes no network requests.

The fields distinguish the requested date, snapshot date and application date. Planning applies when the selected rule has a later application date. A separate flag identifies hypothetical dates after the snapshot. A request outside the supplied date range fails explicitly. Only the registration case has multiple historic readings. The other cases compare different factual inputs against a fixed reading. The date bounds describe coverage of the examples, not the complete history of EU law.

## Service decision rules

If staff tell residents they can use a phone, which decision gives them that authority, where, and from what date?

- A record becomes visible on its known date. A binding record changes the answer only from its effective date. Dates are inclusive calendar days.
- A network decision covers Harbour. A Harbour record cannot authorise the whole network. The demonstration uses two fixed scopes and two independent questions.
- An idea, proposal, opinion, working agreement or implementation report gives context. Only an explicit decision or obligation can grant or prohibit an action in this example.
- A withdrawal cites a binding record in the same scope and topic. The original remains in history. If valid effects still disagree, a human must resolve the conflict. Source order cannot settle it.
- A review can correct a context label. The correction must cite a verbatim excerpt, give a reason and preserve the original label. This demo accepts at most one correction per record. Real approval needs a separately reviewed record.
- The verifier checks a nonblank, case-sensitive substring. It cannot infer whether a quote supports a claim. A true quote can come from an expired decision or a proposal.

## A correction you can replay

In [the review ledger](../data/reviews.json), a reviewer corrects record R14. Compare 16 and 17 March 2026 using the network scope. The classification changes and the answer stays unknown. That is the intended outcome. A human correction updates the evidence used on later queries without training a model.

The files represent a trusted, manually curated input. To try a different correction, edit a local copy of the review file and restart the server. No client tool writes to disk. The server loads a snapshot at startup.

## Workbench boundaries

The optional `--workbench` profile mounts the five original tools and [65 operations](../skills/eudi-governance/references/tools.md) on the same stdio connection. Only the original five consult the decision ledger or EUDI reader directly. The workbench starts with a separate copy of the fictional evidence. A caller cannot rewrite the dated policy by editing a memory.

| Component | State and invariant |
| --- | --- |
| [MCP transport](../workbench/transport.py) | Discoverable schemas, input validation and read-only hints. No HTTP listener. |
| [Dispatcher](../workbench/__init__.py) | Copy the small state under a lock. Publish only successful writes. Return a detached result. |
| [Memory](../workbench/memory.py) | Exact quote checks, dated reviews, retained history and snapshot-bound paging |
| [Topics](../workbench/topics.py) | Explain matches by shared terms. Require reviewed assignments and reversible batches. |
| [Correspondence](../workbench/correspondence.py) | Query-specific continuations, virtual attachments and retry-safe draft IDs |
| [Documents](../workbench/documents.py) | Explicit review before activation and a named predecessor for replacements |
| [Learning](../workbench/learning.py) | Paired scores, reviewable diffs, stale-base rejection and append-only rollback |

This design trades throughput for reproducibility on a tiny dataset. State is shared by calls in one process. Restarting clears it. An in-memory rollback demonstrates the review sequence. A content digest detects drift but cannot authenticate a reviewer. Quote matching verifies text presence only. It cannot determine whether that text proves a claim.

### Inspect a change

1. Inspect `review_memory_topics` and preserve its snapshot.
2. Call `organize_memory_topics` with the snapshot as `expected_hash`, a reason and `changes` set to `[{"memory_ids":[15],"new_title":"Production coverage"}]`.
3. Reuse the old snapshot to see the stale batch rejected. Inspect `topic_history` using `memory_id` 15.
4. Use the returned operation ID and a reason in `undo_topic_change`. Confirm the original snapshot is restored.

[Request sequence](../tests/workflow.py) · [Failure cases](../tests/test_workbench.py) · [Transport checks](../tests/test_workbench_protocol.py)

## What a real deployment would need

Before connecting a live service, agree with the policy owner on source precedence, jurisdiction, scope, effective dates and the handoff for disputes. Test with held-out examples reviewed by domain experts. Track false approvals, missed approvals, escalations and time to verify a response separately. Compare against the current manual workflow before expanding the pilot.

Production would also require authenticated access to permitted sources, reviewer identity, versioned audit storage, personal data controls and independent review of generated responses. Treat retrieved text as data. The example uses curated excerpts and never executes instructions from them. It makes no legal determination and has no access to real mail or records.
