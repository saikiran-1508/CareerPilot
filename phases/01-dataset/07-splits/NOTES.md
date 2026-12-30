# Phase 1.7 · Split by candidate

The reviewed pilot has ten candidates, each with three job applications. We assign whole candidates to train, validation and test, then export matching master records and instruction conversations. Each person belongs to exactly one partition.

[Assignment plan](split_plan.json) · [Split report](split_report.json) · [Previous lesson](../06-review/NOTES.md) · [Phase 1 progress](../NOTES.md)

## 1. Check the reviewed input

From the project root, run these commands in PowerShell. Use your project Python environment with the Phase 1.4 dependencies.

```powershell
Set-Location .\phases\01-dataset\07-splits
python -m pip install -r ..\04-schema\requirements.txt
python ..\06-review\build_review.py --check
$source = '..\06-review\pilot.reviewed.jsonl'
$originalHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$rows = @(Get-Content -LiteralPath $source -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$rows | Group-Object candidate_id | Select-Object Name, Count
```

Expect ten candidate groups of three applications each. The builder verifies that the Phase 1.6 outputs still match their review ledger and source records before splitting.

The reviewed drafts have an AI review and await human approval. Their review status carries forward into every partition.

## 2. Decide what each partition does

| Partition | Role in future experiments |
| --- | --- |
| train | Supplies fine-tuning examples and demonstrations for few-shot prompts |
| validation | Helps select prompts, training settings and model checkpoints |
| test | Measures the selected configuration after development choices are fixed |

Suppose Mira's developer application entered training and her cloud application entered testing. The model could see Mira's résumé during training even though the job is different. Grouping by `candidate_id` keeps all three of her applications together.

All 30 examples were written and reviewed before this split. These partitions reserve examples for future project experiments. The AI author has already seen the source material while creating and reviewing it.

## 3. Choose the pilot proportions

We chose **60% train, 20% validation and 20% test** to leave two people in each holdout group. With three examples per person, this gives 18 training examples and six examples in each holdout.

| Split | Candidate IDs | Candidates | Emails |
| --- | --- | ---: | ---: |
| train | C01, C02, C05, C06, C08, C10 | 6 | 18 |
| validation | C03, C09 | 2 | 6 |
| test | C04, C07 | 2 | 6 |

The explicit membership in `split_plan.json` makes the allocation reproducible. The same plan and source produce the same outputs on every run. There is no random shuffle or seed to regenerate.

The training group contains two freshers, two juniors, one experienced professional and one career switcher. Validation contains a fresher and an experienced professional. Test contains a fresher and a junior. With only one career switcher and two experienced candidates, this pilot cannot represent every career category in all three partitions.

Each candidate brings one strong, one partial and one weak match. Training therefore has six examples of each match strength, while validation and test have two of each.

## 4. Read the plan and the partition schema

```powershell
Get-Content -Raw -LiteralPath split_plan.json -Encoding utf8 | ConvertFrom-Json | Format-List
Get-Content -Raw -LiteralPath split-record.v1.schema.json -Encoding utf8 | ConvertFrom-Json | Select-Object title, required
```

The [plan](split_plan.json) lists every candidate exactly once. The builder reports an error if the plan repeats a person, misses a source candidate, adds an unknown ID, or leaves a partition empty.

The [partition schema](split-record.v1.schema.json) carries forward all 18 fields from Phase 1.4. Its `split` field accepts `train`, `validation` or `test`. The title identifies this stage. The cleaned-pilot schema remains the contract for the earlier unassigned snapshot.

## 5. Build both kinds of files

```powershell
python build_splits.py
python build_splits.py --check
```

Both commands should print:

```text
train: 6 candidates | 18 examples
validation: 2 candidates | 6 examples
test: 2 candidates | 6 examples
PASS: candidate grouping and overlap checks passed. Human approval pending.
```

The [builder](build_splits.py) copies each reviewed record into its candidate's group and sets its `split` field. It validates these records against the partition schema and uses the Phase 1.5 formatter to build the matching conversations.

