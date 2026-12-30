# Pilot email review rubric

Review each application against its full résumé and job posting. Record the reviewer's identity, claim evidence, findings and corrections. For this pass the reviewer is the Codex AI assistant. A human can use the same rubric to decide whether to approve a reference.

1. Read the résumé and vacancy before the draft. Trace names, numbers, technical skills and past actions to their source. A new question or an offer to discuss future work can be a reasonable request.
2. Check the whole letter, including the opening and closing. The selected facts can be accurate while another sentence introduces an unverified process, artifact or employer practice.
3. Check relevance to the advertised work. Retain weak matches as explicitly labeled benchmark cases and record their limited evidence. A polished email cannot establish suitability for a senior vacancy.
4. Check the subject, greeting, signature and next action. Favor concise, specific wording grounded in the project or role.
5. Apply precise edits where needed and explain why. Preserve existing supported experience and the intent of the application.

## Decisions in the review ledger

- `retain` means the original wording meets this AI review rubric.
- `revise` means the ledger contains at least one exact replacement with an explanation.
- `ai_reviewed_pending_human` identifies the review pass. The dataset's existing `draft_pending_human_review` value continues to describe approval status.

Each ledger entry quotes the résumé sentences used in the draft, comments on the opening and closing, and records findings before corrections. Review notes cover the remaining phrasing. Corrections aim to remove a claim whose detail exceeds the supplied evidence.

## Quality labels

Relevance describes how directly the résumé supports the advertised work. `direct` covers the main requirements, `transferable` covers some work with an identified gap, and `limited` describes the weak-match cases. These are qualitative reviewer judgments.

A final editorial assessment records factual support, employer and role accuracy, professional tone, clear next action and conciseness as pass or concern. Counts of findings describe this single AI review. Human review can uncover additional issues.

## Human approval

Inspect each proposed revision alongside its source and mark your agreement or further changes in a separate decision log. Explicitly record who approved a reference before using an approved status. Keep all examples unassigned until the candidate-aware split in Phase 1.7.
