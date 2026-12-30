# Phase 1.6 · Review the pilot emails

We compared each of the 30 draft emails with its candidate résumé and job posting. This pass retains 18 originals and proposes revisions to 12. The reviewer is the Codex AI assistant. The review records and generated outputs identify this as an AI review pending human approval.

[Review rubric](rubric.md) · [All review decisions](review_ledger.json) · [Reviewed emails](pilot.reviewed.jsonl) · [Reviewed instruction examples](instructions.reviewed.jsonl)

## 1. Prepare your workspace

Start in PowerShell from the project root. Use the Python environment from Phase 1.4.

```powershell
Set-Location .\phases\01-dataset\06-review
python -m pip install -r ..\04-schema\requirements.txt
python ..\05-instructions\build_instructions.py --check
$source = '..\03-cleaning\pilot.cleaned.jsonl'
$originalHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$rows = @(Get-Content -LiteralPath $source -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$ledger = @(Get-Content -Raw -LiteralPath review_ledger.json -Encoding utf8 | ConvertFrom-Json)
```

The input contains the same 30 fictional applications that we used in Phase 1.5. The historical instruction export remains the record of those original drafts. This lesson creates a reviewed copy and a corresponding reviewed instruction export.

## 2. Read the source before judging the writing

Select Leo's design application and inspect every source field before the email.

```powershell
$leo = $rows | Where-Object sample_id -eq 'C02-J04'
$leo | Format-List resume_text, job_description, supported_facts, email_subject, email_body
$leoReview = $ledger | Where-Object sample_id -eq 'C02-J04'
$leoReview | Format-List selected_resume_evidence, opening_and_closing_review
$leoReview.findings | Format-List kind, before, after, reason
```

Leo used Figma to redesign a fictional cinema booking flow. Five classmates tried the prototype, and he revised the seat-selection screen. Those actions support the two selected résumé sentences and the application to a junior product design role.

The closing offers to show before-and-after seat maps. The source establishes a screen revision, but gives no evidence that those maps exist. We replaced that promise with an offer to discuss the changes he made after watching classmates. This distinction matters even when the central project paragraph matches the résumé perfectly.

## 3. Apply the same rubric to every paragraph

For each email, follow these steps.

1. **Inspect the identity.** Compare the target company and title with the posting, and compare the signature with the résumé name.
2. **Trace factual claims.** Check the opening, evidence paragraph and closing. Match technical tools, counts, project artifacts, past actions and working relationships to the source.
3. **Read questions as questions.** Offering to discuss a hypothetical API change can be a reasonable next action. Saying that you already built the feature needs source evidence. A question that presumes an undocumented employer practice can also need revision.
4. **Check the match.** A library API project supports an entry-level API role. It provides little evidence for production cloud leadership. A weak-match draft can honestly ask about transferability while the reviewer records its limited relevance.
5. **Check quality.** Look for a clear subject, appropriate greeting, specific employer connection, concise body and a next action that follows from the documented experience.
6. **Record your judgment.** State what you checked, quote any wording that needs correction, and explain the change.

The application interests and preferences are proposed wording in the fictional candidate's voice. An actual applicant should confirm those preferences before sending a draft.

## 4. Read the 30-record review ledger

Each object in `review_ledger.json` refers to exactly one application.

| Field | Meaning |
| --- | --- |
| sample_id | Links the judgment to the original application |
| reviewer | Codex AI assistant for this pass |
| review_status | ai_reviewed_pending_human describes the review |
| source_email_sha256 | Fingerprint of the original subject, one LF character, then the original body |
| source_record_sha256 | Fingerprint of the whole source record, including the résumé and vacancy |
| decision | retain or revise |
| selected_resume_evidence | Exact source sentences used in the reference |
| opening_and_closing_review | Individual explanation of the surrounding wording |
| evidence_gap | Requirement lacking evidence, copied from the original annotation |
| relevance | direct, transferable or limited |
| findings | Exact field, original text, replacement and reason for each edit |
| final_checks | AI judgments about factual support, target identity, tone, next action and conciseness after editing |

The fingerprints make an outdated review detectable. If someone changes an original email, résumé or posting, the builder asks for an updated review before applying the recorded edits. The record fingerprint uses JSON with sorted keys, UTF-8 characters and compact separators. Each replacement must match exactly once.

## 5. Inspect the twelve corrections