| Output | Contents |
| --- | --- |
| [data/train.jsonl](data/train.jsonl) | 18 master records for training candidates |
| [data/validation.jsonl](data/validation.jsonl) | 6 master records for validation candidates |
| [data/test.jsonl](data/test.jsonl) | 6 master records for test candidates |
| [instructions/train.jsonl](instructions/train.jsonl) | Training conversations aligned with the master records |
| [instructions/validation.jsonl](instructions/validation.jsonl) | Validation conversations |
| [instructions/test.jsonl](instructions/test.jsonl) | Test conversations |
| [split_report.json](split_report.json) | Membership, category coverage, overlap checks and file fingerprints |

The build replaces these generated files. Make an intentional membership change in the plan, then rebuild all outputs together. Keep development choices independent of test scores. Human review status stays `draft_pending_human_review` throughout.

## 6. Inspect candidate membership yourself

```powershell
$train = @(Get-Content -LiteralPath data/train.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$validation = @(Get-Content -LiteralPath data/validation.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$test = @(Get-Content -LiteralPath data/test.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$trainIds = @($train.candidate_id | Sort-Object -Unique)
$validationIds = @($validation.candidate_id | Sort-Object -Unique)
$testIds = @($test.candidate_id | Sort-Object -Unique)
$trainIds | Where-Object { $_ -in $validationIds -or $_ -in $testIds }
$validationIds | Where-Object { $_ -in $testIds }
$train | Group-Object match_strength | Select-Object Name, Count
$originalHash -eq (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
```

The two overlap queries should produce no rows. The match-strength groups each contain six records, and the hash comparison returns `True`.

To verify the instruction mapping, inspect a training example. Its metadata split must match the file, and its assistant answer must match the reviewed master.

```powershell
$chats = @(Get-Content -LiteralPath instructions/train.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$chat = $chats | Where-Object sample_id -eq $train[0].sample_id
$answer = $chat.messages[2].content | ConvertFrom-Json
$chat.split -eq 'train'
$answer.body -ceq $train[0].email_body
$answer.subject -ceq $train[0].email_subject
```

All three comparisons should return `True`. Only the messages enter the model context. The split tag remains export metadata.

## 7. Read the overlap report

The builder rejects shared candidate, sample and job IDs across partitions. It also compares complete résumés, postings and email bodies after normalizing whitespace and capitalization. This catches a duplicated résumé even if someone gives it another candidate ID.

A second check compares postings and bodies with Python's `SequenceMatcher`, using `autojunk=False`. It scans 252 cross-partition pairs per field and flags scores of **0.85 or higher**. This threshold is an engineering choice for detecting similar wording in this pilot. It measures textual resemblance and can miss semantic duplication expressed with different words.

The observed maximum similarity is about 0.591 for postings and 0.620 for email bodies. There are zero normalized exact overlaps and zero pairs at or above the near-duplicate threshold. Shared system instructions, greetings and common professional wording are expected across the conversations.

```powershell
$report = Get-Content -Raw -LiteralPath split_report.json -Encoding utf8 | ConvertFrom-Json
$report.splits | Format-List
$report.overlap_checks | ConvertTo-Json -Depth 6
```

The report also fingerprints the reviewed source, review report, plan, schema, system prompt and each generated dataset. `--check` reconstructs every artifact in memory and compares it byte for byte with the saved version.

## 8. Test the grouping rules and explain them back

```powershell
python -m unittest -v test_splits
```

The six tests cover all 30 records, preserved source fields, complete candidate assignment, duplicate candidate rejection, document overlap, similar answers, instruction alignment, fingerprints and schema compatibility. [Read the tests](test_splits.py)

**Practice without editing the saved plan.** Paste this block into PowerShell from this folder.

```powershell
@'
import json
from pathlib import Path
from build_splits import assign_groups

records = [json.loads(line) for line in Path("../06-review/pilot.reviewed.jsonl").read_bytes().splitlines()]
plan = json.loads(Path("split_plan.json").read_bytes())
plan["assignments"]["test"].append("C01")
try:
    assign_groups(records, plan["assignments"])
except ValueError as error:
    print(error)
'@ | python -
```

Expect `Candidate C01 assigned more than once`. Explain why moving all three of Mira's applications to one partition resolves that grouping problem while moving a single application does not.

The test set contains six emails but only two independent candidate groups. A result can change substantially if one candidate is easy or difficult. Use this pilot to check the experiment pipeline, report raw counts and candidate coverage, and reserve a larger independent evaluation collection before drawing broad conclusions about email quality.
