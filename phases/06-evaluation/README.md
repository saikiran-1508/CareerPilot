# Phase 6 · Evaluation

[Learning path](../../README.md) · [Previous phase](../05-context/README.md) · [Next phase](../07-fine-tuning/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Decide whether a draft is useful

A polished letter with an invented credential fails the main goal. We will score factual support separately from writing style.

### 1. Write a small rubric

| Check | How to score it |
| --- | --- |
| Employer and role | Verify the intended names throughout the draft |
| Candidate facts | Label every claim supported, contradicted or unverified |
| Relevance | 0 for unrelated, 1 for a skill list, 2 for a relevant example tied to the role |
| Format | Record subject presence and body word count |
| Editing effort | Have a reviewer choose ready, minor edits or major rewrite |

### 2. Calculate factual support

Suppose a draft has four factual claims and the source supports three. Claim support is 3 ÷ 4 = 75%. Flag the unsupported claim separately. A draft with no candidate claims has no support rate to compute. Mark it for lack of evidence rather than awarding it full marks.

### 3. Calibrate reviewers

Have two people score a few development examples independently if available. Discuss disagreements and refine ambiguous criteria. A model reviewer can flag claims for inspection. Compare its labels with the human decisions before relying on it.

### 4. Test the evaluator

Use deliberately flawed drafts. Insert a wrong company at the end of an otherwise correct email. Add a fake achievement to another. Check whether the evaluator catches each error. Keep the tests separate from the held-out comparison.

**Exercise** Score the [two Phase 1.1 examples](../01-dataset/01-collection/review.md). Identify a factual or company failure that a length check misses.

**Completion check** Save the rubric version, reviewer labels and examples of false alarms or missed errors. Freeze the rubric before final comparisons.
