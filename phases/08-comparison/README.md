# Phase 8 · Model comparison

[Learning path](../../README.md) · [Previous phase](../07-fine-tuning/README.md) · [Next phase](../09-application/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Compare the approaches fairly

Our question is whether adapting the same model improves the emails enough to justify the work.

### 1. Freeze the experiment

Select the baseline prompts and adapter using development and validation cases. Freeze the test cases, rubric, generation settings and hardware. Mark the version of every component. A new prompt selected after looking at test answers needs a fresh test to support an independent claim.

### 2. Generate paired drafts

For each test case, run the pretrained model with instructions alone, the pretrained model with demonstrations and the tuned model. Use the same source facts for each approach. To isolate the effect of the adapter, compare the base and tuned models using the same prompt too. If sampling is enabled, repeat with recorded seeds.

### 3. Review without model names

Randomize the order of responses and hide which method produced each one. Give the reviewer the source material and rubric. Record wins, losses, ties, unsupported claims, average edit effort and response times. Count candidates as well as rows because several cases can share the same résumé.

### 4. Interpret the trade-off

Report raw counts with percentages. Break out strong and weak matches. If a result depends on one candidate, say so. Revisit any improvement in tone that comes with more unsupported facts. Pick the simplest approach that meets the agreed quality goals.

**Exercise** A hypothetical tuned model wins 6 out of 10 style votes but invents a degree twice. Explain why the style score alone cannot justify using it.

**Completion check** Produce a table of measured results, anonymized example errors and a decision with limitations. Keep hypothetical numbers out of the results table.
