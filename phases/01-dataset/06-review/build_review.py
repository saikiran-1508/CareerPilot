"""Apply the recorded AI editorial review and regenerate the instruction examples."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "05-instructions"))
from build_instructions import save_artifact
from format_instruction import format_instruction
from validate_pilot import DATA, unique_properties, validate_file

CHECKS = ("factual_support", "employer_and_role", "professional_tone",
          "clear_next_action", "conciseness")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def apply_review(records, ledger):
    reviews = {entry["sample_id"]: entry for entry in ledger}
    require(len(reviews) == len(ledger), "Duplicate sample ID in review ledger")
    require(set(reviews) == {r["sample_id"] for r in records}, "Ledger must cover the exact source IDs")
    reviewed = []
    for original in records:
        sample = original["sample_id"]
        entry = reviews[sample]
        fingerprint = sha256((original["email_subject"] + "\n" + original["email_body"]).encode("utf-8")).hexdigest()
        require(entry["source_email_sha256"] == fingerprint, f"{sample}: review predates the current email")
        source_record = json.dumps(original, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        require(entry["source_record_sha256"] == sha256(source_record.encode("utf-8")).hexdigest(),
                f"{sample}: review predates the current source record")
        require(entry["reviewer"] == "Codex AI assistant" and
                entry["review_status"] == "ai_reviewed_pending_human", f"{sample}: check reviewer attribution")
        require(entry["selected_resume_evidence"] == original["supported_facts"],
                f"{sample}: review evidence differs from source")
        require(entry["evidence_gap"] == original["evidence_gap"], f"{sample}: review gap differs from source")
        require(entry["final_checks"] == dict.fromkeys(CHECKS, "pass"), f"{sample}: unresolved quality check")
        expected_decision = "revise" if entry["findings"] else "retain"
        require(entry["decision"] == expected_decision, f"{sample}: decision disagrees with findings")
        row = original.copy()
        for finding in entry["findings"]:
            field, before, after = finding["field"], finding["before"], finding["after"]
            require(field in ("email_subject", "email_body"), f"{sample}: unsupported edit field")
            require(isinstance(before, str) and bool(before) and
                    isinstance(after, str) and bool(after.strip()) and before != after,
                    f"{sample}: invalid replacement")
            require(row[field].count(before) == 1, f"{sample}: edit must match exactly once")
            require(bool(finding["reason"].strip()), f"{sample}: edit requires a reason")
            row[field] = row[field].replace(before, after, 1)
        reviewed.append(row)
    return reviewed


def jsonl_bytes(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8")


def prepare_artifacts():
    _, errors = validate_file(DATA)
    require(not errors, "\n".join(errors))
    source = DATA.read_bytes()
    records = [json.loads(line, object_pairs_hook=unique_properties) for line in source.splitlines()]
    ledger_bytes = (HERE / "review_ledger.json").read_bytes()
    ledger = json.loads(ledger_bytes, object_pairs_hook=unique_properties)
    reviewed = apply_review(records, ledger)
    output = jsonl_bytes(reviewed)
    with TemporaryDirectory() as directory:
        path = Path(directory) / "reviewed.jsonl"
        path.write_bytes(output)
        _, errors = validate_file(path)
    require(not errors, "\n".join(errors))

    prompt_bytes = (HERE.parent / "05-instructions" / "system_prompt.txt").read_bytes()
    prompt = prompt_bytes.decode("utf-8").strip()
    require(bool(prompt), "The system prompt is empty")
    instructions = jsonl_bytes([format_instruction(row, prompt) for row in reviewed])
    report = {
        "review_pass": "careerpilot-ai-editorial-review-v1",
        "reviewer": "Codex AI assistant",
        "source": "../03-cleaning/pilot.cleaned.jsonl",
        "source_sha256": sha256(source).hexdigest(),
        "ledger_sha256": sha256(ledger_bytes).hexdigest(),
        "rubric_sha256": sha256((HERE / "rubric.md").read_bytes()).hexdigest(),
        "system_prompt_sha256": sha256(prompt_bytes).hexdigest(),
        "reviewed_sha256": sha256(output).hexdigest(),
        "instructions_sha256": sha256(instructions).hexdigest(),
        "examples": len(records),
        "decisions": dict(sorted(Counter(e["decision"] for e in ledger).items())),
        "finding_types": dict(sorted(Counter(f["kind"] for e in ledger for f in e["findings"]).items())),
        "human_approval": "pending",
        "review_status_counts": dict(Counter(r["review_status"] for r in reviewed)),
        "split_counts": dict(Counter(r["split"] for r in reviewed)),
        "scope": "Source-relative factual and editorial review by one AI reviewer",
    }
    return {
        "pilot.reviewed.jsonl": output,
        "instructions.reviewed.jsonl": instructions,
        "review_report.json": (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify saved artifacts against the review ledger")
    args = parser.parse_args()
    try:
        artifacts = prepare_artifacts()
        if args.check:
            for name, data in artifacts.items():
                path = HERE / name
                require(path.exists() and path.read_bytes() == data, f"Rebuild required for {name}")
        else:
            for name, data in artifacts.items():
                save_artifact(HERE / name, data)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"{exc}\n")
    report = json.loads(artifacts["review_report.json"])
    print(f"PASS: {report['examples']} AI-reviewed examples; "
          f"{report['decisions'].get('revise', 0)} revised; "
          f"{report['decisions'].get('retain', 0)} retained. Human approval pending.")


if __name__ == "__main__":
    main()
