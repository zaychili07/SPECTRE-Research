# Research source guide

SPECTRE's archived research spans distinct experimental branches. The retained ordinary-ranking comparator at the December 2, 2026 archive boundary was **R168 wider**; R175 contains the latest recovered research and repairs. See [results and limitations](../docs/RESULTS.md) before comparing scores across panels.

## Directly browsable source

- [R175](r175/): peak-processing consistency, mass-coordinate correction, proposal and companion-spectrum experiments, and candidate-source studies. The Python, Markdown and shell source is included here.
- [R168](workspaces/later/spectre168/): the retained ordinary-ranking branch and its surrounding studies. Python, Markdown and shell files are included here.
- [Evidence sources](../docs/EVIDENCE.md): exact archived evidence behind the scope, mathematics, results and model-use chronology.
- [Mathematics and source map](../docs/MATHEMATICS_SOURCE_MAP.md): displayed equations tied to the recovered implementations.

These browsable copies are a selected view. The complete **3,250-file historical workspace collection**, the fuller R175 records and fitted artifacts, and older release objects are preserved in the [curated ZIP bundles](../archives/README.md).

## Recover the full source tree

After obtaining the complete repository and following the archive instructions:

```bash
python tools/verify_release.py
python tools/unpack_archives.py extract all restored/full-source
```

The new output directory contains `research/workspaces/`, `research/r175/`, `history/records/`, `history/releases/`, and `foundations/`. The four project-fitted joblib files are historical artifacts; the publication tools hash and copy them without deserializing them.

Historical scripts can contain original environment paths and dependencies. The publication does not convert them into a new unified runtime or establish a fresh scientific result. See [reproducibility](../docs/REPRODUCIBILITY.md) for what additional assets and split records each experiment requires.
