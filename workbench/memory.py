"""Evidence, unresolved work and session handovers."""
from .core import TODAY, contains, day, digest, lookup, matches, operation, page, require

RULES = {
    "mail_search": "Scope the folder, dates and terms. Check every continuation.",
    "drafting": "Read the complete conversation and review prior outcomes. Draft only.",
    "sweep_coverage": "Reconcile every folder and page. Record any missing intervals.",
    "corpus_ingest": "Confirm origin, version and authority before replacing an edition.",
    "connector_troubleshooting": "Inspect capabilities and scope. Keep credentials out of evidence.",
}


@operation
def rules_for(s, activity):
    return {"rule": lookup(RULES, activity)}


def rows(s, a):
    return [r for r in s["memories"].values()
            if not r.get("retired") and matches(r, a, "project", "kind")]


@operation
def recall(s, **a):
    return page([r for r in rows(s, a) if contains(r["content"], a.get("query"))], a)


@operation
def memory_details(s, memory_id):
    return {"record": lookup(s["memories"], memory_id)}


def check_record(s, row):
    if row["kind"] == "legal_source":
        require(row.get("citation"), "A legal source needs a citation")
    if row.get("scope") == "activity":
        require(row.get("activity"), "Identify the activity")
    for field in ("due_at", "review_at", "verified_at", "valid_from", "valid_to"):
        if row.get(field):
            day(row[field])
    if row.get("valid_from") and row.get("valid_to"):
        require(row["valid_from"] <= row["valid_to"], "Invalid validity interval")
    if row.get("due_at"):
        require(row.get("due_source_ref"), "Identify the source of a deadline")
    closing = row.get("work_status") in ("closed", "resolved")
    if row["kind"] == "open_question":
        require(row.get("work_status", "open") in {"open", "waiting", "resolved", "closed"},
                "Use open, waiting, resolved or closed")
    if closing:
        require(row.get("evidence"), "Closure requires evidence")
        require(not row.get("missing_requirement"),
                f"Missing evidence in the exercise: {row.get('missing_requirement')}")
    for item in row.get("evidence") or []:
        doc = lookup(s["docs"], item.get("chunk_id"))
        quote = item.get("quote", "")
        require(quote.strip() and quote in doc["text"], "No exact quote in that passage")


@operation(write=True)
def remember(s, kind, content, **a):
    require(kind in {"fact", "rule", "legal_source", "open_question"}, "Unknown kind")
    project = a.pop("project", "library")
    for r in rows(s, dict(project=project, kind=kind)):
        if " ".join(r["content"].casefold().split()) == " ".join(content.casefold().split()):
            return dict(memory_id=r["memory_id"], duplicate=True)
    if a.get("related_memory_id"):
        linked = lookup(s["memories"], a["related_memory_id"])
        a.setdefault("topic_id", linked["topic_id"])
    if a.get("topic_id") is not None:
        lookup(s["topics"], a["topic_id"])
    else:
        tid = max(s["topics"]) + 1
        s["topics"][tid] = dict(title=" ".join(content.split()[:9]), aliases=[])
        a["topic_id"] = tid
    i = max(s["memories"]) + 1
    row = dict(memory_id=i, project=project, kind=kind, content=content, known=TODAY,
               history=[], **a)
    check_record(s, row)
    candidates = [r["memory_id"] for r in rows(s, {"project": project})
                  if r["topic_id"] == row["topic_id"] and r["kind"] == kind]
    s["memories"][i] = row
    return dict(memory_id=i, topic_id=row["topic_id"], duplicate=False,
                potential_conflicts=candidates, basis="same subject and kind, human review required")


@operation(write=True)
def reconcile(s, old_id, new_id, action, **a):
    require(action in {"coexist", "supersede", "correct"} and old_id != new_id,
            "Choose coexist, correct or supersede for distinct records")
    old, new = [lookup(s["memories"], n) for n in (old_id, new_id)]
    require(old["project"] == new["project"], "Different projects")
    edge = dict(old_id=old_id, new_id=new_id, action=action, **a)
    old["history"].append(edge)
    new["history"].append(edge)
    if action != "coexist":
        old["retired"] = True
        old["replaced_by"] = new_id
    return {"relation": edge}


