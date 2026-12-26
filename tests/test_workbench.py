"""Business outcomes, failure paths and isolation. No MCP dependency."""
import re
import unittest

from replay import handover
from workbench import TOOLS, Workbench
from workbench.core import SKILL
from workflow import workflow


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.call = Workbench().call

    def test_workflow_binds_real_results(self):
        flow = workflow()
        outputs = {}
        last = None
        while True:
            try:
                name, args = flow.send(last)
            except StopIteration:
                break
            last = self.call(name, **args)
            outputs[name] = last
        self.assertEqual(set(outputs), set(TOOLS))
        self.assertTrue(outputs["open_evidence"]["exact"])
        self.assertEqual(outputs["review_ingestion"]["attempt"]["status"], "activated")
        self.assertTrue(outputs["log_session"]["sweep_report"]["complete"])
        self.assertEqual(outputs["add_draft_attachments"]["draft"]["attachments"], ["inspection.txt"])
        self.assertEqual(outputs["review_memory_topics"]["snapshot"], outputs["undo_topic_change"]["snapshot"])
        self.assertEqual(outputs["skill_write_status"]["current_hash"], outputs["rollback_skill"]["current_hash"])
        self.assertEqual(outputs["loop_stats"]["counts"]["lessons"], 3)
        self.assertEqual(self.call("list_lessons", status="open")["total"], 0)

    def test_permission_does_not_close_the_production_question(self):
        answer = handover()
        self.assertEqual((answer["earlier"], answer["now"]), ("conflict", "allow"))
        self.assertEqual(answer["basis"], ["R08"])
        self.assertEqual(answer["withdrawn_by"], "R10")
        self.assertEqual(answer["portrait_storage"], "deny")
        self.assertIn("Harbour test only", answer["report"])
        self.assertIsNone(answer["due_at"])
        self.assertEqual(answer["review_at"], "2026-04-10")

    def test_repeated_memory_and_deadline_provenance(self):
        base = dict(kind="open_question", content="Who has the report?")
        with self.assertRaises(ValueError):
            self.call("remember", **base, due_at="2026-05-01")
        result = self.call("remember", **base, due_at="2026-05-01", due_source_ref="fictional assignment")
        again = self.call("remember", content=" WHO has  the report? ", kind="open_question")
        self.assertTrue(again["duplicate"])
        self.assertEqual(result["memory_id"], again["memory_id"])
        self.assertEqual(self.call("review_open_questions", due_before="2026-05-02")["total"], 1)

    def test_review_snapshot_and_quote_guards(self):
        self.call("remember", kind="open_question", content="Which build was tested?")
        first = self.call("review_open_questions", limit=1)
        second = dict(offset=first["next_offset"], snapshot=first["snapshot"])
        self.assertEqual(len(self.call("review_open_questions", **second)["items"]), 1)
        for evidence in ([], [dict(chunk_id=6, quote="Every branch passed.")]):
            with self.assertRaises(ValueError):
                self.call("update_memory_review", memory_id=15, reason="Invalid closure",
                          evidence=evidence, work_status="resolved")
        self.assertFalse(self.call("open_evidence", chunk_id=6, quote=" ")["exact"])
        self.call("update_memory_review", memory_id=15, reason="Waiting", review_at="2026-04-22")
        with self.assertRaises(ValueError):
            self.call("review_open_questions", **second)
        self.assertEqual(len(self.call("memory_details", memory_id=15)["record"]["history"]), 1)

    def test_a_pilot_quote_cannot_close_a_production_gap(self):
        proof = [dict(chunk_id=6, quote="The test read succeeded.")]
        with self.assertRaisesRegex(ValueError, "production report"):
            self.call("update_memory_review", memory_id=15, work_status="resolved",
                      reason="Wrong scope", evidence=proof)
        question = self.call("remember", kind="open_question", content="Did the pilot read work?")
        self.call("update_memory_review", memory_id=question["memory_id"], work_status="resolved",
                  reason="Pilot test confirmed", evidence=proof)
        self.assertEqual(self.call("review_open_questions")["total"], 1)
        self.assertEqual(self.call("review_open_questions", include_resolved=True)["total"], 2)

    def test_topic_batch_is_atomic_and_undo_is_ordered(self):
        original = self.call("review_memory_topics")["snapshot"]
        args = dict(reason="Review assignments", expected_hash=original)
        move = dict(memory_ids=[15], new_title="Inspection")
        with self.assertRaises(ValueError):
            self.call("organize_memory_topics", changes=[move, dict(memory_ids=[123], topic_id=1)], **args)
        self.assertEqual(self.call("review_memory_topics")["snapshot"], original)
        op = self.call("organize_memory_topics", changes=[move], **args)
        with self.assertRaises(ValueError):
            self.call("organize_memory_topics", changes=[move], **args)
        self.call("set_memory_topic", memory_ids=[15], topic_id=1, reason="Restore")
        with self.assertRaises(ValueError):
            self.call("undo_topic_change", operation_id=op["operation_id"], reason="Stale")

    def test_candidates_never_merge_and_retirement_preserves_history(self):
        baseline = self.call("review_memory_topics")["snapshot"]
        match = self.call("suggest_memory_topics", query="mobile reader")
        self.assertEqual(match["items"][0]["topic_id"], 1)
        self.assertEqual(self.call("review_memory_topics")["snapshot"], baseline)
        self.call("forget", memory_id=15, reason="Training")
        self.assertEqual(self.call("review_open_questions")["total"], 0)
        self.assertTrue(self.call("topic_history", topic_id=1)["items"][-1]["retired"])
        self.assertEqual(Workbench().call("review_open_questions")["total"], 1)

    def test_coverage_rejects_drift_and_missing_folders(self):
        a = dict(date_from="2026-04-08", date_to="2026-04-09", max_results=2,
                 targets=[dict(folder_path="Inbox"), dict(folder_path="Sent")])
        first = self.call("search_mail_folders", **a)
        self.assertFalse(first["complete"])
        a["checkpoint"] = first["checkpoint"]
        last = self.call("search_mail_folders", **a)
        self.assertTrue(last["complete"])
        self.assertEqual([x["entry_id"] for x in first["items"] + last["items"]],
                         ["M1", "M2", "M3", "M4"])
        a["date_from"] = "2026-04-09"
        with self.assertRaises(ValueError):
            self.call("search_mail_folders", **a)
        with self.assertRaises(ValueError):
            self.call("search_mail", folder_path="Missing")

    def test_attachment_paging_and_wrong_thread(self):
        a = self.call("read_attachment", entry_id="M3", max_chars=8)
        b = self.call("read_attachment", entry_id="M3", review_offset=a["next_offset"])
        self.assertEqual(a["text"] + b["text"], handover()["report"])
        c = self.call("read_thread", entry_id="M3", max_messages=1)
        with self.assertRaises(ValueError):
            self.call("read_thread", entry_id="M4", cursor=c["cursor"])

    def test_draft_retries_and_no_client_files(self):
        a = dict(to="pilot@example.org", subject="Scope", body="Please check", request_id="repeat")
        draft = self.call("create_draft", **a)["draft"]
        self.assertTrue(self.call("create_draft", **a)["duplicate"])
        self.assertEqual(draft["status"], "draft")
        for name, args in [
            ("create_draft", dict(a, body="changed")), ("send_mail", {}),
            ("ingest_document", {"path": "../README.md"}),
            ("add_draft_attachments", dict(draft_db_id=1, attachments=["../report.txt"])),
            ("create_draft", dict(a, to="outside@example.org")),
        ]:
            with self.assertRaises(ValueError):
                self.call(name, **args)
        self.assertEqual(self.call("create_draft", **a)["draft"]["attachments"], [])

    def test_replacement_is_explicit_and_versioned(self):
        attempt = self.call("ingest_document", path="inspection.txt", family="checklist")
        args = dict(attempt_id=attempt["attempt_id"], action="activate", evidence="Inspection",
                    doc_date="2026-04-10", version="3", reason="New evidence")
        with self.assertRaises(ValueError):
            self.call("review_ingestion", **args)
        self.assertEqual(self.call("ingestion_queue", status="pending")["total"], 1)
        self.call("review_ingestion", **args, supersedes_document_id=17)
        self.assertEqual(self.call("list_documents", family="checklist")["items"][0]["version"], "3")
        all_docs = self.call("list_documents", family="checklist", include_superseded=True)
        self.assertEqual(len(all_docs["items"]), 3)

    def test_recovery_and_stale_proposals(self):
        args = dict(skill_name="eudi-governance", old_str="# EUDI governance",
                    new_str="# Review exercise", changelog="Example")
        p = self.call("propose_skill_change", **args)
        q = self.call("propose_skill_change", **args)
        apply = dict(proposal_id=p["proposal_id"], expected_hash=p["base_hash"])
        with self.assertRaises(ValueError):
            self.call("apply_proposal", **apply)
        self.call("resolve_skill_recovery", operation_id="interrupted-1", reason="Review",
                  action="discard", expected_hash=p["base_hash"])
        v = self.call("apply_proposal", **apply)
        with self.assertRaises(ValueError):
            self.call("apply_proposal", proposal_id=q["proposal_id"], expected_hash=v["current_hash"])
        self.assertEqual(Workbench().call("skill_write_status")["current_hash"], p["base_hash"])

    def test_module_map(self):
        ref = SKILL / "references"
        index = (ref / "index.md").read_text(encoding="utf-8")
        routes = re.findall(r"^\| .+? \| \[.+?\]\((.+?\.md)\)", index, re.M)
        self.assertEqual(len(set(routes)), 15)
        self.assertEqual(set(re.findall(r"\]\(([^)]+\.md)\)", index)),
                         {p.name for p in ref.glob("*.md")} - {"index.md"})
