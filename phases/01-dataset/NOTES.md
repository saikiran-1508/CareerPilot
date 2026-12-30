# Phase 1 · Dataset preparation

[Project home](../../README.md) · [Start the hands-on lesson](01-collection/NOTES.md) · [Next phase](../02-llm-fundamentals/NOTES.md)

**Current progress** Phases 1.1 through 1.7 have reproducible pilot artifacts. The reviewed data is partitioned by candidate into 18 training, 6 validation and 6 test examples. Human approval remains pending.

## 1.1 · Collect and inspect a source

Read the [six-cell lesson](01-collection/NOTES.md), [source details](01-collection/source.md) and [review notes](01-collection/review.md). We verified both files and found that the inputs summarize a candidate and a job. The targets are cover letters. We need separate, reviewed email examples for the writing experiment.

**Exercise** Try [the five practice questions](01-collection/practice.md). Explain why only checking for duplicate rows would underestimate repeated answers.

## 1.2 · Explore our pilot data

Rebuild the dataset from ten fictional résumés, thirty job postings and thirty draft references. Compare the same applicant across strong, partial and weak matches. [Follow the Phase 1.2 lesson](02-pilot/NOTES.md).

The pilot includes ten cases at each match strength. The email bodies range from 47 to 76 words. Each row includes the facts used in the email and a description of any material evidence gap. [Inspect the pilot records](02-pilot/pilot.jsonl).

## 1.3 · Clean a working copy

We cleaned a working copy of the 30 applications and checked for formatting changes, duplicate applications and broken evidence links. All 30 already met the rules. The lesson includes an in-memory exercise using Eli's C++ project so you can see what happens to a messy record. [Phase 1.3 notes](03-cleaning/NOTES.md) · [Cleaned dataset](03-cleaning/pilot.cleaned.jsonl)

## 1.4 · Define the fields

All 30 cleaned records passed the v1 schema and consistency checks. Each application has 18 required fields, including a reference subject and body, the selected résumé facts, and a nullable evidence gap. The lesson explains each field and shows how to diagnose and repair a validation error. [Phase 1.4 notes](04-schema/NOTES.md) · [Machine-readable schema](04-schema/pilot-record.v1.schema.json)

## 1.5 · Prepare instructions

We exported all 30 validated records as system, user and assistant messages. The assistant response contains the source subject and body as JSON. Each example retains identifiers, pending review status and its unassigned split alongside the messages. The lesson explains the format, reproducible build and future tokenization and label masking. [Phase 1.5 notes](05-instructions/NOTES.md) · [Instruction dataset](05-instructions/instructions.jsonl)

## 1.6 · Review and approve

The AI review retains 18 original emails and revises 12 to narrow unverified details or imprecise wording. Each of the 30 cases has a source-specific review entry. The reviewed master and instruction copies preserve pending human approval and unassigned splits. [Phase 1.6 notes](06-review/NOTES.md) · [Review ledger](06-review/review_ledger.json) · [Reviewed dataset](06-review/pilot.reviewed.jsonl)

## 1.7 · Reserve unseen cases

We assigned six candidates to training, two to validation and two to test. Each person's three applications stay together. Master records and instruction exports use the same membership. Checks found zero normalized exact overlaps and zero near-duplicate postings or bodies above the selected threshold. [Phase 1.7 notes](07-splits/NOTES.md) · [Assignment plan](07-splits/split_plan.json) · [Split report](07-splits/split_report.json)

**Pilot checkpoint** Every example has source identifiers, an AI-reviewed subject and body, and a partition assignment. The review ledger preserves the proposed edits and their reasons. Human approval and a larger independent evaluation collection remain future work.
