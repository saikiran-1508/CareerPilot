# Phase 1.4 · Define the cleaned pilot schema

A schema describes what one application record can contain. Our input is the JSONL file from Phase 1.3. Each line is a complete record pairing a résumé with an opening and a draft email. [Open the cleaned pilot](../03-cleaning/pilot.cleaned.jsonl)

## 1. Inspect a real record

From the project root, run these commands in PowerShell.

```powershell
Set-Location .\phases\01-dataset\04-schema
python ..\03-cleaning\clean_pilot.py --check
$source = '..\03-cleaning\pilot.cleaned.jsonl'
$rows = @(Get-Content -LiteralPath $source -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$rows.Count
$rows[0].PSObject.Properties.Name
$rows[0] | Format-List sample_id, job_role, company_name, supported_facts, evidence_gap
```

Expect 30 rows. The first is Mira Sen's application for Graduate API Developer at Elm Quay, identified by `C01-J01`. All 30 records have the same 18 keys. Ten records contain JSON null in `evidence_gap`. The other twenty contain text. PowerShell displays null as a blank value. Use `$null -eq $rows[0].evidence_gap` to inspect it directly.

## 2. Trace the 18 fields in one application

All 18 keys are required. Each field is a JSON string except the evidence list and the nullable gap. Ordinary text fields must contain at least one visible, non-whitespace character. A record with an unexpected field fails validation, which helps catch misspellings when writing new records.

| Field | What to enter | Example or rule |
| --- | --- | --- |
| `sample_id` | Identifier for this application, combining the candidate and job IDs with a hyphen | `C01-J01`. Unique in the file. |
| `candidate_id` | Stable identifier for the person whose résumé is used | `C01`. The letter C followed by two digits. Mira uses this ID for all three applications. |
| `job_id` | Stable identifier for the vacancy | `J01`. The letter J followed by two digits. A repeated ID must describe the same opening. |
| `candidate_category` | Career stage assigned when the fictional profile was written | One of `fresher`, `junior`, `experienced` or `career_switcher`. Mira is a fresher. |
| `match_strength` | Author's assessment of how well the résumé supports the requirements of this opening | `strong`, `partial` or `weak`. It can change across one person's applications. |
| `resume_text` | Candidate's source profile including name, background and evidence sentences on their own lines | Mira's profile includes her degree, library API project and pytest work. Preserve the line breaks. |
| `job_description` | The posting used to generate the email | The Elm Quay posting asks for Python API development and automated testing. |
| `company_name` | Hiring employer as written in the posting | `Elm Quay`. Use the same spelling in the draft. |
| `job_role` | Advertised job title | `Graduate API Developer`. It appears in both the posting and the draft. |
| `email_type` | Kind of message the user requests | `direct_application` throughout this pilot. |
| `tone` | Writing style the user requests | `professional` throughout this pilot. |
| `email_subject` | The reference subject line for this application | `Graduate API Developer — Mira Sen`. A single nonblank line. |
| `email_body` | The reference email with greeting, paragraphs and sign-off | Mira asks to discuss testing a change to loan renewals. Limit the whole body to 150 whitespace-separated words. |
| `supported_facts` | A JSON array of distinct sentences selected from the résumé and used in the draft | At least one entry. For example, Mira's evidence includes “I wrote pytest cases for overdue returns and documented the endpoints.” |
| `evidence_gap` | A material job requirement that the résumé does not substantiate | JSON `null` for strong matches. Use nonblank text for partial and weak matches, such as `monthly reporting` for C01-J02. |
| `data_source` | Origin of the record | `CareerPilot fictional pilot v1` identifies the locally authored dataset. |
| `review_status` | Current editorial state of the reference | `draft_pending_human_review`. Passing validation leaves the draft awaiting review. |
| `split` | Dataset partition assigned to the record | `unassigned` for this snapshot. We will assign training, validation and test groups in a later phase. |

For later generation experiments, the writer receives the résumé, vacancy, email type and tone. The subject and body are reference outputs. Keep the reference outputs and review annotations out of the generation prompt so the experiment measures the model's own writing.

