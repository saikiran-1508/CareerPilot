# Phase 2 · LLM fundamentals

You will follow a résumé sentence through tokenization, embedding lookup, causal attention and next-token prediction. Then you will inspect the assistant response tokens that would contribute to supervised fine-tuning loss. The runnable exercises use small, explicit calculations and the pretrained SmolLM2-135M-Instruct model on CPU.

[Model specification](model_spec.json) · [Recorded tokenizer results](results/tokens.json) · [Recorded model results](results/model.json) · [Learning path](../../README.md)

## 1. Prepare the project environment

The machine used for this lesson has Python 3.13.1 and CPU PyTorch 2.10.0. Its installed Transformers 4.54.0 required a compatible Hub version. We created a project virtual environment that reuses the installed PyTorch and installed huggingface-hub 0.34.4 locally. The working package versions are in [requirements.txt](requirements.txt).

For a fresh checkout, run the following from the project root. Creating a new environment uses its own installed packages. An existing environment can use the same pinned requirements.

```powershell
if (-not (Test-Path -LiteralPath .venv\Scripts\python.exe)) { python -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r phases\02-llm-fundamentals\requirements.txt
Set-Location phases\02-llm-fundamentals
$careerPilotPython = (Resolve-Path ..\..\.venv\Scripts\python.exe).Path
& $careerPilotPython -c "import torch, transformers; print(torch.__version__, transformers.__version__)"
```

Our run prints `2.10.0+cpu 4.54.0`. Installation time and wheel sizes depend on your platform. The commands below use `-X utf8` for readable output in Windows terminals.

## 2. Download and identify the model

```powershell
& $careerPilotPython -X utf8 download_model.py
```

This first run needs internet access. The downloader fetches eight files from a fixed revision and stores them under `data/models/smollm2-135m-instruct` in the project root. The weights are about 269 MB. The model folder is ignored by Git. The script checks file sizes and the published SHA-256 for the weights, then records hashes for all files in a local download manifest. Later runs verify and reuse the files.

We chose the 135M instruction model to make its internal calculations accessible on CPU. The upstream model card lists the model under Apache-2.0 and describes its instruction training. [SmolLM2 model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct)

The model specification pins revision `12fd25f77366fa6b3b4b768ec3050bf629380bac`. A model revision identifies the snapshot used by the exercises. The tokenizer and weights come from that same snapshot. The inference scripts load local files.

## 3. Inspect tokenization

```powershell
& $careerPilotPython -X utf8 token_lab.py
```

A tokenizer converts text into pieces and integer IDs. This model uses a byte-level subword vocabulary. Common pieces can cover whole words, while other words span several pieces. The program prints four examples and checks that decoding the complete sequence reproduces each input exactly.

For `I built a FastAPI service in Python.` we measured seven whitespace-separated words and nine tokens.

| Token ID | Vocabulary piece |
| ---: | --- |
| 57 | I |
| 2837 | Ġbuilt |
| 253 | Ġa |
| 17386 | ĠFast |
| 16073 | API |
| 2754 | Ġservice |
| 281 | Ġin |
| 5905 | ĠPython |
| 30 | . |

The displayed `Ġ` represents a preceding space in these vocabulary pieces. In the terminal the script displays it as `\u0120`. Byte-level pieces for accented words can look unfamiliar in the vocabulary. Read the decoded full sequence to check the text.

Standalone `FastAPI` and `fastapi` both use two tokens, but their IDs differ. Leading whitespace can also change which vocabulary entry is selected. The script saves these observations to `results/tokens.json`.

**Try it.** Add a name or a C++ project sentence to the tuple of examples in `token_lab.py`. Predict the token count, run the script and compare. Restore the original examples if you want the saved report to match the recorded lesson.

## 4. Follow an embedding lookup

```powershell
& $careerPilotPython -X utf8 model_lab.py
```

This script runs the real-model experiments for steps 4, 7 and 8 together and saves `results/model.json`. Loading the model can take some time on the first run.

A token ID selects a row from a learned embedding table. For this model the table has **49,152 rows and 576 coordinates per row**. The nine-token example produces a tensor with shape `[1, 9, 576]`, meaning one sequence, nine positions and 576 numbers at each position.

