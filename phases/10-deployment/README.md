# Phase 10 · Deployment and monitoring

[Learning path](../../README.md) · [Previous phase](../09-application/README.md)

**Status** Planned lesson. The steps below describe the experiment to run when we reach this phase.

## Make the application repeatable and observable

The goal is to know which version produced a draft and to detect when a change makes results worse.

### 1. Package a known configuration

Record the application version, model revision, adapter, tokenizer, prompt and evaluation rubric. Rebuild in an isolated environment. Keep credentials outside the repository. Use fictional records in demos and deployment tests.

### 2. Create a release check

Run a stable suite of cases for the employer name, unsupported claims, empty inputs, timeouts and output length. Measure generation time and memory on the proposed machine. Compare against the last accepted version. Use a separate release suite if the final research benchmark is meant to remain independent.

### 3. Monitor with minimal data

Track failure counts, review flags, response times and generation lengths. The 95th percentile latency is the time at or below which about 95% of measured requests finished. Inspect it alongside the median to spot occasional slow requests. Keep résumé contents, email addresses and complete drafts out of routine logs.

### 4. Practice recovering from a regression

Change one prompt in a test environment and rerun the checks. If unsupported claims increase, restore the previous prompt and model combination. Repeat the same checks to confirm recovery. Write down the observed failure and the recovery steps.

**Exercise** Imagine response time doubles after adding retrieval. Which timings would distinguish slow retrieval from extra generation time?

**Completion check** Show a repeatable build, a measured quality report and a tested recovery procedure. Any future agent should keep drafting separate from authorized submission and track prior actions to prevent duplicates.
