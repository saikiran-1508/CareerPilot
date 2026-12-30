# Phase 1.1 · Explore a dataset for the first time

[Phase 1](../README.md) · [Open the notebook](01_explore_cover_letters.ipynb) · [Offline report](01_cover_letters.html) · [Practice with answers](practice.md)

**Question for this lesson** Can we give a model these examples and trust it to learn how to write an accurate application email?

We inspected [ShashiVish/cover-letter-dataset](https://huggingface.co/datasets/ShashiVish/cover-letter-dataset). Its 1,162 rows are useful for learning inspection techniques. We found duplicated answers, unsupported claims and missing email subjects. We have kept the snapshot separate from any future training data.

## 1. Choose how to explore

- **Read first.** Open `01_cover_letters.html` from this folder in a browser. Expand “View Python” under a question to see its code. No installation or model is needed.
- **Learn by doing.** Run the six code cells in `01_explore_cover_letters.ipynb`. Use the steps below to inspect a different record, change the length limit and check your results.
- **Check the source.** The [source note](source.md) explains where the data came from, how to verify both files and what the dataset author left unspecified.

## 2. Prepare Python

We ran the analysis in Python 3.13.1 with pandas 2.3.3 and PyArrow 26.0.1. The following steps create an isolated environment so you can repeat it. If you use an existing kernel with those packages, skip to section 3.

Open PowerShell in the folder containing the project README and the phases directory. This workspace is in a folder named `poilot`. A fresh clone will usually be called `CareerPilot`.

```powershell
Get-Location
Test-Path -LiteralPath .\phases\01-dataset\01-collection
python --version
```

Expect `True` on the second line. Check that Python reports 3.13 before following the tested package combination.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\phases\01-dataset\01-collection\requirements.txt
.\.venv\Scripts\python.exe -m pip install jupyterlab
.\.venv\Scripts\python.exe -m jupyterlab
```

The first command creates a private Python installation for this project. The next installs pandas to work with tables and PyArrow to read the Parquet files. The last two install and launch the notebook editor. Using the interpreter path directly avoids PowerShell activation issues.

## 3. Open and run the notebook

1. In JupyterLab, open **phases → 01-dataset → 01-collection → 01_explore_cover_letters.ipynb**.
2. Choose the Python kernel from the project environment. A kernel is the process that remembers the variables created by your earlier cells.
3. Click the first code cell and press **Shift + Enter**. Move down in order. A cell with a star beside it is still running.
4. On the first run in a new checkout, the notebook needs internet access for two small files. This workspace already has them. Later runs verify and reuse the local copies.
5. To repeat the experiment from an empty Python session, restart the kernel and run all cells.

## 4. Understand each cell

### Cell 1 · Turn the files into tables

`pd.read_parquet` returns a DataFrame, a table with named columns. The published train and test files stay separate as `train` and `test`. We also build `df` with `pd.concat` for a combined overview. Its two index levels preserve each row's split and original position.

**Check** 813 training rows + 349 test rows = 1,162 rows. Each has nine columns. These split names come from the publisher. No training took place here.

### Cell 2 · Understand what the model would see

Run `inspect_row(8)`. Pandas starts this index at zero, so this is the ninth training example. Read the candidate details and vacancy before looking at the letter.

| Source | Fields | What to ask |
| --- | --- | --- |
| Employer | Job Title, Hiring Company, Preferred Qualifications | What does this role need? |
| Candidate | Applicant Name, Past Working Experience, Current Working Experience, Skillsets, Qualifications | What can this person honestly say? |
| Reference | Cover Letter | Does the draft connect those facts correctly? |

For the AI Engineer role at IBM, the applicant's AI degree is relevant. Notice how preferred qualifications and candidate qualifications belong to different people. Mixing them can turn an employer's wish into an invented achievement.

### Cell 3 · Count missing fields and roles

`fillna("")` makes missing cells easy to check. `str.strip()` removes spaces around each value. `eq("")` marks blank fields. `any(axis=1)` asks whether at least one column is blank in each row. We found 24 affected rows. A single row can have several blanks.

We count roles using a separate Series. Calling `casefold()` lets us count uppercase and lowercase versions together. There are 67 raw title strings and 61 after normalization. Data Scientist alone accounts for 515 rows, or 44.3%. That is a reason to seek greater variety when collecting our own examples.

### Cell 4 · Test an email constraint

`letters.str.split().str.len()` counts whitespace-separated words per letter. The median is 108.5. Exactly 512 letters exceed our proposed 150-word limit. The reference field has no lines beginning with a Subject label followed by a colon. We also lack a dedicated subject column.

### Cell 5 · Investigate suspicious statements

In a fresh code cell run `inspect_row(162, show_letter=True)`. Look for evidence of the stated sales increase in the original fields. Now try row 140 and follow the employer name throughout the letter.

A text search only finds matching strings. Read surrounding sentences before deciding whether a claim is supported. See [our review notes](review.md) for both examples.

### Cell 6 · Find repeated answers

`test[target].isin(train[target])` gives one True or False value per test row. Summing counts True values. The mean gives the affected fraction. We found 54 affected rows out of 349, or 15.5%. Those rows contain 45 distinct shared letters. Only one test row matches a training row in all nine fields.

**Why this matters** A model could repeat a familiar answer on part of the test. A strong score would then be harder to interpret. We will design a separate evaluation set for CareerPilot.

## 5. If something goes wrong

| Symptom | What to check |
| --- | --- |
| Python cannot import pandas or PyArrow | Run `import sys` and `print(sys.executable)` in a cell. Check that it points to the environment you installed into. |
| NameError mentioning train or df | Restart the kernel and run from cell 1. |
| Missing project folder | Launch Jupyter from the folder that contains phases. |
| A download fails | Check access to Hugging Face and the pinned URLs in cell 1. You can read the saved outputs offline. |
| Checksum mismatch | Compare your local hashes with [the source note](source.md) before using the files. |

## 6. Finish the lesson

Try the [short exercises](practice.md) before looking at their answers. You are done when you can explain why 54 matching letters and one matching row are both correct, and why this dataset needs further review before reuse.
