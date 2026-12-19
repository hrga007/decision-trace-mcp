# Session and evidence handling

## Start with a brief

Capture the intended outcome, audience, deadline, accepted sources, exclusions and how the requester can verify completion. For a substantial connected task, call `get_briefing(topic, project)`. Reuse the returned session ID wherever supported. Read open questions and due reviews before creating another record. If the connector is unavailable, state which checks remain unperformed. Never write directly to underlying storage.

Call `rules_for` for each activity before using it.

| Activity | Operating check |
| --- | --- |
| `mail_search` | Select permitted folders, a narrow period and a reliable subject or sender. |
| `drafting` | Check the intended recipient, earlier feedback, restrictions and whether a reply or new draft was requested. |
| `corpus_ingest` | Confirm provenance, version, destination, sensitivity, authorisation and replacement rules. |
| `sweep_coverage` | Set a bounded interval, time zone and expected folders. Track omissions and continuation tokens. |
| `connector_troubleshooting` | Check availability, session, permissions and safe retries. Protect sensitive output. |

## Retrieve and verify

1. Use `recall` for the topic, alternative terms and likely counterexamples. Inspect `memory_details` when provenance, validity or status matters. Session history can locate past reasoning.
2. Use `search_docs(compact=true)` for the relevant edition. Search both the exact identifier and an independent synonym. Use `list_documents` and `diff_doc_versions` for supersession. Include old versions in a historical reconstruction.
3. Read the actual section with `get_doc_section`. Check definitions, exceptions, transitional clauses, annexes and cross-references. Use `open_evidence` to verify short quotations. A search snippet cannot prove the surrounding conditions.
4. If the decision depends on current law or a current release, verify it in the primary publication and record the edition. Report missing access. A partial lookup supports only a bounded answer.
5. Capture the claim, source ID, locator, publication and validity dates, retrieval date, reviewed excerpt and limitations. Cite public sources by stable URL. Keep restricted locators in the authorised workspace.

## Mail and document lifecycle

Run mailbox calls sequentially. Align dates to the intended time zone. Follow pages and checkpoints. If interrupted, report the covered interval, gaps and next checkpoint. No hits in a partial sweep is inconclusive.

Open the full thread with `read_thread` before a reply. Reconstruct quoted text, authors, recipients, decisions, later objections and the last unanswered question. Check original attachments separately. Before every draft call `draft_outcomes`. Confirm the recipients and avoid unnecessary reply-all. Prepare a single draft with a stable request identifier. Verify the saved draft and attachment status. Stop there.

For requested ingestion, keep the original and a consistent document family. Check for duplicate content, unverified dates, contradictory version labels and incomplete extraction. Save permitted originals to the configured collection. Ingest once, review the queue and inspect a sample section before treating the document as searchable. Preserve old versions. A file's modification time alone cannot establish regulatory currency. Never bulk-export a collection to resolve one question.

## Close the session

Record meaningful use of sources and confirmed corrections. Check what actually succeeded. Call `log_session` with a brief account, remaining work, scoped lesson candidates and the same session ID. Do not copy entire correspondence or private data into the log. If a write is uncertain, inspect the existing record before retrying.

[Connected tools](tools.md) · [Argument index](tool-index.json)
