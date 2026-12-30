# Phase 5 · Context engineering

[Learning path](../../README.md) · [Previous phase](../04-baseline/README.md) · [Next phase](../06-evaluation/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Select facts before writing

A résumé can contain several projects. We want the generator to choose the most relevant supported detail for each opening. Start with ordinary text matching before deciding whether embeddings help.

### 1. Split facts from requirements

Give each résumé fact a stable ID and retain its source sentence. Separately label job requirements as required or preferred. Preserve uncertainty. A missing skill in a résumé means we lack evidence for that skill.

### 2. Try simple matching

Compare normalized phrases. Python should match Python. A posting that asks for text classification might miss a project described as sorting support tickets by topic. Keep a list of missed matches for the next experiment.

### 3. Compare semantic matching

An embedding model can represent each requirement and project as a vector. Cosine similarity compares their directions. Inspect the top two projects for each requirement and manually mark whether the match is relevant. A high score can suggest evidence to review. It cannot prove deployment, years of experience or business impact.

### 4. Build the writer's input

Include the target role, company and selected evidence. Keep the evidence IDs available for review. Record unsupported requirements separately. If the entire résumé fits, compare against simply providing the full text. Introduce retrieval over a larger collection only if it improves selection.

**Exercise** For a student who built a ticket classifier and a web dashboard, change the job from NLP engineer to frontend developer. Which project should move up? Which source sentence proves it?

**Completion check** Save the ranked evidence for both roles, the cases each method missed and a draft showing how the selected facts changed the wording.
