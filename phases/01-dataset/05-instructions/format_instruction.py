"""Format one validated application as portable chat messages."""
import json

USER_FIELDS = ("resume_text", "job_description", "email_type", "tone")
METADATA_FIELDS = ("sample_id", "candidate_id", "job_id", "review_status", "split")


def format_instruction(record, system_prompt):
    user_input = {key: record[key] for key in USER_FIELDS}
    reference = {"subject": record["email_subject"], "body": record["email_body"]}
    return {
        **{key: record[key] for key in METADATA_FIELDS},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": json.dumps(user_input, ensure_ascii=False)},
            {"role": "assistant", "content": json.dumps(reference, ensure_ascii=False)},
        ],
    }
