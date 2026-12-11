# SPECTRE source publication audit

Audit scope: original research snapshot through the December 2, 2026 archive boundary, with R175 current research. Read-only ZIP/text inspection; no scientific code or model was executed and no remote write was performed. This is a source/provenance screening report, not a claim of complete legal clearance or absence of every possible secret.

## Outcome

The portable source collections support a broad curated release after removing four downloaded/generated payloads and the four provider-tooling/transfer-receipt files identified in the follow-up below and replacing account-specific links/IDs. No AS355 text or filename was found in the inspected portable source collections, direct R175 text records, or top-level canonical documents. The separate scan of all 700 standalone Original text records also found no AS355 match. No configured API-token, credential-literal, AWS key, private-key, Hugging Face token, or GitHub-token pattern matched. Preserve original archive bytes and hashes privately; publish only the derived curated copies.

## Coverage and identity

- Workspace source ZIP SHA-256: `555bfe4b3ddb58e6471a2a6fd4cfad120158bb74dfadc07b952eb3e80da299b3`.
- Native source ZIP SHA-256: `6efc7b65737bfeaffdcb5b6c72847045c2b502fbdcde66c456ac8446c579eeb5`.
- Inspected source/text set: **10,468 unique byte objects**, **17,580 source aliases**. This includes workspace text/code, native portable objects, direct R175 small text/receipts, canonical top-level documents and text members of the early SPECTRE supplement.
- All **7,477 native content-addressed object hashes** were checked against their bytes.
- Native schema: `archives` maps archive SHA-256 to `representative_name`, `native_ids`, original archive size and `members`. A member records path, SHA-256, size, CRC and executable status. There are **483 archive records, 481 with selected members, and 14,105 selected member paths**. This explains the 481-archive description: two records have no selected members.
- The six workspace notebooks contain **zero stored outputs and zero non-null execution counts**. Their Kaggle/kernel metadata describe original SPECTRE notebooks; no AS355 string was present.
- Separately scanned **700 standalone Original text records**, totaling **1,008,801,635 bytes**, with streaming pattern checks and complete per-file SHA-256s. No AS355, credential/token/key pattern, conventional email-domain match, or personal Windows path matched. **79** records contain private file identifiers; **18** contain account-specific ChatGPT URLs. These require the same deterministic sanitization. Details are in `original_records_scan_private.json`.
- Large nested original ZIP archives, models, external raw data and sealed evaluation payloads remain outside the source scan. A text credential scan of the Original result records does not establish data-redistribution rights for every embedded scientific record.

## Concrete exclusions

These source objects have no native object aliases in the inspected index. Use exact paths/hashes from `publication_exclusions.json`; do not rely on a broad substring filter.

| Workspace ZIP member | Original SHA-256 | Reason |
|---|---|---|
| `sources/historical/mona_audit/app-source.js` | 05e69263b368542384601cc32c429febda898080dbc47dd8c2f6a70a7abcc32d | Minified downloaded MoNA website JavaScript, with bundled third-party code and public contact addresses; not original SPECTRE source. |
| `sources/later/spectre162/work/st3514.html` | 6dea27a310deb8863f9b5b55858eca33fff334ee8a9e82e2aee4848ad56d565b | Downloaded Metabolomics Workbench study webpage with third-party contact metadata; keep source URL and original checksum instead. |
| `sources/later/spectre162/work/st3514_files.html` | cc5a4df628968042c5dfef05a687e24bd29f3f56f6fe1a721f2fa0c8dbf5873f | Downloaded Metabolomics Workbench file-list webpage; keep source URL/checksum instead of website copy. |
| `sources/later/spectre172/deliver/SPECTRE_R172_peak_explorer.html` | 869908585f4b816ecf36148afe238a1d3c3f3de61cf911a9f0953d5040f8fa16 | Generated explorer embeds approximately 3 MB of individual peak/structure records; retain explorer/template.html and builder source, omit generated data payload from a source-only publication. |

Keep `spectre172/explorer/template.html` and its builder code. Keep `spectre162/work/st3514_listing.html`: despite its extension, it is a 7-Zip listing receipt, not a downloaded website implementation.

## Private identifiers and contacts

Private Library identifiers occur in **278 unique objects** and account-specific ChatGPT URLs in **45**. These overlaps include the native `member_index.json` itself and historical download/readme records. Produce a public index without `native_ids`. Replace account-only links/identifiers with explicit archival placeholders, preserving public upstream URLs. Avoid promising that redacted download instructions remain executable.

