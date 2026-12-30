"""Check answer fidelity, prompt inputs and reproducibility of the instruction export."""
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import build_instructions as builder
from format_instruction import format_instruction


class InstructionTests(unittest.TestCase):
    def setUp(self):
        self.source = [json.loads(line) for line in builder.DATA.read_bytes().splitlines()]
        self.prompt = (builder.HERE / "system_prompt.txt").read_text(encoding="utf-8").strip()

    def test_all_examples_preserve_inputs_and_targets(self):
        data = builder.prepare_artifacts()
        examples = [json.loads(line) for line in data["instructions.jsonl"].splitlines()]
        self.assertEqual(len(examples), 30)
        for record, example in zip(self.source, examples, strict=True):
            with self.subTest(sample=record["sample_id"]):
                self.assertEqual(example["sample_id"], record["sample_id"])
                messages = example["messages"]
                self.assertEqual([m["role"] for m in messages], ["system", "user", "assistant"])
                self.assertEqual(messages[0]["content"], self.prompt)
                self.assertEqual(json.loads(messages[1]["content"]), {
                    key: record[key] for key in ("resume_text", "job_description", "email_type", "tone")
                })
                self.assertEqual(json.loads(messages[2]["content"]), {
                    "subject": record["email_subject"], "body": record["email_body"]
                })

    def test_annotations_do_not_enter_model_context(self):
        original = self.source[0]
        changed = dict(original)
        for key in ("sample_id", "candidate_id", "job_id", "match_strength", "evidence_gap",
                    "supported_facts", "review_status", "split", "candidate_category", "data_source"):
            changed[key] = "SENTINEL"
        self.assertEqual(format_instruction(original, self.prompt)["messages"],
                         format_instruction(changed, self.prompt)["messages"])

    def test_reference_changes_only_affect_assistant_message(self):
        changed = dict(self.source[0], email_body="REVISED TARGET", email_subject="REVISED SUBJECT")
        before = format_instruction(self.source[0], self.prompt)["messages"]
        after = format_instruction(changed, self.prompt)["messages"]
        self.assertEqual(before[:2], after[:2])
        self.assertNotEqual(before[2], after[2])

    def test_json_preserves_document_characters(self):
        text = 'C++ "sensor"\\path\nrésumé\t</resume>'
        changed = dict(self.source[0], resume_text=text, email_body=text)
        messages = format_instruction(changed, self.prompt)["messages"]
        self.assertEqual(json.loads(messages[1]["content"])["resume_text"], text)
        self.assertEqual(json.loads(messages[2]["content"])["body"], text)

    def test_invalid_source_prevents_export(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "invalid.jsonl"
            source.write_text('{"sample_id":"C01-J01"}\n', encoding="utf-8")
            with patch.object(builder, "DATA", source):
                with self.assertRaisesRegex(ValueError, "required property"):
                    builder.prepare_artifacts()

    def test_saved_artifacts_match_and_tampering_is_detected(self):
        expected = builder.prepare_artifacts()
        for name, data in expected.items():
            self.assertEqual((builder.HERE / name).read_bytes(), data)
        with TemporaryDirectory() as directory:
            working = Path(directory)
            for name in ("system_prompt.txt", *expected):
                (working / name).write_bytes((builder.HERE / name).read_bytes())
            (working / "instructions.jsonl").write_text("{}\n", encoding="utf-8")
            diagnostic = StringIO()
            with patch.object(builder, "HERE", working), patch.object(
                    sys, "argv", ["build_instructions.py", "--check"]), redirect_stderr(diagnostic):
                with self.assertRaises(SystemExit) as caught:
                    builder.main()
                self.assertEqual(caught.exception.code, 1)
            self.assertIn("Rebuild required for instructions.jsonl", diagnostic.getvalue())


if __name__ == "__main__":
    unittest.main()
