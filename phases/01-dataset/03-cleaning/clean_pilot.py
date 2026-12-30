"""Clean the Phase 1.2 snapshot. Run with --check to verify the saved artifacts."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from cleaning_rules import normalize_record

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "02-pilot" / "pilot.jsonl"


def profile(rows):
    counts = Counter(row["match_strength"] for row in rows)
    return {
        "records": len(rows),
        "candidates": len({r["candidate_id"] for r in rows}),
        "jobs": len({r["job_id"] for r in rows}),
        "match_counts": dict(sorted(counts.items())),
        "null_evidence_gaps": sum(r["evidence_gap"] is None for r in rows),
        "pending_review": sum(r["review_status"] == "draft_pending_human_review" for r in rows),
        "unassigned": sum(r["split"] == "unassigned" for r in rows),
    }


def clean_records(rows):
    if not rows:
        raise ValueError("Empty input")
    by_id = {}
    changes, duplicates = [], []
    body_ids = defaultdict(list)
    for line, original in enumerate(rows, start=1):
        try:
            row = normalize_record(original)
            sample = row["sample_id"]
            if not isinstance(sample, str) or not sample.strip():
                raise ValueError("Missing sample ID")
            if any(f not in row["resume_text"].splitlines() or f not in row["email_body"]
                   for f in row["supported_facts"]):
                raise ValueError(f"{sample} has a broken evidence link")
            changed = [key for key in original if row[key] != original[key]]
            if changed:
                changes.append({"line": line, "sample_id": sample, "fields": changed})
            if sample in by_id:
                if by_id[sample] != row:
                    raise ValueError(f"Conflicting records for {sample}")
                duplicates.append({"line": line, "sample_id": sample})
                continue
            by_id[sample] = row
            body_ids[row["email_body"]].append(sample)
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError(f"Input line {line}: {exc}") from exc
    cleaned = list(by_id.values())
    report = {
        "before": profile(rows),
        "after": profile(cleaned),
        "formatting_changes": changes,
        "removed_duplicate_rows": duplicates,
        "shared_bodies_to_review": [ids for ids in body_ids.values() if len(ids) > 1],
    }
    return cleaned, report


def replace_file(path, data):
    # Stage the complete file beside its destination before replacing it.
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        staged = Path(tmp.name)
        try:
            tmp.write(data)
        except OSError:
            tmp.close()
            staged.unlink(missing_ok=True)
            raise
    try:
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare both saved files with a fresh run")
    args = parser.parse_args()
    source = SOURCE.read_bytes()
    rows = []
    for number, line in enumerate(source.splitlines(), 1):
        try:
            row = json.loads(line.decode("utf-8"))
        except (ValueError, UnicodeError) as exc:
            raise SystemExit(f"Invalid JSONL at input line {number}: {exc}") from exc
        if not isinstance(row, dict):
            raise SystemExit(f"Expected a JSON object at input line {number}")
        rows.append(row)
    cleaned, report = clean_records(rows)
    output = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in cleaned).encode("utf-8")
    report["source_sha256"] = sha256(source).hexdigest()
    report["cleaned_sha256"] = sha256(output).hexdigest()
    audit = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    for name, data in [("pilot.cleaned.jsonl", output), ("cleaning_report.json", audit)]:
        path = HERE / name
        if args.check:
            if not path.exists() or path.read_bytes() != data:
                raise SystemExit(f"Rebuild required for {name}")
        else:
            replace_file(path, data)
    print(f"{len(rows)} input rows | {len(cleaned)} clean rows | "
          f"{len(report['formatting_changes'])} rows reformatted | "
          f"{len(report['removed_duplicate_rows'])} duplicates removed")


if __name__ == "__main__":
    main()
