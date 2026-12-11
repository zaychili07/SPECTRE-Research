# PSS-SPECTRE — Operational Workflow Mission Lock

**Document ID:** PSS-SPECTRE-GOV-OPS-001  
**Version:** 1.0.0  
**Prepared:** 2026-10-14  
**Status:** OWNER-DIRECTED / ISSUED FOR LOCAL ADOPTION  
**Applies to:** All SPECTRE development, authorized local execution, approved release packages, data acquisition, evidence capture and Kaggle proving-ground activity  
**Supersession:** No earlier operating lock superseded. Does not override scientific mission, PSS global doctrine, or experiment-specific HOLDs.  
**Mission principle:** *One tool, one clear responsibility; one run, one declared scope; one result, one preserved evidence record.*

## 1. Purpose and Authority

This lock establishes the standard operating route for PSS-SPECTRE research, package handling, local scientific execution, evidence capture, and Kaggle competition interaction. It prevents a tool from being treated as having authority beyond its assigned responsibility.

> **MISSION LOCK:** Scientific purpose is unchanged: reconstruct 2D molecular structure from fragmentary LC-MS/MS evidence while preserving uncertainty, contradictory observations, and provenance. The evidence-graph blueprint remains a research hypothesis, not an approved production architecture.

Authority hierarchy: PSS Global Doctrine and scientific mission > PSS-SPECTRE preflight and scientific governance > approved experiment/precommitment > this operational workflow > individual tool commands. A more convenient command never overrides an upstream HOLD.

- Scope: Windows local workflow, external D: SSD, VS Code, PowerShell, isolated Python environment, approved release packages, research documentation, and Kaggle proving ground.

- Non-scope: authorization of model training, scientific method adoption, new data licenses, competition submission, or changes to frozen benchmark definitions.


## 2. Tool Responsibility and Non-Authority Matrix

The assigned tool is the preferred operational venue, not a claim that it is technically incapable of other tasks. Execution inside VS Code's PowerShell terminal has the same scientific and file-governance obligations as ordinary Windows PowerShell.

| Environment | Authorized job | Does NOT independently authorize |
| --- | --- | --- |
| VS Code | Write, inspect, diff, debug and review code, experiments, schemas and documentation. | A scientific run may not claim PASS simply because code ran in the editor. |
| Windows PowerShell | Operate governed acquisition/deployment scripts, verify hashes, launch approved runs, collect outputs and receipts. | No change of scientific thresholds, data authority, or experimental scope. |
| SPECTRE .venv | Run approved Python with exact local interpreter and versioned dependencies. | No automatic pip installs, model adoption, or inheritance of global Python packages. |
| D: SSD SPECTRE workspace | Store versioned source, docs, approved packages, staging, outputs and derived data. | Does not replace the immutable Kaggle-source vault. |
| D: CASMI source vault | Preserve unmodified competition ZIP and extracted raw files, hashes and acquisition lineage. | No experimentation that rewrites raw files in place. |
| Kaggle web/CLI | Access official rules, announcements, dataset acquisition and competition resources. | A Kaggle download or leaderboard result is not independent scientific validation. |
| Kaggle notebook runtime | Exercise competition-constrained inference and final permitted submission path. | No claim of hidden-test ground truth or right to bypass compliance gates. |
| Research assistant/browser | Retrieve, compare, draft and review scientific/source evidence with citations. | Cannot execute on local D: or certify local files without user-supplied evidence. |
| Project Owner / PSS governance | Approve release scope, exceptions, method adoption and scientific advancement from reviewed evidence. | May not rewrite the record of a failed or exposed test as unseen success. |


## 3. Canonical Paths and Data Boundaries

