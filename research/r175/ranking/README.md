# Historical molecular ranking and peak coordinates

The 96 historical AP/AQ queries and three already exposed paired-spectrum panels were used for development. The independent molecular reserve remains unopened. The R168 wider molecular ranking and R171 + R173 translation/uncertainty policy remain the comparators. Research outputs in this directory do not establish uncertainty coverage.

## Results

| Policy | AP MRR@25 | AQ MRR@25 |
|---|---:|---:|
| R168 parent | .51582 | .25503 |
| R171 frozen ordinary translation-only | .51582 | .25927 |
| R174 frozen ordinary translation-only | .51582 | .25525 |
| R174 ordinary with 40 products visible to both structural contrast arms | .51582 | .25525 |
| R174 with singleton consensus on both arms | .51582 | .25698 |
| R174 with calibrated product masses | .51582 | .25976 |

Each panel contains 48 molecules. R174 catalog changes from the earlier ordinary experiment are excluded from the translation-only comparison. The AQ product-mass model gained .00473 against R168, with paired query bootstrap 95% interval [0, .01202]. AQ008 rose from fifth to third, AQ017 from fourth to third and AQ024 from fifteenth to thirteenth. First places remained at nine. The mean AP/AQ change of +.00236 was below the +.0500 project threshold. The correction improved on the earlier R171 translation-only result by .00050 AQ MRR.

**Input consistency.** The ordinary adapter had skipped the singleton consensus applied during training and paired testing. A shared float64 implementation recovered the stored training-style inputs in all 538 historical and 611 clean-development acquisitions. Consensus merged nearby products on 394 and 457 acquisitions respectively. With frozen point models and the same R171-eligible strong targets, clean strong-intensity shortfall fell by 1.22 percentage points for R171 and 1.38 points for R174. Clean R171 normalized squared error fell .02148 and unsupported intensity rose .00286. The serving repair and mass calibration were tested separately. See `parity/result.json` and `parity/molecular_results.json`.

**Mass coordinates.** The native structural-product scorer uses a tolerance of max(0.004 Da, 16 ppm), with graded support inside that window. Translation grading accepts 0.018 Da. A training-only gradient boosted median regression corrects predicted m/z while retaining every emitted height and the number and ordering of products. The movement cap is 0.012 Da and less than half the distance to a neighboring product. Of 7,270 original clean-development matches, 5,842 originally fell inside the structural window and 6,378 did after correction. This is +7.37 percentage points, with a paired scaffold-bootstrap 95% interval of [6.38, 8.39]. Mean absolute error fell from 2.351 to 1.771 mDa. On the historical paired molecular reference the mean conditional MRR@25 moved from .49028 to .49949, while fixed hardest-rival win fraction fell from .50260 to .47135. This mixed transfer supports further research. See `centers/protocol.md`, `centers/result.json`, `centers/intervals.json` and `centers/reference_rank.json`.

**Measured-product diagnosis.** The original open source contained no positive intact-condition spectrum for the 24 eligible water-only historical AQ molecules. A diagnostic therefore used 192 separate paired references. Each structural slate contained up to 257 candidates and construction inserted the correct answer into 190 slates. All 576 native tied ranks and fixed-rival decisions across three controls reproduced. Conditional MRR@25 was .49028 for frozen paired R174 spectra, .50167 after deleting unconfirmed emissions, .51911 after also supplying the measured heights, .57087 after also supplying measured centers, .67403 using all measured products in the R174 permitted set, and .75473 for measured intact spectra. Scans with fewer than two usable products may drop out of individual arms. Per-arm scan and product counts, intervals and tie-aware statistics are in `oracle/result.json`. These interventions use answer information and measure headroom only on the paired reference. Presently they cannot measure a perfect-intact ceiling on ordinary AP/AQ.

**Other molecular features.** Recurring product-isotope pairs differentiated candidates for four of 96 queries and could yield no MRR gain even with answer-informed weights. Contrasting candidate evidence against eight close same-formula neighbors lost .00295 AP with no gain on AQ after cross-panel tuning. Choosing the best of the five tested strengths per query using its answer would still gain at most .03930 on average. See `front/README.md` for methods and controls.

## Reproduce

The following commands replay the ordinary candidate rankings against official scorer receipts, the paired references against the three frozen controls, and the two molecular feature experiments. Run from this directory using Python 3.12 with NumPy. The center calibration was trained with scikit-learn and joblib. The archived R174 release and native project are needed only for regeneration from raw structures or training inputs.

```sh
python replay_ordinary.py
python oracle/replay.py
python centers/grade_molecular.py replay
python front/rank_isotopes.py replay
python front/neighborhood.py replay
python centers/check_geometry.py
```

To generate research spectra with the two independently tested adapters, use the R174 environment and supply measured rows in its usual JSON/JSONL format. The mass adapter uses the frozen calibration model and training atlas.

```sh
python centers/predict.py /path/to/R174 measured.jsonl.gz center_research.jsonl.gz
python parity/translate_parity.py /path/to/R174 measured.jsonl.gz parity_research.jsonl.gz --point-model R171
```

The original data are from Krettler and colleagues’ July 2026 Enveda-180 release, © 2026 Enveda, licensed under CC BY 4.0. Derived material includes paired peak evaluations, candidate scores, rank reconstructions and experimental predicted spectra. [Data](https://doi.org/10.5281/zenodo.21346580) · [License](https://creativecommons.org/licenses/by/4.0/)
