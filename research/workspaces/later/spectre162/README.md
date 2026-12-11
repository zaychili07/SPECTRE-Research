# SPECTRE R162 ranking study

The R162D checkpoint raised the source-balanced mixed replay from **0.32502849 to 0.32560490**. R162B first moved CL009 from rank 23 to 19. R162D moved it to 16 and kept CL005 at rank 11. Every earlier acetate hit kept its rank. The archive includes the organizer scorecards, exact supplier ranks, prediction commitments and a runnable Linux predictor.

| Official MRR@25 on the reopened panel | R161D | R162D conserved shortlist |
|---|---:|---:|
| Enveda ordinary, 48 molecules | 0.40439815 | 0.40439815 |
| RIKEN ordinary, 48 molecules | 0.55847028 | 0.55847028 |
| Genuine negative acetate, 11 molecules | 0.01221703 | 0.01394628 |
| Equally weighted three-stratum mean | **0.32502849** | **0.32560490** |
| Earlier 55 acetate molecules | 0.26803701 | 0.26803701 |

The gain comes from one molecule. Nine correct structures still fall outside the top 25. The closest is CL003 at rank 161. If both current hits reached first place and the two ordinary scores held, this list would score 0.38156220. An acetate MRR of 0.53713157 is required to reach 0.50000 under this ordinary baseline. At least six of 11 must enter the top 25. If exactly six enter, all six must rank first.

## Scoring rule

For each measured acetate spectrum, R162B calculates 62 features from the matched product masses and intensities. They describe how much of the observed and simulated spectra agree, how common each matched ion is among isomers, how the match varies with collision energy and whether a product can retain acetate. Production uses public ICEBERG predictions for deprotonated ions. That adduct difference limits transfer to measured acetate.

The model learned its weights on 88 measured structures matched to the public predictions. It chose regularization on 31 structures in separate formula families. For an eligible candidate the score is the dot product of the learned weights and its standardized measurement features, minus the natural logarithm of its incoming rank within the same formula. The ranker reorders the incumbent’s 25 identities within their formula slots. A missing prediction contributes zero extra spectral evidence. The complete set of covered candidates of each formula supplies its comparison background.

| Experiment | Result |
|---|---|
| R162 learned structure and graph score | 0.88708 on 1,611 held-out structures across 468 formula families. Median four candidates. Mixed replay 0.32096. |
| R162B unrestricted calibrated public predictions | 0.32371 mixed. CL009 left the top 25. |
| R162B conserved shortlist | 0.32531 mixed. All 38 existing acetate hits across the current and earlier panels survived. |
| R162D coverage-controlled graph refinement | 0.32560 mixed. The graph may reorder a formula when public predictions cover at least half of its distinct supplier identities and at least two identities. It preserves the incumbent’s 25 identities. All three coverage controls tied on this panel. |
| R162C acetate-retaining and nested fragments | 0.62177 on 98 held-out acetate molecules against 0.60797 using individual peak support. Median three candidates. The freely moving version scored 0.32415 mixed and the conserved version scored 0.32487. |

The formula split uses the preregistered SHA256 rule. A preliminary inventory used BLAKE2b. All models and comparisons used the SHA256 split before grading. The 66 acetate endpoints have zero normalized identity overlaps with the measured training and calibration structures. The training overlap of the upstream public ICEBERG model with these molecules is unknown. The six fully formula-held cases in the calibrated forward comparison were deprotonated spectra from one formula. No fresh three-stratum gate was measured. Kaggle submission remains on hold.

## Reproduce the selected checkpoint

Run in the directory containing the extracted SPECTRE folders. The tested environment used Linux x86-64, Python 3.12.16, RDKit 2026.03.3, NumPy 2.3.5, SciPy 1.17.0, PyArrow 26.0.0 and pandas 2.2.3. The organizer's evaluator pins the RDKit version.

```bash
source spectre162/env.sh
bash spectre162/build.sh
bash spectre162/native_acetate/build.sh
python spectre162/coverage162.py \
  --test spectre156/confirmation/masked.parquet \
  --baseline spectre162/work/mixed_baseline.csv \
  --out replay
cmp replay/majority.csv spectre162/deliver/SPECTRE_R162_checkpoint_top25.csv
```

For a new masked cohort, supply its R161D incumbent top-25 CSV, complete per-molecule supplier rosters with `--pools`, and per-molecule eligibility receipts with `--gates`. The included atlas contains the 48 formulas acquired by the masked study. On a new formula or structure, coverage depends on the available public prediction files. With insufficient formula coverage, R162D uses the R162B conserved order. A formula with no public predictions retains its incumbent order. The shipped top-25 CSV refers to the 107 local benchmark molecules.

## Reproduce the comparison studies

```bash
source spectre162/env.sh
bash spectre162/build.sh
bash spectre162/native_acetate/build.sh
python spectre162/rank162.py --cached-study
python spectre162/apply_forward.py --cached-study
python spectre162/apply_native.py --cached-study
python spectre162/coverage162.py --cached-study
python spectre162/verify_result.py
python spectre162/finalize162.py
```

`coverage162.py` computes the selected R162D checkpoint directly from the masked spectra and original R161D candidate lists. `predict.py` reproduces the intermediate R162B order. The four comparative runners support the same raw input and a full study replay using saved structural features. The archived comparison contains the four prediction commitments, the complete active-case permutations, the independently computed reciprocal ranks and the organizer's scores.

`work/reference_structures.json`, `work/reference_x.npz` and `work/reference_fp.npz` contain the intermediate measured training data. The R161 per-scan reference and its partition are included. To refit all six shrinkage values, run `python spectre162/contrast162.py fit` and `python spectre162/graph162.py` before `python spectre162/calibrate162.py`. The full public-prediction calibration inputs can be rebuilt with `python spectre162/bpublic.py reference` and fitted with `python spectre162/bpublic.py fit`. Building the reference identity inventory from scratch also uses the original 3.03 GB public training parquet with SHA256 `9423f90ec08b941a9646b535bf0606183e86ff0c5a297978f5a70693d41bcd98`. The archive includes the two selected fitted models. Per-formula source URLs, transfer hashes and coverage counts are recorded in `work/atlas/fetch_summary.json`.

For the full-pool diagnostic, `deliver/SPECTRE_R162_full_pool_ranks.csv` gives the position of the first organizer-accepted structure. In the top-25 ranking CSVs, a blank means that the emitted list contained no accepted structure. `deliver/SPECTRE_R162_results.json` records the selected checkpoint, score ceiling, independent-reference limitations and raw replay checks.

The 48 downloaded shards contain 762,118 retained simulated spectra representing 38,106 formula–structure entries. Ten of the 11 correct current structures had a retained prediction. The measured external-source audit is in `work/external_audit.json`. The downloaded prediction atlas, the six-case reference comparison and the reopened 11-molecule acetate panel each answer a different question. [ICEBERG Spectrum Retrieval](https://iceberg-ms.mit.edu/) · [ST003514 dataset paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11607663/)
