# Provenance, coverage and publication changes

This source edition is based on the recovered **December 2, 2026 master archive through R175**, supplemented by the early `SPECTRE.zip` design documents. December 2 is an archive boundary; the exact transfer-of-control date was not independently established. [Scope and evidence](../docs/HANDOFF_SCOPE.md).

## Archived coverage

| Collection | Published coverage |
|---|---:|
| Historical workspaces | 3,250 files after eight exact exclusions |
| Native historical releases | 481 nonempty release records; 14,105 paths; 7,477 distinct objects |
| Direct R175 records and artifacts | 219 files, including four original small joblib models |
| Standalone original research records | 741 files |
| Early foundations supplement | 35 readable files representing 19 top-level originals |
| Complete bundled edition, including indexes and generated metadata | 11,727 files in 14 ZIP bundles |

The counts refer to the bundled source edition. Selected files are also copied into directly browsable Git directories; those copies do not represent additional historical experiments.

## Traceable changes

The bundled `source_manifest.jsonl` records original and published identities. `omitted_payloads.jsonl` records exclusions. `SOURCE_CURATION_SUMMARY.json` records collection counts, source archive hashes, redactions and document conversions. The [archive manifest](../archives/manifest.json) identifies every logical bundle by filename, size, SHA-256 and exact member list. The [parts manifest](../archives/parts_manifest.json) records the 269 small binary files used to store those bundles in Git. Publication tools reconstruct and verify the ZIP bytes automatically.

Account-specific archive identifiers and ChatGPT links were replaced with stable placeholders. Native-source objects were renamed to their published SHA-256 values and their release mappings updated. Public upstream URLs, author names and license notices were preserved. One recovered SureChEMBL notice was converted from Windows-1252 to UTF-8. Word documents were transcribed to readable Markdown; PDF text extraction does not recreate page layout. Large standalone JSON result receipts are stored with lossless gzip compression.

Historical manifests inside restored releases remain historical evidence; they may describe original bytes before publication transformations. Use the current publication manifests to verify the curated bytes.

## Exclusions

AS355 and later competitor-authored pipelines are outside this edition. Eight downloaded/generated website or provider-tooling payloads were specifically excluded from the workspace collection, with their original hashes retained in the [source audit](../docs/SOURCE_AUDIT.md). Full original ZIP containers, raw data collections, upstream pretrained weights and account transfer receipts are not broadly redistributed. The R175 exclusions include 580 arrays and 73 compressed acquisition/prediction payloads; the four small original fitted models remain included. The selected source and derived result records are preserved where covered by the curation rules.

The source edition is extensive but is not a claim to contain every historical chat, linked-only asset or self-contained experimental environment. External models have their own [author and license catalog](../docs/THIRD_PARTY_MODELS.md); model inclusion in that catalog is not evidence that its checkpoint was executed before the archive boundary.

## Verification

```bash
python tools/verify_release.py
```

The publication checks validate bytes and mappings. They do not certify authorship, replace license terms, or reproduce scientific scores. See the [validation record](../docs/VALIDATION.md) and [reproducibility guide](../docs/REPRODUCIBILITY.md).
