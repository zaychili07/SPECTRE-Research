# Prospective alternate-energy pilot

This pilot holds one previously unused intact measurement per normalized molecule at the observed water-loss measurement's energy. A second, authentic measured intact spectrum at a different energy is supplied as input. The complete source archive is identified by SHA256 in acquisition_audit.json.

The fully unexposed population supplied zero eligible molecules. Of 174 preliminary single-water identities, none supplied the full physically usable input and target combination. The separately registered candidate-roster-exposed population supplied 14 preliminary identities and 10 qualifying full InChIKeys. Two qualifying stereoisomers shared a normalized identity, leaving nine distinct molecules on nine scaffold strings. All nine passed the acquisition deduplication checks. Each supported at least one original-roster measured strong product. These data meet the definition for a descriptive pilot. The registered confirmatory minimum was 30, restricted to the fully unexposed population.

| Frozen arm, nine molecules | Strong shortfall | Normalized squared error | Unsupported intensity | Cosine |
| --- | ---: | ---: | ---: | ---: |
| R171 from the water-loss spectrum | 0.2842 | 0.7109 | 0.3478 | 0.6730 |
| Two-input R175 | 0.0285 | 0.2711 | 0.3123 | 0.8556 |
| Different-molecule input control | 0.6746 | 1.8848 | 1.3880 | 0.3822 |
| Direct copy of closest-energy intact measurement | 0.0358 | 0.2925 | 0.1691 | 0.8482 |
| Energy-weighted intact inputs alone | 0.0254 | 0.4035 | 0.2838 | 0.8751 |

The two-input method passed all four original point screens against R171. The nearest-energy copy and the intact-only weighted combination independently passed all four. The two-input method's incremental performance against either intact-only method missed the original four-screen requirement. Compared with nearest-energy copying it decreased normalized squared error by 0.0214 and added 0.1433 unsupported intensity. Compared with weighted intact-only inputs it decreased normalized squared error by 0.1325 and increased strong shortfall by 0.0031. These nine cases give the strongest support to the value of an authentic measured alternate energy. The interval for the two-input normalized squared error difference versus R171 included zero.

All prior measured identities and disclosed measured scaffold strings were screened as registered. Comparator scans came from other identities and distinct scaffolds matched to the same set of alternative programs. Eight control donors came from the nine-case cohort, with one earlier supplemental training donor required. The control had no access to anyone's held target for this test. The shuffled arm intentionally evaluates different actual precursor values. It applies the native mathematical rule through a test harness, and its authentic reconstruction matched the frozen serving entry point on all nine cases.

The eligibility rules are in protocol.md. In the original workspace, first source spectre171/scoring/env.sh and run select_cohort.py, audit.py, prepare_test.py, forecast.py, then grade.py. Selection, input accessions, target labels, policy and evaluation code were hashed before emitting forecasts. The forecasts were hashed before grading. The files selection_lock.json and forecast_lock.json record these commitments. result.json contains all four original screens and 8,000-resample paired intervals by molecule. per_case.csv supplies the underlying metrics.