@operation(write=True)
def update_memory_review(s, memory_id, reason, **a):
    row = lookup(s["memories"], memory_id)
    if a.get("work_status") in {"closed", "resolved"}:
        require(a.get("evidence"), "Attach the evidence for this resolution")
    row["history"].append(dict(reason=reason, previous={k: row.get(k) for k in a}))
    row.update(a)
    check_record(s, row)
    return dict(record=row)


@operation(write=True)
def forget(s, memory_id, reason):
    row = lookup(s["memories"], memory_id)
    row["history"].append(dict(retired=True, reason=reason))
    row["retired"] = True
    return dict(memory_id=memory_id, retired=True)


@operation
def review_memory_evidence(s, **a):
    return page([r for r in rows(s, a) if not r.get("evidence")
                 or (r.get("review_at") and r["review_at"] <= TODAY)
                 or (r.get("valid_to") and r["valid_to"] < TODAY)], a)


@operation
def review_open_questions(s, **a):
    items = [r for r in rows(s, a) if r["kind"] == "open_question" and
             (a.get("include_resolved") or r.get("work_status") not in {"closed", "resolved"})]
    if a.get("due_before"):
        cutoff = day(a["due_before"])
        items = [r for r in items if r.get("due_at") and r["due_at"] < cutoff]
    items.sort(key=lambda r: (r.get("due_at") or "9999-12-31", r["memory_id"]))
    token = digest([items, {k: v for k, v in a.items() if k not in ("offset", "snapshot", "limit")}])
    require(not (a.get("offset") or a.get("snapshot")) or a.get("snapshot") == token,
            "Missing or stale snapshot. Restart at offset zero")
    if a.get("compact"):
        items = [{k: r.get(k) for k in ("memory_id", "content", "due_at", "review_at",
                                         "case_info", "work_status")} for r in items]
    return dict(snapshot=token, **page(items, a))


@operation(write=True)
def get_briefing(s, session_id=None, **a):
    if session_id is None:
        session_id = len(s["sessions"]) + 1
        s["sessions"][session_id] = dict(session_id=session_id, **a)
    session = lookup(s["sessions"], session_id)
    require(matches(session, a, "project", "task_id"), "Session belongs to another task")
    scope = dict(project=session.get("project"))
    return dict(session_id=session_id, session=session,
                open_questions=review_open_questions(s, **scope, compact=True),
                review=review_memory_evidence(s, **scope)["total"],
                matches=recall(s, **scope, query=session.get("topic"), limit=3)["items"])


@operation(write=True)
def log_session(s, summary, session_id=None, **a):
    if session_id is None:
        session_id = get_briefing(s, project=a.get("project"))["session_id"]
    session = lookup(s["sessions"], session_id)
    require("summary" not in session and matches(session, a, "project"), "Closed or mismatched session")
    session.update(summary=summary, **a)
    targets = a.get("lesson_targets") or []
    ids = []
    for i, lesson in enumerate(a.get("lessons") or []):
        key = len(s["lessons"]) + 1
        s["lessons"][key] = dict(lesson_id=key, text=lesson, status="open", session_id=session_id,
                                  target=targets[i] if i < len(targets) else "review")
        ids.append(key)
    return dict(session_id=session_id, lesson_ids=ids, sweep_report=a.get("sweep_report"))


@operation
def search_sessions(s, query, **a):
    items = [r for r in s["sessions"].values() if contains(
        " ".join([r.get("topic", ""), r.get("summary", ""), *(r.get("lessons") or [])]), query)]
    return page(items[::-1] if a.get("recent") else items, a)


@operation(write=True)
def knowledge_feedback(s, memory_ids, event, **a):
    for i in memory_ids:
        lookup(s["memories"], i)
    entry = dict(memory_ids=memory_ids, event=event, **a)
    if a.get("event_id"):
        for old in s["feedback"]:
            if old.get("event_id") == a["event_id"]:
                require(old == entry, "Conflicting event ID")
                return dict(duplicate=True)
    s["feedback"].append(entry)
    return dict(duplicate=False, recorded=entry)


@operation
def export_project_knowledge(s, project, **a):
    return dict(project=project, records=rows(s, dict(project=project)),
                documents=[d for d in s["docs"].values() if d["project"] == project],
                destination="response only")
