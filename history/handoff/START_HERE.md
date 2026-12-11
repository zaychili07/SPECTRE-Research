# SPECTRE master archive
Research snapshot · December 2, 2026

Start with **HANDOFF.md** for the current baseline, what was repaired and the most informative next experiment. **PROJECT_HISTORY.md** traces how SPECTRE got here. Open **INDEX.html** to search all 1,672 identified original records by filename, phase, format and offline availability. It works offline once you extract the ZIP. Use the CSV version in any spreadsheet.

## What you have

| Location | Contents |
|---|---|
| PDFs/Originals and PDFs/Searchable_text | All 23 original PDF records, stored as 17 different files. The 17 different PDFs cover 113 pages, including eight chat exports. Six of the exports show a conversation cutoff. Searchable transcripts, equation and chart transcriptions, and the PDF inventory preserve what is visible on each page. |
| Originals | Original released research bundles, decisions, protocols, scoring results, source files and tables. The index maps filenames and duplicate versions to their actual local path. |
| Historical_workspaces | 3,258 distinct workspace source files, records and figures, with the restorer and a catalog covering 27,893 records. Open workspace_sources.zip for its own readme. The catalog also records data and model locations, versioned copies, and protected-directory boundaries. |
| R175 | Current experiment code, fitted models, protocols, data slices, archived scores, comparison arms and checks. See HANDOFF.md for each branch’s decision and comparison cohort. |
| Sources | Upstream catalog and data provenance. Use original project manifests to identify the matching source edition. |
| indexes | Original-file inventory in CSV and JSON, file IDs, source versions when provided, byte counts and SHA-256 digests when independently available. |
| SHA256SUMS.txt | SHA-256 for every other member of this ZIP. |

The original records total **15.69 GB** before duplicate removal. **1,506 original records are available inside the ZIP**, representing 1,225 distinct original files. The remaining **166 originals are linked individually** from INDEX.html and the CSV. Original links require access to the owner’s ChatGPT account. The archive prioritizes chat exports, source, results and usable research checkpoints; the larger linked releases carry additional models and data. Some workspace items are inventory entries only. Raw data on an external drive, complete ChatGPT threads beyond the preserved exports, and sealed evaluation material are outside this snapshot.
The native source supplement preserves 14,105 paths from 481 distinct release archives. The file indexes/native_release_source_paths.csv.gz lists each original member path. Run Historical_workspaces/extract_release_source.py with an exact original archive name or file ID and a new output directory to restore its selected sources. The index marks linked releases that also have local source extracts.

## Continue from the correct version

1. Look up **SPECTRE_R174_corrections.md** and **SPECTRE_R174_repair_replay.zip** in INDEX.html. The replay includes the original R173 intensity study. **SPECTRE_R173_reference_replay.zip** separately preserves the recovered chat-based reference investigation.
2. For the latest molecular comparison, open **R175/ranking/README.md**. For the conditional intensity implementation and measured-companion comparison, open **R175/proposal/README.md**. For the 250-molecule public natural-product experiments, open **R175/natural/**.
3. Treat early retrospective CASMI scores, held reference-spectrum measures and fresh ordinary molecular rankings as separate benchmarks. The last retained fresh ordinary R168 wider score was **0.20903 MRR@25 on 48 AU molecules**. No R175 study in this archive replaced it.

To verify extracted files, run `python verify_archive.py` in the extracted top directory. Standard Python 3 is sufficient. The verification reads each archived member as bytes. It does not execute research scripts, open sealed evaluations or contact any service.

