"""Check that editorial corrections stay traceable and preserve source facts."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import build_review as review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.records = [json.loads(line) for line in review.DATA.read_bytes().splitlines()]
        self.ledger = json.loads((review.HERE / "review_ledger.json").read_bytes())

    def test_complete_coverage_and_minimal_changes(self):
        original = deepcopy(self.records)
        reviewed = review.apply_review(self.records, self.ledger)
        self.assertEqual(self.records, original)
        self.assertEqual(len(reviewed), 30)
        changed = []
        for before, after in zip(original, reviewed, strict=True):
            difference = {key for key in before if before[key] != after[key]}
            self.assertTrue(difference <= {"email_subject", "email_body"})
            if difference:
                changed.append(before["sample_id"])
            self.assertEqual(after["review_status"], "draft_pending_human_review")
            self.assertEqual(after["split"], "unassigned")
        self.assertEqual(len(changed), 12)

    def test_missing_duplicate_and_unknown_review_ids(self):
        for ledger in (self.ledger[:-1], self.ledger + [self.ledger[0]],
                       [dict(self.ledger[0], sample_id="unknown"), *self.ledger[1:]]):
            with self.subTest(length=len(ledger)), self.assertRaisesRegex(ValueError, "ID|IDs"):
                review.apply_review(self.records, ledger)

    def test_stale_review_and_unresolved_checks(self):
        for field in ("email_subject", "resume_text", "job_description"):
            changed_source = deepcopy(self.records)
            changed_source[0][field] += " revision"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "predates"):
                review.apply_review(changed_source, self.ledger)
        ledger = deepcopy(self.ledger)
        ledger[0]["final_checks"]["factual_support"] = "concern"
        with self.assertRaisesRegex(ValueError, "unresolved"):
            review.apply_review(self.records, ledger)

    def test_patch_must_match_and_have_a_reason(self):
        for field, value, expected in (("before", "absent text", "match exactly once"),
                                       ("reason", "", "requires a reason"),
                                       ("field", "resume_text", "unsupported edit field")):
            ledger = deepcopy(self.ledger)
            finding = next(entry for entry in ledger if entry["findings"])["findings"][0]
            finding[field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, expected):
                review.apply_review(self.records, ledger)

    def test_broken_evidence_blocks_artifacts(self):
        damaged = deepcopy(self.records)
        damaged[0]["email_body"] = damaged[0]["email_body"].replace(
            damaged[0]["supported_facts"][0], "")
        with patch.object(review, "apply_review", return_value=damaged):
            with self.assertRaisesRegex(ValueError, "evidence must appear"):
                review.prepare_artifacts()

    def test_saved_artifacts_and_instruction_targets(self):
        artifacts = review.prepare_artifacts()
        for name, content in artifacts.items():
            self.assertEqual((review.HERE / name).read_bytes(), content)
        rows = [json.loads(line) for line in artifacts["pilot.reviewed.jsonl"].splitlines()]
        chats = [json.loads(line) for line in artifacts["instructions.reviewed.jsonl"].splitlines()]
        for row, chat in zip(rows, chats, strict=True):
            self.assertEqual(row["sample_id"], chat["sample_id"])
            self.assertEqual(json.loads(chat["messages"][2]["content"]),
                             {"subject": row["email_subject"], "body": row["email_body"]})
            self.assertEqual(set(json.loads(chat["messages"][1]["content"])),
                             {"resume_text", "job_description", "email_type", "tone"})


if __name__ == "__main__":
    unittest.main()
