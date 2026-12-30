# Phase 1 · Dataset preparation

[Project home](../../README.md) · [Start the hands-on lesson](01-collection/README.md) · [Next phase](../02-llm-fundamentals/README.md)

**Current progress** We collected and explored one public dataset. The remaining work concerns the data we will design for CareerPilot. The 30-example pilot is a proposal.

## 1.1 · Collect and inspect a source

Read the [six-cell lesson](01-collection/README.md), [source details](01-collection/source.md) and [review notes](01-collection/review.md). We verified both files and found that the inputs summarize a candidate and a job. The targets are cover letters. We need separate, reviewed email examples for the writing experiment.

**Exercise** Try [the five practice questions](01-collection/practice.md). Explain why only checking for duplicate rows would underestimate repeated answers.

## 1.2 · Explore our pilot data

Plan ten fictional candidates, each with three different openings. Vary the strength of the match. One graduate with a Python API project might fit a junior backend role, partially fit a data role and have little evidence for a senior cloud role.

Count examples per role, candidate type and match strength. Check word counts and blanks. If every candidate has an internship, add cases that rely only on course projects. Keep a change log so we can explain why a case was added.

## 1.3 · Clean a working copy

Keep source data unchanged. Remove stray whitespace, keep technical terms like C++ intact and check duplicates. Preserve the distinction between missing experience and explicitly having no experience. Compare the counts before and after each cleaning step.

## 1.4 · Define the fields

| Group | Suggested fields | Reason |
| --- | --- | --- |
| Identity | sample_id, candidate_id, job_id | Track examples and split related cases together |
| Inputs | resume_text, job_description, email_type, tone | Give the writer the same information a user would supply |
| Reference | email_subject, email_body | Store one reviewed response |
| Review | supported_facts, unsupported_claims, review_status | Check factuality against the source |
| History | data_source, split | Document where a row came from and whether it can enter training |

## 1.5 · Prepare instructions

Keep a master record. Derive the model-specific chat format later. The system message sets writing rules, the user provides the inputs and the assistant response contains the reviewed subject and body. Keep reference answers and review labels out of the user's prompt. Otherwise we would give away the answer while testing.

## 1.6 · Review and approve

Read the source before the draft. Trace factual claims back to the résumé, verify the intended employer throughout the email, and check the requested tone and length. Record the reason for any correction. Keep unresolved examples out of the training pool.

## 1.7 · Reserve unseen cases

Assign candidates to groups before splitting examples. Keep shared or nearly identical postings and answers together too. If groups overlap, redesign the examples or keep the connected group in one split. A small pilot can help debug the workflow, but a few test cases give uncertain estimates of performance.

**Completion check for the future phase** Verify that every approved example has a source, reviewed subject and body, and a split assignment. Confirm that no reserved answer, candidate or near-duplicate job appears in training or prompt examples.
