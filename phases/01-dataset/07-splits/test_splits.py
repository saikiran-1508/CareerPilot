"""Check candidate grouping, leakage detection and master/instruction alignment."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

import build_splits as split


class CandidateSplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = [json.loads(line) for line in
                       (split.REVIEW_DIR / "pilot.reviewed.jsonl").read_bytes().splitlines()]
        cls.plan = json.loads((split.HERE / "split_plan.json").read_bytes())
        cls.artifacts = split.prepare_artifacts()

    def test_partition_coverage_and_source_preservation(self):
        source = deepcopy(self.records)
        groups = split.assign_groups(self.records, self.plan["assignments"])
        self.assertEqual(self.records, source)
        self.assertEqual({name: len(rows) for name, rows in groups.items()},
                         {"train": 18, "validation": 6, "test": 6})
        expected = {r["sample_id"]: r for r in self.records}
        memberships = {}
        seen = []
        for name, rows in groups.items():
            for row in rows:
                original = expected[row["sample_id"]]
                self.assertEqual({**row, "split": "unassigned"}, original)
                self.assertEqual(row["split"], name)
                self.assertEqual(memberships.setdefault(row["candidate_id"], name), name)
                seen.append(row["sample_id"])
        self.assertEqual(len(seen), len(set(seen)))
        self.assertEqual(set(seen), set(expected))

    def test_incomplete_or_repeated_candidate_assignments(self):
        plans = []
        missing = deepcopy(self.plan["assignments"])
        missing["train"].pop()
        plans.append(missing)
        repeated = deepcopy(self.plan["assignments"])
        repeated["test"].append(repeated["train"][0])
        plans.append(repeated)
        unknown = deepcopy(self.plan["assignments"])
        unknown["test"].append("C99")
        plans.append(unknown)
        plans.append({"train": [], "validation": ["C03"], "test": ["C04"]})
        for plan in plans:
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                split.assign_groups(self.records, plan)

    def test_normalized_exact_and_job_id_overlap(self):
        for field in ("resume_text", "job_description", "email_body", "job_id"):
            groups = split.assign_groups(self.records, self.plan["assignments"])
            groups["validation"][0][field] = "  " + groups["train"][0][field].upper() + "  "
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                split.check_overlap(groups)

    def test_similar_but_unequal_answers_are_flagged(self):
        groups = split.assign_groups(self.records, self.plan["assignments"])
        groups["validation"][0]["email_body"] = groups["train"][0]["email_body"] + " Thanks."
        with self.assertRaisesRegex(ValueError, "Near-duplicate email_body"):
            split.check_overlap(groups)

    def test_instruction_targets_metadata_and_fingerprints(self):
        report = json.loads(self.artifacts["split_report.json"])
        for name in split.SPLITS:
            rows = [json.loads(line) for line in self.artifacts[f"data/{name}.jsonl"].splitlines()]
            chats = [json.loads(line) for line in self.artifacts[f"instructions/{name}.jsonl"].splitlines()]
            for row, chat in zip(rows, chats, strict=True):
                self.assertEqual(chat["sample_id"], row["sample_id"])
                self.assertEqual(chat["split"], name)
                self.assertEqual(chat["review_status"], "draft_pending_human_review")
                self.assertEqual(json.loads(chat["messages"][2]["content"]),
                                 {"subject": row["email_subject"], "body": row["email_body"]})
        for name, digest in report["output_sha256"].items():
            self.assertEqual(sha256(self.artifacts[name]).hexdigest(), digest)
        for name, data in self.artifacts.items():
            self.assertEqual((split.HERE / name).read_bytes(), data)

    def test_partition_schema_only_changes_title_and_split_rule(self):
        source_schema = json.loads((split.HERE.parent / "04-schema" /
                                    "pilot-record.v1.schema.json").read_bytes())
        partition_schema = json.loads((split.HERE / "split-record.v1.schema.json").read_bytes())
        self.assertEqual(partition_schema["properties"]["split"]["enum"], list(split.SPLITS))
        source_schema["title"] = partition_schema["title"]
        source_schema["properties"]["split"] = partition_schema["properties"]["split"]
        self.assertEqual(partition_schema, source_schema)


if __name__ == "__main__":
    unittest.main()
