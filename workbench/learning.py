"""Review candidates against the in-memory copy of the skill. No file writes."""
from difflib import unified_diff

from .core import digest, lookup, matches, operation, page, positive, require


@operation
def loop_stats(s):
    keys = ("lessons", "evaluations", "feedback", "outcomes", "proposals", "versions")
    return dict(counts={k: len(s[k]) for k in keys},
                regressions=sum(e["delta"] < 0 for e in s["evaluations"].values()))


@operation
def list_lessons(s, oldest_first=False, **a):
    items = [r for r in s["lessons"].values() if matches(r, a, "status", "target")]
    return page(items if oldest_first else items[::-1], a)


@operation(write=True)
def record_learning_evaluation(s, before_score, after_score, sample_size, lesson_ids,
                               higher_is_better=True, **a):
    positive(sample_size, 10000000)
    require(lesson_ids, "Choose at least one lesson")
    for n in lesson_ids:
        lookup(s["lessons"], n)
    i = len(s["evaluations"]) + 1
    delta = (after_score - before_score) * (1 if higher_is_better else -1)
    item = dict(evaluation_id=i, delta=delta, sample_size=sample_size, before_score=before_score,
                after_score=after_score, lesson_ids=lesson_ids, higher_is_better=higher_is_better, **a)
    s["evaluations"][i] = item
    return dict(evaluation=item)


@operation
def learning_evaluations(s, lesson_id=None, **a):
    return page([e for e in s["evaluations"].values()
                 if lesson_id is None or lesson_id in e["lesson_ids"]], a)


@operation(write=True)
def resolve_lesson(s, lesson_id, resolution, **a):
    row = lookup(s["lessons"], lesson_id)
    require(row["status"] == "open", "Lesson already resolved")
    for key, table in [("evaluation_id", "evaluations"), ("memory_id", "memories"),
                       ("proposal_id", "proposals")]:
        if key in a:
            link = lookup(s[table], a[key])
            if key != "memory_id":
                require(lesson_id in (link.get("lesson_ids") or []), "Unrelated result")
    row.update(status="resolved", resolution=resolution, **a)
    return dict(lesson=row)


@operation(write=True)
def resolve_lessons_bulk(s, lesson_ids, resolution, **a):
    targets = {lookup(s["lessons"], n)["target"] for n in lesson_ids}
    require(len(targets) == 1, "Choose lessons with a shared target")
    return dict(items=[resolve_lesson(s, n, resolution, **a)["lesson"] for n in lesson_ids])


def current(s, skill_name="eudi-governance"):
    require(skill_name == "eudi-governance", "Select eudi-governance")
    return s["versions"][-1]


@operation
def skill_history(s, skill_name):
    current(s, skill_name)
    return dict(versions=[dict(version=i, hash=digest(v)) for i, v in enumerate(s["versions"], 1)])


@operation
def skill_write_status(s):
    return dict(version=len(s["versions"]), current_hash=digest(current(s)), recovery=s["recovery"])


@operation(write=True)
def resolve_skill_recovery(s, operation_id, action, expected_hash, reason):
    op = s["recovery"]
    require(expected_hash == digest(current(s)) and operation_id == op["operation_id"]
            and op["status"] == "pending" and action == "discard", "Unverified recovery")
    op.update(status="discarded", resolution=reason)
    return skill_write_status(s)


@operation(write=True)
def propose_skill_change(s, skill_name, changelog, old_str="", new_str="", full_content="", **a):
    base = current(s, skill_name)
    if full_content:
        require(not old_str and not new_str, "Choose replacement or patch")
        content = full_content
    else:
        require(old_str and base.count(old_str) == 1, "Specify one exact passage")
        content = base.replace(old_str, new_str)
    require(content.strip() and content != base, "Empty or unchanged candidate")
    for n in a.get("lesson_ids") or []:
        lookup(s["lessons"], n)
    for n in a.get("evaluation_ids") or []:
        evaluation = lookup(s["evaluations"], n)
        require(evaluation["delta"] >= 0, "Review the regression before proposing this change")
    i = len(s["proposals"]) + 1
    delta = list(unified_diff(base.splitlines(), content.splitlines(), lineterm=""))
    item = dict(proposal_id=i, status="pending", base_hash=digest(base), diff=delta,
                content=content, changelog=changelog, **a)
    s["proposals"][i] = item
    return dict(proposal_id=i, base_hash=item["base_hash"], diff=delta)


@operation
def review_queue(s):
    return dict(items=[{k: v for k, v in p.items() if k != "content"}
                       for p in s["proposals"].values() if p["status"] == "pending"])


def pending(s, i):
    row = lookup(s["proposals"], i)
    require(row["status"] == "pending", "Proposal already reviewed")
    return row


def verify(s, expected_hash):
    require(s["recovery"]["status"] != "pending", "Review interrupted operation first")
    require(digest(current(s)) == expected_hash, "Stale or missing hash")


@operation(write=True)
def apply_proposal(s, proposal_id, expected_hash=""):
    verify(s, expected_hash)
    row = pending(s, proposal_id)
    require(row["base_hash"] == expected_hash, "Proposal is out of date")
    s["versions"].append(row["content"])
    row.update(status="applied", version=len(s["versions"]))
    return skill_write_status(s)


@operation(write=True)
def reject_proposal(s, proposal_id, reason):
    pending(s, proposal_id).update(status="rejected", reason=reason)
    return dict(rejected=proposal_id)


@operation(write=True)
def rollback_skill(s, skill_name, version, expected_hash=""):
    current(s, skill_name)
    verify(s, expected_hash)
    positive(version, len(s["versions"]) - 1)
    s["versions"].append(s["versions"][version-1])
    return skill_write_status(s)
