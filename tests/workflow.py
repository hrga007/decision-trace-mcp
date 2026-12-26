"""A complete chain of requests, with IDs and hashes taken from preceding results."""


def workflow():
    session = yield "get_briefing", dict(topic="mobile", project="library")
    sid = session["session_id"]
    yield "rules_for", dict(activity="sweep_coverage")
    yield "list_folders", {}
    yield "get_store_stats", {}
    yield "search_mail", dict(query="mobile")
    query = dict(targets=[{"folder_path": "Inbox"}, {"folder_path": "Sent"}],
                 date_from="2026-04-08", date_to="2026-04-09", max_results=2)
    first = yield "search_mail_folders", query
    final = yield "search_mail_folders", dict(**query, checkpoint=first["checkpoint"])
    yield "read_mail", dict(entry_id="M3")
    yield "read_thread", dict(entry_id="M3")
    yield "read_attachment", dict(entry_id="M3")
    yield "rules_for", dict(activity="corpus_ingest")
    saved = yield "save_attachments", dict(entry_id="M3")
    path = saved["items"][0]["saved_path"]
    yield "scan_documents", dict(verify_hashes=True)
    attempt = yield "ingest_document", dict(path=path, family="inspection")
    yield "ingestion_queue", dict(status="pending")
    doc = yield "review_ingestion", dict(attempt_id=attempt["attempt_id"], action="activate",
                                        reason="New report", evidence="M3", doc_date="2026-04-09",
                                        version="1")
    yield "list_documents", dict(family="inspection")
    yield "diff_doc_versions", dict(family="checklist")
    yield "povezi_dokumente", dict(src=str(doc["document_id"]), dst="17", tip="checks")
    yield "veze_dokumenta", dict(oznaka="17")
    yield "search_docs", dict(query="provjera")
    yield "predlozi_pojmove", {}
    yield "dodaj_pojam", dict(en="test", hr="provjera")
    result = yield "search_docs", dict(query="provjera", family="inspection")
    chunk = result["items"][0]["chunk_id"]
    yield "get_doc_section", dict(chunk_id=chunk)
    quote = "Harbour test only."
    yield "open_evidence", dict(chunk_id=chunk, quote=quote)
    yield "export_evidence_view", dict(chunk_id=chunk, quote=quote)
    yield "document_feedback", dict(document_id=chunk, search_id=result["search_id"], outcome="used")
    yield "list_memory_topics", {}
    yield "suggest_memory_topics", dict(query="Mobile reader test")
    yield "topic_history", dict(topic_id=1)
    yield "recall", dict(query="Harbour")
    yield "memory_details", dict(memory_id=6)
    yield "review_memory_evidence", {}
    yield "review_open_questions", dict(compact=True)
    new = yield "remember", dict(kind="fact", content="The inspection only covers the pilot.",
                                 evidence=[dict(chunk_id=chunk, quote=quote)], topic_id=1)
    mid = new["memory_id"]
    yield "reconcile", dict(old_id=6, new_id=mid, action="coexist", note="Different reports")
    yield "update_memory_review", dict(memory_id=15, reason="Review the new report",
                                       evidence=[dict(chunk_id=chunk, quote=quote)])
    yield "knowledge_feedback", dict(event="used", memory_ids=[mid])
    yield "set_memory_topic", dict(memory_ids=[mid], new_title="Harbour pilot", reason="Review scope")
    review = yield "review_memory_topics", {}
    op = yield "organize_memory_topics", dict(changes=[dict(memory_ids=[mid], topic_id=1)],
                                             expected_hash=review["snapshot"], reason="Test merge")
    yield "undo_topic_change", dict(operation_id=op["operation_id"], reason="Different scope")
    yield "maintain_memory_topics", dict(dismiss_pair=[1, 2], reason="Separate authority")
    yield "forget", dict(memory_id=mid, reason="End of editing exercise")
    yield "export_project_knowledge", dict(project="library")
    yield "rules_for", dict(activity="drafting")
    yield "contact_profile", dict(email="pilot@example.org")
    yield "draft_outcomes", {}
    yield "create_draft", dict(to="desk@example.org", subject="Handover", body="Review the report.")
    reply = yield "create_draft_reply", dict(entry_id="M3", body="Which production tests remain?")
    did = reply["draft"]["draft_id"]
    yield "add_draft_attachments", dict(draft_db_id=did, attachments=[path])
    yield "review_draft_outcome", dict(draft_id=did, change_kind="scope", note="Specify branches")
    log = yield "log_session", dict(session_id=sid, summary="Pilot reviewed",
                                    sweep_report={"complete": final["complete"]},
                                    lessons=["Check scope", "Record dates", "Keep evidence"])
    yield "search_sessions", dict(query="Pilot")
    yield "list_lessons", {}
    ids = log["lesson_ids"]
    ev = yield "record_learning_evaluation", dict(before_score=1, after_score=2, lesson_ids=ids,
        sample_size=2, test_case="Pilot and control", metric="correct", artifact_ref="exercise",
        change_ref="scope", observation="Synthetic example only")
    yield "learning_evaluations", dict(lesson_id=ids[0])
    skill = "eudi-governance"
    yield "skill_history", dict(skill_name=skill)
    status = yield "skill_write_status", {}
    yield "resolve_skill_recovery", dict(operation_id=status["recovery"]["operation_id"],
        action="discard", expected_hash=status["current_hash"], reason="No write took place")
    patch = dict(skill_name=skill, old_str="# EUDI governance", new_str="# EUDI governance exercise",
                 changelog="Mark the training copy", lesson_ids=ids,
                 evaluation_ids=[ev["evaluation"]["evaluation_id"]])
    proposal = yield "propose_skill_change", patch
    yield "review_queue", {}
    version = yield "apply_proposal", dict(proposal_id=proposal["proposal_id"],
                                           expected_hash=proposal["base_hash"])
    yield "rollback_skill", dict(skill_name=skill, version=1, expected_hash=version["current_hash"])
    second = yield "propose_skill_change", patch
    yield "reject_proposal", dict(proposal_id=second["proposal_id"], reason="Already tested")
    yield "resolve_lesson", dict(lesson_id=ids[0], resolution="tested", proposal_id=proposal["proposal_id"])
    yield "resolve_lessons_bulk", dict(lesson_ids=ids[1:], resolution="reviewed")
    yield "loop_stats", {}