The string ` Python API Python` produces IDs `[5905, 12077, 5905]`. The two Python positions initially select identical rows. After the transformer processes their positions and context, their final hidden vectors differ. The recorded maximum absolute coordinate difference is about 21.7034. Its magnitude alone has no calibrated semantic meaning.

```mermaid
flowchart LR
    A[Text] --> B[Token IDs]
    B --> C[Embedding vectors]
    C --> D[Transformer layers]
    D --> E[Logits for vocabulary]
    E --> F[Next-token choice]
    F --> G[Append token and repeat]
    G --> B
```

## 5. Calculate causal attention by hand-sized matrices

```powershell
& $careerPilotPython -X utf8 attention_lab.py
```

The vectors in this exercise are invented and labeled Python, API and experience for readability. They let you see every number.

1. Each input vector is multiplied by a query, key and value matrix to produce Q, K and V.
2. Each query is compared with permitted keys using `Q @ K.T / sqrt(d)`. Here `d` is two.
3. A causal mask sets future-position scores to negative infinity.
4. Softmax converts each row of permitted scores into weights.
5. Multiplying the weights by V combines information from those positions.

The resulting weights are approximately:

```text
[[1.0000, 0.0000, 0.0000],
 [0.3302, 0.6698, 0.0000],
 [0.2483, 0.2483, 0.5035]]
```

The first position can use only itself. The second can use the first two. The last can use all three. Each row sums to one. The script changes the final input vector and verifies that the earlier outputs stay the same. It also compares the calculation with PyTorch's scaled dot-product attention. [PyTorch attention reference](https://docs.pytorch.org/docs/2.10/generated/torch.nn.functional.scaled_dot_product_attention.html)

A residual connection adds the attention result back to the input. A feed-forward network then transforms each position's features. Our arithmetic example uses identity Q/K matrices, a small value projection and ReLU. The full checkpoint uses learned projections, RMS normalization and a gated feed-forward network with SiLU. Rotary positional encoding changes query and key representations according to their positions.

The checkpoint has 30 layers, nine query heads and three key/value heads with 64 coordinates per head. It shares key/value heads among groups of query heads. The actual attention tensor for the nine-token example has shape `[1, 9, 9, 9]`: batch, query head, query position and key position. The script checks that every future-position weight is zero.

**Try it.** Change the value projection in `attention_lab.py`. Predict whether the attention weights will change. With the same Q and K they should stay the same, while the combined context vectors change. An attention weight by itself cannot establish factual support for an email claim.

## 6. Convert logits into a token choice

```powershell
& $careerPilotPython -X utf8 decoding_lab.py
```

A final projection produces one score, called a logit, for each vocabulary entry. Softmax turns the scores into a probability distribution. The arithmetic exercise assigns invented scores `[3, 2, 0]` to three possible next pieces, Python, AWS and Java.

| Temperature | Python | AWS | Java |
| ---: | ---: | ---: | ---: |
| 0.5 | 0.8789 | 0.1189 | 0.0022 |
| 1.0 | 0.7054 | 0.2595 | 0.0351 |
| 2.0 | 0.5465 | 0.3315 | 0.1220 |

The script divides logits by a positive temperature before softmax. Lower temperatures concentrate the distribution. Greedy decoding chooses the largest score. Top-k limits sampling to the k largest scores. Top-p retains the smallest descending set whose cumulative probability reaches the chosen threshold. The example shows k=2 and p=0.8. Sampling draws a token from the resulting probabilities. A fixed seed helps reproduce that draw in the same environment.

The real-model script begins with `I built a service using` and appends the greedy choice four times. Our measured continuation is shown below.

```text
I built a service using the `requests`
```

After each token the model uses the expanded context to predict the next one. We recompute the prefix with `use_cache=False` to make that loop explicit. A KV cache can retain earlier key and value computations to reduce repeated work during generation.

## 7. Compare two real prompts

The model exercise reads only the first instruction example in the training partition, C01-J01. It passes the system and user messages through the tokenizer's chat template. Then it repeats the run with the words Python and removed from the résumé sentence. The job description remains the same.

Chat templates insert the model's role and boundary tokens. We use `add_generation_prompt=True` for the prompt so the next token belongs to the assistant turn. [Hugging Face chat-template guide](https://huggingface.co/docs/transformers/chat_templating)

