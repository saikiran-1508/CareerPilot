"""Check output format and visible constraints without repairing the generation."""
import json


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field {key!r}")
        result[key] = value
    return result


def assess_output(text, master):
    result = {"valid_json": False, "valid_email_object": False, "body_words": None,
              "issues": [], "parsed": None, "factual_review": "pending"}
    try:
        parsed = json.loads(text, object_pairs_hook=unique_keys)
    except ValueError as exc:
        result["issues"].append(f"JSON parsing failed: {exc}")
        return result
    result["valid_json"] = True
    result["parsed"] = parsed
    if (not isinstance(parsed, dict) or set(parsed) != {"subject", "body"} or
            any(not isinstance(parsed[k], str) or not parsed[k].strip() for k in ("subject", "body"))):
        result["issues"].append("Expected exactly two nonblank string fields: subject and body")
        return result
    result["valid_email_object"] = True
    if "\n" in parsed["subject"] or "\r" in parsed["subject"]:
        result["issues"].append("Subject contains a line break")
    body = parsed["body"]
    result["body_words"] = len(body.split())
    if result["body_words"] > 150:
        result["issues"].append("Body exceeds 150 words")
    for field in ("company_name", "job_role"):
        if master[field].casefold() not in body.casefold():
            result["issues"].append(f"Body omits the exact {field}")
    if master["resume_text"].splitlines()[0].casefold() not in body.casefold():
        result["issues"].append("Body omits the candidate name")
    return result
