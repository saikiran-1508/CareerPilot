"""Try a formatting error and a duplicate in memory using a real pilot example."""
from copy import deepcopy
import json

from clean_pilot import SOURCE, clean_records


def main():
    records = [json.loads(line) for line in SOURCE.read_bytes().splitlines()]
    original = next(row for row in records if "C++" in row["resume_text"] and
                    "C++" in row["email_body"])
    messy = deepcopy(original)
    messy["email_subject"] = "\t" + original["email_subject"] + "  "
    messy["email_body"] = original["email_body"].replace("\n\n", "\r\n\r\n\r\n")
    cleaned, report = clean_records([messy, original])
    assert cleaned == [original]
    assert clean_records(cleaned)[0] == cleaned
    print("Sample:", original["sample_id"])
    print("Before:", repr(messy["email_subject"]))
    print("After: ", repr(cleaned[0]["email_subject"]))
    print("Changed fields:", report["formatting_changes"][0]["fields"])
    print("Input rows: 2 | Retained: 1 | Removed line:", report["removed_duplicate_rows"][0]["line"])
    print("C++ spelling, evidence sentences and original paragraph layout verified.")


if __name__ == "__main__":
    main()