The email detector initially matched 61 unique objects; most are mathematical Python expressions such as `w@np.log(...)`. The only conventional email-domain matches are public third-party contact addresses in the omitted MoNA JavaScript and ST003514 webpage. No owner's private email was found by this screening. Four home-path candidates are three public URL path fragments and a documented `C:\Users\<YOUR_USER>` placeholder. No personal username/home path requires redaction based on those hits.

The scan does not inspect every binary/document metadata stream. Early Word documents should be converted to readable text, then passed through the same private-ID/URL scan; chat exports/PDF history should remain out of the public source bundle as planned.

## Third-party code and data attribution

Two native objects are Novartis/RDKit-style NP/SA scoring implementations with complete embedded three-clause BSD notices. They can remain attributed third-party components; do not call them original SPECTRE inventions or remove their notices. See `VENDORED_COMPONENTS.md` for exact source/archive hashes, original paths, paper references and full notices.

Other recovered attribution includes MassBank record-level source/CC BY or CC0 information, ChEBI CC BY 4.0, ChEMBL/SureChEMBL licensing, and ISAS CC BY-SA adapted observations. Preserve those notices and the model-credit review. A small result receipt may contain public molecular identifiers or derived scores without being a secret; it still must not be relabeled as original source data.

## Curation mechanics

1. Keep original ZIPs and audit manifests private. `source_inventory_private.json` includes original account-specific tokens/URLs and must not be copied into the public repository.
2. Apply the four exact exclusions above and the four provider-tooling/transfer-receipt exclusions below plus the owner's explicit AS355/competitor pipeline exclusion if a later source is introduced.
3. Preserve code, math, protocol/decision records, source-license/attribution files and original derived aggregate result receipts. Do not apply a blanket exclusion to `references/`, `models/`, or small fitted-parameter JSON: those can be original research work.
4. Keep full raw spectra/catalogs, protected answers, external weights, and downloaded prediction atlases outside the source release unless exact asset redistribution terms are separately established.
5. If a content-addressed native object is sanitized, recompute its **published** SHA-256, rename the public object accordingly, and point the public member index to that hash. Preserve the original SHA-256 in the private mapping. Historical release manifests remain historical evidence; a new top-level publication manifest should describe the curated bytes.
6. Document that this is a research-source/history release with data and model assets omitted, so it is not a self-contained reproducible runtime.

## Internal audit records

- `publication_exclusions.json`: exact eight removals, per-object sanitization aliases, attribution retention and safe non-redaction rules.
- `source_inventory_private.json`: byte identities, all original aliases and line-level scan findings.
- `scan_summary.json`: bounded source scan counts and archive hashes.
- `VENDORED_COMPONENTS.md`: publish-safe component attribution and retained notices.
- `original_records_scan_private.json`: completed streaming scan of all 700 standalone Original text records, with private-ID/URL locations and original hashes.

## Follow-up: provider runtime tooling removed before publication

The final staged scan found three copied ChatGPT Library implementation helpers under `research/workspaces/historical/r48pilot/setup/current/`. This subtree contains exactly three files. They implement authenticated hosted-app calls, uploads and file materialization; they are neither SPECTRE scientific code nor required for its mathematical methods. No embedded copyright/license permission notice was found. Their original bytes match the staged bytes. Exclude all three rather than relabeling or redistributing provider tooling.

The adjacent `setup/uploaded.json` is only a service upload receipt with original local paths and owner-specific file identifiers. Exclude it too; the underlying SPECTRE scientific report/source remains elsewhere.

| Original workspace member | Original SHA-256 | Bytes |
|---|---|---:|
| `sources/historical/r48pilot/setup/current/library_upload.py` | `adf1fbea02b596640ce79f99d9bc586f7a87e633db96e5cbaf7087d403843473` | 45,230 |
| `sources/historical/r48pilot/setup/current/library_hosted_apps.py` | `147358d64f2d2c3da4cb48189b2f4090de2a424ed3694e27952803383d2e17e6` | 15,081 |
| `sources/historical/r48pilot/setup/current/library_file_transfer.py` | `beea79b7ae838ff9b9a190121c17d912fd31a1ef44463d8ee64546f5ee273e1c` | 22,262 |
| `sources/historical/r48pilot/setup/uploaded.json` | `bdfc4f9d83e930319205f659f489e827f2e56d92c836f3c7f4f1bf2faacf6af4` | 1,858 |

A follow-up search for the helper class names and distinctive provider constants across workspace text/code and all 7,477 native objects found only these three implementations. There are no native object aliases for the four excluded files. `provider_tooling_exclusions.json` provides exact paths and hashes; those entries have also been appended to `publication_exclusions.json`. No credentials were printed or code executed.

