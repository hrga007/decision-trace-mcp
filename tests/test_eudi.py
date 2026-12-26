"""Pin decision branches and their evidence independently of the casebook."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch
from urllib.parse import urlparse

import build_eudi
from eudi import CASES, REFS, SOURCES, CUT, review

EXPECTED = {
    "registration": ("authorisation_required", ["RP-ORIGINAL", "RP-AMEND", "RP"]),
    "excess": ("proportionality_review", ["RP"]),
    "order": ("mandatory_action", ["RP"]),
    "card": ("issuer_policy_needed", ["PID"]),
    "attestation": ("listed_revocation_trigger", ["PID"]),
    "collision": ("ambiguous_match", ["MATCH"]),
    "unique": ("unique_match", ["MATCH"]),
    "central": ("national_choice", ["MATCH"]),
    "release": ("scheme_assessment", ["CERT"]),
    "conformance": ("additional_evidence_needed", ["ARF", "CERT"]),
}


class EudiTests(unittest.TestCase):
    def test_ten_branches_and_exact_evidence(self):
        self.assertEqual(set(CASES), set(EXPECTED))
        for key, (outcome, sources) in EXPECTED.items():
            with self.subTest(case=key):
                row = review(key)
                self.assertEqual(row["classification"], outcome)
                self.assertEqual(list(row["evidence"]), sources)
                self.assertEqual(row["as_of"], CUT)
                self.assertFalse(row["future_example"])
                self.assertEqual(len(set(row["viewpoints"])), 2)
                self.assertTrue(row["actors"] and row["next_check"] and row["finding"])

    def test_source_dates_and_edition_order(self):
        seen = set()
        for case in CASES.values():
            dates = [v["from"] for v in case["versions"]]
            self.assertEqual(dates, sorted(set(dates)))
            for version in case["versions"]:
                for ref in version["sources"]:
                    seen.add(ref)
                    self.assertLessEqual(SOURCES[ref]["available"], version["from"])
                    url = urlparse(SOURCES[ref]["url"])
                    self.assertEqual(url.scheme, "https")
                    self.assertIn(url.hostname, {"eur-lex.europa.eu", "github.com"})
                    self.assertTrue(SOURCES[ref]["locator"])
        self.assertEqual(seen, set(SOURCES))

    def test_original_does_not_leak_future_amendment(self):
        initial = review("registration", "2026-07-21")
        self.assertEqual(initial["classification"], "original_wording")
        self.assertEqual(len(initial["history"]), 1)
        self.assertEqual(list(initial["evidence"]), ["RP-ORIGINAL"])
        self.assertNotIn("2026/1730", json.dumps(initial))

    def test_publication_is_not_entry_into_force(self):
        for day in ("2026-07-22", "2026-08-10"):
            row = review("registration", day)
            self.assertEqual(row["classification"], "amendment_published")
            self.assertEqual(list(row["evidence"]), ["RP-ORIGINAL", "RP-AMEND"])
        effective = review("registration", "2026-08-11")
        self.assertEqual(effective["mode"], "planning")
        self.assertEqual(effective["classification"], "authorisation_required")
        self.assertEqual(len(effective["history"]), 3)

    def test_future_date_and_deferred_application(self):
        for key in ["registration", "excess", "order", "collision", "unique", "central"]:
            row = review(key, "2026-12-23")
            self.assertEqual(row["mode"], "planning")
            self.assertTrue(row["future_example"])
            applied = review(key, "2026-12-24")
            self.assertEqual(applied["mode"], "simulation")
            self.assertTrue(applied["future_example"])
        self.assertEqual(review("card")["mode"], "snapshot")
        self.assertIsNone(review("attestation")["application_date"])

    def test_unsupported_dates_and_questions(self):
        for key, day in [("registration", "2025-05-06"), ("card", "2026-08-10"),
                         ("central", "2026-12-25"), ("unknown", CUT),
                         ("release", "20260811"), ("card", "2026-02-29")]:
            with self.assertRaises(ValueError):
                review(key, day)

    def test_missing_publication_at_requested_date(self):
        with patch.dict(SOURCES["PID"], {"available": "2026-12-24"}):
            with self.assertRaisesRegex(ValueError, "available"):
                review("card")

    def test_documented_tool_inventory(self):
        records = json.loads((REFS / "tool-index.json").read_text(encoding="utf-8"))
        self.assertEqual(len(records), 65)
        self.assertEqual(len({t["name"] for t in records}), len(records))
        guide = (REFS / "tools.md").read_text(encoding="utf-8")
        for t in records:
            self.assertIn(chr(96)+t["name"]+chr(96), guide)
            self.assertIn(t["purpose"], guide)
            self.assertFalse(set(t["optional"]) & set(t["required"]))
            self.assertNotIn("key", t["required"] + t["optional"])
            schema = t["inputSchema"]
            self.assertEqual(schema["required"], t["required"])
            self.assertEqual(set(schema["properties"]), set(t["required"] + t["optional"]))
            self.assertFalse(schema["additionalProperties"])

    def test_standalone_skill_links(self):
        root = REFS.parent.resolve()
        self.assertTrue((root / "SKILL.md").is_file())
        for file in root.rglob("*.md"):
            for ref in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                resolved = (file.parent / ref).resolve()
                self.assertTrue(resolved.is_relative_to(root) and resolved.is_file(), ref)

    def test_offline_artifacts_in_sync(self):
        for name, result in [("EUDI-Wallet.html", build_eudi.html()),
                             ("docs/eudi-cases.md", build_eudi.markdown())]:
            self.assertEqual((build_eudi.ROOT / name).read_text(encoding="utf-8"), result)

    def test_offline_walkthrough_anchors_and_sources(self):
        class Audit(HTMLParser):
            def __init__(self):
                super().__init__()
                self.anchors = []
                self.hrefs = []
                self.resources = []

            def handle_starttag(self, tag, attrs):
                fields = dict(attrs)
                if "id" in fields:
                    self.anchors.append(fields["id"])
                if "href" in fields:
                    self.hrefs.append(fields["href"])
                if "src" in fields or tag in {"form", "script", "iframe", "object"}:
                    self.resources.append(tag)

        page = Audit()
        page.feed(build_eudi.html())
        self.assertFalse(page.resources)
        self.assertEqual(len(set(page.anchors)), len(page.anchors))
        for key in EXPECTED:
            self.assertIn("case-"+key, page.anchors)
        self.assertTrue(all(h[1:] in page.anchors for h in page.hrefs if h.startswith("#")))
        self.assertEqual({h for h in page.hrefs if not h.startswith("#")},
                         {s["url"] for s in SOURCES.values()})
