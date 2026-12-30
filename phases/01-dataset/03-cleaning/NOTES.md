# Phase 1.3 · Clean a working copy of the pilot

In this lesson you will read the saved Phase 1.2 examples, apply a small set of cleaning rules and measure their effects. Start from the committed JSONL so you can reproduce the experiment. [Phase 1.2 source](../02-pilot/pilot.jsonl)

## 1. Establish a baseline

From the project root, open PowerShell and run the following commands.

```powershell
Set-Location .\phases\01-dataset\03-cleaning
python ..\02-pilot\explore_pilot.py
$source = '..\02-pilot\pilot.jsonl'
$originalHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$originalHash
```

The source has 30 applications, 10 candidates and 30 openings. Ten strong matches have a JSON null in the evidence gap field. The authors used null here to mean that they recorded no gap for this opening. A candidate's experience can still be unknown. Keep the original marker and rely on the résumé for factual claims.

The SHA-256 of the source bytes used for this lesson was `ed2e489aebfd5f9f5497574ca3419871b70bc2744927abc74b713749856bfb74`. PowerShell may display it in uppercase.

## 2. Inspect one example before cleaning

Stay in the lesson folder for the rest of the commands. Each line in the file holds a complete application. Ask PowerShell to read the JSON so you can see the actual paragraphs, tabs and null values.

```powershell
$rows = Get-Content -LiteralPath $source -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ }
$eli = $rows | Where-Object sample_id -eq 'C04-J10'
$eli | Format-List sample_id, resume_text, email_subject, email_body, supported_facts
$rows | Group-Object candidate_id | Select-Object Name, Count
```

Look for Eli's C++ sensor project in the résumé, the evidence list and the email. Each occurrence must keep the plus signs. The blank line after the greeting separates paragraphs. Each candidate appears in three rows because they have three different openings.

## 3. Decide what to change

| What you see | Cleaning decision | Why |
| --- | --- | --- |
| Extra spaces, tabs or nonbreaking spaces in prose | Collapse runs to one ordinary space and trim line edges | Words remain readable and comparable |
| Windows or old-style line breaks | Convert to LF and keep at most one empty line between paragraphs | Résumé lines and email paragraphs retain their structure |
| A technology name such as C++, C# or .NET | Keep punctuation and capitalization | These characters identify the technology |
| A JSON null in evidence_gap | Preserve null | This is an intentional annotation for the ten strong matches |
| A required prose field that is absent or blank | Stop and identify the input line | Filling a blank résumé or employer would invent information |
| Two rows with the same ID and equal normalized fields | Keep the first and record the duplicate's source line | These rows describe the same application |
| Two versions of the same ID with different content | Stop for a decision | The application ID alone cannot tell us which version is correct |
| Two distinct IDs sharing an email body | Retain both and report the IDs for review | Reused writing can occur across different applications |

The rules apply to the supplied prose and evidence sentences. IDs, labels, factual numbers, review status and split assignment pass through as supplied. The checks cover exact duplicates after normalization. Judging whether two differently worded letters are too similar requires a separate review. [Read the text rules](cleaning_rules.py)

## 4. Create the working copy

```powershell
python clean_pilot.py
```

Expected output for the committed pilot:

```text
30 input rows | 30 clean rows | 0 rows reformatted | 0 duplicates removed
```

The script reads the Phase 1.2 file, normalizes a new record for each row, verifies that every selected fact still appears in the résumé and email, then reconciles duplicates. It writes two files beside the script. Rerunning it replaces these generated files. [Cleaner](clean_pilot.py) · [Working copy](pilot.cleaned.jsonl) · [Audit report](cleaning_report.json)

## 5. Interpret the numbers

```powershell
$report = Get-Content -Raw -LiteralPath cleaning_report.json | ConvertFrom-Json
$report.before
$report.after
$report.formatting_changes.Count
$report.removed_duplicate_rows.Count
$report.shared_bodies_to_review.Count
```

| Observation | Before | After |
| --- | ---: | ---: |
| Applications | 30 | 30 |
| Candidates | 10 | 10 |
| Openings | 30 | 30 |
| Strong / partial / weak examples | 10 / 10 / 10 | 10 / 10 / 10 |
| Intentional null evidence gaps | 10 | 10 |
| Drafts awaiting human review | 30 | 30 |
| Examples awaiting split assignment | 30 | 30 |

All three change lists are empty. The pilot was assembled from structured fictional records in Phase 1.2, and its whitespace already meets these rules. The output can therefore be byte-for-byte identical to the input.

## 6. Try cleaning a messy example

```powershell
python practice.py
```

The exercise copies Eli's record into memory. It adds a tab and trailing spaces to the subject, adds extra line breaks to the body, then supplies a second copy of the original record. The report lists two changed fields and identifies input line 2 as a duplicate. The code also checks that a second cleaning pass produces the same record. This property is called **idempotence**. [Inspect the exercise](practice.py)

**Try it yourself.** In Python from this folder, run the following example. Predict where the paragraph break will remain and which punctuation will survive.

```python
from cleaning_rules import normalize_text
s = "  C++\t sensor logger  \r\n\r\n\r\n  Compared  readings. "
print(repr(normalize_text(s)))
```

Expected result: `'C++ sensor logger\n\nCompared readings.'`

## 7. Verify the result

```powershell
python clean_pilot.py --check
python -m unittest -v test_cleaning
$originalHash -eq (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$originalHash -eq (Get-FileHash -LiteralPath pilot.cleaned.jsonl -Algorithm SHA256).Hash
```

The first command reconstructs both artifacts in memory and compares them with the saved files. The six tests exercise technical names, nulls, blank fields, duplicate conflicts, shared bodies and evidence links. The first hash comparison checks that your source stayed intact through the lesson. The second compares the working copy with the source. Both are `True` for this snapshot. A later dataset with real formatting corrections should have a different cleaned hash.

**Completion check.** Explain why Eli can appear in three applications, when the cleaner can discard a duplicate, and how to tell that the source stayed intact. The cleaned data is ready for Phase 1.4, where we define the dataset fields more formally.
