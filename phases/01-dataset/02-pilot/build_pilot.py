"""Build one self-contained JSONL record per fictional application."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_index(filename, key):
    rows = json.loads((HERE / filename).read_text(encoding="utf-8"))
    index = {row[key]: row for row in rows}
    if len(index) != len(rows):
        raise ValueError(f"Repeated {key} in {filename}")
    return index


def build_records():
    candidates = load_index("candidates.json", "candidate_id")
    jobs = load_index("jobs.json", "job_id")
    drafts = load_index("drafts.json", "job_id")
    if jobs.keys() != drafts.keys():
        raise ValueError("Every job needs one draft with the same job_id.")
    records = []
    for job_id, job in jobs.items():
        person = candidates[job["candidate_id"]]
        evidence = []
        for number in job["evidence_indices"]:
            if not 1 <= number <= len(person["facts"]):
                raise ValueError(f"Unknown fact {number} for {job_id}")
            evidence.append(person["facts"][number - 1])
        draft = drafts[job_id]
        company, role = job["company"], job["role"]
        opening = draft["opening"].format(company=company, role=role)
        paragraphs = ["Dear Hiring Team,", opening, " ".join(evidence),
                      draft["closing"], f"Best regards,\n{person['name']}"]
        records.append({
            "sample_id": f"{person['candidate_id']}-{job_id}",
            "candidate_id": person["candidate_id"], "job_id": job_id,
            "candidate_category": person["category"], "match_strength": job["match_strength"],
            "resume_text": "\n".join([person["name"], person["background"], *person["facts"]]),
            "job_description": f"{role} at {company}. {job['work']} Required experience includes {job['required']}.",
            "company_name": company, "job_role": role,
            "email_type": "direct_application",
            "tone": "professional", "email_subject": f"{role} — {person['name']}",
            "email_body": "\n\n".join(paragraphs), "supported_facts": evidence,
            "evidence_gap": job["evidence_gap"], "data_source": "CareerPilot fictional pilot v1",
            "review_status": "draft_pending_human_review", "split": "unassigned",
        })
    return records


if __name__ == "__main__":
    records = build_records()
    output = HERE / "pilot.jsonl"
    lines = (json.dumps(row, ensure_ascii=False) for row in records)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {len(records)} records to {output.name}")
