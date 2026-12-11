# Publication validation

Checked **December 11, 2026**. This record separates the rebuilt bundle checks from the earlier flat-tree staging checks. None of these publication checks produces a new scientific performance result.

## Newly executed bundle verification

The rebuilt utilities were run against the final **14-bundle collection reconstructed from 269 binary parts** in the repository. The collection contains **11,727 archived files**, totaling **137,009,058 compressed bundle bytes**. Individual binary parts are at most 512 KiB; the verified ZIP bytes are streamed into temporary files before member access.

The `archives/manifest.json` used for these checks has SHA-256:

`0224b50f79062bdc6786ba2b438ef1e797575ed99bf72c64b2c0e795cdaf6821`

The parts manifest `archives/parts_manifest.json` has SHA-256 `a3d507b927013876cbc45a5c4e829fc7a155a8949ce98075dc2b318e280e7442`. The completed checks verified:

- Every binary part's SHA-256, expected byte length and sequential path, followed by the complete reassembled ZIP checksum.

- Every bundle's SHA-256 and byte size, its exact declared member list, and ZIP member integrity.
- All **11,724** file hashes and sizes recorded in the bundled `source_manifest.jsonl`.
- The **three generated metadata files** omitted from that self-referential manifest through their enclosing authenticated ZIP bytes.
- All content-addressed historical objects against their published SHA-256 filenames.
- A complete unpack of **all 11,727 files**, followed by a second hash/size comparison of the **11,724 extracted files** with individual hash records.

The bundle metadata files are `source_manifest.jsonl`, `omitted_payloads.jsonl` and `SOURCE_CURATION_SUMMARY.json`. Their exclusion from the per-member source manifest prevents recursive or incomplete metadata hashing; their ZIP hashes remain checked.

## Newly executed historical-release roundtrips

The restoration utility read the release index and source objects directly from the final ZIP bundles:

| Original release | Restored source paths | Verified behavior |
|---|---:|---|
| `PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip` | 47 | Every restored file matched its published hash and size. |
| `SPECTRE_R117_readable_Python.zip` | 84 | Every restored file matched its published hash and size. |

The full-bundle unpacker also refused an existing output directory. No restored research script was executed.

## Invalid-input checks

Focused checks for this final part-backed layout confirmed refusal of:

- Parent-directory traversal, absolute paths and Windows drive paths.
- Backslash ambiguity, dot/parent path components, NTFS alternate-stream names, Windows device names and trailing-dot names.
- A deliberately changed byte in a binary archive part.
- An existing output directory.

The earlier bundle-layout validation also exercised case-colliding output paths, symbolic-link ZIP entries, ZIP members missing from the declared member list and changed ZIP bytes. Those checks are preserved as earlier recorded checks, rather than described as new runs against the part-backed publication.

All three publication tools passed Python syntax parsing. They use only the standard library and do not deserialize joblib files or import the scientific research modules.

## Top-level publication verification

The tests above concern the final bundle bytes and the restoration utilities. The directly browsable files and Git publication envelope have a separate integrity manifest, `provenance/published_files.sha256`, generated after the final documents and tools are assembled. The default command checks that manifest in addition to the bundles:

```bash
python tools/verify_release.py
```

The bundle-only command is:

```bash
python tools/verify_release.py --archives-only
```

The 11,727-member count refers to files inside the research bundles; it is not the count of top-level Git files. Integrity verification establishes correspondence to the recorded bytes, not authorship, a digital signature, or successful scientific reproduction.

## Earlier staging checks preserved in the record

The earlier flat-tree publication notes recorded verification of **7,477 original native source-object hashes**, and path/size/ZIP-CRC comparisons between the uploaded `Originals.zip` and `R175.zip` and their canonical archive subtrees. Those notes also recorded RCS1 and R117 restoration checks, source/authorship review, account-reference removal, provider-tooling exclusions and preservation of embedded third-party chemistry-scoring notices.

These are earlier recorded checks. They should not be read as newly repeated checks of every original upload during the bundle rebuild. The new bundle roundtrips and counts above are the checks executed for the rebuilt layout. The publication manifests record original and published identities separately; some bytes differ because of documented account-reference removal, encoding conversion or document transcription.

## Scientific and coverage limits

Ranking, spectrum-translation and diagnostic numbers were recovered from historical result records and reconciled with the canonical handoff. They were not regenerated by this publication. The four small R175 fitted joblib artifacts were preserved and hashed without loading them. The final R175 selection contains **219 files**; **580 array files and all 73 original compressed acquisition/prediction payloads are omitted**, matching the publication scope. The large standalone historical result receipts under `history/records/` remain included. No upstream neural checkpoint was installed, no scientific training job was launched, and no competition submission was made.

AS355 and later competitor-authored pipeline material remain outside the original SPECTRE release. Upstream models and recovered third-party components retain their original credit; including a model in the reference catalog does not establish execution before the archive boundary.

The recoverable archive does not contain every historical conversation or every linked-only runtime asset. Historical instructions and links can refer to files omitted from the selected public source edition. See [REPRODUCIBILITY.md](REPRODUCIBILITY.md) and the bundled curation and omission manifests for those boundaries.
