"""Build portable chat examples, or verify the saved output with --check."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from format_instruction import format_instruction

HERE = Path(__file__).resolve().parent
SCHEMA_DIR = HERE.parent / "04-schema"
sys.path.insert(0, str(SCHEMA_DIR))
from validate_pilot import DATA, SCHEMA, unique_properties, validate_file


def prepare_artifacts():
    # Validate before any writes, using the Phase 1.4 contract.
    count, errors = validate_file(DATA)
    if errors:
        raise ValueError("\n".join(errors))
    source = DATA.read_bytes()
    records = [json.loads(line, object_pairs_hook=unique_properties) for line in source.splitlines()]
    if len(records) != count:
        raise ValueError("Source count changed during validation")
    prompt_bytes = (HERE / "system_prompt.txt").read_bytes()
    prompt = prompt_bytes.decode("utf-8").strip()
    if not prompt:
        raise ValueError("The system prompt is empty")
    examples = [format_instruction(record, prompt) for record in records]
    output = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in examples).encode("utf-8")
    manifest = {
        "format_version": "careerpilot-instructions-v1",
        "source": "../03-cleaning/pilot.cleaned.jsonl",
        "source_sha256": sha256(source).hexdigest(),
        "schema_sha256": sha256(SCHEMA.read_bytes()).hexdigest(),
        "system_prompt_sha256": sha256(prompt_bytes).hexdigest(),
        "instruction_sha256": sha256(output).hexdigest(),
        "examples": len(examples),
        "candidates": len({r["candidate_id"] for r in examples}),
        "role_order": ["system", "user", "assistant"],
        "user_fields": ["resume_text", "job_description", "email_type", "tone"],
        "assistant_fields": ["subject", "body"],
        "review_counts": dict(sorted(Counter(r["review_status"] for r in examples).items())),
        "split_counts": dict(sorted(Counter(r["split"] for r in examples).items())),
        "tokenization": "deferred_until_model_selection",
    }
    audit = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    return {"instructions.jsonl": output, "manifest.json": audit}


def save_artifact(path, contents):
    with NamedTemporaryFile(dir=path.parent, delete=False) as staged:
        temporary = Path(staged.name)
        try:
            staged.write(contents)
        except OSError:
            staged.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify both outputs against current inputs")
    args = parser.parse_args()
    try:
        artifacts = prepare_artifacts()
        if args.check:
            for name, contents in artifacts.items():
                path = HERE / name
                if not path.exists() or path.read_bytes() != contents:
                    parser.exit(1, f"Rebuild required for {name}\n")
        else:
            for name, contents in artifacts.items():
                save_artifact(HERE / name, contents)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    count = json.loads(artifacts["manifest.json"])["examples"]
    print(f"PASS: {count} instruction examples {'verified' if args.check else 'built'}.")


if __name__ == "__main__":
    main()
