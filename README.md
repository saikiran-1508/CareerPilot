# CareerPilot

An AI engineering learning project about writing short, truthful job application emails from a résumé and a job posting. The experiment will compare a pretrained model with a fine-tuned version of the same model. The applicant reviews the draft before it goes anywhere.

**Start with [Phase 1.1 · Explore the first dataset](phases/01-dataset/01-collection/NOTES.md).** The lesson explains each command, walks through one record and shows how to reproduce the findings on Windows. You can also [read the executed notebook on GitHub](phases/01-dataset/01-collection/01_explore_cover_letters.ipynb) or open [the HTML report](phases/01-dataset/01-collection/01_cover_letters.html) in a browser after cloning.

## What we found so far

Phase 3 records full continuation generation with cache and token-budget experiments. The local model repeated résumé wording and failed the requested JSON email format in this run. The notes include measured timings, raw outputs and recovery from interrupted experiments. [Phase 3 learning notes](phases/03-inference/NOTES.md)

Phase 2 contains CPU experiments with a pinned SmolLM2 model. Follow token IDs into embeddings and attention, inspect next-token probabilities, and reproduce the assistant-only loss calculation. [Phase 2 learning notes](phases/02-llm-fundamentals/NOTES.md)

Phase 1.7 groups the reviewed pilot by candidate into 18 training, 6 validation and 6 test applications, with matching instruction sets. The notes explain membership, overlap checks and the limitations of two-candidate holdouts. [Phase 1.7 learning notes](phases/01-dataset/07-splits/NOTES.md)

Phase 1.6 records an AI quality and factual review of all 30 applications, with 12 revisions and 18 retained originals. The reviewed emails and instruction answers remain pending human approval. [Phase 1.6 learning notes](phases/01-dataset/06-review/NOTES.md)

Phase 1.5 exports the 30 applications into instruction conversations with source identifiers and a reproducible manifest. Each conversation pairs the résumé and vacancy with the draft reference email. [Phase 1.5 learning notes](phases/01-dataset/05-instructions/NOTES.md)

Phase 1.4 defines and validates the 18 fields in a cleaned pilot application. Use the field guide to inspect a real record and try the validator on a deliberately incomplete match annotation. [Phase 1.4 learning notes](phases/01-dataset/04-schema/NOTES.md)

Phase 1.3 provides a cleaned working copy and a before-and-after audit of all 30 applications. Run the lesson to reproduce the audit and practice cleaning an example. [Phase 1.3 learning notes](phases/01-dataset/03-cleaning/NOTES.md)

Phase 1.2 contains 30 original fictional application examples. Follow one candidate across three openings, rebuild the dataset and check your results. [Phase 1.2 learning notes](phases/01-dataset/02-pilot/NOTES.md)

We inspected 1,162 rows of [ShashiVish/cover-letter-dataset](https://huggingface.co/datasets/ShashiVish/cover-letter-dataset). One letter claims a 20% sales increase without supporting evidence in its inputs. Another switches employers mid-letter. Of 349 test rows, 54 have letter text that also appears in training.

We will use this snapshot for exploration. Training and testing require reviewed examples, clear reuse terms and an independent test set. No model has been trained or deployed.

## Learning path

Each numbered folder contains a guide, an exercise and a way to check your understanding. Dataset phases 1.1 through 1.7 and the Phase 2 and 3 experiments include recorded results and reproduction commands.

| Guide | What you will learn | Progress |
| --- | --- | --- |
| [0 · Project design](phases/00-design/NOTES.md) | Define the task, the evidence and the failure cases. | Initial design |
| [1 · Dataset preparation](phases/01-dataset/NOTES.md) | Inspect a public dataset and plan reviewed examples. | In progress |
| [2 · LLM fundamentals](phases/02-llm-fundamentals/NOTES.md) | See how a model reads and predicts text. | Experiments completed |
| [3 · Model inference](phases/03-inference/NOTES.md) | Run one model and record the settings. | Experiments completed |
| [4 · Baseline email generator](phases/04-baseline/NOTES.md) | Compare two ways to prompt the model. | Planned |
| [5 · Context engineering](phases/05-context/NOTES.md) | Choose résumé facts that support the job requirements. | Planned |
| [6 · Evaluation](phases/06-evaluation/NOTES.md) | Measure factuality, relevance and writing quality. | Planned |
| [7 · Supervised fine-tuning](phases/07-fine-tuning/NOTES.md) | Adapt the same model using reviewed examples. | Planned |
| [8 · Model comparison](phases/08-comparison/NOTES.md) | Compare drafts on unseen cases with a fair test. | Planned |
| [9 · Application development](phases/09-application/NOTES.md) | Connect each module to an editable draft. | Planned |
| [10 · Deployment and monitoring](phases/10-deployment/NOTES.md) | Package the application and detect regressions. | Planned |

## Get a local copy

If you already have this project open, skip cloning. Otherwise run these commands in PowerShell.

```powershell
git clone https://github.com/saikiran-1508/CareerPilot.git
Set-Location CareerPilot
```

Follow the [environment setup and notebook walkthrough](phases/01-dataset/01-collection/NOTES.md#2-prepare-python). The notebook fetches two verified Parquet files on the first run. Raw files and the local Python environment are excluded from Git.

See [the Git walkthrough](phases/00-design/git-workflow.md) to learn how the repository was created and how to save later lessons.
