# R175 historical molecular-head checks

The measured molecular data and scorer inputs come from the two exposed ordinary Enveda development panels, AP and AQ, with 48 molecules each. Both tests use the same candidate lists and official identity scoring as the R168 wider comparator. The first 100 positions were eligible for revision. All deeper positions retain the molecular parent's full ranks. The diagnostics that use per-query answer knowledge are marked as oracles.

| Molecular ranking policy | AP MRR@25 | AQ MRR@25 | Mean gain |
|---|---:|---:|---:|
| R168 wider comparator | 0.51582 | 0.25503 | — |
| Recurrent M+2 product pair, cross-fitted | 0.51582 | 0.25503 | 0 |
| Local same-formula evidence, cross-fitted | 0.51287 | 0.25503 | −0.00147 |
| Local evidence, best registered strength chosen separately with each answer | 0.56823 | 0.28123 | +0.03930 |

**Product-isotope evidence.** The earlier R169 method combined a spectrum-wide excess of putative M+2 doublets and a whole-candidate chlorine/bromine flag. Here candidate-specific fragments had to retain chlorine or bromine and match the observed base of a doublet repeated in another collision-energy program. An off-mass pair controls the possibility of coincidental matches. The measured masks lack precursor-isolation width, so an absent companion cannot rule out an element. AP yielded 18 recurring proposed pairs across 10 queries, versus 3 and 21 pairs in the two neighboring spacing controls. AQ yielded 22 across 7, versus 3 and 6. Of 96 queries, just two per panel supported different scores across the candidate heads. Only two AP and one AQ correct head structures gained positive matched evidence. Even a separate oracle nonnegative weight for every query could not move a correct answer to a better scored position in MRR@25 on either panel. This rules out spending deadline time tuning this bounded feature. The result is specific to the measured scans, single-bond fragments, studied elements and top-100 scope.

**Local molecular evidence.** A second correction compared each structure to its closest same-formula chemical rivals using three frozen numerical scorers. The update selected independently on the other panel lost AP021's correct first place, dropping it to second. Two other truths improved from third to second. AP consequently fell 0.00295 with one fewer first, and AQ selected zero strength. At the same fitted AP strength, randomized same-formula neighbors reached 0.51744, versus 0.51287 with the chemically closest neighbors. At unit strength the true-neighborhood rule scored 0.50736 AP and 0.24174 AQ. Even a perfect selector choosing independently per query from the five tested strengths has a maximum mean improvement of +0.03930, short of +0.05000. An additional structural evidence term, differing candidate order, or another action outside that policy family would be required. These values grant no fresh-test authority.

**Reproduction.** The two replay commands run on Python 3.12 / NumPy 2.3.5 from this directory. The files contain measured product observations, candidate fragment matches, structural neighbor indices, parent scores, saved labels and the separate organizer score receipts. Both commands regenerate the predictions and compare with the previously executed official scorer. `isotopes.py PROJECT`, `rank_isotopes.py project PROJECT R174` and `neighborhood.py project PROJECT` regenerate the input evidence in the full native SPECTRE environment. The data preparation and charting layers do not require access to the unused independent evaluations.

```sh
python rank_isotopes.py replay
python neighborhood.py replay
```

Primary source spectra derive from the July 2026 Enveda-180 release by Krettler and colleagues, © 2026 Enveda, CC BY 4.0. Changes consist of measuring recurrent product pairs, matching candidate fragments and transforming fixed historical molecular scores. [Data](https://doi.org/10.5281/zenodo.21346580) · [License](https://creativecommons.org/licenses/by/4.0/)

Fragment isotope distributions depend on the precursor isotopes admitted by the isolation process. [Goldfarb et al., Approximating Isotope Distributions of Biomolecule Fragments](https://doi.org/10.1021/acsomega.8b01649)