## 3. Translate those decisions into JSON Schema

Open [the v1 schema](pilot-record.v1.schema.json) alongside the table. Follow these steps to make the same design yourself.

1. Set the top-level `type` to `object`. The schema applies to one decoded JSONL line. A file of 30 examples runs through it 30 times.
2. Add all the field names to `properties` and `required`. Set `additionalProperties` to `false`. A missing `tone` and a misspelled `toon` will both be reported.
3. Use `type` and `pattern` for identifiers, `enum` for a fixed choice among multiple labels, and `const` for a field with one allowed value in this version. Put the reusable nonblank string rule in `$defs.text` and refer to it with `$ref`.
4. Define `supported_facts` as an `array` with string items, `minItems` of 1 and `uniqueItems` set to true. This catches a single string accidentally entered in place of a list, an empty list and duplicate evidence.
5. Define `evidence_gap` to accept text or null overall. Then apply `if`, `then` and `else` so that the match label determines which type is valid. For a strong match, enter the JSON literal `null` without quotes. The field still needs to be present.
6. Keep file-level checks in the validator. Two individually valid records can repeat a sample ID. A correctly typed evidence string can also describe something the candidate never said.

The contract is specific to the **cleaned pilot v1** stage. Its file name carries the version. A future milestone that adds approved drafts or split assignments should publish a compatible extension or a new contract and explain which files it accepts.

## 4. Install the validator and check the pilot

Run these commands in PowerShell from this lesson folder using your project Python environment.

```powershell
python -m pip install -r requirements.txt
python validate_pilot.py
```

Expected output:

```text
PASS: 30 records satisfy the cleaned pilot v1 contract.
```

The validator checks the schema against JSON Schema Draft 2020-12, reads the data one line at a time, and reports line numbers starting at 1. For each validly shaped record, it checks the composite ID, consistent candidate and job details across rows, the word limit, and the role and employer in the posting and body. Each selected fact must match a résumé line and occur verbatim in the body. Human review still assesses whether other sentences exaggerate the applicant's experience. [Read the validator](validate_pilot.py)

## 5. Break one rule and repair it

Mira's second application is a partial match. Use this PowerShell exercise to create a temporary one-record JSONL file. Only the temporary file receives the edits. Using UTF-8 without a byte-order mark keeps the example readable by the JSONL parser on Windows.

```powershell
$example = Get-Content -LiteralPath $source -Encoding utf8 | Select-Object -Skip 1 -First 1 | ConvertFrom-Json
$practice = [System.IO.Path]::GetTempFileName()
$encoding = [System.Text.UTF8Encoding]::new($false)
$gap = $example.evidence_gap
try {
    $example.evidence_gap = $null
    [System.IO.File]::WriteAllText($practice, ($example | ConvertTo-Json -Depth 5 -Compress), $encoding)
    python validate_pilot.py $practice
    $LASTEXITCODE

    $example.evidence_gap = $gap
    [System.IO.File]::WriteAllText($practice, ($example | ConvertTo-Json -Depth 5 -Compress), $encoding)
    python validate_pilot.py $practice
    $LASTEXITCODE
} finally {
    Remove-Item -LiteralPath $practice
}
```

The first run points to `line 1 $.evidence_gap` and exits with status 1. Line 1 is the first record in the temporary file. Restoring `monthly reporting` makes the one-record check pass with status 0. The generic validator accepts a valid subset, which is useful for diagnosing one example at a time.

## 6. Verify your schema

```powershell
python -m unittest -v test_schema
python validate_pilot.py ..\03-cleaning\pilot.cleaned.jsonl
```

The six tests cover the 30-record snapshot, conditional gaps, required fields, closed categories, evidence links, inconsistent IDs and malformed JSONL. [Inspect the examples used in the tests](test_schema.py)

**Check yourself.** Suppose a new row has the valid-looking ID `C01-J02` and `job_id` equal to `J03`. Which part catches the error? The schema accepts both strings individually. The validator recomputes `C01-J03` from the component IDs and reports the mismatch at `$.sample_id`.
