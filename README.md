# CareerPilot

An AI engineering learning project about writing short, truthful job application emails from a résumé and a job posting. The experiment will compare a pretrained model with a fine-tuned version of the same model. The applicant reviews the draft before it goes anywhere.

**Start with [Phase 1.1 · Explore the first dataset](phases/01-dataset/01-collection/README.md).** The lesson explains each command, walks through one record and shows how to reproduce the findings on Windows. You can also [read the executed notebook on GitHub](phases/01-dataset/01-collection/01_explore_cover_letters.ipynb) or open [the HTML report](phases/01-dataset/01-collection/01_cover_letters.html) in a browser after cloning.

## What we found so far

We inspected 1,162 rows of [ShashiVish/cover-letter-dataset](https://huggingface.co/datasets/ShashiVish/cover-letter-dataset). One letter claims a 20% sales increase without supporting evidence in its inputs. Another switches employers mid-letter. Of 349 test rows, 54 have letter text that also appears in training.

We will use this snapshot for exploration. Training and testing require reviewed examples, clear reuse terms and an independent test set. No model has been trained or deployed.

## Learning path

Each numbered folder contains a guide, an exercise and a way to check your understanding. Planned guides describe future experiments. The recorded results are in Phase 1.1.

| Guide | What you will learn | Progress |
| --- | --- | --- |
| [0 · Project design](phases/00-design/README.md) | Define the task, the evidence and the failure cases. | Initial design |
| [1 · Dataset preparation](phases/01-dataset/README.md) | Inspect a public dataset and plan reviewed examples. | In progress |
| [2 · LLM fundamentals](phases/02-llm-fundamentals/README.md) | See how a model reads and predicts text. | Planned |
| [3 · Model inference](phases/03-inference/README.md) | Run one model and record the settings. | Planned |
| [4 · Baseline email generator](phases/04-baseline/README.md) | Compare two ways to prompt the model. | Planned |
| [5 · Context engineering](phases/05-context/README.md) | Choose résumé facts that support the job requirements. | Planned |
| [6 · Evaluation](phases/06-evaluation/README.md) | Measure factuality, relevance and writing quality. | Planned |
| [7 · Supervised fine-tuning](phases/07-fine-tuning/README.md) | Adapt the same model using reviewed examples. | Planned |
| [8 · Model comparison](phases/08-comparison/README.md) | Compare drafts on unseen cases with a fair test. | Planned |
| [9 · Application development](phases/09-application/README.md) | Connect each module to an editable draft. | Planned |
| [10 · Deployment and monitoring](phases/10-deployment/README.md) | Package the application and detect regressions. | Planned |

## Get a local copy

If you already have this project open, skip cloning. Otherwise run these commands in PowerShell.

```powershell
git clone https://github.com/saikiran-1508/CareerPilot.git
Set-Location CareerPilot
```

Follow the [environment setup and notebook walkthrough](phases/01-dataset/01-collection/README.md#2-prepare-python). The notebook fetches two verified Parquet files on the first run. Raw files and the local Python environment are excluded from Git.

See [the Git walkthrough](phases/00-design/git-workflow.md) to learn how the repository was created and how to save later lessons.
