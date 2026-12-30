"""Check the saved pilot and print descriptive statistics. Uses standard Python."""
import json
from collections import Counter, defaultdict
from statistics import median

from build_pilot import HERE, build_records


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    rows = [json.loads(line) for line in (HERE / "pilot.jsonl").read_text(encoding="utf-8").splitlines()]
    check(rows == build_records(), "Saved data differs from the sources. Run build_pilot.py.")
    check(len(rows) == 30, "This pilot design expects 30 records.")
    for field in ("sample_id", "job_id", "job_description", "email_body"):
        check(len({row[field] for row in rows}) == len(rows), f"Duplicate {field}")
    required = ("resume_text", "job_description", "company_name", "job_role", "email_subject", "email_body")
    match_counts = defaultdict(Counter)
    categories = {}
    lengths = []
    for row in rows:
        sample = row["sample_id"]
        check(all(row[key].strip() for key in required), f"{sample}: blank required field")
        person = row["candidate_id"]
        categories[person] = row["candidate_category"]
        strength = row["match_strength"]
        match_counts[person][strength] += 1
        check(bool(row["evidence_gap"]) == (strength != "strong"), f"{sample}: check evidence gap")
        body = row["email_body"]
        check(row["company_name"] in body and row["job_role"] in body, f"{sample}: check addressee")
        check("{" not in body and "}" not in body, f"{sample}: unresolved placeholder")
        facts = row["supported_facts"]
        check(bool(facts) and all(f in row["resume_text"].splitlines() and f in body for f in facts),
              f"{sample}: check selected evidence")
        words = len(body.split())
        check(words <= 150, f"{sample}: over 150 words")
        lengths.append(words)
    design = {"fresher": 4, "junior": 3, "experienced": 2, "career_switcher": 1}
    check(Counter(categories.values()) == design, "Candidate category counts differ from the design.")
    check(all(counts == {"strong": 1, "partial": 1, "weak": 1} for counts in match_counts.values()),
          "Each candidate should have one case per match strength.")
    print(f"{len(rows)} examples | {len(categories)} candidates | {len({r['job_id'] for r in rows})} openings")
    for category in design:
        n = sum(r["candidate_category"] == category for r in rows)
        print(f"{category:16} {design[category]} candidates   {n:2} emails")
    print("Match counts:", dict(Counter(r["match_strength"] for r in rows)))
    roles = Counter(r["job_role"] for r in rows)
    print(f"Role coverage: {len(roles)} distinct titles; rows per title {min(roles.values())} to {max(roles.values())}")
    print(f"Email body words including greeting and sign-off: min {min(lengths)}, median {median(lengths)}, max {max(lengths)}")
    print("Missing required text fields: 0 | Duplicate reference bodies: 0")
    print("Cases with a recorded evidence gap:", sum(bool(r["evidence_gap"]) for r in rows))


if __name__ == "__main__":
    main()
