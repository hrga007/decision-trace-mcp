"""Reconstruct the dated record, including nonbinding advice and reviewer corrections."""
from decisions import Ledger, Scope, Topic, read


def topic_history(ledger: Ledger, topic: Topic, scope: Scope, as_of: str) -> dict:
    """Compare curated viewpoints and recover ledger changes up to an inclusive date."""
    current = ledger.trace(topic, scope, as_of)
    visible = {r["id"]: r for r in current["evidence"]}
    perspectives = []
    for note in read("perspectives.json"):
        row = visible.get(note["record"])
        if not row or row["reason"] == "outside_scope":
            continue
        if note.get("requires_review") and "review" not in row:
            continue
        known = row["review"]["reviewed"] if note.get("requires_review") else row["known"]
        perspectives.append({**note, "known": known, "source": row["source"],
                             "quote": row["quote"], "kind": row["kind"]})

    events = []
    for rid, row in visible.items():
        review = row.get("review")
        initial = review["from"] if review else row["kind"]
        events.append((row["known"], rid, "recorded", initial))
        if review:
            events.append((review["reviewed"], rid, "reviewed", review["to"]))
        if "effective" in row and row["effective"] <= as_of:
            events.append((max(row["known"], row["effective"]), rid, "effective", row["kind"]))

    # All timestamps are day-granular. Events on one day share the end-of-day verdict.
    snapshots = {}
    timeline = []
    for when, rid, event, kind in sorted(events, key=lambda e: (e[0], e[1], e[2] == "effective")):
        if when not in snapshots:
            snapshots[when] = ledger.trace(topic, scope, when)
        snapshot = snapshots[when]
        row = visible[rid]
        changes = {"date": when, "record": rid, "event": event, "classification": kind,
                   "source": row["source"], "scope": row["scope"],
                   "end_of_day": snapshot["verdict"], "basis": snapshot["basis"]}
        if event == "reviewed":
            changes["correction"] = row["review"]
        if "withdraws" in row:
            changes["withdraws"] = row["withdraws"]
        timeline.append(changes)
    return {"topic": topic, "scope": scope, "as_of": as_of,
            "verdict": current["verdict"], "basis": current["basis"],
            "perspectives": sorted(perspectives, key=lambda p: p["known"]),
            "timeline": timeline}
