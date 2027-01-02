# Phase 3 · Run and measure local inference

You will load the pinned model from Phase 2, give it a real CareerPilot training prompt, and inspect its complete generated continuation. The experiment compares caching, a repeated call and a smaller output budget.

[Generation settings](settings.json) · [Recorded results](results/inference.json) · [Phase 2 notes](../02-llm-fundamentals/NOTES.md) · [Next phase](../04-baseline/NOTES.md)

## 1. Prepare the local model

Run these commands from the project root in PowerShell. Use the virtual environment created in Phase 2.

```powershell
.\.venv\Scripts\python.exe -m pip install -r phases\03-inference\requirements.txt
.\.venv\Scripts\python.exe -X utf8 phases\02-llm-fundamentals\download_model.py
Set-Location phases\03-inference
$careerPilotPython = (Resolve-Path ..\..\.venv\Scripts\python.exe).Path
```

The downloader verifies or retrieves the same model files. Inference uses the local files and checks the published weights fingerprint before loading. We keep SmolLM2-135M-Instruct, float32 on CPU, one computation thread and eager attention so the setup follows Phase 2.

The checkpoint contains about 135 million parameters. Their storage, cached activations and generation work all contribute to memory use. The report records parameter storage bytes, which account for the model tensors themselves. Operating-system process memory also includes libraries, temporary operations and cache data.

## 2. Inspect what enters the prompt

Open [prompt_input.py](prompt_input.py). The loader checks the fingerprints of the training master and instruction files against the Phase 1.7 split report. It selects a requested training ID and verifies that its user message matches its master record.

For C01-J01 the prompt includes Mira's résumé, the Elm Quay vacancy and the writing instructions. The reference assistant answer is available in the source dataset for later comparison. The generation input contains only the system and user turns.

```powershell
$train = @(Get-Content -LiteralPath ..\01-dataset\07-splits\instructions\train.jsonl -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$example = $train | Where-Object sample_id -eq 'C01-J01'
$example.messages[0..1] | Format-List role, content
```

**Try it.** Find the Python API project and the desired job title in the user message. Identify which turn contains the reference body. Explain why including that turn in a generation prompt would make the result unsuitable for testing independent writing.

## 3. Read the generation settings

The [settings file](settings.json) requests 128-token budgets for the first cached run and its repeat. The paired uncached and short cached runs each receive 16 tokens. All runs use greedy decoding with sampling disabled. The token budget counts newly generated tokens, including a generated stopping token.

| Run | Cache | Purpose |
| --- | --- | --- |
| first_cached | On | Measure the first generation after loading |
| repeat_cached | On | Repeat the same request with the already-loaded model |
| uncached | Off | Measure 16 tokens while recomputing earlier key/value states |
| short_cached | On | Observe what happens with a 16-token output limit |

The repeat call starts a fresh conversation cache while reusing the loaded model. It does not continue the first answer.

Earlier attempts used a 256-token full budget and a long uncached comparison. One attempt was stopped, and a later command session ended before saving its report. We reduced the default full budget to 128, kept the cache comparison at 16, and added incremental saving so completed calls survive later failures.

