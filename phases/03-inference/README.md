# Phase 3 · Model inference

[Learning path](../../README.md) · [Previous phase](../02-llm-fundamentals/README.md) · [Next phase](../04-baseline/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Run one local model

Inference means using a model's existing weights to produce an answer. This first experiment asks whether our machine can generate a complete short draft reliably.

### 1. Select a model that fits

Record available RAM, GPU memory if present and disk space. Choose an instruction-tuned model whose license fits the intended use. Start small. Model weights, temporary operations and cached context all consume memory. A lower-precision copy can save memory and may change the output.

### 2. Pair the tokenizer and model

Record the exact model identifier and revision. Load the tokenizer from the same revision. Use its chat template to format the system and user messages. Inspect a decoded input to confirm that the role, company and résumé are present and the reference answer is absent.

### 3. Generate one response

Use a fictional graduate and a Python vacancy. Start with sampling disabled to reduce variation. Set a maximum number of new tokens and record whether the model stops naturally. For a decoder-only model that returns prompt and answer together, decode just the generated portion.

### 4. Measure the run

Record the model version, hardware, input tokens, generated tokens, elapsed time and stop reason. Time model loading separately from writing. Compare the first generation with a second generation after the model is already loaded.

**Exercise** Lower the output limit until the sign-off disappears. Restore it and check whether the complete email returns.

**Completion check** Save one complete example and a reproducible settings record. If the response stops at the token cap, adjust the cap before treating this as a writing-quality issue.
