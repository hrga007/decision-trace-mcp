# Workbench tools

Start the optional workbench to run all 65 operations on a fictional library in memory. A fresh process resets everything. Use synthetic values only. Paths, exports, drafts and instruction changes are virtual. No operation sends mail or opens a user file.

[Input schemas](tool-index.json) give the required and optional arguments. They describe the shared surface of the tools. Read [workbench limits](workbench.md) before relying on any result. A connected system must supply its own permissions, evidence store and review controls.

## Work session and evidence search

| Operation | Purpose |
| --- | --- |
| `get_briefing` | Start or resume a scoped session. Check outstanding work, stale evidence and prior corrections. |
| `rules_for` | Load the procedure for the specific activity before touching its data. |
| `recall` | Search project memory for a claim and its synonyms. Check for duplicates before adding a fact. |
| `memory_details` | Inspect provenance, review status, scope and evidence before relying on a memory. |
| `search_sessions` | Find previous reasoning and handovers. Reopen the evidence behind the summary. |
| `search_docs` | Search compact passages scoped to the relevant family. Include old versions for a dated comparison. |
| `get_doc_section` | Read the full provision or section with its qualifications before citing it. |
| `open_evidence` | Check an exact excerpt against the retrieved passage. Preserve any mismatch. |
| `export_evidence_view` | Create a limited view of an authorised excerpt. Inspect the result before any disclosure. |
| `document_feedback` | Record whether a search result supported the answer, with the passage and response reference. |
| `knowledge_feedback` | Record evidence use, correction or retrieval failure. Keep the event distinct from the claim itself. |
| `log_session` | Close the session with outcomes, open questions and scoped lesson candidates. |

## Document stewardship

| Operation | Purpose |
| --- | --- |
| `list_documents` | Find the active edition and, when needed, the superseded members of a document family. |
| `diff_doc_versions` | Compare named releases, then inspect the changed passage in each original. |
| `scan_documents` | Inventory the permitted collection. Track pagination and missing or changed files. |
| `ingest_document` | Index an authorised document with origin, date, family and version. Quarantine ambiguous replacements. |
| `ingestion_queue` | Inspect incomplete, skipped or failed attempts before retrying. |
| `review_ingestion` | Resolve one attempt using evidence. Verify the edition before activating or superseding a record. |
| `veze_dokumenta` | Follow relationships from a document identifier to related material and verify both ends. |
| `povezi_dokumente` | Record an evidenced direction and relation between two document identifiers. |
| `predlozi_pojmove` | Collect candidate vocabulary from recent queries. Review ambiguous translations with a specialist. |
| `dodaj_pojam` | Add a verified English and Croatian term pair with a note on scope. |
| `export_project_knowledge` | Prepare a scoped export only for an approved destination. Check content and access controls first. |

## Correspondence and draft review

| Operation | Purpose |
| --- | --- |
| `list_folders` | Map authorised folders before a targeted search. Avoid expanding the scope without need. |
| `get_store_stats` | Estimate permitted mailbox size and time coverage before a larger review. |
| `search_mail` | Search a narrow time range, subject or sender. Follow continuation tokens until the required range is covered. |
| `search_mail_folders` | Review explicit folder targets over a bounded interval. Preserve checkpoints and report gaps. |
| `read_mail` | Open a selected original, checking author, date and attachment names. |
| `read_thread` | Read all parts of the conversation in sequence before preparing a reply. Follow all cursors. |
| `read_attachment` | Inspect named pages or an excerpt from the selected attachment. Flag incomplete extraction. |
| `save_attachments` | Save only permitted originals to a configured workspace. Verify name, result and ingestion status. |
| `contact_profile` | Check a recipient when identity or salutation is ambiguous. A profile confers no decision authority. |
| `draft_outcomes` | Check comparable reviewed drafts before composing. Do not infer approval from a missing outcome. |
| `create_draft_reply` | Prepare a reply to the verified original. Check recipients and files. Stop at a draft. |
| `create_draft` | Create a new draft only on request. Check addressees, subject, body and files. |
| `add_draft_attachments` | Add authorised files to the intended saved draft and verify the resulting attachment list and status. |
| `review_draft_outcome` | Record a reviewed change as style, fact or process feedback. Do not infer a general rule from one edit. |

## Knowledge and disputed claims

| Operation | Purpose |
| --- | --- |
| `remember` | Write one supported, deduplicated item with scope, origin and evidence. Resolve potential conflicts immediately. |
| `reconcile` | Relate the new and previous items, explaining scope, coexistence, correction or supersession. |
| `update_memory_review` | Attach evidence, validity and review dates to the intended existing item. Preserve prior history. |
| `review_memory_evidence` | Page through missing or stale references. Prioritise high-impact claims. |
| `review_open_questions` | Revisit unresolved items by owner or date. Require evidence before closing an item. |
| `forget` | Retire a specific item only when explicitly authorised. Check retention requirements and give a reason. |

## Learning, evaluation and controlled change

| Operation | Purpose |
| --- | --- |
| `loop_stats` | Inspect coverage and measured outcomes. Separate missing observations from failures. |
| `list_lessons` | Triage lessons by age, status and destination. Merge repeat signals before proposing a change. |
| `learning_evaluations` | Check prior measurements, their sample sizes and unresolved regressions. |
| `record_learning_evaluation` | Save paired results, metric direction, affected cases, evidence and limitations. |
| `resolve_lesson` | Record one outcome and link the accepted memory, test or proposal when applicable. |
| `resolve_lessons_bulk` | Close only homogeneous, individually verified items sharing the same documented resolution. |
| `propose_skill_change` | Prepare one narrow change with evidence, evaluations and a change note for review. |
| `review_queue` | Inspect the proposed diff, target, original content hash and side effects. |
| `skill_history` | Inspect version lineage and the last known good revision. |
| `skill_write_status` | Check outstanding operations and recovery state before any write. |
| `apply_proposal` | Apply only the exact approved proposal after checking the base hash. Verify the new version. |
| `reject_proposal` | Record why a specific proposal was declined and leave the deployed instructions untouched. |
| `rollback_skill` | Restore a reviewed revision only after approval and a current hash check. Rerun controls. |
| `resolve_skill_recovery` | Reconcile an interrupted operation with the verified current hash and an approved recovery choice. |

## Subject history and reversible organisation

| Operation | Purpose |
| --- | --- |
| `list_memory_topics` | Find subjects by title or alias. Review singletons before merging any records. |
| `suggest_memory_topics` | Rank possible subjects by language overlap. Inspect the records behind each match. |
| `topic_history` | Reconstruct dated evidence for a subject, including corrections and unresolved matters. |
| `set_memory_topic` | Assign selected records to a reviewed subject. Preserve the reason for the move. |
| `review_memory_topics` | Inspect subjects and candidate pairs alongside the history of previous changes. |
| `maintain_memory_topics` | Dismiss reviewed false matches and keep a reason. Similarity alone never changes membership. |
| `organize_memory_topics` | Apply a reviewed batch of assignments against a matching snapshot. Reject the entire batch on a bad row. |
| `undo_topic_change` | Restore an earlier assignment after checking for intervening edits. |
