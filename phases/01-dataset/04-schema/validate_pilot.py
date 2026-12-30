"""Validate one JSON object per UTF-8 line against the cleaned pilot contract."""
import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
SCHEMA = HERE / "pilot-record.v1.schema.json"
DATA = HERE.parent / "03-cleaning" / "pilot.cleaned.jsonl"


def unique_properties(pairs):
    record = {}
    for key, value in pairs:
        if key in record:
            raise ValueError(f"repeated JSON property {key!r}")
        record[key] = value
    return record


def validate_file(path):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    errors = []
    lines = 0
    with path.open("rb") as source:
        for lines, raw_line in enumerate(source, start=1):
            try:
                row = json.loads(raw_line.decode("utf-8"), object_pairs_hook=unique_properties)
            except ValueError as exc:
                errors.append(f"line {lines}: invalid JSONL: {exc}")
                continue
            for error in validator.iter_errors(row):
                errors.append(f"line {lines} {error.json_path}: {error.message}")
    if lines == 0:
        errors.append("empty dataset")
    return lines, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DATA,
                        help="JSONL to check (defaults to the Phase 1.3 cleaned pilot)")
    args = parser.parse_args()
    try:
        count, errors = validate_file(args.path)
    except OSError as exc:
        parser.exit(1, f"{exc}\n")
    if errors:
        for message in errors:
            print(message, file=sys.stderr)
        return 1
    print(f"PASS: {count} records satisfy the cleaned pilot v1 contract.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
