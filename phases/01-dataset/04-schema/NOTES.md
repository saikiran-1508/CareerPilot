# Phase 1.4 · Define the cleaned pilot schema

A schema describes what one application record can contain. Our input is the JSONL file from Phase 1.3. Each line is a complete record pairing a résumé with an opening and a draft email. [Open the cleaned pilot](../03-cleaning/pilot.cleaned.jsonl)

## 1. Inspect a real record

From the project root, run these commands in PowerShell.

```powershell
Set-Location .\phases\01-dataset\04-schema
python ..\03-cleaning\clean_pilot.py --check
$source = '..\03-cleaning\pilot.cleaned.jsonl'
$rows = @(Get-Content -LiteralPath $source -Encoding utf8 | ForEach-Object { ConvertFrom-Json -InputObject $_ })
$rows.Count
$rows[0].PSObject.Properties.Name
$rows[0] | Format-List sample_id, job_role, company_name, supported_facts, evidence_gap
```

Expect 30 rows. The first is Mira Sen's application for Graduate API Developer at Elm Quay, identified by `C01-J01`. All 30 records have the same 18 keys. Ten records contain JSON null in `evidence_gap`. The other twenty contain text. PowerShell displays null as a blank value. Use `$null -eq $rows[0].evidence_gap` to inspect it directly.
