# Reproducibility and runtime boundaries

This is a source-and-results edition of the recovered December 2 research snapshot. The publication process verifies recovered file identities and the source-restoration utility. It does not rerun every historical experiment, train external models, submit to a competition, or establish new performance.

## What works without scientific dependencies

Use a current Python installation with standard-library support for `pathlib`, `argparse`, `json`, and `hashlib`:

```bash
python tools/verify_release.py
python tools/restore_release.py list R168
python tools/restore_release.py list RCS1
```

`verify_release.py` verifies the published bytes against `provenance/published_files.sha256`. The manifest excludes itself. `restore_release.py` verifies source-object checksums and writes the selected members into a new directory. It refuses to overwrite an existing destination and does not execute the recovered code.

An original archive's SHA-256 identifies that original ZIP. It is not the hash of its curated source edition. `provenance/source_manifest.jsonl` and `history/releases/index.json` retain original and published identities separately.

## Reading large result receipts

Some original JSON/CSV result records were too large to make comfortable source files. They are preserved as deterministic `.gz` files, with no numerical rounding or result selection during compression. Standard gzip software can unpack them. For example:

```python
import gzip
import json

with gzip.open("history/records/R053-R099/SPECTRE_R75_fragment_ranking.json.gz", "rt", encoding="utf-8") as stream:
    result = json.load(stream)
```

These are archived results with their original study conditions. Loading a result receipt is not the same as reproducing an experiment.

## Historical scientific runtimes

The [R168 research kit instructions](../research/workspaces/later/spectre168/release/REPLAY.md) record a Linux x86-64 environment with Python 3.12.16, RDKit 2026.03.3, and GCC 14.2. Those are the archived environment claims; this publication does not certify a fresh installation of that stack. Other releases have their own assumptions.

The R166 restoration manifest describes **797 runtime files totaling 5,870,029,468 bytes**, assembled from **five supplemental volumes and 17 original dependency archives**. The selected portable source in this repository is not a replacement for that full runtime. The R168 code then depends on earlier R166/R167 assets and study-specific reference material. [Source: archived R166 setup and R168 replay instructions.]

To reconstruct a particular experiment:

1. Identify its exact release and whether it was retained, exploratory, retrospective, or rejected.
2. Restore the selected source into a new working directory.
3. Read its historical README, parent-input manifest, policies, and source/asset notices.
4. Obtain the exact permitted dataset and catalog versions from their original providers or the owner's retained archives.
5. Match upstream model checkpoints and software versions using recorded hashes wherever available.
6. Re-run that experiment's own verification and split protocol before interpreting its outputs.

Historical download instructions that referenced an account-specific archive have been replaced with stable `archive_reference_…` placeholders. They remain provenance records, not working public download URLs. Relative links inside historical documents may also refer to the full original archive rather than this curated source edition.

## Assets kept separate

Full external source databases, raw competition datasets, protected evaluation material, downloaded prediction atlases, and third-party pretrained weights are not distributed as SPECTRE-owned assets. The omitted-payload inventory records the source-edition omissions. Selected derived study records and figures remain part of the research history with their original attribution.

The four small R175 joblib files are recovered project-fitted artifacts. They were not loaded during publication. The external-model catalog is a set of attribution and official obtain/run references, not a bundled model runtime or a claim that an unverified historical checkpoint has been identified.

## Verification reported by this publication

See [VALIDATION.md](VALIDATION.md) for the actual publication checks and their limits. The scientific scores in [RESULTS.md](RESULTS.md) remain recovered historical results until independently reproduced with the corresponding assets and protocols.
