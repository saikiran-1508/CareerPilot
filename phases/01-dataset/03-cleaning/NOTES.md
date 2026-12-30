# Phase 1.3 · Clean a working copy of the pilot

In this lesson you will read the saved Phase 1.2 examples, apply a small set of cleaning rules and measure their effects. Start from the committed JSONL so you can reproduce the experiment. [Phase 1.2 source](../02-pilot/pilot.jsonl)

## 1. Establish a baseline

From the project root, open PowerShell and run the following commands.

```powershell
Set-Location .\phases\01-dataset\03-cleaning
python ..\02-pilot\explore_pilot.py
$source = '..\02-pilot\pilot.jsonl'
$originalHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$originalHash
```

The source has 30 applications, 10 candidates and 30 openings. Ten strong matches have a JSON null in the evidence gap field. The authors used null here to mean that they recorded no gap for this opening. A candidate's experience can still be unknown. Keep the original marker and rely on the résumé for factual claims.

The SHA-256 of the source bytes used for this lesson was `ed2e489aebfd5f9f5497574ca3419871b70bc2744927abc74b713749856bfb74`. PowerShell may display it in uppercase.
