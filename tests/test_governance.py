import unittest

from decisions import Ledger
from governance import topic_history


class HistoryTests(unittest.TestCase):
    def history(self, when, topic="mobile"):
        return topic_history(Ledger.load(), topic, "network", when)

    def test_future_expert_interpretation_is_hidden(self):
        before = self.history("2026-03-16")
        self.assertEqual([p["record"] for p in before["perspectives"]], ["R03","R07"])
        self.assertFalse(any(t["date"] > before["as_of"] for t in before["timeline"]))

    def test_history_retains_old_label_and_reason(self):
        after = self.history("2026-03-17")
        versions = [t for t in after["timeline"] if t["record"] == "R14"]
        self.assertEqual([t["classification"] for t in versions], ["working_agreement", "proposal"])
        self.assertTrue(versions[-1]["correction"]["reason"])
        self.assertEqual(versions[-1]["end_of_day"], "unknown")
        self.assertEqual(after["perspectives"][-1]["known"], "2026-03-17")

    def test_topic_and_role_boundaries(self):
        later = self.history("2026-04-10", "portrait")
        self.assertEqual([v["record"] for v in later["perspectives"]], ["R13"])
        self.assertEqual(later["basis"], ["R12"])

    def test_timelines_link_withdrawal_to_original(self):
        trace = self.history("2026-04-09")
        row = next(e for e in trace["timeline"] if e["record"] == "R10" and e["event"] == "effective")
        self.assertEqual((row["withdraws"],row["basis"]), ("R09",["R08"]))

    def test_active_date_and_publication_are_different(self):
        events = [e for e in self.history("2026-04-01")["timeline"] if e["record"] == "R08"]
        self.assertEqual([e["end_of_day"] for e in events], ["unknown","allow"])