A KV cache stores earlier attention keys and values to avoid recalculating them at every token step. Turning caching off exposes that repeated work. The resulting timing difference depends on model, prompt length and hardware. [Hugging Face cache guide](https://huggingface.co/docs/transformers/kv_cache)

## 4. Run the experiment

```powershell
& $careerPilotPython -X utf8 run_inference.py
```

The script loads the model once, then performs all four generation calls. It prints loading and generation status and saves `results/inference.json` before loading and after each completed call. The `completed` flag becomes true when all four calls finish. An interrupted run keeps a valid partial report with the last active call. This CPU run can take several minutes. Python imports occur before the first loading message.

Open [local_model.py](local_model.py) alongside the run. Follow these steps.

1. The tokenizer's chat template converts the two prompt messages into token IDs and opens the assistant turn.
2. The runner checks that prompt tokens plus the output allowance fit the model's context window.
3. `model.generate` predicts successive tokens until it reaches a configured stopping token or the output cap.
4. A decoder-only model returns the prompt and generated continuation together. We slice at the original prompt length to extract the generated IDs.
5. We decode the continuation both with and without special boundary tokens. The JSON checks read the text with boundary tokens removed.

The returned text receives no formatting repair. The runner records a parsing error if the requested JSON structure is absent.

## 5. Understand the recorded measurements

| Field | What it tells you |
| --- | --- |
| completed and active_run | Whether all calls finished and which operation is in progress |
| source_sha256 and settings_sha256 | Which data files and default settings were used |
| effective_full_budget | Output budget after any command-line override |
| model and revision | Exact checkpoint identity |
| runtime | Python and library versions, CPU details and selected thread count |
| loading.load_seconds | Time to construct the tokenizer and model after imports and weight verification |
| parameter_storage_bytes | Storage for deduplicated model parameters, excluding the KV cache and temporary work |
| input_tokens | Length of the templated prompt |
| generated_tokens | Continuation length, including an end token if produced |
| generation_seconds | Time inside the model generation call |
| generated_tokens_per_second | Total generated tokens divided by generation time |
| stop_reason | eos, max_new_tokens or other |
| raw_generated_text | Continuation including model boundary tokens |
| generated_text | Continuation after removing special tokens |
| checks | Format, visible email constraints and pending factual review |

The throughput includes prompt processing during the generation call. It is an average for one request. It does not measure time to the first token. Load time excludes Python imports and the file-checksum calculation.

An end token means the model chose to stop. Reaching the token cap means the caller stopped generation at its configured allowance. Either result can still contain a poor email, so inspect the text and the format checks too.

The saved run used 266 prompt tokens. Model loading took 10.877 seconds after imports and verification. The parameter tensors occupy 538,060,032 bytes, and the configured context limit is 8,192 tokens.

| Recorded call | Generated tokens | Generation seconds | Stop | Valid email object |
| --- | ---: | ---: | --- | --- |
| first_cached | 128 | 29.326 | max_new_tokens | false |
| repeat_cached | 128 | 29.359 | max_new_tokens | false |
| uncached | 16 | 72.876 | max_new_tokens | false |
| short_cached | 16 | 7.216 | max_new_tokens | false |

The cached repeat produced exactly the same token IDs. Both 16-token calls also agreed, and their output was a prefix of the longer cached continuation. The short pair is the direct cache comparison. These are measurements from one CPU session and can vary with system load.

The model copied résumé text and repeated documentation phrases until the caller's cap stopped it. The generated continuation is an unterminated JSON string and contains no valid subject/body object. This is an observed format-following and repetition failure for this checkpoint and prompt. The run demonstrates why generation, output validation and factual review need their own checks.

## 6. Inspect output validity and stopping behavior

```powershell
$report = Get-Content -Raw -LiteralPath results/inference.json -Encoding utf8 | ConvertFrom-Json
$report.runs | Select-Object name, input_tokens, generated_tokens, generation_seconds, stop_reason
$report.comparisons | Format-List
$report.runs[0].generated_text
$report.runs[0].checks | Format-List
```

The format checker attempts to parse the generated text directly as JSON. It requires exactly two nonblank string fields, `subject` and `body`. It rejects duplicate keys. For an email object, it also checks subject line breaks, the 150-word limit, exact employer and role names, and the candidate name.

The `factual_review` field stays pending. Passing visible checks would still require comparing each claim against the résumé. A draft could mention the right company and still invent a qualification.

Read `generated_text` alongside `raw_generated_text`. Removing a model boundary token is part of decoding. The checker leaves missing JSON braces, prose before an object and unfinished sentences visible in the record.

## 7. Reproduce a smaller experiment

Use a separate output file for your practice run.

```powershell
& $careerPilotPython -X utf8 run_inference.py --max-new-tokens 64 --output results/practice.json
```

This changes the full-budget calls to 64 new tokens. The paired cache calls retain the 16-token allowance in `settings.json`. Compare the resulting stop reasons and text with the saved 128-token run.

```powershell
$practice = Get-Content -Raw -LiteralPath results/practice.json -Encoding utf8 | ConvertFrom-Json
$practice.runs | Select-Object name, generated_tokens, generation_seconds, stop_reason
```

**Questions to answer.** Did lowering the cap cut the text before a sentence or JSON boundary? Did increasing it produce the requested format? Which measurements directly compare equal generation lengths?

The loader accepts IDs from the training partition. Use `--sample-id` to select another training example when you explore further. Keep validation for selecting later configurations and test for final evaluation. The current run experiments with C01-J01.

If model files are absent, run the Phase 2 downloader. If the data fingerprint check fails, inspect or rebuild the Phase 1.7 split outputs. If the context check rejects the prompt and allowance, reduce the requested output budget or deliberately shorten the input.

## 8. Run the checks and explain the result

```powershell
& $careerPilotPython -X utf8 -m unittest -v test_inference
```

The seven tests run without loading model weights. They cover excluding reference answers, refusing a held-out ID, strict JSON checks, visible email constraints, continuation slicing, EOS at the token cap, invalid budgets, context overflow and preservation of completed calls when a later call fails. [Read the tests](test_inference.py)

Write your answers after inspecting the recorded report.

1. Where is the reference assistant turn excluded?
2. Which tokens were returned by the model and which slice became the generated answer?
3. What caused each run to stop?
4. Are repeated cached calls identical in this environment?
5. Do the cached and uncached 16-token outputs agree, and how do their timings compare?
6. Does the generated output satisfy the requested format? Which source facts would you check next?
7. Why can a reliable inference pipeline still produce an unsuitable email?

The Phase 3 result is a measured generation trace for one training case. We will use the recorded format and content failures to formulate the prompt experiments in Phase 4.
