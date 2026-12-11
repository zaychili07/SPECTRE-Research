# R175 • Competition inputs and collision-energy transfer

The Enveda CASMI 2026 timeline lists December 7 for entry acceptance and team mergers and December 14 for the final submission. Both dates have an 11:59 p.m. UTC cutoff, or 6:59 p.m. U.S. Eastern. The public challenge spectrum interface includes an absolute detector-scale field, base_peak_intensity, and the original collision-energy string and units. Its documented test fields have no explicit retention time, CCS, candidate formula or MS1 isotope envelope. Those quantities are available in a separate producer deposit; using them as though supplied for an anonymous challenge spectrum would misstate the input. The two previously frozen ordinary SPECTRE panels have nine fields. Neither includes the raw apex. The local snapshots named test.parquet are small notebook fixtures. The public 1,213-scan challenge placeholder has been separately reported to contain no [M-H2O+H]+ ions; the hidden distribution is unobserved. [Competition timeline](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/) · [Organizer data description mirrored on Kaggle](https://www.kaggle.com/code/evgendvorkin/enveda-casmi-2026/input?scriptVersionId=350922451) · [Independent placeholder inventory](https://github.com/mxm-1x/Enveda-CASMI-2026/blob/main/DATA_AUDIT.md)

## A measured applicability gap

All 1,153,785 enveda-180 and all 1,184 enveda-np-examples spectra in the local competition training file report instrument family timsTOF. R171/R174 accept a finer instrument label, Bruker timsTOF Pro 2. In 71 ordinary development scans we independently aligned the source accession, mass, declared adduct, energy, all fragment masses and all normalized intensities to the original producer file. Those 71 source records explicitly identify Pro 2. Substituting the published generic family label reduced supported scans from 71 to zero. The new opt-in adapter restored all 71 through the exact source binding and reproduced all 2,840 translated peak values, parent uncertainty fields and evidence traces. A generic family label alone carries no evidence about the exact instrument model. Unknown sources, conflicting metadata or changed measurements receive no new coverage. This adapter changes translation eligibility for verified acquisitions only. The incumbent molecular ranking runs independently.

Among the 250 official training natural-product identities there were 24 positive single-water-loss spectra on 22 identities. Eighteen scans use 20/50 eV, four use 35 eV, one uses 20 eV, and one uses 20/40/60/80 eV. Only the 20 eV acquisition has a native program. The exact adduct spelling is [M-H2O+H]+. In the competition enveda-180 training subset no rows carry that exact adduct. The entire public competition training parquet contained no other positive single-water-loss rows explicitly labeled timsTOF. Public natural-product training examples had historical project exposure. Their connectivity keys do not overlap the R174 fit, historical development or supplemental development collections. Candidate ordering and hidden test labels were not accessed.

## Measured comparison at the natural-product settings

Twenty wet scans had a full structure-key match to a measured intact scan at the same recorded instrument label, program and precursor mass after adding one water. One was out of range (80 eV), leaving 19 usable pairs across 19 compounds. Sixteen used stepped 20/50 and three used single 35. Eighteen compounds had a strong product within R171's available masses. Among 62 measured strong products, 42 had direct wet evidence, seven had only one-water-shifted evidence and 13 had neither. The R171 proposal set could reach 55.

| Measured comparison | Reachable strong shortfall ↓ | Normalized squared error ↓ | Unsupported height ↓ | Cosine ↑ |
|---|---:|---:|---:|---:|
| Copy the measured wet products | 0.47028 | 0.85395 | 0.25126 | 0.60059 |
| Apply one water shift | 0.75780 | 1.65707 | 0.76674 | 0.14731 |
| Native physical mix of copy and shift | 0.35290 | 0.92549 | 0.50308 | 0.58105 |
| Use the single 40 eV learned model for all | 0.48870 | 0.90476 | 0.24225 | 0.61369 |
| Use native stepped model for stepped acquisitions and nearest single setting for single acquisitions | 0.43304 | 0.78496 | 0.19076 | 0.63835 |
| Interpolate bracketing learned scores component by component | 0.41392 | 0.81698 | 0.24153 | 0.63802 |

The component interpolation used 0.25×20 + 0.75×40 for 35 eV, and 0.50×20 + 0.25×40 + 0.25×60 for measured stepped 20/50. The latter weights assume equal contributions across the nominal programmed steps. Dwell time and the actual fragment response are unknown. Every research output records the measured energy separately from the model settings. The tested interface declines programs containing energies outside 20–60 eV. Plain timsTOF inputs are identified as family-only transfer. R173 source-calibrated intervals have not been validated for these conditions. Related published library work tested spectral interpolation between collision energies. The SPECTRE numbers here are direct paired measurements from the public training records. [Primary spectroscopy study](https://www.pnnl.gov/publications/augmentation-msms-libraries-spectral-interpolation-improved-identification)

Interpolating reduced strong shortfall by 7.48 points against the blanket 40 eV control (paired 95% interval 2.16–13.16 improvement). The more demanding stepped-versus-single model control reduced that advantage to **1.91 points** and raised unsupported height by **0.05077**. Interpolation also raised squared error by 0.03201 versus that control. Acquisition-type matching alone reduced strong shortfall by **5.57 points** against blanket 40 while improving the other three point metrics. The bootstrap interval for that 5.57-point result spans a 2.64-point loss to a 15.19-point gain. Most of the evidence comes from stepped 20/50. The three 35 eV cases had 0.23486 shortfall with direct wet copy and 0.30505 with interpolation. Acquisition-type matching was evaluated in a follow-up comparison after the first results, on the same 19 public compounds. These data support testing energy-aware transfer on independent, properly characterized records. They establish no molecular MRR gain or release qualification.

## What the omitted absolute scale buys

A separate paired comparison restored raw wet apex and cross-energy intensity ratios from the source-matched R174 inputs. It held model class, training donors, numerical settings and output masses fixed against an otherwise-identical scale-free control. On clean development (234 molecules, 611 scans), the selected raw-scale arm reduced strong shortfall by **0.10 percentage points** against the scale-free arm (paired interval 0.05–0.15) and **0.20 points** against R171 (interval 0.03–0.38). Unsupported height increased by **0.03801** versus R171; the limit is 0.03. The raw intensity is an actual detector reading with modest incremental evidence on this task. It carries no absolute molecular abundance calibration. These results concern paired public reference measurements; the separate Kaggle placeholder and hidden test performance are not graded.

## Reproduce

The following commands use Python 3.12 and the R174 release dependencies. Replace R174_ROOT with the extracted directory containing study.py. The first three commands need no external catalog or downloads.

```sh
python contract.py R174_ROOT verify
python energy.py R174_ROOT
python step_comparator.py R174_ROOT
python scale.py R174_ROOT
```

`energy_predict.py R174_ROOT INPUT.json OUTPUT.json` runs the exploratory acquisition-type comparator on eligible 35 eV and stepped 20/50 eV wet rows; add `--method interpolation` for the component model. Both record the actual measurement setting in the output. `contract.py R174_ROOT predict --input INPUT.json --output OUTPUT.json` runs native translation with the separate exact-source adapter. The supplied 71-entry provenance file covers only the verified original acquisitions. The raw-scale and energy fit use different cohorts and comparisons. The working molecular and intensity defaults remain those of R174.

`public_np_pairs.json.gz` contains anonymized paired measurements derived from the existing Enveda CASMI 2026 public training file under its competition data terms. Extraction selects exact positive wet adduct, pairs same acquisition settings, and transforms source identifiers into opaque per-compound/per-scan IDs. No sample submission rows or hidden labels are included. The record-bound adapter proof uses the original Enveda-180 release, © 2026 Enveda, CC BY 4.0, matched to previously stored AQ input acquisitions. [Competition](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/data) · [Enveda-180 source](https://doi.org/10.5281/zenodo.21346580) · [Enveda-180 license](https://creativecommons.org/licenses/by/4.0/)
