"""Load one training example and construct a prompt without the reference answer."""
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPLIT_DIR = HERE.parent / "01-dataset" / "07-splits"


def load_example(sample_id):
    report = json.loads((SPLIT_DIR / "split_report.json").read_bytes())
    indexed = {}
    hashes = {}
    for name in ("data/train.jsonl", "instructions/train.jsonl"):
        contents = (SPLIT_DIR / name).read_bytes()
        digest = sha256(contents).hexdigest()
        if digest != report["output_sha256"][name]:
            raise ValueError(f"Training source fingerprint mismatch for {name}")
        records = [json.loads(line) for line in contents.splitlines()]
        table = {r["sample_id"]: r for r in records}
        if len(table) != len(records) or any(r["split"] != "train" for r in records):
            raise ValueError(f"Invalid training records in {name}")
        indexed[name] = table
        hashes[name] = digest
    if sample_id not in indexed["data/train.jsonl"]:
        raise ValueError(f"{sample_id} is absent from the training partition")
    master = indexed["data/train.jsonl"][sample_id]
    conversation = indexed["instructions/train.jsonl"][sample_id]
    if [m["role"] for m in conversation["messages"]] != ["system", "user", "assistant"]:
        raise ValueError("Expected system, user and reference messages")
    prompt = [dict(m) for m in conversation["messages"][:2]]
    expected = {key: master[key] for key in ("resume_text", "job_description", "email_type", "tone")}
    if json.loads(prompt[1]["content"]) != expected:
        raise ValueError("The user input differs from its master record")
    return master, prompt, hashes
