# Historical release catalog

The curated native-source collection preserves **14,105 source paths** from **481 nonempty historical release archives**, represented by **7,477 distinct published content objects**. Two original archive records contained no selected source files and are not exposed as restorable releases.

The full `member_index.json` and object collection are inside the [native-release bundles](../../archives/README.md). A small selection of source objects cited by the mathematics and result documentation is also directly browsable under `objects/`.

Each member mapping records its original path, original SHA-256 and size, and published SHA-256 and size. Account-specific references were removed from the public copies. The object filename is the **published** SHA-256; original and published hashes can differ. This preserves the identity of the original evidence while making publication changes explicit.

## Find and restore a release

The standard-library utility reads the index and objects directly from the verified archive bundles:

```bash
python tools/restore_release.py list RCS1
python tools/restore_release.py list R117
python tools/restore_release.py extract "PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip" restored/rcs1
```

Use an exact release name or a unique original-archive SHA-256 prefix. Restoration requires a new output directory and verifies the selected files' published hashes. It recovers selected public source members, not the full original ZIP's external data and runtime assets.

The [reproducibility guide](../../docs/REPRODUCIBILITY.md) explains the scope. The [vendored-component notices](../../docs/VENDORED_COMPONENTS.md) identify the recovered third-party chemistry scorers whose original attribution remains intact.
