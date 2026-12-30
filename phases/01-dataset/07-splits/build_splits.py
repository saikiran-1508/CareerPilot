"""Build candidate-disjoint master and instruction sets; use --check to verify them."""
import argparse
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "06-review"))
from build_review import jsonl_bytes, prepare_artifacts as reviewed_artifacts, require
from build_instructions import save_artifact
from format_instruction import format_instruction
from validate_pilot import unique_properties

REVIEW_DIR = HERE.parent / "06-review"
SPLITS = ("train", "validation", "test")
NEAR_THRESHOLD = 0.85


def assign_groups(records, assignments):
    require(set(assignments) == set(SPLITS), "Plan must contain train, validation and test")
    membership = {}
    for split in SPLITS:
        candidates = assignments[split]
        require(isinstance(candidates, list) and bool(candidates), f"{split}: expected a nonempty candidate list")
        for candidate in candidates:
            require(isinstance(candidate, str), f"{split}: expected candidate IDs as strings")
            require(candidate not in membership, f"Candidate {candidate} assigned more than once")
            membership[candidate] = split
    require(set(membership) == {r["candidate_id"] for r in records},
            "Plan must cover the exact source candidate IDs")
    groups = {split: [] for split in SPLITS}
    for row in records:
        split = membership[row["candidate_id"]]
        groups[split].append(dict(row, split=split))
    return groups


def normalize(text):
    return " ".join(text.casefold().split())


def check_overlap(groups):
    # Whitespace and capitalization variants should also be caught.
    fields = ("sample_id", "candidate_id", "job_id", "resume_text", "job_description", "email_body")
    for field in fields:
        owners = {}
        for split in SPLITS:
            for row in groups[split]:
                key = normalize(row[field])
                previous = owners.setdefault(key, split)
                require(previous == split, f"Cross-split overlap in {field}: {row['sample_id']}")
    scan = {}
    for field in ("job_description", "email_body"):
        maximum = 0.0
        closest = None
        comparisons = 0
        for left, right in combinations(SPLITS, 2):
            for a in groups[left]:
                for b in groups[right]:
                    comparisons += 1
                    similarity = SequenceMatcher(None, normalize(a[field]), normalize(b[field]),
                                                 autojunk=False).ratio()
                    if similarity > maximum:
                        maximum, closest = similarity, [a["sample_id"], b["sample_id"]]
                    require(similarity < NEAR_THRESHOLD,
                            f"Near-duplicate {field} across splits: {a['sample_id']} and {b['sample_id']}")
        scan[field] = {"comparisons": comparisons, "max_similarity": round(maximum, 6),
                       "closest_samples": closest, "pairs_at_or_above_threshold": 0}
    return {"normalized_exact_overlap": dict.fromkeys(fields, 0),
            "near_duplicate_method": "SequenceMatcher on casefolded, whitespace-normalized text; autojunk=False",
            "near_duplicate_threshold": NEAR_THRESHOLD, "near_duplicate_scan": scan}


def prepare_artifacts():
    # Refuse to partition a saved review that no longer matches its ledger or sources.
    for name, expected in reviewed_artifacts().items():
        require((REVIEW_DIR / name).read_bytes() == expected, f"Rebuild the Phase 1.6 artifact {name}")
    source = (REVIEW_DIR / "pilot.reviewed.jsonl").read_bytes()
    records = [json.loads(line, object_pairs_hook=unique_properties) for line in source.splitlines()]
    plan_bytes = (HERE / "split_plan.json").read_bytes()
    plan = json.loads(plan_bytes, object_pairs_hook=unique_properties)
    require(plan["group_by"] == "candidate_id", "The plan must group by candidate_id")
    groups = assign_groups(records, plan["assignments"])
    overlap = check_overlap(groups)

    schema_bytes = (HERE / "split-record.v1.schema.json").read_bytes()
    schema = json.loads(schema_bytes)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    prompt_bytes = (HERE.parent / "05-instructions" / "system_prompt.txt").read_bytes()
    prompt = prompt_bytes.decode("utf-8").strip()
    require(bool(prompt), "The system prompt is empty")
    artifacts = {}
    summaries = {}
    for split, rows in groups.items():
        for row in rows:
            errors = list(validator.iter_errors(row))
            require(not errors, f"{row['sample_id']}: " + "; ".join(e.message for e in errors))
        artifacts[f"data/{split}.jsonl"] = jsonl_bytes(rows)
        artifacts[f"instructions/{split}.jsonl"] = jsonl_bytes(
            [format_instruction(row, prompt) for row in rows])
        candidates = {r["candidate_id"]: r["candidate_category"] for r in rows}
        summaries[split] = {
            "candidates": sorted(candidates), "candidate_count": len(candidates), "examples": len(rows),
            "candidate_categories": dict(sorted(Counter(candidates.values()).items())),
            "match_counts": dict(sorted(Counter(r["match_strength"] for r in rows).items())),
            "review_counts": dict(sorted(Counter(r["review_status"] for r in rows).items())),
        }
    report = {
        "version": plan["version"],
        "allocation_method": plan["allocation_method"],
        "source": "../06-review/pilot.reviewed.jsonl",
        "source_sha256": sha256(source).hexdigest(),
        "source_review_report_sha256": sha256((REVIEW_DIR / "review_report.json").read_bytes()).hexdigest(),
        "plan_sha256": sha256(plan_bytes).hexdigest(),
        "schema_sha256": sha256(schema_bytes).hexdigest(),
        "system_prompt_sha256": sha256(prompt_bytes).hexdigest(),
        "human_approval": "pending",
        "splits": summaries,
        "overlap_checks": overlap,
        "output_sha256": {name: sha256(data).hexdigest() for name, data in artifacts.items()},
    }
    artifacts["split_report.json"] = (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify saved files against the candidate plan")
    args = parser.parse_args()
    try:
        artifacts = prepare_artifacts()
        for name, contents in artifacts.items():
            path = HERE / name
            if args.check:
                require(path.exists() and path.read_bytes() == contents, f"Rebuild required for {name}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                save_artifact(path, contents)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"{exc}\n")
    report = json.loads(artifacts["split_report.json"])
    for split in SPLITS:
        summary = report["splits"][split]
        print(f"{split}: {summary['candidate_count']} candidates | {summary['examples']} examples")
    print("PASS: candidate grouping and overlap checks passed. Human approval pending.")


if __name__ == "__main__":
    main()