| Purpose | Canonical location / identity |
| --- | --- |
| Project home | D:\PSS-SPECTRE |
| Approved scientific Python | D:\PSS-SPECTRE\.venv\Scripts\python.exe |
| Governance and decisions | D:\PSS-SPECTRE\docs\governance |
| Source, tests and research | D:\PSS-SPECTRE\src ; \tests ; \docs\research ; \docs\validation |
| Release archives and staged extraction | D:\PSS-SPECTRE\packages\<release-id> |
| Run outputs | D:\PSS-SPECTRE\outputs\<stage>\<run-id> |
| Immutable Kaggle source authority | D:\CASMI\data\raw\kaggle\2026-09-27 |
| Acquisition drop zone | %USERPROFILE%\Downloads (untrusted temporary landing area) |

- Only the official competition-source files retain the existing CASMI path and identifiers. A later version is a new explicitly fingerprinted dataset authority; never silently overwrite the current acquisition.

- Do not move or copy an existing .venv between directories; recreate and independently baseline it if a workspace path changes.

- Output, staging, cache and derived files remain outside the immutable raw authority folder.


## 4. One Governed Operational Lifecycle

> **MISSION LOCK:** ISSUE APPROVED RELEASE -> DOWNLOADS (UNTRUSTED) -> VERIFY IDENTITY -> PRESERVE ON D: -> SAFE STAGING -> INSTALL WITHOUT CONFLICT -> CONTRACT TEST -> AUTHORIZED RUN -> EVIDENCE CAPTURE -> INDEPENDENT RECONCILIATION -> OWNER ADVANCEMENT DECISION.

1. Before a release: state stage ID, scope, source and exact expected hashes, allowed files, prohibited files, dependency changes, validation controls, output schema, and permitted commands.

1. Acquire: download the approved release ZIP and, only if issued, its companion installer into Downloads; select by exact release ID and expected SHA-256, not merely newest file or a matching wildcard.

1. Authenticate and verify: compare the archive/installer hashes with an independently communicated expected value. Review content; matching SHA-256 proves file identity, not that executable code is safe.

1. Preserve: copy/move the untouched release archive to D:\PSS-SPECTRE\packages\<release-id>; verify the stored copy again. Never delete the only authoritative release copy.

1. Stage safely: extract to a new release-specific staging folder; reject traversal/absolute paths, links outside staging, duplicate destinations and suspicious extraction sizes. Verify every staged payload against the signed/issued manifest.

1. Install without silent replacement: preflight all destination conflicts; exact-match files may be reused, differing governed files require a new version and explicit approval. Verify installed hashes again.

1. Execute: verify the approved interpreter and dependencies, run bounded synthetic/contract tests, then launch only the authorized stage runner under the declared input and resource boundaries.

1. Capture: persist console log, report, run ID, hashes, dependency/environment state, execution exit status, and deployment receipt under a new output directory.

1. Review: return the complete requested evidence to the scientific review process. Console PASS is a reported result until independently reconciled against artifacts.

1. Advance: the owner/governance records PASS/HOLD/FAIL and issues a separate next-stage release. Completion does not silently authorize the next experiment.


## 5. Scientific Execution Contract

Every stage-specific run receives an explicit PRE contract, a DURING capture, and a POST review. These records must remain traceable to exact source and environment versions.

| PRE (before execution) | DURING (capture) | POST (review and disposition) |
| --- | --- | --- |
| Experiment ID, objective, hypothesis, approved data and columns, expected hashes, allowed dependencies, read/write paths, tests, resource limits and stop conditions. | Run ID, actual command/interpreter, versions, source fingerprints, timestamps, console events, failures, sampled scope and outputs. | Report and receipt hashes, exceptions, limitations, interpretation, independent reconciliation, regression scope, next authorized action. |

- PowerShell controls orchestration; the governed Python runner performs the specified scientific or metadata operations. Tests and assertions in the runner cannot expand the declared scope.

- An integrity check, contract test, benchmark PASS, high metric, successful Kaggle notebook, and scientific discovery are DIFFERENT claims. Each keeps its own evidence and decision.

- Fail closed on checksum drift, missing inputs, unexpected schema, dependency mismatch, unauthorized columns, unsafe extraction, destination conflicts, resource limits, or incomplete capture.


