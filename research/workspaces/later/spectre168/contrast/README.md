# R168 rival-conditioned fragment evidence

This module scores candidate structures against the measured MS/MS products in a single query. It uses the same ordered candidate identities for each model comparison. The first 25 positions in the input pool belong to the R167 incumbent. The fragment model does not use that order, case ID, source supplier or any target identity.

Each accepted product ion can match a one- or two-bond cut of the candidate graph, with supported hydrogen shifts, neutral water/carbon dioxide losses and appropriate ion carriers. For a water-loss precursor, the product hypothesis must fit the remaining oxygen budget. A nested match requires two M/Z peaks whose candidate atom subsets are strictly contained and whose charge carriers are compatible. A nested match is structural consistency observed in MS/MS; the experiment does not contain direct MS³ transitions.

For observed peak weight (w_j), candidate soft support (h_{cj}), and rival reference (ar h_{-c,j}), the contribution is based on (d_{cj}=log[(0.1+h_{cj})/(0.1+ar h_{-c,j})]). The reference shrinks same-formula rivals toward the mass-matched and whole-slate rivals; the candidate is removed from each mean. A separate leave-one-out reference emphasizes fingerprint-nearest rivals. Symmetric 0.043 Da mass windows estimate local accidental matches. These log-support ratios are uncalibrated physical scores. The frozen primary score averages three observations: nested fragment support contrast, nearest-rival contrast after subtracting the sideband, and chance-corrected support with a larger weight for peaks reproduced at a different collision energy. The eight raw columns expose these and the alternate summaries to supervised calibration in the parent experiment.

## Use

From the prior SPECTRE study root:

```bash
source spectre168/contrast/env.sh
g++ -O3 -std=c++17 -fPIC -shared spectre168/contrast/evidence.cpp -o spectre168/contrast/evidence.so
python spectre168/contrast/extract.py --mask path/to/masked.parquet --pool path/to/pools --out path/to/feature_arrays --workers 2
```

The API is `from contrast168 import score_slate, COLUMNS`. Calling `score_slate(masked_rows, ordered_smiles)` yields the eight-column matrix and the fixed score. For a single case, `explain.py --mask PATH --pool DIR --case ID --left ROW --right ROW --out FILE` yields an exact additive breakdown of the left-minus-right primary margin, with rows numbered from zero. The example is the two leading incumbent candidates on the first earlier internal query and was chosen without using labels. Use `diagnose.py FEATURE_DIR REPORT.json` to count candidates with exactly identical numerical feature vectors. Reported collision counts are lower bounds on practical ambiguity.

Each feature archive includes the ordered SMILES, raw feature matrix `x`, corresponding `columns`, primary `score`, source pool SHA-256, masked input SHA-256 and implementation digests. Each panel manifest verifies its per-case files. The optional cache contains raw per-peak supports for re-computing empirical rival references whenever the slate expands. Scoring with a larger reference slate can change a physical score for a structure that was already present.
