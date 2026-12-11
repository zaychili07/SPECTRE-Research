# SPECTRE R175 | What a measured intact companion changes

The ordinary wet-only mass selector remains experimental. On the clean 234-molecule development panel it gained 32 previously unreachable strong peaks and displaced nine at the same proposal capacity. Its molecule-averaged gain was 1.40 percentage points, with a 95% scaffold-bootstrap interval from −0.08 to +2.83. The predeclared two-point development screen was missed. The simpler fixed-slot transfer gained 23 and displaced 23. These results assess mass proposals, before the 40-peak emission decision.

Among the 173 strong peaks missing from all R174 mass proposals, 15 had a direct or water-shifted counterpart in any available raw wet scan for that molecule. A different-energy intact spectrum was available for 152, and 147 recurred in it (97 remained strong). In precursor- and program-matched other-molecule controls, eight of 152 recurred. The 773-molecule fitting bank contained a strong product at the observed mass or corresponding neutral loss in the same energy program for 149 of the 173. These counts are retrospective across individual peak observations and can include the same compound at multiple energies.

## Conditional translation

An actual alternate-energy positive intact acquisition changes the forecast. The frozen conditional policy gets an observed product contribution from the same molecule at a different energy, transfers its actual product masses to up to 32 extra slots, and blends its normalized heights 75:25 with the R171 point estimates. The companion's precursor must lie within 0.018 Da of wet precursor plus H₂O and its instrument must match. Each query's current-program intact measurements are excluded. A missing measured companion gives the R171 point. The public tests verify that all 2,840 ordinary points across 71 wet scans follow this fallback. R171 uncertainties remain properties of the parent point estimator.

| Clean R173 released confirmation, 189 molecules and 513 acquisitions | Strong shortfall ↓ | Normalized squared error ↓ | Unsupported height / measured total ↓ | Cosine ↑ |
|---|---:|---:|---:|---:|
| R171 wet-only | 0.34907 | 0.99946 | 0.42103 | 0.59476 |
| Closest measured intact energy alone | 0.29451 | 0.65970 | 0.26186 | 0.73552 |
| Energy-weighted measured intact peers alone | 0.26921 | 0.66280 | 0.29346 | 0.75212 |
| Frozen R175 conditional blend | 0.22044 | 0.63533 | 0.37065 | 0.75126 |

**Frozen comparator wording.** Both intact-only controls use exactly the same accepted alternate-energy records as the conditional model, with their own measured product mass rosters. Both receive the common R171 fallback on the 33 unpaired scans. The energy-weighted comparator uses average collision-program proximity, one-to-one product assignments, base-peak normalization and a 40-peak maximum. The closest-energy control copies the nearest measured program. On paired scans, neither control uses measured wet fragment intensities. There were 480 paired acquisitions across 156 molecules. The full clean grade includes all 513 acquisitions. For this norm and target metric, 175 of 189 molecules had reachable strong products.

The released 189 were external to fitting and previously graded for R173. R175 decreased strong shortfall by 12.86 percentage points versus R171 (95% paired molecule interval 8.45–17.42). Against the measured weighted control it decreased shortfall by 4.88 points (3.96–5.89), improved squared error by 0.02747, increased unsupported height by 0.07719, and decreased cosine by 0.00086. The wet-only point baseline comparison passes all four frozen screens. The same-companion comparison exposes the cost of adding wet-derived predictions. On the independent clean source, 0.04794 of the 0.04877 shortfall improvement versus weighted controls was at masses covered by both source types. Parent-only peaks contributed +0.10463 unsupported height, partially offset elsewhere. This real companion input was unavailable for ordinary wet-only queries. This package contains no improved molecular MRR claim.

## Runtime and replay

The dependencies and the R174 checkpoint are the same ones as the previous release. From this directory execute:

```sh
python verify.py /path/to/unpacked/SPECTRE_R174 --full
python paired_api.py /path/to/unpacked/SPECTRE_R174 wet.json measured_intact.json predictions.json
```

`paired_api.predict(wet_rows, measured_intact_rows, r174_directory)` is the two-input operational entry point. Read `input_contract.md` for normalization and source identifiers. `intact_only.controls` implements the measured-only comparisons. `public_conditional_results.json` reports the primary, full and paired-only released cohorts. `development_intact_only_results.json` supplies matching controls on the earlier 200, 192 and 234-molecule panels. `conditional_release_lock.json`, `public_evaluation_lock.json` and `public_forecast_lock.json` distinguish the frozen runtime, comparator/grade and committed spectra. The stages and false-height forensic counts have their own protocols, scripts and machine-readable outputs. Calibrated wet-only transfer can be regenerated with `proposals.py`, followed by `adaptive.py`. All sources and outputs here belong to previously assigned R174 development or the already released R173 confirmation. No independent unopened reserve was accessed by this module.

The input arrays are normalized, subsetted and paired derivatives of the July 2026 Enveda-180 release by Krettler and colleagues, © 2026 Enveda under CC BY 4.0. [Enveda-180](https://doi.org/10.5281/zenodo.21346580) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [NIST hybrid product and neutral-loss comparison](https://www.nist.gov/publications/hybrid-search-method-identifying-metabolites-absent-tandem-mass-spectrometry-libraries)
