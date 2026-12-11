# Curated source and results archives

The complete curated source edition contains **11,727 files in 14 logical ZIP bundles**, totaling **137,009,058 compressed bytes**. It preserves the recovered SPECTRE research through the December 2, 2026 archive boundary, including R175, with the publication exclusions and attribution described in [scope](../docs/HANDOFF_SCOPE.md) and [provenance](../provenance/README.md).

## How the archives are stored

To make publication reliable, each ZIP is stored as small binary parts under `parts/<bundle-name>/part-0001.bin`, with **269 parts** in total. These are byte chunks of the ZIP files; they are not independent archives. The [parts manifest](parts_manifest.json) records their sizes and hashes, and the [bundle manifest](manifest.json) records the reconstructed ZIP identities and exact member paths.

**The publication tools reconstruct the ZIPs automatically. No manual joining is needed.** Clone or download the complete repository, keeping its directory structure intact. The tools use only Python's standard library, verify the recorded bytes and refuse to overwrite an existing output directory.

```bash
git clone https://github.com/zaychili07/SPECTRE-Research.git
cd SPECTRE-Research
python tools/verify_release.py
python tools/unpack_archives.py list
python tools/unpack_archives.py extract all restored/full-source
```

To inspect one older release without unpacking everything:

```bash
python tools/restore_release.py list RCS1
python tools/restore_release.py extract "PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip" restored/rcs1
```

## Bundle inventory

These are logical ZIP names reconstructed from the parts. They are not standalone ZIP download links.

| Logical bundle | Contained files | Compressed MB |
|---|---:|---:|
| `spectre-foundations-001.zip` | 35 | 0.13 |
| `spectre-manifests-001.zip` | 4 | 0.83 |
| `spectre-native-releases-001.zip` | 6956 | 18.05 |
| `spectre-native-releases-002.zip` | 522 | 1.22 |
| `spectre-original-records-001.zip` | 468 | 17.39 |
| `spectre-original-records-002.zip` | 7 | 11.06 |
| `spectre-original-records-003.zip` | 1 | 12.02 |
| `spectre-original-records-004.zip` | 1 | 8.90 |
| `spectre-original-records-005.zip` | 1 | 14.69 |
| `spectre-original-records-006.zip` | 6 | 18.26 |
| `spectre-original-records-007.zip` | 116 | 18.43 |
| `spectre-original-records-008.zip` | 141 | 2.62 |
| `spectre-r175-001.zip` | 219 | 1.78 |
| `spectre-workspace-001.zip` | 3250 | 11.65 |

The native-release bundles contain the public member index and content-addressed objects for 481 historical releases. Workspace and R175 bundles preserve their selected source paths. Original-record bundles contain reports, result receipts, figures and readable document transcriptions. The manifests bundle contains the detailed source, omission and curation records.

Large standalone JSON result receipts are losslessly gzip-compressed inside the ZIPs. The four small project-fitted R175 joblib models are retained and can be copied without loading them. Full raw data collections and upstream neural checkpoints are not bundled. The 580 R175 arrays and 73 compressed acquisition/prediction payloads are excluded from this source edition.

Selected R175 and R168 code and every source cited by the research summaries are [directly browsable](../research/README.md). The complete historical source lives in these bundles. Scientific replay still requires each experiment's external assets, environment and splits; see [reproducibility](../docs/REPRODUCIBILITY.md) and the [validation record](../docs/VALIDATION.md).
