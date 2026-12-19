"""Resolve human-labelled evidence at a point in time. No network or model calls."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Literal

Scope = Literal["network", "harbour"]
Topic = Literal["mobile", "portrait"]
CONTEXT = {"idea", "proposal", "opinion", "working_agreement", "implementation"}
BINDING = {"decision", "obligation"}
DATA = Path(__file__).resolve().parent / "data"
OUTCOME = {
    "unknown": "No active authority establishes an answer for this scope.",
    "allow": "The active evidence permits this action.",
    "deny": "The active evidence prohibits this action.",
    "conflict": "The active sources disagree. Escalate to the policy owner.",
}


def day(value: str) -> str:
    if date.fromisoformat(value).isoformat() != value:
        raise ValueError("Use a calendar date in YYYY-MM-DD format")
    return value


def exact_quote(source: str, quote: str) -> bool:
    return bool(quote.strip()) and quote in source


def read(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class Ledger:
    """Demo trust boundary: reviewed local files. Clients cannot submit new policy."""

    def __init__(self, sources, records, reviews):
        self.sources = dict(sources)
        self.records = {r["id"]: dict(r) for r in records}
        self.reviews = {}
        if len(self.records) != len(records):
            raise ValueError("Duplicate record ID")
        for r in self.records.values():
            self._validate(r)
        for review in reviews:
            r = self.records[review["record"]]
            if (r["id"] in self.reviews or review["from"] != r["kind"]
                    or review["from"] not in CONTEXT or review["to"] not in CONTEXT
                    or review["from"] == review["to"] or not review["reason"].strip()
                    or day(review["reviewed"]) < r["known"]
                    or not exact_quote(self.sources[r["source"]], review["quote"])):
                raise ValueError("Invalid review or attempted promotion to authority")
            self.reviews[r["id"]] = dict(review)

    @classmethod
    def load(cls):
        return cls(read("sources.json"), read("records.json"), read("reviews.json"))

    def _validate(self, r):
        day(r["known"])
        if (not self.sources.get(r["source"], "").strip()
                or r["topic"] not in ("mobile", "portrait")
                or r["scope"] not in ("harbour", "network")):
            raise ValueError("Missing source or unsupported subject")
        kind = r["kind"]
        if kind in CONTEXT:
            if {"effect", "effective", "withdraws"} & r.keys():
                raise ValueError("Context cannot change policy")
            return
        day(r["effective"])
        if kind in BINDING:
            if r.get("effect") not in ("allow", "deny") or "withdraws" in r:
                raise ValueError("Invalid policy effect")
        elif kind == "withdrawal":
            target = self.records.get(r.get("withdraws"))
            if (not target or target["kind"] not in BINDING or "effect" in r
                    or any(target[k] != r[k] for k in ("topic", "scope"))
                    or target["known"] > r["known"]
                    or target["effective"] > r["effective"]):
                raise ValueError("Invalid withdrawal target")
        else:
            raise ValueError("Unknown evidence type")

    def verify(self, source: str, quote: str) -> dict:
        if source not in self.sources:
            raise ValueError("Unknown source")
        return {"source": source, "exact": exact_quote(self.sources[source], quote)}

    def trace(self, topic: Topic, scope: Scope, as_of: str) -> dict:
        day(as_of)
        if scope not in ("harbour", "network") or topic not in ("mobile", "portrait"):
            raise ValueError("Unsupported topic or scope")
        visible = sorted(
            (r for r in self.records.values() if r["topic"] == topic and r["known"] <= as_of),
            key=lambda r: (r["known"], r["id"]),
        )
        withdrawn = {r["withdraws"]: r["id"] for r in visible
                     if r["kind"] == "withdrawal" and r["effective"] <= as_of}
        evidence = []
        active = []
        for r in visible:
            rid = r["id"]
            entry = {**r, "quote": self.sources[r["source"]]}
            review = self.reviews.get(rid)
            if review and review["reviewed"] <= as_of:
                entry.update(kind=review["to"], review=review)
            if r["scope"] not in ("network", scope):
                reason = "outside_scope"
            elif r["kind"] in CONTEXT:
                reason = "context"
            elif r["effective"] > as_of:
                reason = "scheduled"
            elif r["kind"] == "withdrawal":
                reason = "withdrawal"
            elif rid in withdrawn:
                reason = "withdrawn"
                entry["withdrawn_by"] = withdrawn[rid]
            else:
                reason = "active"
                active.append(r)
            entry["reason"] = reason
            evidence.append(entry)
        effects = {r["effect"] for r in active}
        verdict = "conflict" if len(effects) > 1 else next(iter(effects), "unknown")
        return {"topic": topic, "scope": scope, "as_of": as_of, "verdict": verdict,
                "explanation": OUTCOME[verdict], "basis": [r["id"] for r in active],
                "evidence": evidence}
