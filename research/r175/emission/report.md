# SPECTRE R175 emission audit

**Recommendation.** Retain the R171 point spectrum. A measured-data diagnostic shows that restoring strong-peak heights is feasible at the current output size. The proposed replacement still struggles to identify the right peaks on unseen-to-fit molecules.

## How much is the cutoff responsible for?

Measured intact spectra were used to construct the three diagnostic rows below. The label-free R171 and R174 rows use only wet input at inference. The primary metric is mean positive shortfall on strong measured ions that R171 could propose. Lower values are better.

| Method | Historical 192 | Clean supplemental 234 |
|---|---:|---:|
| R171 | 0.29927 | 0.37169 |
| R174 | 0.32312 | 0.38532 |
| One measured-label-selected swap of existing R171 heights | 0.14838 | 0.18202 |
| R174 same 40 masses and same 40 height values, ordered with measured labels | 0.14299 | 0.16295 |
| R174 full existing candidate roster and same 40 height values, ordered with measured labels | 0.07511 | 0.08953 |
| One label-free R171 height exchange | 0.29470 | 0.36932 |

The diagnostic with a single exchange met all four point screens on each outer development panel. Of 588 beneficial measured-label exchanges in clean development, 275 involved the original base peak. A policy that fixes the base peak alone would leave many opportunities untouched. The unchanged set of emitted m/z values accounts for 75.2% of the clean gain exhibited by the two R174 reassignment diagnostics together. The broader measured-label diagnostic matched 1,040 strong products on clean development, including all 82 newly reachable ones. The R174 point spectrum matched 879 strong products, including five newly reachable ones.

The operational exchange chooses the best pair using estimated strong-ion gain, full squared error and unsupported intensity. It requires agreement from the R174 score and exchanges no more than two heights. Clean underprediction improved by **0.24 percentage points**, with a molecule-bootstrap 95% benefit interval of 0.07–0.45. Historical improvement was **0.46 points** (0.18–0.76). Full error, unsupported intensity and cosine each improved slightly in both cohorts. The point requirement is a five-percentage-point improvement. The unexposed cohorts were kept closed.

The small gain has a measurable cause. Among the 588 clean scans with a beneficial measured-label exchange, the R174 corroboration rule admitted the best pair in only **21**. The learned policy selected that exact pair in **15**. The typical absolute height difference being exchanged was **0.0162**, compared with **0.4908** for the measured-label choice. Of the 588 proposed decisions, 244 improved squared error, 132 worsened it and 212 tied. Removing the corroboration requirement during calibration made strong shortfall worse by 0.0077 and squared error worse by 0.0094. The required capability is to recognize a large, incorrect incumbent height ordering with evidence that can safely contradict it.

## Testing measured energy information

The data include a stepped wet acquisition and up to three single-energy acquisitions for a molecule. I fitted nonnegative relative contributions for the 20, 40 and 60 eV scans when at least two individual energies and the stepped scan were available. The training data for this decomposition are the query's measured wet peaks. The coefficients describe a relative composition on the total-area scale. They do not measure absolute ion yield or prove a specific fragmentation reaction.

On 124 clean-development molecules with sufficient wet peaks, fitting coefficients on one set of m/z anchors reduced stepped-wet reconstruction error from **0.32401 to 0.30332 on disjoint anchors**, compared with equal weights. The molecule-bootstrap 95% interval for the change was −0.03980 to −0.00093. A corresponding historical analysis on 119 molecules gave 0.29548 to 0.27029. Contact between a wet feature and an intact outcome was tested separately.

For point prediction and emission choice, the wet-mixture calculation adds collision-energy trajectories, candidate-specific residuals at direct and shifted masses, and adjacent m/z controls. On 773 fitting molecules a classifier learned six measured-height categories. A linear-sum assignment allocated the exact R174 per-scan height multiset to distinct mass candidates. The 200 calibration molecules selected a strong preference for the existing 40 emitted m/z values for the point objective. Its clean reachable-strong shortfall was 0.38513, compared with 0.37169 for R171. On 73 within-scan comparisons from the 77 previously missed products, the estimated benefit of a cutoff slot beat an unconfirmed candidate at a nearby original rank **56.2%** of the time (95% molecule-bootstrap interval 43.3–68.7). The equal-mixture control gave the same pair credit. Fifty-nine of the 77 belonged to acquisitions with an empirical energy mixture.

## A separate candidate-selection endpoint

The primary strong-shortfall metric omits masses outside R171's roster. Every one of the 77 was originally outside that roster. Recovering those masses can improve the all-strong endpoint, while displacing original products can make the primary point score worse.

A separate full-roster policy was selected only from the six prespecified calibration alternatives. All three full-roster options passed the secondary screening rule on calibration, while the chosen point model kept the original output masses. The secondary policy was locked after the point-model results and before full-roster grading on the outer panels.

| Panel | Newly reachable strong matches, R174 → coverage policy | All strong matches, R174 → coverage policy | Gross strong gains / losses | Both secondary checks pass |
|---|---:|---:|---:|---|
| Internal calibration | 4 → 16 | 735 → 743 | 16 / 8 | Yes |
| Historical development | 5 → 6 | 775 → 767 | 6 / 14 | No |
| Clean supplemental development | 5 → 15 | 879 → 879 | 16 / 16 | Yes |

On the clean panel, 11 of the 77 missed strong ions entered the new output. One previously recovered strong ion outside the original mass roster disappeared. The net gain in newly reachable strong matches was ten, with a molecule-bootstrap count interval of 4–17. The net gain across all strong matches was zero, with interval −12 to +12. The clean equal-mixture control gave 16 new and 878 total, and the historical control gave seven new and 769 total. The source of the clean coverage increase cannot be isolated to the fitted energy weights. Historical coverage and the point criteria both preclude promotion.

## Replay

The component uses the immutable R174 replay as its data and model dependency. Set the environment variable `SPECTRE_R174` to the extracted R174 directory, or place that directory as `SPECTRE_R174` beside this component. `verify_emission.py` reconstructs the clean 611 paired scans from the frozen model. `oracle.py`, `emission.py`, `swap.py`, `coverage.py`, `check_mixture.py` and `pair_diagnosis.py` reproduce the individual studies. `emission_heads.joblib` is the frozen classifier, `lock.json`, `swap_lock.json` and `coverage_lock.json` record code, policy and model hashes. The clean per-product trace is `coverage_77.csv.gz`; the three development transition tables record which actual strong products were gained and displaced. Measurements derive from the previously attributed Enveda-180 acquisition archive. [Producer project](https://github.com/enveda/enveda-180) · [Dataset](https://doi.org/10.5281/zenodo.21346580)
