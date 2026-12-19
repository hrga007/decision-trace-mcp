"""Run a short, reproducible customer walkthrough without installing packages."""
import argparse
from decisions import Ledger

SCENARIOS = [
    ("mobile", "harbour", "2026-03-15"),
    ("mobile", "network", "2026-03-15"),
    ("mobile", "network", "2026-03-28"),
    ("mobile", "network", "2026-04-01"),
    ("mobile", "network", "2026-04-04"),
    ("mobile", "network", "2026-04-09"),
    ("portrait", "network", "2026-04-09"),
]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", choices=["harbour", "network"], default="network")
    parser.add_argument("--topic", choices=["mobile", "portrait"], default="mobile")
    parser.add_argument("--date", help="Run a single case on YYYY-MM-DD")
    parser.add_argument("--all", action="store_true", help="Include nonbinding evidence")
    args = parser.parse_args()
    cases = [(args.topic, args.scope, args.date)] if args.date else SCENARIOS
    ledger = Ledger.load()
    for case in cases:
        answer = ledger.trace(*case)
        print(*case, "=>", answer["verdict"].upper())
        print(" ", answer["explanation"])
        for row in answer["evidence"]:
            if args.all or row["reason"] in ("scheduled", "active", "withdrawal"):
                print(f"  {row['id']}  {row['source']}  {row['reason']}: {row['quote']}")
                if "review" in row:
                    print("   Review:", row["review"]["reason"])
        print()
