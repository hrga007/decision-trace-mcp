"""Replay a handover in a disposable process. Python 3.11+, standard library only."""
import argparse
import json

from decisions import Ledger
from workbench import Workbench


def handover():
    bench = Workbench()
    ledger = Ledger.load()
    trace = ledger.trace("mobile", "network", "2026-04-09")
    previous = ledger.trace("mobile", "network", "2026-04-04")
    evidence = {r["id"]: r for r in trace["evidence"]}
    question = bench.call("review_open_questions", compact=True)["items"][0]
    thread = bench.call("read_thread", entry_id="M3")
    report = bench.call("read_attachment", entry_id=thread["items"][-1]["entry_id"])
    control = ledger.trace("portrait", "network", "2026-04-09")
    return {"earlier": previous["verdict"], "now": trace["verdict"], "basis": trace["basis"],
            "withdrawn_by": evidence["R09"].get("withdrawn_by"), "report": report["text"],
            "question": question["content"], "review_at": question["review_at"],
            "due_at": question["due_at"], "portrait_storage": control["verdict"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = handover()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Mobile passes | Library network | 9 April 2026")
        print(f"Policy        {result['earlier']} -> {result['now']} ({', '.join(result['basis'])})")
        print(f"Withdrawal    R09 withdrawn by {result['withdrawn_by']}")
        print("Inspection   ", result["report"])
        print("Still open   ", result["question"])
        print("Next review  ", result["review_at"], "| Deadline", result["due_at"] or "unconfirmed")
        print("Store images ", result["portrait_storage"])
