# Natural-product transfer on 250 public molecules

The commercial spectral-profile correction changed mean reciprocal rank at 25 (MRR@25) from 0.08006 to 0.08057 on the organizer’s exposed natural-product examples. A catalog-membership adjustment raised the same baseline to 0.21875. This supports testing a natural-product candidate prior. The profile correction has yet to demonstrate a transferable improvement on natural-product identification.

| Ranking on 250 public molecules | MRR@25 | First | In first 25 |
|---|---:|---:|---:|
| Precursor mass error | 0.09621 | 7 | 119 |
| R170 spectrum-to-fingerprint retrieval and mass error | 0.08006 | 7 | 94 |
| R170 plus R175 measured profile | 0.08057 | 6 | 98 |
| Precursor mass error and source prior | 0.18807 | 19 | 156 |
| R170 and source prior | 0.21875 | 30 | 160 |
| R170, source prior and R175 measured profile | 0.21900 | 29 | 158 |
| R170 restricted to COCONUT | 0.22882 | 30 | 173 |

All 1,184 public examples are timsTOF scans. The frozen 16-condition R175 model recognizes 546 scans across 135 molecules. The source includes 209 scans at stepped 20/50 eV, 124 at 35 eV and 110 at 80 eV, outside its calibrated settings. Among the 135 supported molecules, R170 scored 0.07644 and R170 plus R175 scored 0.07740. The other 115 kept the baseline predictions.

The R170 baseline uses the frozen measured spectrum-to-fingerprint model, the original 3,446,583-entry chemistry catalog and the neutral masses obtained from supported precursor adducts. The mass model uses the same candidates and precursor objective. All 250 answers occurred in the mass pools by their published connectivity identifiers. Median pool size was 395. The union of the first 256 entries from each of three candidate orderings contained 249 answers. The answers were scored after predictions were locked, with no forced insertion. Each method emitted its actual 25 structure strings. The organizer scorer and an independent rank calculation agreed.

## What caused the change

The source-prior arm apportions approximately half the prior mass to each of the two sets of candidates within the same mass window, COCONUT entries and all other entries. The frozen prior changed 138 molecules for the better and eight for the worse. Its MRR@25 gain was +0.13869 with a molecule-paired 95% bootstrap interval of [+0.10967,+0.16927]. However, 249 of the 250 known public answers already occur in COCONUT. The median window contains 61.5 COCONUT entries. A strong catalog gain on this panel cannot establish performance on novel or absent structures.

Adding the commercial spectral profile to the unweighted baseline changed MRR@25 by +0.00051 [−0.01420,+0.01529]. Adding it after the source prior changed MRR@25 by +0.00025 [−0.01760,+0.01882]. With the source prior held fixed, adding R170 spectral retrieval to the precursor-only baseline yielded +0.03068 [−0.01673,+0.07721]. Without a source prior the same comparison was −0.01615 [−0.04802,+0.01645]. These source and measurement comparisons use separate baselines so the large collection-membership effect can be located correctly.

Eighty-nine of the 135 profile-supported molecules had a different molecule sharing exactly the same set of calibrated adduct and energy settings. Replacing each molecule’s six-channel profile with that of the nearest-mass eligible donor produced MRR@25 of 0.07519, compared with 0.08856 using its own profile and 0.08989 without a profile. The authentic-minus-donor difference was +0.01337 [−0.00431,+0.03344]. With the source prior, the same three scores were 0.18662, 0.21972 and 0.22339, respectively. The authentic-minus-donor difference was +0.03310 [−0.01213,+0.08016]. A single matched donor selection supplies this sensitivity check. The intervals resample query molecules, and donor reuse can induce dependence.

Applying the exact same source prior and broad bank to the two exposed commercial panels reversed the direction. AP fell from 0.02778 to 0.01042, and AQ fell from 0.03405 to 0.00800. The broad-bank mass windows contained just 2 of 48 AP answers and 6 of 48 AQ answers by raw connectivity. None of their 96 answers occurred in the COCONUT subsets. These comparisons use the broad bank and intentionally exclude SPECTRE’s specialized commercial candidate route. The source prior warrants a domain-aware comparison against that specialized route before deployment.

## Scope and replay

The public natural products were already visible to earlier SPECTRE work. Of the 41 designated as reserve structures by the historical R141 rule, the prior R166 audit found all 41 had previous exposure. Separate checks found zero raw or organizer-canonical overlaps between these 250 molecules and the R170 commercial reference identities or R175 commercial fitting/calibration reference identities. The raw structures also had zero matches against 14,435 historical R170 source aliases. Of 1,184 natural-product scans, 1,182 had at least three genuine product ions for a rounded-copy check. None matched the top ten product ions or all available ions when fewer than ten were present, including normalized intensities, among 11,619 commercial scans within 0.02 Da of a query precursor. The rule rounds mass and relative intensity to 0.01. None of the 546 six-channel natural-product condition profiles matched the 65,411 commercial R175 profiles at the same condition when each channel was rounded to five decimals. These checks narrow the scope of direct observation reuse.

The 250 structures form 180 stereochemistry-free Murcko scaffold groups, counting the nine acyclic molecules as one group. Resampling whole scaffolds leaves 95% intervals of [+0.10905,+0.17096] for the source prior and [−0.01495,+0.01529] for the spectral profile on the unweighted baseline.

These measurements evaluate a new ranking proxy built on a broad chemical candidate bank. They do not measure the complete competition deployment, the leaderboard or a wholly external natural-product cohort.

Run `python verify_np.py` here to replay checksums and scores from the sealed records. Run `python verify_np.py --organizer` to grade the emitted molecular strings with the bundled organizer metric. That path requires pandas, NumPy and RDKit 2026.03.3. The compact evidence includes the masked scans, separate public answers, all forecasts, profile-shuffle donor IDs and precursor-only controls. To regenerate forecasts from the project’s original frozen molecular bank and checkpoint, set `SPECTRE_PROJECT` to the checkout and run `./run.sh` with the R175 profile sibling directory present. The molecular catalog, R170 weights and commercial training references are original project assets.

The organizer describes the natural-product task on the [competition page](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview). COCONUT aggregates open natural-product collections. [COCONUT 2.0 publication](https://doi.org/10.1093/nar/gkae1063)
