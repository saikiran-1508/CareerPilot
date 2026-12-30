"""Whitespace rules for the prose fields in the CareerPilot pilot."""
import re

PROSE = ("resume_text", "job_description", "company_name", "job_role",
         "email_subject", "email_body", "evidence_gap")


def normalize_text(text):
    """Normalize prose spacing while keeping paragraph boundaries and punctuation."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t\u00a0]+", " ", line).strip(" ") for line in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n")


def normalize_record(record):
    cleaned = record.copy()
    for field in PROSE:
        value = record[field]
        if field == "evidence_gap" and value is None:
            continue
        if not isinstance(value, str):
            raise ValueError(f"Expected text in {field}")
        cleaned[field] = normalize_text(value)
        if not cleaned[field]:
            raise ValueError(f"Blank {field} requires review")
    facts = record["supported_facts"]
    if not isinstance(facts, list) or not facts or any(not isinstance(f, str) for f in facts):
        raise ValueError("Expected a nonempty list of evidence sentences")
    cleaned["supported_facts"] = [normalize_text(f) for f in facts]
    if any(not fact for fact in cleaned["supported_facts"]):
        raise ValueError("Blank evidence sentence requires review")
    return cleaned
