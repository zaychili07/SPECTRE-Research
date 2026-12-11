# Candidate selection for R168

The immutable core supplies a maximum of 224 distinct molecules per query. The first 25 are frozen R167 incumbents. Up to 40 additional distinct structures come from the native spectrum-based retrieval. Further candidates enter by cycling through the first 1,000 CIDs in each of three mass-compatible lists. The lists use the frozen R167 forward projection with an error penalty, the equal forward–reverse projection with that penalty, and the unpenalized forward projection. Each structure is validated with the organizer connectivity and heavy composition. The augmented pool retains the whole core and appends up to 56 new structures from the independent measured-reference route. That route alternates between measured-plus-global and measured-only all-CID projections; `measured_only_rank` records the latter.

Each per-query NPZ carries aligned arrays. `sm` contains concrete SMILES, and `key` is the normalized connectivity identifier. `source` shows the first admission route. `head_rank`, `native_rank`, `forward_rank`, `blend_rank`, `forward_only_rank` and `measured_rank` are 1-based, and zero denotes an unknown or unobserved rank. `forward_rank` includes the mass residual. Native rank covers the full native list. Projection ranks use the best known CID for the identity among the three decoded prefixes and validate its rank within each 1,000-CID list. Raw CID rank is distinct from the final ranking after chemical identity deduplication. On the augmented roster, the measured channel may additionally assign an observed rank to an existing core molecule. `cid` gives a matched real record when available.

Run in the existing workspace after the frozen R167 projection and catalog assets are restored.

```bash
source spectre168/pools/env.sh
python spectre168/pools/build.py AP
python spectre168/pools/augment.py AP
```

For a masked prospective cohort, run the same programs with its immutable spectrum, fingerprints, native order and R167 head.

```bash
python spectre168/pools/build.py AS --input spectre168/eval/fresh/work --head spectre168/eval/fresh/predictions/r167.csv
python spectre168/pools/augment.py AS --input spectre168/eval/fresh/work --measured spectre168/wide/AS
```

The input working directory contains `masked.parquet`, `index/fronts.json.gz`, `fp/ids.npy`, `fp/morgan.npy` and `fp/index.json`. The measured route supplies ordered `cid` arrays. The generation paths never consume answer files. Every panel manifest binds the masked inputs or source CID orders, scripts and selected rosters.
