"""Regression checks for the pilot's cleaning decisions."""
from copy import deepcopy
import json
import unittest

from clean_pilot import SOURCE, clean_records
from cleaning_rules import normalize_text


class PilotCleaningTests(unittest.TestCase):
    def setUp(self):
        self.original = json.loads(SOURCE.read_bytes().splitlines()[0])
        self.other = deepcopy(self.original)

    def test_technical_names_and_paragraphs(self):
        self.assertEqual(normalize_text("  C++\t C#\u00a0.NET\r\n\r\n\r\nNode.js  "),
                         "C++ C# .NET\n\nNode.js")

    def test_source_null_and_application_state(self):
        cleaned, _ = clean_records([self.original])
        self.assertIsNone(cleaned[0]["evidence_gap"])
        self.assertEqual(cleaned[0]["review_status"], "draft_pending_human_review")
        self.assertEqual(cleaned[0]["split"], "unassigned")

    def test_conflicting_ids(self):
        self.other["email_subject"] += " revised"
        with self.assertRaisesRegex(ValueError, "Input line 2: Conflicting"):
            clean_records([self.original, self.other])

    def test_shared_body_across_ids(self):
        self.other["sample_id"] = "practice-only"
        cleaned, report = clean_records([self.original, self.other])
        self.assertEqual(len(cleaned), 2)
        self.assertEqual(report["shared_bodies_to_review"],
                         [[self.original["sample_id"], "practice-only"]])

    def test_missing_and_blank_inputs(self):
        for field in ("resume_text", "company_name", "evidence_gap"):
            for action in ("blank", "absent"):
                with self.subTest(field=field, action=action):
                    row = self.original.copy()
                    if action == "absent":
                        del row[field]
                    else:
                        row[field] = " \t "
                    with self.assertRaisesRegex(ValueError, "Input line 1"):
                        clean_records([row])

    def test_detect_broken_evidence(self):
        self.other["supported_facts"] = ["Unverified claim"]
        with self.assertRaisesRegex(ValueError, "broken evidence link"):
            clean_records([self.other])


if __name__ == "__main__":
    unittest.main()
