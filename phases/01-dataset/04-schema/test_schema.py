"""Exercise the pilot contract with small variants of the committed rows."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from validate_pilot import DATA, validate_file


class PilotSchemaTests(unittest.TestCase):
    def setUp(self):
        self.rows = [json.loads(line) for line in DATA.read_bytes().splitlines()]
        self.strong, self.partial = self.rows[:2]

    def errors_for(self, *rows):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "sample.jsonl"
            path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            return "\n".join(validate_file(path)[1])

    def test_cleaned_snapshot(self):
        self.assertEqual(validate_file(DATA), (30, []))

    def test_required_nullable_gap(self):
        self.assertEqual(self.errors_for(self.strong, self.partial), "")
        missing = self.strong.copy()
        del missing["evidence_gap"]
        self.assertIn("required property", self.errors_for(missing))
        for original, value in [(self.strong, "AWS"), (self.partial, None), (self.partial, " ")]:
            with self.subTest(value=value):
                self.assertIn("$.evidence_gap", self.errors_for(dict(original, evidence_gap=value)))

    def test_field_shapes_and_pilot_state(self):
        for key, value in [("email_subject", "Two\nlines"), ("candidate_id", "C1"),
                           ("match_strength", "excellent"), ("supported_facts", []),
                           ("review_status", "approved"), ("split", "train"),
                           ("supported_facts", self.strong["supported_facts"] * 2)]:
            with self.subTest(key=key, value=value):
                self.assertIn(f"$.{key}", self.errors_for(dict(self.strong, **{key: value})))
        self.assertIn("Additional properties", self.errors_for(dict(self.strong, extra=True)))

    def test_links_between_fields(self):
        self.assertIn("$.sample_id", self.errors_for(dict(self.strong, job_id="J99")))
        self.assertIn("$.supported_facts[0]", self.errors_for(dict(self.strong, supported_facts=["New claim"])))
        self.assertIn("$.email_body", self.errors_for(dict(self.strong, email_body="word " * 151)))

    def test_identity_across_lines(self):
        self.assertIn("already appears on line 1", self.errors_for(self.strong, self.strong))
        changed = dict(self.partial, candidate_category="experienced")
        self.assertIn("inconsistent profile", self.errors_for(self.strong, changed))
        changed = dict(self.strong, candidate_id="C99", sample_id="C99-J01",
                       job_description=self.strong["job_description"] + " Revised.")
        self.assertIn("inconsistent posting", self.errors_for(self.strong, changed))

    def test_jsonl_read_errors(self):
        for data, expected in [(b"", "empty dataset"), (b"\n", "line 1"), (b"{}\n{", "line 2"),
                               (b'{"a":1,"a":2}', "repeated JSON property"), (b"\xff", "line 1")]:
            with self.subTest(data=data), TemporaryDirectory() as directory:
                path = Path(directory) / "invalid.jsonl"
                path.write_bytes(data)
                self.assertIn(expected, "\n".join(validate_file(path)[1]))


if __name__ == "__main__":
    unittest.main()
