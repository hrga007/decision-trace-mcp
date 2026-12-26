"""Subject retrieval, review and reversible batch edits."""
import re
from copy import deepcopy
from itertools import combinations

from .core import digest, lookup, operation, page, require
from .memory import rows


def tokens(text):
    return {w for w in re.findall(r"\w+", text.casefold()) if len(w) > 2
            and w not in {"the", "and", "for", "from", "every", "all", "only"}}


def subjects(s, a):
    result = []
    for i, t in s["topics"].items():
        members = [r for r in rows(s, a) if r["topic_id"] == i]
        if members:
            result.append(dict(topic_id=i, **t, count=len(members),
                               memory_ids=[r["memory_id"] for r in members]))
    return result


@operation
def list_memory_topics(s, **a):
    query = a.get("query", "").casefold()
    return page([t for t in subjects(s, a) if (not a.get("singleton_only") or t["count"] == 1)
                 and query in " ".join([t["title"], *t["aliases"]]).casefold()], a)


def vocabulary(s, t):
    return tokens(" ".join([t["title"], *t["aliases"],
                            *(s["memories"][i]["content"] for i in t["memory_ids"])]))


@operation
def suggest_memory_topics(s, query, **a):
    terms = tokens(query)
    matches = []
    for t in subjects(s, a):
        overlap = terms & vocabulary(s, t)
        if overlap:
            matches.append(dict(**t, matched=sorted(overlap), score=len(overlap) / len(terms)))
    return page(sorted(matches, key=lambda x: (-x["score"], x["topic_id"])), a)


@operation
def topic_history(s, memory_id=None, topic_id=None, newest_first=False, **a):
    if memory_id is not None:
        require(topic_id is None, "Select a memory or topics")
        topic_id = lookup(s["memories"], memory_id)["topic_id"]
    keys = topic_id if isinstance(topic_id, list) else [topic_id]
    require(keys, "Select at least one topic")
    for key in keys:
        lookup(s["topics"], key)
    history = [r for r in s["memories"].values() if r["topic_id"] in keys]
    history.sort(key=lambda r: (r["known"], r["memory_id"]), reverse=newest_first)
    return page(history, a)


def snapshot(s):
    return dict(topics=deepcopy(s["topics"]),
                membership={i: r["topic_id"] for i, r in s["memories"].items()})


@operation
def review_memory_topics(s, **a):
    items = subjects(s, {})
    pairs = []
    for left, right in combinations(items, 2):
        pair = [left["topic_id"], right["topic_id"]]
        common = vocabulary(s, left) & vocabulary(s, right)
        if common and str(pair) not in s["dismissed"]:
            pairs.append(dict(pair=pair, matched=sorted(common)))
    changes = [{k: v for k, v in c.items() if k != "before"} for c in s["changes"]]
    return dict(snapshot=digest(snapshot(s)), pairs=page(pairs, a),
                subjects=page(items, dict(a, offset=a.get("subject_offset", 0))),
                changes=page(changes, dict(a, offset=a.get("change_offset", 0))))


@operation(write=True)
def maintain_memory_topics(s, dismiss_pair=None, reviewed_pairs=None, reason="", **a):
    pairs = list(reviewed_pairs or [])
    if dismiss_pair:
        pairs.append(dict(pair=dismiss_pair, reason=reason))
    for item in pairs:
        left, right = sorted(item["pair"])
        for i in (left, right):
            lookup(s["topics"], i)
        note = item.get("reason") or reason
        require(note.strip() and left != right, "Distinct topics and a reason required")
        s["dismissed"][str([left, right])] = note
    return dict(dismissed=s["dismissed"], remaining=review_memory_topics(s)["pairs"]["total"])


@operation(write=True)
def organize_memory_topics(s, changes, expected_hash, reason, **a):
    before = snapshot(s)
    require(changes and digest(before) == expected_hash, "Empty batch or stale subject snapshot")
    seen = set()
    for c in changes:
        ids = c["memory_ids"]
        require(ids and len(ids) == len(set(ids)) and not seen.intersection(ids),
                "Each record must occur once")
        seen.update(ids)
        title = c.get("new_title", "").strip()
        tid = c.get("topic_id")
        if tid is None:
            require(title, "Supply a destination or a new title")
            tid = max(s["topics"]) + 1
            s["topics"][tid] = dict(title=title, aliases=[])
        target = lookup(s["topics"], tid)
        if title:
            target["title"] = title
        if c.get("aliases"):
            target["aliases"] = sorted(set(target["aliases"] + c["aliases"]))
        for mid in ids:
            lookup(s["memories"], mid)["topic_id"] = tid
    op = dict(operation_id=len(s["changes"]) + 1, before=before, after=digest(snapshot(s)),
              memory_ids=sorted(seen), reason=reason)
    s["changes"].append(op)
    return dict(operation_id=op["operation_id"], snapshot=op["after"], changed=sorted(seen))


@operation(write=True)
def set_memory_topic(s, memory_ids, reason, **a):
    change = {k: a[k] for k in ("topic_id", "new_title", "aliases") if k in a}
    return organize_memory_topics(s, [dict(memory_ids=memory_ids, **change)],
                                  digest(snapshot(s)), reason)


@operation(write=True)
def undo_topic_change(s, operation_id, reason, **a):
    active = [c for c in s["changes"] if not c.get("undone")]
    require(active and active[-1]["operation_id"] == operation_id, "Undo the latest active batch first")
    op = active[-1]
    require(op["after"] == digest(snapshot(s)), "Membership changed after the batch")
    s["topics"] = deepcopy(op["before"]["topics"])
    for i, tid in op["before"]["membership"].items():
        s["memories"][i]["topic_id"] = tid
    op.update(undone=True, undo_reason=reason)
    return dict(undone=operation_id, snapshot=digest(snapshot(s)))
