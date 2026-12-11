# R168 water-loss experiments

Two scores use the declared precursor adduct and measured fragments. Every case starts with the frozen R167 top 25 and the direct neutral-mass catalog. Neither score reads any query identity, answer, supplier label, or acquisition identifier during inference.

## Coherent precursor graph

For one declared water loss, enumerate connected, valid structures whose mass is exactly 18.010564684 Da below the candidate with the same formal charge. Try alcohol elimination, carboxylic acid elimination, primary amide or aldoxime dehydration, and five- or six-member lactone or lactam cyclization. Repeat for a declared double loss. Cap distinct products at 16 per molecule. Enumerated structures are hypotheses, and actual gas-phase rearrangements can be outside these rules.

For each product, find how well its one- and two-cut fragment masses explain the full observed peak series. Nearby off-mass windows correct for chance coincidence. The best full-series graph match and best forward model match are separate features and can choose different sites. Average-site features and the intact parent are controls. For candidates without a valid product the seven new product columns are zero. Three parent features remain available. Cases with no usable water-loss spectra preserve the incumbent.

Fit a query-balanced pairwise logistic model on 185 historically admitted molecules with measured water-loss spectra and different same-formula opponents. The five formula-grouped folds gave mean reciprocal rank 0.82262 using parent features and 0.83843 using all features. A frozen upstream model may already have seen some historical compounds.

## Paired measured correction

198 molecules from the frozen historical training partition have both positive dehydrated and intact protonated precursor spectra. Pair each water-loss scan with the nearest collision energy measured on the same molecule. Map each scan through the frozen reverse model. A centered RBF ridge regressor predicts the change in its 1,024-dimensional Morgan log-odds vector. The small negative-polarity set had only five paired compounds and receives no correction.

The five formula-grouped diagnostic folds include 147 compounds with different same-formula opponents. MRR is 0.74627 with measured water spectra, 0.75159 with a constant mean shift, 0.78400 with the predicted conditional shift and 0.89127 with actual intact spectra. The final model uses all 198 pairs. At deployment, weight the shift by the proportion of applicable water scans in the incoming query and retain the frozen model's polarity averaging. Compare each candidate in the direct mass window against this vector and the independent forward projection, with the same mass-error penalty in all arms.

## Historical ranking results

| Ordinary AQ, 48 cases | MRR@25 | Correct in top 25 | First |
| --- | ---: | ---: | ---: |
| Frozen R167 | 0.202163 | 18 | 8 |
| Graph admission using parent evidence | 0.206242 | 19 | 8 |
| Graph admission using all evidence | 0.206635 | 19 | 8 |
| Paired screen, original reverse vector | 0.206077 | 18 | 8 |
| Paired screen, constant shift | 0.208854 | 20 | 8 |
| Paired screen, learned shift | 0.209202 | 20 | 8 |

AP has no applicable scans and remains at 0.377696 on 48 cases. The 224- and at-most-280-structure graph slates produce identical aggregate results. On AQ, the paired method improves three ranks, worsens one and ties 44 against R167. A 10,000-resample paired descriptive 95% interval for the development gain is −0.00008 to +0.01607. It does not account for policy selection. Relative to the constant-shift control, a single case accounts for the learned method's gain. Among 20 earlier native misses with positive water spectra, the correct exact catalog CID reaches the top 25 for two cases under each direct-screen arm. These checks do not establish a wider retrieval gain or a fresh benchmark result.

## Reproduction

From the project root source `spectre168/dehydrated/env.sh`. Run `collect.py` and `train.py` to fit graph weights. For each masked panel run `export.py PANEL`, then `ranking.py PANEL`. Add `--augmented` to both scripts to score the expanded slates. The sibling wide-reference builder supplies the cleaned historical bank for `paired.py`; then run `paired_screen.py PANEL`. Run `dev_grade.py`, `dev_grade.py --augmented` and `paired_grade.py` only for AP/AQ, the hard-coded development panels. `validate.py` verifies hash locks, graph conservation and array alignment.

The graph API is `hydration.features(rows, smiles)` (10 raw columns) or `hydration.score(rows, smiles)` (one calibrated score). The paired API is `paired.direction(rows)` (one 1,024-dimensional log-odds correction). Ranking CSVs and their input/output hash manifests are in `orders` and `paired`. AR prediction files were sealed on masked input. Keep grading and final selection in the central assessment.

For centrally registered AS and AT cohorts, run `fresh.py AS` or `fresh.py AT` from this directory's environment. The adapter obtains the exact query set from the hashed fresh mask, waits for its augmented slates, and writes both required downstream inputs. It calls the same graph and admission functions used on development. The release manifest lists a minimal owned subset alongside inherited R165–R167 dependencies. The paired reference branch is archived as a separate development experiment.
