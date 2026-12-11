# SPECTRE R168 research kit

The primary model routes a query with at least one registered water-loss adduct to the measured-neighbor admission rule. It can introduce up to three molecules. For other queries, the ranker scores up to 280 structures using the six candidate-order priors and the calibrated fragment comparison, then takes the highest 25. The selected formula is `reference/.88/1/open`. Read `spectre168/ranker/policy.json` for all parameters and `spectre168/eval/primary_registration.json` for the independent component hashes.

AP and AQ are the older development cohorts, with 48 molecules each. R167 scored 0.37770 on AP and 0.20216 on AQ. The selected R168 procedure produced 0.40145 and 0.21859 on the development predictions used for model selection. The wider single-bond chemical comparator and reciprocal-rank-weighted comparator have separately frozen recipes. Both remain secondary methods. A comparison applied after locking the broader model found that scoring beyond 280 candidates yielded the same correct ranks across both development panels. Each panel placed nine candidates from beyond 280 into the output, with zero correct matches among those admissions. On AQ, the broader source-only scoring rule achieved 0.25125 and the full source-plus-fragment rule achieved 0.25503. The detailed comparisons are in `pools/broad/development_attribution.json`. The decision to submit uses the separately registered fresh ordinary Enveda primary panel and a threshold of 0.50000. The evaluation bundle records the complete fresh result.

## Contents

| Directory under `spectre168` | Role |
| --- | --- |
| `pools` | Retrieve up to 224 candidates from the frozen incumbent, native lists and three independent catalog projection orders. Append up to 56 from measured-reference search. |
| `pools/broad` | Screen the union of five top-1,000 catalog lists with single-bond fragment and sideband evidence. `policy.json` contains the secondary fitted model and validation weights. |
| `wide` | Match measured spectral neighbors, score the full directly admissible CID list and apply the protected water-loss admission rule. The 14,434-structure historical reference bank is included. |
| `contrast` | Measure nested bond cuts, rival-conditioned fragment support, matches at different collision energies and shifted-window noise. The source and compiled native kernel are included. |
| `dehydrated` | Rebuild precursor molecules after removing water and score the feasible products. Includes the separate matched intact/water spectral mapping and its fitted matrix. |
| `calibration` | Refit chemical evidence on 449 observed reference queries with genuine same-formula alternatives. Contains the acquired training comparisons and fitted coefficients. |
| `ranker` | Compute the candidate-level scores and fit, compare and select from the proposed scoring rules using grouped held-out development predictions. |
| `contrast/swap` | Compare rank-25 boundary competitors with reciprocal-rank-weighted pairwise logistic loss. Includes the fitted vector, five held-fold vectors, rank audits and measured-ion explanations of four development cases. |
| `deploy` | Build the separately distributable runtime overlay for the existing R166 Kaggle model. Its code path accepts the R167 output and computes the selected policy directly. |
| `release`, `eval` and `diagnostics` | Verify integrity, replay the development study and inspect baseline, scoring and registration procedures. `diagnostics/limits.py` decomposes observed losses after grades have been opened. |

The package contains the fitted R168 models, training fixtures, source and small development outputs. Large historical source data, direct catalog indexes, per-query feature matrices and fresh-study data have separate lifecycles. The paths and SHA-256 records for historical requirements are in `release/parent_inputs.json` and the complete `spectre166/competition/kit/restore_manifest.json`.

## Restore and verify on Linux

1. Unzip this kit into a new working directory. From that directory run `python spectre168/release/verify.py` to check every kit member against `SPECTRE_R168_FILES.json` and the primary model against the independent registration.
2. Restore the R166 research package and its assembled R166 runtime at the same root. Unzip the R167 pruning experiments there. The runtime restoration expects the 17 named original ZIPs and five supplemental volumes. The enclosed `spectre167/deliver/SPECTRE_R167_release_files.md`, `spectre166/competition/kit/SPECTRE_R166_DOWNLOADS.md` and `ORIGINALS.md` point to the prior releases. Each of the two research archives carries its own file manifest. For a raw-donor rebuild, restore `spectre163/work/measured.parquet` from the R164 research archive and download the Enveda-180 revised release using the DOI in `parent_inputs.json`.
3. Use Python 3.12 with the versions in `spectre166/competition/requirements.txt`. The tested environment ran CPython 3.12.16, RDKit 2026.03.3 and GCC 14.2 on x86-64 Linux. Set up the pinned dependencies before sourcing the scripts. The historical environment also searches `/tmp/r162deps` for vendored dependencies. The full graph and search path runs on a CPU.
4. Run `python spectre168/release/verify.py --parents`. This additionally checks the research entry points, earlier heads, two development masks, admitted training keys and inherited learned models. The R166 manifest covers the rest of the catalog and prior runtime. After `source spectre168/env.sh`, run `python spectre168/release/smoke.py` to replay the fixed intact and water-loss training fixtures numerically.

The included shared objects are the registered Linux builds. To compile for another compatible target in a working copy, use the commands below. Rebuilding can change the binary hash, so attach fresh build verification when comparing other platforms with the registered release.

```sh
g++ -O3 -std=c++17 -fPIC -shared spectre168/contrast/evidence.cpp -o spectre168/contrast/evidence.so
g++ -O3 -mpopcnt -fPIC -shared spectre168/wide/near.cpp -o spectre168/wide/near.so
g++ -O3 -std=c++17 -fPIC -shared spectre168/pools/broad/bridge.cpp -o spectre168/pools/broad/bridge.so
```

## Replay the fixed study

In a disposable copy of the assembled workspace, run the following from the project root. The panel script regenerates any missing catalog fingerprints, the two candidate slates, the measured all-CID route, the graph and hydration features, and the candidate-aligned reference vectors. The historical `spectre167/projection/internal/coarse` and `external_full/coarse` lists come from the R167 pruning experiments archive.

```sh
bash spectre168/release/replay_panel.sh AP
bash spectre168/release/replay_panel.sh AQ
(source spectre168/env.sh && python spectre168/ranker/run.py train)
(source spectre168/contrast/swap/env.sh && python spectre168/contrast/swap/rank_swap.py fit)
```

Compare `ranker/development.json` and `contrast/swap/oof.json` with your retained copy. Some metadata receipts include elapsed times. The direct molecular orders and organizer scores provide the numerical comparison. The R166/R167 historical restore helpers also operate on whole catalog blocks, so disk and memory requirements follow those releases.

The source-training fixtures are included. Run `calibration/chemical.py` and `dehydrated/train.py` in the `spectre168/env.sh` environment to refit their coefficients. `calibration/make_cases.py`, `dehydrated/collect.py` and `wide/reference.py` rebuild these acquired comparisons and the full reference bank from historical inputs. The first two collectors expect the frozen raw file at `/tmp/r165-21346580-enveda-180-filtered.jsonl.gz`. The full bank collector allows `--training-jsonl`. `dehydrated/paired.py` fits the paired model from the bank. `pools/broad/extract.py AP` and its AQ equivalent build the separate chemistry-controlled experiment, then `pools/broad/rank.py fit` fits opposite-panel models in the `pools/broad/env.sh` environment. The truth-reading training and development graders are restricted to the earlier AP/AQ cohort. Fresh prediction sealing and grading are independent.

For production-style inference on new opaque spectra, use the separately verified Kaggle runtime and its top-level setup guide or its `deploy/infer.py` API assembled by `deploy/build.py`. The research APIs and complete individual component entry points are documented in their respective README files. The two fresh panels and their grading files are distributed with the evaluation evidence.
