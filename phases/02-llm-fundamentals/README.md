# Phase 2 · LLM fundamentals

[Learning path](../../README.md) · [Previous phase](../01-dataset/README.md) · [Next phase](../03-inference/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## How does a model read a résumé?

By the end of this lesson you should be able to trace a sentence from text to the next predicted token. Use a short, fictional input such as “I built a FastAPI service in Python.”

### 1. Inspect the tokens

Choose the tokenizer that belongs to the selected model. A tokenizer converts text into pieces and assigns an integer ID to each piece. Print the original string, its token pieces and the IDs. Decode them back to text. Repeat with “fastapi” and compare. A word can span multiple tokens, so 150 words and 150 tokens are different limits.

### 2. Follow the numbers

A token ID looks up a vector in a learned table called an embedding. The model also uses information about position. In a transformer layer, attention combines information from permitted positions, and a feed-forward network transforms each position's representation. In a causal language model, predictions cannot look ahead to a later answer token.

### 3. Inspect one prediction

End a prompt with “I built a service using”. Read the final position's scores, called logits. Softmax turns those scores into probabilities. Inspect the five most likely continuations. Append one token and repeat. The model produces a paragraph by continuing this process.

### 4. Connect prediction to truth

A phrase like “deployed on AWS” can sound plausible even if the résumé never mentions AWS. Model probability alone cannot verify a candidate's experience. Revisit [the 20% sales claim](../01-dataset/01-collection/review.md) and explain how the same risk applies.

**Exercise** Keep the job posting fixed and remove Python from the résumé. Does the predicted continuation change? Record the observed result without assuming what the model should predict.

**Completion check** Save a table of tokens, IDs and next-token probabilities for both inputs. Explain which facts the writer is allowed to use.
