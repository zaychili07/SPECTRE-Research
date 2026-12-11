# PSS-SPECTRE — Operator Quick Reference v1.0.0

**Authority:** PSS-SPECTRE-GOV-OPS-001; supplement only. Full mission lock controls on disagreement.

| Situation | Default operational venue | Required boundary |
|---|---|---|
| Writing/debugging source or reviewing scientific docs | VS Code | Changes versioned, no silent rewrite of frozen tests |
| Running approved tests or research stages | Windows PowerShell | Exact `D:\PSS-SPECTRE\.venv\Scripts\python.exe` |
| Installing dependencies | Governed SPECTRE environment via explicit Python | New license/version/hash/environment record; authorization before installation |
| Receiving release ZIP | Downloads then `D:\PSS-SPECTRE\packages\<release>` | Verify issuer + expected SHA; safe staging; no blind overwrite |
| Reading raw competition data | `D:\CASMI\data\raw\kaggle\2026-09-27` | Immutable source with exact checksums |
| Producing derived outputs | `D:\PSS-SPECTRE\outputs\<stage>\<run-id>` | New run directory; report + receipt + hashes |
| Downloading official data or final submission | Kaggle CLI/web/notebook | Competition rules; final offline <=9h; `submission.csv` |
| Scientific advancement | PSS governance review | PASS/HOLD/FAIL scoped to reviewed evidence |

## Mandatory operational sequence

**ISSUE -> ACQUIRE -> HASH VERIFY -> ARCHIVE ON D: -> SAFE STAGE -> INSTALL/VERIFY -> CONTRACT TEST -> SCOPED RUN -> CAPTURE -> REVIEW -> AUTHORIZE NEXT STAGE.**

## STOP/HOLD immediately when

- Any identity/hash/schema/dependency mismatch, unsafe extraction or governed overwrite conflict appears.
- The stage requests unapproved source columns or touches immutable raw input.
- Contract tests fail or the scientific report is incomplete.
- A request tries to convert a console PASS into scientific validation without review.

## Canonical Python check from normal PowerShell

```powershell
$root = 'D:\PSS-SPECTRE'
$py = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $py)) { throw 'SPECTRE Python missing' }
& $py --version
& $py -m pip freeze --all
```

**Reminder:** `.venv` activation is optional. Normal Windows PowerShell is an approved execution surface; VS Code is our primary development surface.

**Current gate (2026-10-14):** E0-C1 reported complete; upload JSON report and console summary for independent reconciliation before any E0-C2 run.

