"""Small, deterministic state for a single stdio process. No caller-supplied paths."""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "eudi-governance"
TODAY = "2026-04-09"
HANDLERS = {}
WRITES = set()


def operation(func=None, *, write=False):
    def register(f):
        if f.__name__ in HANDLERS:
            raise RuntimeError(f"Duplicate operation {f.__name__}")
        HANDLERS[f.__name__] = f
        if write:
            WRITES.add(f.__name__)
        return f
    return register(func) if func else register


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def day(value):
    require(date.fromisoformat(value).isoformat() == value, "Use YYYY-MM-DD")
    return value


def positive(value, maximum=1000):
    require(type(value) is int and 0 < value <= maximum, f"Choose 1 to {maximum}")
    return value


def page(rows, args):
    start = args.get("offset", 0)
    require(type(start) is int and start >= 0, "Invalid offset")
    end = start + positive(args.get("limit", 20))
    return dict(items=rows[start:end], total=len(rows), next_offset=end if end < len(rows) else None)


def lookup(rows, key):
    if key not in rows:
        raise ValueError(f"Unknown identifier {key}")
    return rows[key]


def matches(row, args, *fields):
    return all(not args.get(k) or args[k] == row.get(k) for k in fields)


def contains(text, query):
    return (query or "").casefold() in text.casefold()


def initial():
    sources = read_json(ROOT / "data/sources.json")
    records = read_json(ROOT / "data/records.json")
    reviews = {v["record"]: v for v in read_json(ROOT / "data/reviews.json")}
    memories = {}
    docs = {}
    for r in records:
        i = int(r["id"][1:])
        content = sources[r["source"]]
        memories[i] = dict(memory_id=i, project="library", source=r["source"], record=r["id"],
                           topic_id=1 if r["topic"] == "mobile" else 2, content=content,
                           kind="fact", known=r["known"], scope=r["scope"],
                           discussion_status=reviews.get(r["id"], {}).get("to", r["kind"]),
                           evidence=[dict(chunk_id=i, quote=content)], history=[])
        docs[i] = dict(document_id=i, chunk_id=i, family=r["source"], title=r["source"],
                       version="1", doc_date=r["known"], project="library", text=content,
                       status="active", section_ref="1")
    memories[15] = dict(memory_id=15, topic_id=1, project="library", kind="open_question",
                        known=TODAY, content="Has a production test covered every branch?",
                        missing_requirement="network-wide production report",
                        work_status="open", review_at="2026-04-10", evidence=[], history=[],
                        case_info={"environment": "production", "owner": "unassigned"})
    for i, body in [(16, "Check the pilot reader."), (17, "Check each production reader.")]:
        docs[i] = dict(document_id=i, chunk_id=i, family="checklist", title="Reader checklist",
                       version=str(i-15), doc_date=f"2026-04-0{i-8}", project="library",
                       text=body, status="active" if i == 17 else "superseded", section_ref="1")
    files = {"inspection.txt": "Harbour test only. Production coverage is unverified."}
    return dict(memories=memories, docs=docs, files=files, mail=read_json(ROOT / "data/mail.json"),
                topics={1: dict(title="Mobile pass acceptance", aliases=["phone", "reader"]),
                        2: dict(title="Portrait retention", aliases=["image", "storage"])},
                changes=[], dismissed={}, relations=[], glossary={}, attempts={}, sessions={},
                drafts={}, outcomes=[], feedback=[], lessons={}, evaluations={}, proposals={},
                versions=[(SKILL / "SKILL.md").read_text(encoding="utf-8")],
                recovery={"operation_id": "interrupted-1", "status": "pending",
                          "reason": "Simulated interruption before a write"})
