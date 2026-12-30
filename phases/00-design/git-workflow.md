# How we save each lesson in Git

[Project design](README.md) · [Project home](../../README.md)

Git saves local snapshots called commits. GitHub stores a remote copy only after a push. The current workflow keeps commits local until the owner requests a push.

## 1. Understand the first commit

These commands explain the setup of this project. They are for a new, empty folder. **Skip them in an existing checkout.** The README here already contains the learning path.

```powershell
git init
Set-Content -LiteralPath README.md -Value '# CareerPilot' -Encoding utf8
git add README.md
git commit -m "first commit"
git branch -M main
git remote add origin https://github.com/saikiran-1508/CareerPilot.git
```

- `init` creates a hidden Git directory. The README gives visitors a starting point.
- `add` stages a specific file for the next snapshot. Editing it again requires staging it again.
- `commit` records what was staged. Its short identifier lets us inspect that snapshot later.
- `branch` names the working branch. `origin` is the local nickname for the GitHub URL.

We checked the remote before publishing anything. A configured remote alone does not upload files.

## 2. Read the actual history

Run from the project root.

```powershell
git status --short --branch
git remote -v
git log --oneline --reverse
git log --oneline -- phases/01-dataset
git show --stat HEAD
git check-ignore -v data/raw/cover-letter-dataset/train.parquet
```

The first command shows the branch and uncommitted changes. The next two show the remote and local snapshots. The filtered log shows just one phase. The last command explains which rule keeps the downloaded data out of commits.

## 3. Save a later lesson

After you edit a file, inspect the change, stage only the relevant files, then check what will enter the commit. For example, after adding a genuine finding to the Phase 1 guide, run the following.

```powershell
git diff -- phases/01-dataset/README.md
git add -- phases/01-dataset/README.md
git diff --cached
git commit -m "Phase 1: explain the new data quality finding"
```

For each phase, aim for eight or more meaningful checkpoints. Separate the learning goal, data contract, setup, first experiment, checks, findings, reproducibility and final lesson when those changes exist. Avoid committing raw résumés, credentials, unreviewed notebook outputs or empty changes.

## 4. Publish only when requested

After reviewing the local history, the first publication command is `git push -u origin main`. It uploads commits on main and establishes which remote branch to track. Later pushes can use `git push`. Stop and inspect any unexpected remote changes instead of overwriting them.