## 6. Python and Dependency Boundary

A normal PowerShell session does not need to activate the virtual environment. The canonical executor is the full path below, regardless of whether the prompt displays (.venv).

```powershell
$root = "D:\PSS-SPECTRE"
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py)) { throw "SPECTRE Python missing" }
& $py --version
& $py -m pip freeze --all
```

- Prefer & $py -B <approved-runner.py> in governed PowerShell; check $LASTEXITCODE immediately. Avoid bare python, py, pip or installed interpreter guessed from PATH.

- The 0.8A clean baseline is preserved historically; E0-B subsequently authorized PyArrow 26.0.0. New dependencies require explicit provenance, license, version, wheel or package hash, compatibility and environment-change record.

- Kaggle CLI can remain an acquisition/submission utility outside SPECTRE .venv; do not mix its global Python environment with the scientific interpreter by accident.

- Never print Kaggle credentials, API tokens or secrets in reports, scripts, log dumps or shared captures.


## 7. Immutable Data and Validation Firewall

- The frozen September 27 Kaggle ZIP and its three extracted files remain byte-for-byte immutable. Every later observation or derivative links back to the source file identity and declared transformation.

- Inference-visible information is distinguished from TRAIN supervision labels. Structure columns are permitted only in separately authorized evaluation/training scope, never smuggled into inference-path evidence.

- The downloadable test.parquet is a training-derived placeholder; it cannot establish hidden-test generalization or sealed evaluation.

- Row-group sentinel findings are local to their declared sampling scheme. E0-C1 first-64-per-group observations are NONREPRESENTATIVE and do not estimate full-population frequencies.

- Raw peak arrays, chemical labels, full scans, candidate retrieval, model training, and leaderboard probing require separately precommitted scope and gates.


## 8. Kaggle Authority and Submission Boundary

Kaggle is SPECTRE's initial proving ground, not SPECTRE's operating system, research mission or truth authority.

- Kaggle web / CLI: read official documentation and rule changes, acquire authorized source files, and perform explicitly governed notebook/artifact operations.

- Local SPECTRE research: design, test, and validate on independently isolated TRAIN-derived cohorts with controlled leakage, candidate universe and exposure state.

- Competition-final path: notebook execution with internet OFF, within the competition's <=9-hour CPU/GPU limit, and output named submission.csv. External assets require eligibility and licensing review.

- Any visible public score is competition feedback, not a replacement for internal validation or proof of molecular truth.

- Do not use private/hidden test information, artificially inferred class membership, or a leaderboard result to retroactively alter a frozen evaluation claim.


## 9. Required Release and Evidence Records

| Record | Minimum responsibility |
| --- | --- |
| Release manifest | Release ID/version; file inventory; sizes; SHA-256; approved execution scope and expected input identities. |
| Deployment receipt | Acquisition source; verified ZIP/installer identity; staged and installed hashes; collision checks; operator execution state. |
| Environment record | Interpreter, dependencies, packages/wheels, license changes and environment fingerprints. |
| Run manifest | Run ID; parent release; source hashes; accepted columns/rows; precommitment ID; random seed, limits and output paths. |
| Console summary | Stage outcome and relevant checks, with honest PASS/HOLD/FAIL terminology. |
| Scientific report | Measured findings, scope, missing evidence, limitations, untested aspects and negative controls. |
| Independent review / decision | Verified hashes and internal consistency; scientific interpretation; next-stage authorization or HOLD. |

- Never place the SHA-256 of a file inside that same file as if it were stable. Hash a completed manifest or receipt externally and record the result in a parent record.

- Do not silently modify a completed run report, experiment threshold or file after hashing. Corrections get new IDs with supersession lineage.


## 10. STOP, HOLD, and Exception Rules

