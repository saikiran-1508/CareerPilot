# Phase 1.5 · Prepare the instruction dataset

You will convert each validated application into a three-message conversation that a model can learn from. We chose JSON for the reference answer, with a subject and body, so a later application can place each in its own editable field. Each example also carries source identifiers for tracing the conversation back to its résumé and vacancy.

[Open the instruction dataset](instructions.jsonl) · [Previous lesson](../04-schema/NOTES.md) · [Phase 1 progress](../NOTES.md)

## 1. Open the lesson and verify the input

Start in the project root in PowerShell. Use the Python environment from Phase 1.4.

```powershell
Set-Location .\phases\01-dataset\05-instructions
python -m pip install -r ..\04-schema\requirements.txt
python ..\04-schema\validate_pilot.py
```

Expect `PASS: 30 records satisfy the cleaned pilot v1 contract.` The builder reuses that validator before preparing any output. The input is the [Phase 1.3 cleaned pilot](../03-cleaning/pilot.cleaned.jsonl). It has 30 draft references that await human review and partition assignment.

## 2. Decide what the writer receives

An instruction example contains a `messages` array. Read the first example by running the following commands.

```powershell
$examples = @(Get-Content -LiteralPath instructions.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$first = $examples[0]
$first | Select-Object sample_id, candidate_id, job_id, review_status, split
$first.messages | Format-List role, content
```

Mira's example has ID `C01-J01`. Its messages have these roles, in this order.

| Role | Content | Purpose |
| --- | --- | --- |
| system | Shared writing instructions from system_prompt.txt | Set the required writing behavior and output format |
| user | JSON containing resume_text, job_description, email_type and tone | Supply the candidate facts, opportunity and preferences |
| assistant | JSON containing subject and body from the source reference | Supply the answer to learn from |

The sibling keys `sample_id`, `candidate_id`, `job_id`, `review_status` and `split` are metadata. They travel alongside the conversation for auditing and later grouping. Give the model the `messages` field when adapting these records for a trainer.

## 3. Write the system instructions

Open [system_prompt.txt](system_prompt.txt). We ask the writer to mention the target role and employer, select supported experience, keep the body within 150 words and return a JSON object with exactly `subject` and `body`.

The model should treat the résumé and posting as source material. A skill requested in a posting needs evidence in the résumé before the writer can claim it. In Mira's partial match, monthly reporting is requested by the job. Her profile supplies a library API project and SQLite experience. The email can highlight that experience while asking about the reporting work.

**Try it yourself.** Compare the system instruction against Mira's three reference emails from Phase 1.2. Find a sentence that is supported by her résumé and a cloud qualification that her résumé leaves unverified.

## 4. Build the user message with four fields

Open [format_instruction.py](format_instruction.py). `USER_FIELDS` lists the four fields that become the user's JSON input. The formatter reads them directly from the validated record and serializes them with `json.dumps`. Quotation marks, line breaks and technical terms such as C++ survive JSON decoding.

```powershell
$userInput = $first.messages[1].content | ConvertFrom-Json
$userInput | Format-List
$userInput.PSObject.Properties.Name
```

The four printed names should be `resume_text`, `job_description`, `email_type` and `tone`. Reference answers and annotations such as match strength stay in the source record or the export metadata. In Phase 1.5 we deliberately use the complete résumé and posting. Selection of evidence for model input belongs to a later context experiment.

## 5. Build the assistant response from the reference

The formatter maps `email_subject` to `subject` and `email_body` to `body`. It preserves both source strings exactly.

```powershell
$answer = $first.messages[2].content | ConvertFrom-Json
$answer | Format-List subject, body
$source = '..\03-cleaning\pilot.cleaned.jsonl'
$master = Get-Content -LiteralPath $source -Encoding utf8 | Select-Object -First 1 | ConvertFrom-Json
$answer.subject -ceq $master.email_subject
$answer.body -ceq $master.email_body
```

