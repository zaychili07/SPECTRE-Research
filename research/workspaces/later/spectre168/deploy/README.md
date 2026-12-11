# SPECTRE R168 competition inference

The notebook consumes the Enveda CASMI26 competition test parquet and writes `/kaggle/working/submission.csv`. It runs the original R166 search, applies the R167 weight-1 water-loss ranker, then applies the frozen R168 policy to each molecule. Each row has its original molecule ID and 25 distinct ranked structures.

## Required inputs

1. Attach the Enveda CASMI26 competition input.
2. Attach the same assembled R166 runtime dataset used by R167. The notebook finds its `spectre166-runtime.json` marker and uses the bundled CPython 3.12 Linux x86-64 wheels.
3. Add `SPECTRE_R168_runtime.zip` as a file in an attached private dataset. Keep the zip itself accessible under that filename. The notebook checks its SHA-256 before unpacking it. For uploaders which automatically expand a zip, put this runtime zip inside an outer upload archive so the inner filename remains visible.
4. Import `SPECTRE_R168_CASMI26.ipynb`. Use a CPU session with Internet off and one worker. Run or save a version to generate the competition CSV. Submitting that version is a separate action subject to the fresh ordinary Enveda gate.

## Selected computation

Any measured scan carrying `[M-H2O+H]+`, `[M-2H2O+H]+` or `[M-H2O-H]-` activates the measured-neighbor policy. It evaluates mass-compatible structures from the catalog, using product-ion and neutral-loss evidence from a fixed historical reference bank. It can admit up to three outsiders while protecting the original top ranks from tail displacement.

Other queries use up to 280 distinct structures. Their prior combines existing, native and projected ranks. A likelihood term calibrated on measured same-formula reference comparisons scores how individual candidate graphs explain the observed fragments relative to their rivals. The selected model assigns 0.88 of the route prior to the incumbent list before adding this term.

The new attachment contains inference code, the historical reference representation, calibrated coefficients and the two previously missing R167 projection models. The parent supplies catalog masses, structures, spectral models and Python wheels. No training panel answers, held-out slates or saved query rankings are needed for inference.

## Local reproduction

The notebook also recognizes `SPECTRE_KAGGLE_INPUT` and `SPECTRE_KAGGLE_WORKING`. They can point to a local input tree containing the three attachments and to an empty writable output directory. Run all notebook cells sequentially in the same CPython 3.12 Linux x86-64 kernel. The parent creates a fresh `spectre166-*` directory for each run. Its `query/receipt.json` records the parent stages, and `query/r168_receipt.json` records how many queries took each selected route and the output checksum.