| Measurement | Original résumé | Python removed from résumé |
| --- | ---: | ---: |
| Prompt tokens | 266 | 264 |
| Probability of token 18, a quotation mark | 0.23339234 | 0.22141390 |

In both conditions the quotation mark is the most probable next token. Other probabilities and their order change. The report stores the five most probable vocabulary entries for each prompt and the probability of the same probe token under both conditions. The five probabilities are taken from the full vocabulary distribution and do not sum to one.

This observation shows a context effect at the first response token. It provides no evidence that the model would avoid inventing Python experience in a complete letter. The quotation mark also illustrates that a likely next token can lead to a poorly formatted answer. A later generation and evaluation phase will test complete outputs.

**Try it.** Inspect `context_comparison` in the saved JSON and compare the two user messages. Check that only the résumé text changed. Ask which qualification still occurs in the posting and why its presence cannot establish the candidate's experience.

## 8. Inspect assistant-only training labels

The model script then formats the complete C01-J01 conversation, including the reference assistant answer. It checks that the generation prompt is an exact token prefix of the complete conversation for this tokenizer.

Our example has 384 tokens in total. The first 266 are prompt tokens. The remaining 118 include the JSON reference answer and the template's response-ending content.

For loss calculation, we set the prompt labels to `-100`, which the loss ignores. At each remaining prediction position, the target is the next token in the reference. The model compares logits at positions up to the penultimate token with labels shifted one position forward. The first answer token is therefore predicted from the last prompt position. Padding labels should also be ignored in a later batched trainer.

The script computes this shifted cross-entropy manually and checks it against the model's built-in loss. Both measured **1.893844** for this reference. The small decoding exercise also shows `-log(p_target)` and confirms it matches cross-entropy for a single target. [PyTorch cross-entropy reference](https://docs.pytorch.org/docs/2.10/generated/torch.nn.CrossEntropyLoss.html)

In training, backpropagation computes how the loss changes with each trainable parameter. An optimizer uses those gradients and a learning rate to update parameters. The current script computes the loss in inference mode and records `weights_updated: false`. The number tells us how well this model predicts one reference under the selected masking. It cannot measure application email quality on its own.

Pretraining teaches next-token patterns across a broad corpus. Instruction tuning uses formatted requests and desired responses to adapt the behavior. CareerPilot's later fine-tuning experiment will use approved examples and preserve the candidate partitions.

## 9. Read the saved results and check your understanding

```powershell
$tokens = Get-Content -Raw -LiteralPath results/tokens.json -Encoding utf8 | ConvertFrom-Json
$measured = Get-Content -Raw -LiteralPath results/model.json -Encoding utf8 | ConvertFrom-Json
$tokens.examples | Select-Object text, word_count, token_count
$measured.architecture | Format-List
$measured.assistant_loss | Format-List
```

The JSON reports contain the actual run's model revision, package versions, tensor shapes, token tables and predictions. The real-model report also fingerprints the training instruction file. Rerunning the scripts replaces the reports. Small floating-point differences can occur on different hardware or library versions.

Each runnable exercise contains assertions for its central claims. Tokenization must round-trip, causal attention must match PyTorch's implementation, future weights must be zero, repeated token embeddings must initially match, and the two shifted loss calculations must agree.

If imports fail, run the command with the project interpreter stored in `$careerPilotPython` and compare installed versions with the requirements. If a model file is missing, rerun the downloader. If verification fails, inspect the reported file and its size or checksum before running the model.

Write your own answers before checking the code:

1. Why can one word use two or more tokens?
2. Why do the two Python positions start with the same embedding and finish with different hidden vectors?
3. Which causal-mask entries prevent an earlier position from seeing a later one?
4. How does raising temperature affect the highest-probability token's share?
5. Why is a probability of an AWS-related token insufficient evidence of AWS experience?
6. Which label predicts the first assistant token, and which labels are ignored?
7. What would need to be added to turn a loss calculation into a parameter update?

You have completed the exercises when you can reproduce the token counts, explain the attention matrix and trace the prompt/answer boundary in the saved report. Phase 3 will use these concepts to run and measure complete draft generation.
