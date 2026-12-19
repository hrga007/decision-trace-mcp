import unittest

from decisions import Ledger, read
from evaluate import evaluate


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.ledger = Ledger.load()
        self.records = read("records.json")

    def snapshot(self, when):
        return {r["id"]: r for r in self.ledger.trace("mobile", "network", when)["evidence"]}

    def reject(self, edits, reviews=None):
        rows = [{**r, **edits.get(r["id"], {})} for r in self.records]
        with self.assertRaises(ValueError):
            Ledger(read("sources.json"), rows, reviews or [])

    def test_scenario_matrix(self):
        self.assertEqual(evaluate(), [])

    def test_future_knowledge_is_hidden(self):
        self.assertNotIn("R08", self.snapshot("2026-03-24"))
        self.assertEqual(self.snapshot("2026-03-25")["R08"]["reason"], "scheduled")

    def test_branch_does_not_decide_network(self):
        self.assertEqual(self.snapshot("2026-03-12")["R05"]["reason"], "outside_scope")

    def test_context_never_authorizes(self):
        for kind in ("idea", "proposal", "opinion", "working_agreement", "implementation"):
            with self.subTest(kind=kind):
                self.reject({"R01": {"kind": kind, "effect": "allow"}})

    def test_correction_preserves_previous_snapshot(self):
        after = self.snapshot("2026-03-17")["R14"]
        self.assertEqual(after["kind"], "proposal")
        self.assertEqual(after["review"]["from"], "working_agreement")
        before = self.snapshot("2026-03-16")["R14"]
        self.assertEqual(before["kind"], "working_agreement")
        self.assertNotIn("review", before)

    def test_review_cannot_create_authority(self):
        self.reject({}, [{**read("reviews.json")[0], "to": "decision"}])

    def test_review_needs_real_quote(self):
        self.reject({}, [{**read("reviews.json")[0], "quote": "Approved everywhere."}])

    def test_quote_check(self):
        self.assertTrue(self.ledger.verify("BOARD-1", "Harbour only")["exact"])
        for bad in ["", "  ", "harbour only", "approved for all"]:
            self.assertFalse(self.ledger.verify("BOARD-1", bad)["exact"])
        with self.assertRaises(ValueError):
            self.ledger.verify("FAKE-1", "Harbour only")

    def test_exact_quote_is_not_enough(self):
        self.assertTrue(self.ledger.verify("PLAN-1", "at every branch")["exact"])
        self.assertEqual(self.snapshot("2026-03-01")["R02"]["reason"], "context")

    def test_invalid_queries(self):
        for args in [("mobile", "network", "2026-02-30"), ("mobile", "network", "20260304"),
                     ("mobile", "other", "2026-02-01"), ("rain", "network", "2026-05-01")]:
            with self.assertRaises(ValueError):
                self.ledger.trace(*args)

    def test_withdrawal_cannot_cross_scope_or_topic(self):
        self.reject({"R10": {"scope": "harbour"}})
        self.reject({"R10": {"withdraws": "R12"}})
        self.reject({"R10": {"withdraws": "MISSING"}})

    def test_early_withdrawal_invalid(self):
        self.reject({"R10": {"effective": "2026-04-03"}})

    def test_scheduled_withdrawal_preserves_conflict(self):
        self.assertEqual(self.snapshot("2026-04-08")["R09"]["reason"], "active")
        self.assertEqual(self.snapshot("2026-04-09")["R09"]["withdrawn_by"], "R10")

    def test_duplicate_and_orphan_records_fail(self):
        with self.assertRaises(ValueError):
            Ledger(read("sources.json"), self.records * 2, [])
        self.reject({"R02": {"source": "invented"}})

    def test_file_order_independent(self):
        reversed_ledger = Ledger(read("sources.json"), self.records[::-1], read("reviews.json"))
        args = ("mobile", "network", "2026-04-04")
        self.assertEqual(self.ledger.trace(*args), reversed_ledger.trace(*args))

    def test_late_publication_is_not_backdated(self):
        rows = [{**r, "known": "2026-04-03"} if r["id"] == "R08" else r for r in self.records]
        ledger = Ledger(read("sources.json"), rows, [])
        self.assertEqual(ledger.trace("mobile", "network", "2026-04-02")["verdict"], "unknown")

    def test_implementation_alone_is_insufficient(self):
        only_log = [r for r in self.records if r["kind"] == "implementation"]
        answer = Ledger(read("sources.json"), only_log, []).trace("mobile", "harbour", "2026-03-11")
        self.assertEqual(answer["verdict"], "unknown")