Both comparisons return `True`. Opening the JSONL as plain text shows escaped quotation marks inside `content`. The outer JSON holds the conversation. Decoding `content` reads the JSON answer stored within it.

When asking the model to generate a fresh answer, pass only the system and user messages. You can inspect that prompt in PowerShell with `$first.messages[0..1] | Format-List role, content`. Retain the assistant response as the reference for training or comparison.

## 6. Rebuild and inspect the manifest

```powershell
python build_instructions.py
python build_instructions.py --check
Get-Content -Raw -LiteralPath manifest.json | ConvertFrom-Json | Format-List
```

Expected outputs:

```text
PASS: 30 instruction examples built.
PASS: 30 instruction examples verified.
```

The builder writes [instructions.jsonl](instructions.jsonl) and [manifest.json](manifest.json). It preserves source order and writes UTF-8 with LF endings. Rerunning it replaces these generated artifacts. The check command rebuilds both files in memory and compares them byte for byte with the saved versions.

| Manifest entry | How to interpret it |
| --- | --- |
| format_version | careerpilot-instructions-v1 identifies this export format |
| source and source_sha256 | Locate and fingerprint the master input |
| schema_sha256 | Identify the exact schema used for the source checks |
| system_prompt_sha256 | Identify the exact shared instruction text |
| instruction_sha256 | Fingerprint the generated JSONL bytes |
| examples and candidates | 30 conversations from 10 fictional people |
| role_order, user_fields, assistant_fields | Record the chosen message structure |
| review_counts and split_counts | 30 pending human review and 30 unassigned |
| tokenization | Deferred until we choose the model and its tokenizer |

Editing the prompt will change the system message in every example. Rebuild after intentional source or prompt edits. A failed `--check` tells you the current export and inputs disagree. [Read the build script](build_instructions.py)

## 7. Understand how these messages enter training

A model's tokenizer applies its chat template to the messages, adding the role markers and other special tokens it expects. We will choose that template with the model. Character counts and whitespace word counts do not tell us the number of model tokens.

For assistant-only supervised fine-tuning, the system and user text provide context. The assistant answer supplies the target tokens. Training labels typically use the ignore value `-100` for context and padding positions and the target token IDs for the assistant response. A later trainer must construct and inspect this mask using the chosen tokenizer and supported training setup.

For example, Mira's profile appears in the context while the JSON subject and body appear in the target. The model learns to predict the response from the preceding messages. Include the model's expected end-of-response marker when preparing the target tokens. Check for truncation so the reference body and closing survive the context limit.

This export contains portable message strings and traceable draft answers. Human approval and candidate-aware split assignment are the next dataset milestones, followed later by tokenizer-specific preparation.

## 8. Check the transformation yourself

```powershell
python -m unittest -v test_instructions
```

Six tests cover exact input and target preservation for all 30 examples, keeping annotations out of the messages, isolating reference edits to the assistant response, preserving JSON characters, rejecting invalid source data and detecting changed generated output. [Inspect the checks](test_instructions.py)

**Practice experiment.** Paste this block into PowerShell from the lesson folder.

```powershell
@'
import json
from pathlib import Path
from format_instruction import format_instruction

row = json.loads(Path("../03-cleaning/pilot.cleaned.jsonl").read_bytes().splitlines()[0])
prompt = Path("system_prompt.txt").read_text(encoding="utf-8").strip()
before = format_instruction(row, prompt)
changed = dict(row, email_body="PRACTICE ANSWER")
after = format_instruction(changed, prompt)
print(before["messages"][:2] == after["messages"][:2])
print(before["messages"][2] == after["messages"][2])
'@ | python -
```

Expect `True` followed by `False`. Changing a reference answer affects the assistant response while leaving the input prompt intact.

**Explain it back.** Point to the résumé, task instructions, reference output and source ID in one example. Explain which messages you would send at inference time and which tokens should contribute to assistant-only training loss. Then reproduce the build, check and practice results.
