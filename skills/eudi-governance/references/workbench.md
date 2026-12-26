# Workbench guide

All [65 operations](tools.md) run in memory with a fixed date of 9 April 2026. A new process resets the exercise. The five read-only demonstrations use a separate immutable ledger and casebook. A draft, correction or skill edit cannot alter the policy verdict.

## Starting points

- Use project `library`, topic 1 for mobile passes and topic 2 for portraits. Memory 15 has a review date and no assigned deadline. It has an explicit missing-evidence flag. The exercise lacks a production report, so the pilot quote cannot close that question. Other quote checks establish text presence only.
- Search `Inbox` and `Sent` using inclusive UTC dates. Each target has `folder_path` and optionally `store_name` set to `library`. Use M3 and `inspection.txt` to trace the pilot report. Mail addresses belong to the reserved example domain.
- Search `checklist` editions 1 and 2. A document has one section with matching numeric document and chunk IDs. Evidence takes the form `[{"chunk_id":6,"quote":"The test read succeeded."}]`. Use string identifiers for document links.
- A new document starts pending. Review it with `activate` or `reject`. Activation requires a version, document date, evidence and explicit identification of any edition replaced.
- Use `review_memory_topics` for a snapshot. A batch change looks like `[{"memory_ids":[15],"new_title":"Production coverage"}]`. Pass the snapshot as `expected_hash`. Undo restores the latest complete batch. Candidates use word overlap. Review every proposed match.
- Use `review_open_questions` with the returned snapshot for later offsets. `reconcile` accepts `coexist`, `correct` and `supersede`. Retired entries remain in topic history.
- Instruction editing uses a disposable copy of `eudi-governance`. Inspect `skill_write_status` and resolve the seeded interruption with `discard` and the current hash. Review the diff before applying a proposal. Rollback appends a copy of the selected earlier version.

## Limits

The [input catalogue](tool-index.json) preserves optional fields shared with connected adapters. The exercise implements a focused subset of their semantics. It has a flat store, fixed dates, literal search, simple translated terms, plain text attachments, single-recipient replies and process-local state. There is no OCR, live delivery, remote model, disk export, production identity or authorisation service. Paths are virtual fixture names. Exports return values directly to the caller.

Client labels, telemetry, cache refresh, recursive traversal, retry hints and production-only switches have no external effect. Review summaries and reported scores are supplied by the caller. A hash checks freshness, never human consent. A real integration needs authenticated roles, durable audit and independent approval controls. Never pass private data to this example.
