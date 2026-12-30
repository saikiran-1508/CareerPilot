# Phase 1.2 · Build and explore the pilot email dataset

We wrote ten fictional résumés and gave each person three different vacancies. Read the three emails for the same person side by side. Their history stays fixed, so you can see what the job description changes about the application.

[Open the 30 examples](pilot.jsonl) · [Phase 1 overview](../NOTES.md) · [Previous lesson](../01-collection/NOTES.md)

## 1. Open the lesson on your computer

Start in PowerShell in the CareerPilot project folder and run the following commands. The two scripts use the Python standard library. Python 3.13 is the version used for this lesson.

```powershell
Set-Location .\phases\01-dataset\02-pilot
python --version
python explore_pilot.py
```

The first line of results should read `30 examples | 10 candidates | 30 openings`. This command reads the committed [pilot.jsonl](pilot.jsonl), compares it with the source files and prints a summary. Each line of a JSONL file holds a complete example.

## 2. Write one résumé

Open [candidates.json](candidates.json). Begin with candidate C01, Mira Sen. She has a computer science degree and built a library API for a capstone. We stored her name, career stage, background and two first-person statements. When assembling the dataset we join these pieces into `resume_text`.

**Try it yourself.** On paper, invent a candidate and write two sentences about things they actually did in your fictional scenario. Include a tool and an action. “I wrote pytest cases for overdue returns” gives the writer something more specific to say than “hard worker.” If you want a number in the email, put the measured result and its context in the résumé first.

## 3. Design three openings for that person

Open [jobs.json](jobs.json). Each opening has its own ID, employer, title, responsibilities and required experience. The match label describes how much of *this posting* the résumé supports. It is an annotation we assigned by reading both documents.

| C01 case | Match | Selected evidence | Missing evidence |
| --- | --- | --- | --- |
| J01 · Graduate API Developer | Strong | Library API and automated tests | The stated requirements are covered |
| J02 · Database Assistant | Partial | SQLite loan records | Monthly reporting |
| J03 · Cloud Platform Lead | Weak | Testing and documenting an application | Production AWS operations and on-call leadership |

For your practice candidate, create one vacancy with requirements their facts directly demonstrate, another with one material gap, and a third whose main responsibilities reach beyond their evidence. Record each gap in plain language. In the source file, `evidence_indices` starts at **1**. The value `[2]` selects the second sentence in that candidate's facts list. Keep those indices aligned if you reorder facts.

## 4. Write a short email for each opening

Open [drafts.json](drafts.json). Each job has its own opening sentence and closing request. We wrote these in the candidate's voice. The builder fills in the role and company, inserts the selected résumé sentences between the opening and closing, and adds a greeting, signature and subject.

In J01, Mira offers to discuss how she would test a change to a loan-renewal endpoint. In J03, she describes her project-level experience and asks whether the team would consider her testing background. Check that every job-specific requirement mentioned as a personal qualification has evidence.

**Practice edit.** In your own working copy, change only the closing for J02. Ask how branch managers use monthly lending reports. Predict which email will change before rebuilding. Preserve the original wording somewhere if you want to repeat the published results.

## 5. Build the dataset

```powershell
python build_pilot.py
python explore_pilot.py
```

The [builder](build_pilot.py) looks up a résumé by candidate ID and a draft by job ID. It creates one row for each opening and writes all 30 rows to `pilot.jsonl`. This replaces the generated file on each run, so make your edits in the three source files. Building a second time with the same sources produces the same bytes.

| Fields inside a row | What to do with them |
| --- | --- |
| resume_text, job_description, email_type, tone | Supply these when asking a model to write an application |
| email_subject, email_body | Compare the model's draft with this reference |
| sample_id, candidate_id, job_id | Find cases and track which documents they share |
| candidate_category, match_strength, evidence_gap, supported_facts | Inspect coverage and check whether a claim is supported |
| data_source, review_status, split | Track origin, review progress and future assignment |

The source is original fictional material authored for this pilot. All records are marked `draft_pending_human_review` and `unassigned`. Keep the reference and review fields out of prompts when testing generation.

## 6. Inspect one candidate from PowerShell

Run these commands in the lesson folder. Converting each line from JSON gives PowerShell objects whose fields you can select.

```powershell
$pilot = Get-Content -LiteralPath pilot.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ }
$mira = $pilot | Where-Object candidate_id -eq 'C01'
$mira | Select-Object sample_id, job_role, match_strength, evidence_gap
$mira | Format-List email_subject, email_body
```

**Check yourself.** All three applications should have the same applicant. AWS belongs to the cloud posting's requirements. Mira can discuss what she tested without claiming to have operated AWS. Now repeat with C10 and see how Tara uses teaching experience and her JavaScript quiz for different roles.

## 7. Reproduce the coverage and quality checks

Read [explore_pilot.py](explore_pilot.py) alongside its output. It checks IDs, selected facts, duplicate bodies, required text fields, role and employer names, one case of each strength per candidate and a 150-word body limit.

| Observation | Result for the committed dataset |
| --- | --- |
| Candidate mix | 4 freshers, 3 junior professionals, 2 experienced professionals, 1 career switcher |
| Email mix | 12 fresher, 9 junior, 6 experienced, 3 career-switcher examples |
| Match strengths | 10 strong, 10 partial, 10 weak |
| Role coverage | 30 distinct titles, one example each |
| Email body lengths | Minimum 47, median 59, maximum 76 words including greeting and signature |
| Missing required text fields / duplicate reference bodies | 0 / 0 |
| Cases with an evidence gap | 20 |

**Interpretation.** The ten résumés each appear three times. A later split that assigns individual rows at random could put the same person in both training and testing. Thirty role titles provide breadth, but a single example per title gives little evidence about performance on any one role. Template assembly also makes these drafts more uniform than real applicant writing. Independent editorial review belongs in Phase 1.6.

**Small experiment.** In PowerShell, run `$pilot | Group-Object match_strength | Select-Object Name, Count`. Then try grouping by `candidate_id`. Explain why each match group has ten rows and each candidate group has three. If a check fails after a practice edit, read the sample ID in the error, trace it back to the sources, correct your edit and rebuild.

## 8. Finish the lesson

Choose one partial match. Point to the exact résumé sentence supporting the email, name the requirement that is still unverified and write a closing that asks a relevant question without claiming that skill. You have reproduced the experiment when you can explain that case and rerun both scripts with the expected counts.

The next dataset lesson is Phase 1.3, cleaning a working copy while retaining the original sources.
