"""Fixed expectations, including exact evidence IDs. Run with Python 3.11+."""
from decisions import Ledger

# Expected values are hand-specified and independent of the resolver.
CASES = [
    ("mobile", "network", "2026-01-31", "unknown", []),
    ("mobile", "network", "2026-02-18", "unknown", []),
    ("mobile", "harbour", "2026-02-20", "unknown", []),
    ("mobile", "harbour", "2026-03-05", "unknown", []),
    ("mobile", "harbour", "2026-03-09", "unknown", []),
    ("mobile", "harbour", "2026-03-10", "allow", ["R05"]),
    ("mobile", "harbour", "2026-03-15", "allow", ["R05"]),
    ("mobile", "network", "2026-03-15", "unknown", []),
    ("mobile", "network", "2026-03-16", "unknown", []),
    ("mobile", "network", "2026-03-17", "unknown", []),
    ("mobile", "network", "2026-03-31", "unknown", []),
    ("mobile", "harbour", "2026-03-31", "allow", ["R05"]),
    ("mobile", "network", "2026-04-01", "allow", ["R08"]),
    ("mobile", "harbour", "2026-04-01", "allow", ["R08"]),
    ("mobile", "network", "2026-04-04", "conflict", ["R08", "R09"]),
    ("mobile", "harbour", "2026-04-08", "conflict", ["R08", "R09"]),
    ("mobile", "network", "2026-04-09", "allow", ["R08"]),
    ("portrait", "harbour", "2026-02-14", "unknown", []),
    ("portrait", "network", "2026-02-15", "deny", ["R12"]),
    ("portrait", "harbour", "2026-04-09", "deny", ["R12"]),
]


def evaluate():
    ledger = Ledger.load()
    failures = []
    for topic, scope, when, verdict, basis in CASES:
        result = ledger.trace(topic, scope, when)
        if (result["verdict"], result["basis"]) != (verdict, basis):
            failures.append((topic, scope, when, verdict, basis, result["verdict"], result["basis"]))
    return failures


if __name__ == "__main__":
    failed = evaluate()
    for failure in failed:
        print("Mismatch:", failure)
    print(f"{len(CASES) - len(failed)}/{len(CASES)} scenario checks passed (outcome + evidence IDs)")
    raise SystemExit(bool(failed))
