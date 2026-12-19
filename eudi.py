"""Version-bounded casebook. Each path is an explicit hypothesis, never a live compliance ruling."""
import json
from pathlib import Path
from typing import Literal

from decisions import day

REFS = Path(__file__).parent / "skills" / "eudi-governance" / "references"
SOURCES = json.loads((REFS / "sources.json").read_text(encoding="utf-8"))
CASES = json.loads((REFS / "cases.json").read_text(encoding="utf-8"))
CUT = "2026-12-19"
APPLICATION = "2026-12-24"
Case = Literal["registration", "excess", "order", "card", "attestation",
               "collision", "unique", "central", "release", "conformance"]


def review(case: Case, as_of: str = CUT) -> dict:
    day(as_of)
    if case not in CASES:
        raise ValueError("Select a documented EUDI scenario")
    if as_of > APPLICATION:
        raise ValueError("Outside this snapshot. Review later legislation and implementation evidence.")
    entry = CASES[case]
    variants = [v for v in entry["versions"] if v["from"] <= as_of]
    if not variants:
        raise ValueError("No version in this casebook for the requested date")
    active = variants[-1]
    ids = active["sources"]
    if any(SOURCES[s]["available"] > as_of for s in ids):
        raise ValueError("A source would be shown before it was available")
    deferred = entry.get("applies") == APPLICATION
    if deferred and as_of < APPLICATION:
        timing = "planning"
    elif as_of > CUT:
        timing = "simulation"
    else:
        timing = "snapshot"
    return {
        "case": case, "as_of": as_of, "snapshot": CUT, "mode": timing,
        "future_example": as_of > CUT, "application_date": entry.get("applies"),
        "question": entry["question"], "actors": entry["actors"],
        "viewpoints": entry["viewpoints"], "finding": active["finding"],
        "classification": active["classification"], "next_check": active["check"],
        "history": [{k: v[k] for k in ("from", "classification", "finding", "sources")}
                    for v in variants],
        "evidence": {s: SOURCES[s] for s in ids},
        "boundary": "Synthetic facts and illustrative interpretations. Check the original acts and local evidence."
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--date", default=CUT)
    args = parser.parse_args()
    print(json.dumps(review(args.case, args.date), ensure_ascii=False, indent=2))