| Application | What needed attention | Revised approach |
| --- | --- | --- |
| C02-J04 · Product design | Promise of before-and-after maps | Discuss the documented seat-selection changes |
| C02-J05 · Design research | Claim of preparing prototype sessions | Discuss observed classmate use and ask about field interviews |
| C05-J13 · Support | Undocumented process for deciding guide topics | Discuss access tickets and existing troubleshooting guides |
| C06-J16 · QA automation | Specific workflow converting failed checkouts to tests | Discuss maintained tests and documented payment failures |
| C07-J19 · Inventory | Claimed distinction between receiving errors and late shipments | Discuss reconciliation and the late-shipment report |
| C07-J20 · Procurement | Unspecified supplier-facing colleagues | Discuss the report and ask about contract work |
| C07-J21 · Logistics planning | Assumed use of stock discrepancies in planning decisions | Ask whether reconciliation experience would be relevant |
| C08-J24 · Analytics director | Broad leadership wording around analyst mentoring | State what the résumé supports and identify the budget and manager gaps |
| C09-J25 · Documentation | Undocumented version-specific tutorial check | Discuss Python example testing and engineering reviews |
| C09-J26 · Developer education | Claim about the employer's lesson sequence | Refer to API lesson writing stated in the posting |
| C09-J27 · Compiler engineering | Broad claim about testing programming-language examples | Name the documented Python tutorial work |
| C10-J29 · Frontend | Promise of keyboard-only quiz completion | Discuss the implemented keyboard navigation |

These corrections range from factual uncertainty to overly broad phrasing. We found no invented degree or new achievement metric in this pass. The ledger records the narrower issues we did identify. The 18 retained originals have their own review notes.

## 6. Build the reviewed copies

```powershell
python build_review.py
python build_review.py --check
```

Expected output from both commands:

```text
PASS: 30 AI-reviewed examples; 12 revised; 18 retained. Human approval pending.
```

The [builder](build_review.py) validates the source with the Phase 1.4 contract, checks the ledger against all source IDs and email fingerprints, and applies exact replacements. It validates the resulting records again, then reuses the Phase 1.5 formatter and system prompt to regenerate the assistant targets.

| Generated file | What it contains |
| --- | --- |
| pilot.reviewed.jsonl | All 30 master records after the recorded email edits |
| instructions.reviewed.jsonl | Conversations whose assistant answers match the reviewed subject and body |
| review_report.json | Decision counts, finding categories, input and output fingerprints, review attribution and pending approval |

All master records retain `draft_pending_human_review` and `unassigned`. The ledger records that an AI review occurred. This avoids making a human approval claim on behalf of the user.

## 7. Compare an edited result with its source

```powershell
$reviewed = @(Get-Content -LiteralPath pilot.reviewed.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$after = $reviewed | Where-Object sample_id -eq 'C02-J04'
$leo.email_body
$after.email_body
$originalHash -eq (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$ledger | Group-Object decision | Select-Object Name, Count
Get-Content -Raw -LiteralPath review_report.json -Encoding utf8 | ConvertFrom-Json | Format-List
```

The hash comparison should return `True`. The decision groups should show 18 retain and 12 revise. Read the two design emails sentence by sentence and point out the one modified closing.

For the reviewed instruction export, decode the assistant JSON and compare it with the edited master record.

```powershell
$chats = @(Get-Content -LiteralPath instructions.reviewed.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$chat = $chats | Where-Object sample_id -eq 'C02-J04'
$answer = $chat.messages[2].content | ConvertFrom-Json
$answer.body -ceq $after.email_body
$answer.subject -ceq $after.email_subject
```

Both comparisons should return `True`. A correction to the master email must reach the instruction target too.

## 8. Verify and practice your own review

```powershell
python -m unittest -v test_review
```

Six tests exercise exact ledger coverage, source preservation, edit restrictions, stale fingerprints, unresolved judgments, evidence links and alignment between the reviewed master and instruction answers. [Inspect the tests](test_review.py)

**Practice.** Review C10-J29 using Tara's full résumé. Does keyboard navigation establish that a learner can finish every quiz action with a keyboard? Write down the exact source sentence, your decision, your proposed wording and your reason. Compare with the ledger after making your judgment.

Repeat with C06-J17, a retained email. Check whether it claims Appium experience or asks a question about investigating payment issues. An email can be factually careful while a required skill remains unverified.

To reproduce the review independently, keep your own decision log with sample ID, reviewer name, source fingerprint, accept/revise decision, reason and any proposed replacement. Compare your judgments with the AI ledger before deciding which references to approve. A real human approval requires that person's recorded decision.

This pass uses one AI reviewer on AI-authored fictional examples. Its counts describe that review and can contain missed issues or cautious edits. Candidate suitability, writing preferences and factual interpretation still benefit from an independent reader. In Phase 1.7 we will group examples for splitting, keeping review provenance available.
