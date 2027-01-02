"""Check reference exclusion, output parsing and stopping behavior without loading weights."""
import json
from types import SimpleNamespace
import unittest

import torch

from local_model import generate_response
from output_checks import assess_output
from prompt_input import load_example


class TinyTokenizer:
    eos_token_id, pad_token_id, bos_token_id = 9, 0, 1

    def apply_chat_template(self, messages, **kwargs):
        return torch.tensor([[1, 2, 3]])

    def decode(self, tokens, **kwargs):
        return " ".join(str(token) for token in tokens.tolist())


class TinyModel:
    config = SimpleNamespace(max_position_embeddings=20)

    def __init__(self, continuation):
        self.continuation = continuation

    def generate(self, input_ids, attention_mask, generation_config):
        return torch.cat([input_ids, torch.tensor([self.continuation])], dim=1)


class InferenceTests(unittest.TestCase):
    def test_training_prompt_excludes_the_reference(self):
        master, prompt, hashes = load_example("C01-J01")
        self.assertEqual([m["role"] for m in prompt], ["system", "user"])
        self.assertEqual(json.loads(prompt[1]["content"]),
                         {key: master[key] for key in ("resume_text", "job_description", "email_type", "tone")})
        self.assertEqual(len(hashes), 2)
        with self.assertRaisesRegex(ValueError, "absent from the training"):
            load_example("C04-J10")

    def test_json_output_and_factual_review_are_distinct(self):
        master, _, _ = load_example("C01-J01")
        payload = {"subject": "Application", "body": "Graduate API Developer at Elm Quay.\nMira Sen"}
        result = assess_output(json.dumps(payload), master)
        self.assertTrue(result["valid_email_object"])
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["factual_review"], "pending")
        for invalid in ('Here is your email:\n{}', '{"subject":"A","body":"B","body":"C"}',
                        '{"subject":"A","body":""}', '["subject", "body"]'):
            with self.subTest(invalid=invalid):
                self.assertFalse(assess_output(invalid, master)["valid_email_object"])

    def test_visible_constraints(self):
        master, _, _ = load_example("C01-J01")
        result = assess_output(json.dumps({"subject": "A\nB", "body": "word " * 151}), master)
        self.assertIn("Subject contains a line break", result["issues"])
        self.assertIn("Body exceeds 150 words", result["issues"])
        self.assertIn("Body omits the candidate name", result["issues"])

    def test_continuation_slicing_and_eos_at_the_limit(self):
        result = generate_response(TinyTokenizer(), TinyModel([5, 9]), [], 2, True)
        self.assertEqual(result["generated_token_ids"], [5, 9])
        self.assertEqual(result["input_tokens"], 3)
        self.assertEqual(result["stop_reason"], "eos")

    def test_budget_stop_and_invalid_budgets(self):
        result = generate_response(TinyTokenizer(), TinyModel([5, 6]), [], 2, False)
        self.assertEqual(result["stop_reason"], "max_new_tokens")
        for limit in (0, -1, True):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                generate_response(None, None, [], limit, True)

    def test_context_overflow_is_explicit(self):
        model = TinyModel([])
        model.config = SimpleNamespace(max_position_embeddings=4)
        with self.assertRaisesRegex(ValueError, "context limit"):
            generate_response(TinyTokenizer(), model, [], 2, True)


if __name__ == "__main__":
    unittest.main()
