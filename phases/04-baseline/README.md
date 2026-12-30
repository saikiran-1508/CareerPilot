# Phase 4 · Baseline email generator

[Learning path](../../README.md) · [Previous phase](../03-inference/README.md) · [Next phase](../05-context/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## What can a pretrained model do by itself?

A baseline is a simple, repeatable experiment against which we compare later changes. We will use the same fictional candidate and posting for both prompt styles.

### 1. Select a development case

Choose a reviewed development example. Keep the reference answer hidden from the model. For example, the candidate built a Python library API and the employer asks for Python and AWS.

### 2. Run a zero-shot prompt

Zero-shot means giving instructions without showing a completed example. A possible writing instruction is shown below.

> Write a subject and a professional application email of at most 150 words. Use only supported candidate facts. Address the role and employer. Highlight one relevant project and invite a conversation.

Supply the résumé and vacancy in clearly separated sections. Store the response, prompt version and generation settings.

### 3. Add examples

Few-shot prompting includes a small number of demonstrations. Choose one or two reviewed applications from the training pool, with different candidates and employers. Keep the original instructions, test input and model settings unchanged. Verify that the examples fit the context window.

### 4. Diagnose changes

Compare the drafts sentence by sentence. Did the model copy a company name from a demonstration? Did it preserve the subject format? Did the additional prompt length affect speed? Distinguish a writing improvement from a new factual error.

**Exercise** Include a demonstration in which AWS is supported. Check whether the model incorrectly transfers AWS to the library project.

**Completion check** Save both prompts and both outputs with their settings. Document one improvement or a reason to keep the simpler prompt. Use the development pool for these iterations.
