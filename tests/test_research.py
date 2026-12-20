"""Regression tests for the phase-two evidence and review boundary."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from analysis import calculate, load_data
from ingest import Recipe, extract_excerpt
from research import (
    ResearchStore, check_model_response, create_run, load_disclosures, question_evidence,
    structured_evidence,
)


class ResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        financials, _, cls.sources = load_data()
        cls.financials = calculate(financials)
        cls.current = cls.financials.query("fy == 2026")
        cls.disclosures = load_disclosures()

    def retrieve(self, question, current=None):
        return question_evidence(question, self.current if current is None else current, self.sources, self.disclosures)

    def test_extractor_stops_when_official_layout_changes(self):
        recipe = Recipe("test", "Dell", "D26", "driver", "Item 7", "results", "Revenue was")
        page = b'<div id="results"><p>Revenue was <span>higher</span>. Operating profit declined.</p></div>'
        self.assertEqual(extract_excerpt(page, recipe), "Revenue was higher.")
        with self.assertRaisesRegex(ValueError, "source section missing"):
            extract_excerpt(page.replace(b"results", b"different"), recipe)
        with self.assertRaisesRegex(ValueError, "expected text missing"):
            extract_excerpt(page.replace(b"Revenue was", b"Sales were"), recipe)

    def test_snapshot_contains_traceable_narrative_and_checked_financials(self):
        self.assertEqual(len(self.disclosures), 16)
        self.assertTrue(all(len(row["document_sha256"]) == 64 for row in self.disclosures))
        overview = structured_evidence(self.current, self.sources, self.disclosures)
        self.assertEqual(len(overview), 25)
        hp = next(item for item in overview if item["id"] == "H26-PS")
        self.assertIn("28.3% increase in average selling price", hp["text"])
        self.assertIn("#", hp["references"][0]["url"])

    def test_dell_driver_question_gets_management_and_calculated_facts(self):
        evidence, _ = self.retrieve("What drove Dell’s FY2026 revenue growth?")
        self.assertTrue(all(item["company"] == "Dell" for item in evidence))
        self.assertIn("D26-ISG", [item["id"] for item in evidence])
        self.assertIn("18.80%", " ".join(item["text"] for item in evidence))
        self.assertIn("AI-optimized servers", " ".join(item["text"] for item in evidence))

    def test_bilingual_financial_question_and_prior_year_scope(self):
        old = self.financials.query("fy == 2024")
        evidence, _ = self.retrieve("戴尔FY2024营业利润率是多少？", old)
        self.assertEqual(len(evidence), 1)
        self.assertIn("6.12%", evidence[0]["text"])
        self.assertIn("dell-20250131", evidence[0]["references"][0]["url"])

    def test_scope_mismatch_and_unsupported_questions_are_blocked(self):
        for question in (
            "What is Lenovo's market share?", "Explain HP strategy for FY2025",
            "What is Apple's revenue?", "Explain Dell’s quarterly growth",
            "Who is the CEO?",
        ):
            with self.subTest(question=question):
                evidence, reason = self.retrieve(question)
                self.assertFalse(evidence)
                self.assertTrue(reason)
        old = self.financials.query("fy == 2024")
        self.assertFalse(self.retrieve("What was HP's FY2024 AI strategy?", old)[0])
        self.assertFalse(self.retrieve("Explain HP strategy", self.current.query("company == 'Dell'"))[0])

    def test_failed_reference_duplicate_number_and_peer_omission_checks(self):
        evidence, _ = self.retrieve("Compare Lenovo and Dell on FY2026 operating margin")
        examples = [
            "not json",
            '{"references":["E999"],"takeaway":"A comparison."}',
            '{"references":["E1","E1"],"takeaway":"A comparison."}',
            '{"references":["E1","E2"],"takeaway":"Operating margin was 91%."}',
            '{"references":["E1"],"takeaway":"A comparison."}',
        ]
        for raw in examples:
            with self.subTest(raw=raw):
                citations, _, issues = check_model_response(raw, evidence)
                self.assertEqual(citations, [])
                self.assertTrue(issues)
        refs, takeaway, issues = check_model_response('{"references":["E1","E2"],"takeaway":""}', evidence)
        self.assertEqual(len(refs), 2)
        self.assertEqual(takeaway, "")
        self.assertFalse(issues)

    def test_model_error_logged_and_rule_mode_never_calls_model(self):
        evidence, _ = self.retrieve("Explain Dell's FY2026 strategy")

        def unavailable(*args):
            raise ConnectionError("model not listening")

        args = ("Explain Dell's FY2026 strategy", ["Dell"], 2026)
        model_run = create_run(*args, "local", evidence, infer=unavailable)
        self.assertIn("Local model request failed", model_run["issues"][0])
        rules = create_run(*args, "rules", evidence, infer=unavailable)
        self.assertEqual(rules["mode"], "rules")
        self.assertIsNone(rules["model"])
        self.assertTrue(rules["citations"])

    def test_persistence_review_policy_and_replay(self):
        evidence, _ = self.retrieve("Explain Dell's FY2026 strategy")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.sqlite3"
            store = ResearchStore(path)
            original = create_run("Explain Dell's FY2026 strategy", ["Dell"], 2026, "rules", evidence)
            store.save(original)
            store.review(original["id"], "Confirmed", "Checked Item 1.")
            reloaded = ResearchStore(path)
            saved = reloaded.get(original["id"])
            self.assertEqual(saved["status"], "Confirmed")
            self.assertEqual(saved["review_note"], "Checked Item 1.")
            retry = create_run(saved["question"], saved["companies"], saved["fy"], saved["mode"],
                               saved["evidence"], parent_id=saved["id"])
            reloaded.save(retry)
            self.assertEqual(retry["evidence_sha256"], saved["evidence_sha256"])
            self.assertEqual(reloaded.get(retry["id"])["status"], "Draft")
            self.assertEqual(reloaded.recent()[0]["parent_id"], saved["id"])
            with self.assertRaises(ValueError):
                reloaded.review(original["id"], "Rejected", "Already reviewed.")

            def invent(*args):
                return json.dumps({"references": ["E999"], "takeaway": "Revenue rose by 80%."}), "stub"

            blocked = create_run("Explain Dell's strategy", ["Dell"], 2026, "local", evidence, infer=invent)
            reloaded.save(blocked)
            self.assertEqual(reloaded.get(blocked["id"])["status"], "Blocked")
            with self.assertRaises(ValueError):
                reloaded.review(blocked["id"], "Confirmed", "Not allowed.")
            reloaded.review(blocked["id"], "Rejected", "Citation does not exist.")
            self.assertEqual(reloaded.get(blocked["id"])["status"], "Rejected")


if __name__ == "__main__":
    unittest.main()
