# Dataset source and integrity

[Walkthrough](README.md) · [Notebook](01_explore_cover_letters.ipynb)

## What we selected

[ShashiVish/cover-letter-dataset](https://huggingface.co/datasets/ShashiVish/cover-letter-dataset) pairs candidate and role details with a letter. That makes it useful for asking whether a generated claim is supported. A candidate-job match score alone would give us no writing sample to check.

The [dataset card at the inspected revision](https://huggingface.co/datasets/ShashiVish/cover-letter-dataset/blob/25dd9bc5278725231b6cdd204200794c5ecf66ba/README.md) describes nine fields. It leaves the origin of the writing, human review and reuse license unspecified. We are using this copy for local exploration. Resolve those questions before including any records in a training or redistribution plan.

## How to check the source yourself

We requested the file list and identifiers from Hugging Face. In PowerShell, run these read-only commands.

```powershell
$revision = '25dd9bc5278725231b6cdd204200794c5ecf66ba'
$uri = "https://huggingface.co/api/datasets/ShashiVish/cover-letter-dataset/revision/${revision}?blobs=true"
$metadata = Invoke-RestMethod -Uri $uri
$metadata.sha
$metadata.siblings | Select-Object rfilename, size, lfs
```

A **revision** selects the exact snapshot. A **checksum** is a fingerprint for a file. If the source changes in the future, the notebook will still request this version and compare the bytes with the expected checksums.

| Local file | Source file | Bytes |
| --- | --- | ---: |
| train.parquet | train-00000-of-00001-b1700331af6d3576.parquet | 349,799 |
| test.parquet | test-00000-of-00001-460abe60f17dbc1c.parquet | 157,719 |

The notebook's first cell creates **data/raw/cover-letter-dataset** under the project root and fetches the two missing files. After running it, inspect the fingerprints from the project root.

```powershell
Get-FileHash -Algorithm SHA256 -Path 'data/raw/cover-letter-dataset/*.parquet' | Format-List
```

| Split | Expected SHA-256 |
| --- | --- |
| Train | `1503920e3a1a3300ec8d3591ef5574c9ebdcedf2dc178338845fb6a5770c38a3` |
| Test | `72ca3412962a12e8af602888fbd96c4a7ef03ea777e57193f51442dcc90a76e5` |

Uppercase and lowercase hexadecimal digits represent the same value. If the hashes differ, stop and inspect your copy before continuing. Matching hashes tell us we read the intended bytes. We still need to check the truth of each writing example.
