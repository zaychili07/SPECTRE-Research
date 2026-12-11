# Reproducibility and runtime boundaries

This is a source-and-results edition of the recovered December 2 research snapshot. The complete selected source and result collection is distributed as **14 deterministic ZIP bundles, stored as 269 binary parts under `archives/parts/`**; key source files and the research narrative are also directly browsable. The publication utilities transparently reconstruct each ZIP in a temporary file; users do not concatenate or decode parts manually. Publication checks verify file identities, archive contents and restoration behavior. They do not establish new scientific performance.

## Verify the downloaded publication

The three publication utilities use **Python 3.10 or newer and only the standard library**. Run them from the repository root:

```bash
python tools/verify_release.py
python tools/unpack_archives.py list
python tools/restore_release.py list R168
python tools/restore_release.py list RCS1
```

`verify_release.py` checks the directly published files against `provenance/published_files.sha256`, then checks each binary part against `archives/parts_manifest.json` and each reconstructed research bundle's byte size, SHA-256, declared member paths and ZIP integrity. It also checks the archived source/result members against the published member hashes in the bundled `source_manifest.jsonl`. Metadata that cannot recursively hash itself is authenticated by its enclosing ZIP hash. The top-level integrity manifest excludes itself.

`python tools/verify_release.py --archives-only` runs the bundle and contained-member checks without the top-level published-file manifest. It is useful for verifying the archive collection without the directly browsable source subset; it does not verify the other directly browsable files.

These hashes identify the supplied bytes. They are not a digital signature or an independent scientific validation.

## Unpack the complete source and result collection

```bash
python tools/unpack_archives.py extract all recovered-spectre
```

The destination must be a **new directory**. All reconstructed bundles have disjoint member paths and are assembled under that directory. The full 11,727-file source and result collection comes from the binary parts automatically. The tool verifies the selected ZIP hashes, path lists and member integrity before writing files. It refuses absolute paths, parent-directory traversal, Windows drive paths, ambiguous paths, ZIP symlinks and existing destinations. It does not import archived Python or load model artifacts.

For one bundle, use the exact filename shown by the list command:

```bash
python tools/unpack_archives.py extract spectre-manifests-001.zip recovered-manifests
```

Use `all` when you want a combined tree. Repeated extraction into an existing destination is deliberately refused.

The complete unpacked tree contains `research/workspaces/`, `research/r175/`, `history/records/`, `history/foundations/`, content-addressed historical sources under `history/releases/`, and the curation manifests. The directly browsable subset in the Git repository is not the whole collection.

## Restore one historical release

The restoration utility reads the historical release index directly from the verified ZIP bundles; a full unpack is unnecessary:

```bash
python tools/restore_release.py list RCS1
python tools/restore_release.py extract "PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip" restored/rcs1
```

The identifier may be an exact original release filename or a unique prefix of its original archive SHA-256. The utility verifies the selected content objects and writes them at their original relative paths in a new directory. It preserves recorded executable flags without executing the files.

This restores the **selected public source edition**, not the original complete ZIP and not an assembled scientific runtime. The index records the original archive hash and original member hashes separately from the published member hashes. Account-reference removal and other recorded curation changes can make those hashes differ.

## Read large result receipts

Large JSON/CSV records are preserved as deterministic `.gz` files inside the bundles. Compression does not round the numerical values. After unpacking, for example:

```python
import gzip
import json

path = "recovered-spectre/history/records/R053-R099/SPECTRE_R75_fragment_ranking.json.gz"
with gzip.open(path, "rt", encoding="utf-8") as stream:
    result = json.load(stream)
```

Loading an archived result is not the same as reproducing its experiment. `source_manifest.jsonl` records original identities, published identities, encoding conversions and account-reference removals. `omitted_payloads.jsonl` records the selected-source omissions.

## Historical scientific runtimes

The R168 research kit's `release/REPLAY.md`, under `research/workspaces/later/spectre168/` in the bundles, records Linux x86-64 with Python 3.12.16, RDKit 2026.03.3 and GCC 14.2. Those are historical environment claims; publication does not certify a fresh installation of that stack. Other releases have their own assumptions.

The archived R166 restoration manifest describes **797 runtime files totaling 5,870,029,468 bytes**, assembled from **five supplemental volumes and 17 original dependency archives**. The selected source in this publication does not replace that runtime. The R168 code also depends on earlier R166/R167 assets and study-specific reference material. These requirements are documented in the archived R166 setup and R168 replay instructions.

To reconstruct an experiment:

1. Identify its exact release and whether its result was retained, exploratory, retrospective or rejected.
2. Restore the selected source into a new working directory.
3. Read that release's README, parent-input manifest, source notices and evaluation protocol.
4. Obtain the permitted dataset and catalog editions from their providers or the retained original archives.
5. Match the recorded fitted dependencies and software versions, using hashes where available.
6. Run that experiment's own verification and split protocol before interpreting its outputs.

Historical account-specific download references have been replaced with archival placeholders. They are provenance records, not working public download URLs. Internal links and embedded integrity manifests in old documents may refer to the complete original release, rather than the curated source edition.

## Model and data boundaries

Full external databases, raw competition datasets, protected evaluation material, downloaded prediction atlases and third-party pretrained weights are outside this source release. R175 also omits 580 array files and all 73 original compressed acquisition/prediction payloads; its retained 219 files include code, readable records and four fitted project artifacts. Selected derived study records and figures remain with their attribution.

The **four small R175 joblib files** are recovered project-fitted artifacts. Publication preserves and hashes their bytes without loading them. The external-model catalog supplies attribution and official obtain/run references; it is not a bundled upstream runtime or proof that an uncertain historical checkpoint has been identified.

See [VALIDATION.md](VALIDATION.md) for the publication checks actually executed and the distinction between earlier staging checks and the rebuilt bundle checks. Scores in [RESULTS.md](RESULTS.md) remain recovered historical results until reproduced with their corresponding assets and protocols.