| Observed condition | Required response |
| --- | --- |
| Hash, file, schema or dependency mismatch | STOP. Preserve diagnostics. Do not run the scientific stage. |
| Unexpected archive entry, path escape or overwrite conflict | STOP. Quarantine release; inspect before any installed-file changes. |
| Missing permissions, execution-policy block or script trust uncertainty | HOLD. Review script provenance; do not globally disable security settings for convenience. |
| Incomplete or failed synthetic controls | STOP. Do not continue from installer to scientific run. |
| Run exception or incomplete report | CAPTURE / HOLD. A successful exit code is not assumed. |
| Completed console PASS without uploaded report | REPORTED_COMPLETE; independent scientific reconciliation pending. |
| New dependency or wider input population | NEW VERSION + PRECOMMITMENT + authorized scientific/legal gate before use. |
| Sought scientific or competition advancement | Separate governed owner decision; never implied by an earlier technical PASS. |

Downloaded scripts should be reviewed and verified before optional Unblock-File. PowerShell execution policy is defense in depth, not a complete security boundary. An archive checksum alone is not permission to execute its scripts.

Permitted exceptions require owner authorization, explicit scope/reason, affected artifacts, temporary boundaries, rollback/containment, and a versioned decision. Emergency handling cannot rewrite earlier evidence.


## 11. Current Application and Next Gate (October 14, 2026)

| Stage | Documented status |
| --- | --- |
| E0-A frozen-file preflight | Operator-reported PASS; prior file-envelope verification established. |
| E0-B Parquet schema metadata | Independently reconciled report hash and row-group totals; scoped PASS. |
| E0-C1 TRAIN sentinel | Operator-reported COMPLETE, 1,344 first-64-row samples across 21 row groups; report review remains outstanding. |
| E0-C2 / deeper peak-array census | HOLD; must receive new scoped precommitment and separate release. |
| Advanced modeling and final competition submission | HOLD; scientific and runtime gates remain in force. |

> **MISSION LOCK:** Next authorized operational action: upload the E0-C1 BOUNDED_REPORT.json and CONSOLE_SUMMARY.txt, reconcile the scientific scope, and only then authorize a subsequent E0-C2 or broader census release. Do not advance simply because the installer printed COMPLETED.


## 12. Adoption, Revision, and Day-to-Day Rule

- This is a standing SPECTRE operational mission lock, subordinate to PSS scientific governance and versioned independently of the research blueprint.

- Local adoption: place the issued DOCX and Markdown in D:\PSS-SPECTRE\docs\governance without overwriting an earlier differing governed file; record SHA-256 and adoption decision in the decision log.

- Updates are versioned and reviewed. A new mission-lock version does not retroactively change meanings of previously frozen results.

> **MISSION LOCK:** If we are WRITING or DEBUGGING, open VS Code. If we are DEPLOYING, VERIFYING or RUNNING an approved stage, use PowerShell with SPECTRE's exact Python. If we are ACQUIRING COMPETITION DATA or qualifying a submission, use Kaggle under its rules. If we are deciding what the science supports, use the governed evidence and PSS advancement process.


## Source Basis and External Checks

- Internal governing documents: Project Sixth Sense Global Doctrine; Scientific Capability Doctrine; System-Wide Doctrine; Layer Maturity Doctrine; PSS Progressive Multi-Pass Evidence Assurance Doctrine v1.0.0; PSS-SPECTRE Preflight Charter v0.1.0; SPECTRE Blueprint v0.2.0; current E0 package contracts and reported captures.

- Python venv manual: https://docs.python.org/3.14/library/venv.html (environment isolation and activation optional).

- VS Code Python documentation: https://code.visualstudio.com/docs/languages/python/ (editor interpreter selection and integrated terminal).

- Microsoft PowerShell execution policies: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies (execution policy is not a security boundary).

- Kaggle official CLI documentation: https://github.com/Kaggle/kaggle-cli/blob/main/docs/competitions.md (download path and ZIP handling).

- Enveda CASMI 2026 competition: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview (offline notebook and runtime contract).

- Enveda CASMI 2026 dataset: https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data (downloadable TEST is a training-derived placeholder).


