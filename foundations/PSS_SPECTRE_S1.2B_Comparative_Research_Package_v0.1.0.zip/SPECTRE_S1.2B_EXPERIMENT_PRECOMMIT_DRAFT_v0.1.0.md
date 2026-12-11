# PSS-SPECTRE — S1.2B Controlled Comparison & Falsification Plan

**Document:** SPECTRE-S1.2B-PRECOMMIT-DRAFT-001  
**Version:** 0.1.0 / 2026-10-13  
**Status:** RESEARCH DESIGN ONLY — NOT YET PRECOMMITTED FOR EXECUTION  
**Current authority:** Literature comparison / baseline design only. No model adoption, training, or architecture freeze.

## 1. Scientifically testable research question

Does explicit peak-to-relation-to-hypothesis provenance, dependency-controlled scoring, and targeted residual re-investigation improve **molecule-level 2D structure identification** over well-designed one-pass and iterative comparators when candidate availability, model exposure, observation budget, compute, and test population are controlled?

### H0 (null)
At fixed candidate universes, identical candidate-generating providers, precursor and acquisition context, and matched computational budget, SPECTRE's forensic evidence-graph mechanisms produce **no reproducible improvement** in molecule-level rank/coverage and calibrated uncertainty compared with the strongest eligible comparator. Apparent gains may instead reflect extra candidate availability, additional compute, dependence double-counting, test exposure, or population-specific tuning.

### H1 (research alternative)
In at least a predeclared, independently evaluated subset of molecules, context-dependent weak/peripheral observations and explicit evidence ancestry provide additional **candidate-discriminating** information that survives dependency ablation, residual-selection controls, and unseen molecule/instrument/novelty evaluations, without unacceptable losses elsewhere.

No directional winner is assumed. Neither hypothesis is confirmed by current literature.

## 2. Hypotheses and required controls

| ID | SPECTRE claim to challenge | Strong null/negative control |
|---|---|---|
| GAP-01 | Non-destructive evidence retention protects information from premature filtering | Strong chemically informed denoiser with equal peak/token budget; raw unfiltered baseline |
| GAP-02 | Dependencies among shared peak ancestry can be tracked to avoid spurious corroboration | Duplicate-peak injection and relation duplication; deliberately rewired dependency graph |
| GAP-03 | Residual-targeted interrogation identifies stronger molecules than static ranking | Random residual selection, intensity-targeted residual selection, same count of model calls |
| GAP-04 | Multi-spectrum reconciliation improves molecule-level inference | Best single spectrum, naive averaging, equal-budget consensus; shuffled spectrum-to-molecule assignment negative control |
| GAP-05 | Calibrated hypothesis sets better communicate ambiguity | Standard confidence score/gap, matched calibration split, distribution-shift stress |
| GAP-06 | Improvement extends beyond fixed candidate universes | Separate candidate-recall stage plus de novo novelty proxy where correct structure removed from retrieval |

## 3. Cohorts and data boundaries

- Raw source is the previously frozen **Enveda CASMI 2026 train.parquet**, not its training-derived visible test placeholder. Frozen local SHA-256: `9423F90EC08B941A9646B535BF0606183E86FF0C5A297978F5A70693D41BCD98`.
- Partition **by molecule / RDKit-canonicalized connectivity (InChIKey14) before spectrum-level transforms**; explicitly check duplicate structures across libraries.
- Establish independent development, frozen regression, sealed generalization, and rotating novelty cohorts. Once exposed in tuning, a cohort cannot be called sealed.
- Prespecify validation proxies: (A) reference-spectrum available to retrieval, (B) structure known to candidate database but spectra excluded, (C) correct structure absent from candidate universe and isolated by structural similarity. These are **proxies**, not the hidden CASMI classes.
- Separate instrument/source/adduct/ion-mode/energy/mass/peak-count stratum analyses. No guarantee can be claimed for unrepresented combinations.
- Audit every candidate database and pretrained provider's provenance, training overlap, and legal status before use.
- Dataset identity verifies bytes but does not prove correct chemistry annotations or complete noise-origin ground truth.

## 4. Minimal staged experiments

**Stage E0 — Measurement reproducibility.** Reproduce exact molecule-level MRR@25, InChIKey14 canonicalization and candidate deduplication. Establish model-free baselines and candidate recall ceilings. No new intelligence architecture.

**Stage E1 — Observation retention.** Compare raw, intensity-window, permissive intensity, and chemistry-informed views under equal token/peak budgets. Evaluate family-specific effects. Keep source immutable and log dropped/retained peaks.

**Stage E2 — Evidence ancestry.** Introduce graph records only (observation, transformation, derived relation, formula/adduct, candidate). Show exact parent trace; run duplicate-support negative controls. No claim of improved accuracy until E3.

**Stage E3 — Matched-candidate rescoring.** Use the **same candidate set** from one authorized generator. Compare fixed ranker, graph-aware ranker, dependency-aware ranker and residual-guided counterfactual reranker; hold candidate count, provider version, seed and compute budget fixed.

**Stage E4 — Multi-spectrum contextual tests.** On molecules with multiple observations compare per-spectrum mean/best, condition-aware aggregation and SPECTRE's proposed contextual reconciliation. Distinguish technical replicates from spectra at different collision energies/adducts.

**Stage E5 — End-to-end novelty stress.** Re-introduce retrieval and de novo providers only after candidate availability and licensing are resolved. Track true candidate generation recall separately from reranking, plus full MRR@25.

## 5. Primary and secondary endpoints

**Primary**: macro MRR@25 per molecule (paired by molecule), top-1 and top-5 connectivity accuracy, candidate recall@25 and candidate recall@100 (when generated). Report **conditional MRR given ground-truth candidate available** separately from candidate generation ceiling.

**Secondary**: formula/adduct top-K accuracy; same-formula/isomer decoy ranking; change in ranks after targeted residual challenge; false-support/double-counting rate under synthetic negative controls; residual burden with auditable definitions; calibration/Brier/ECE **only if outputs are actual calibrated probabilities**; prediction-set coverage/size with explicit assumptions; memory and wall-clock.

**Statistical plan**: Paired molecule-cluster bootstrap confidence intervals with predeclared hypothesis family, multiple-testing adjustment for multiple subgroups, full failure inventory. Do not select a winner based on one aggregate score or one favorable stratum. Define numerical acceptance thresholds **before the sealed evaluation**, after development-only variance/power reconnaissance.

## 6. Scientific failure traps

1. **Feature attribution ≠ chemical causality.** Peak removal that changes a rank shows model sensitivity, not proof of precursor origin or a chemical reaction.
2. **No omniscient fragment labels.** A known molecular structure does not automatically tell which specific measured peaks are electronic noise, contaminants or true product ions. Use independently annotated references or bounded synthetic perturbation only for such origin-label claims.
3. **No evidence amplification.** A peak and three features derived from it do not become four independent measurements.
4. **Conformal scope.** Coverage requires representative calibration assumptions; missing truth from candidate universe invalidates the usual finite candidate-set inference.
5. **Submission scope.** An MS-only hidden test cannot receive NMR/IR evidence from the multimodal SECS experiments. Do not compare headline accuracies across modalities.
6. **No test contamination.** Kaggle visible `test.parquet` comes from training and is replaced on hidden rerun; exclude it from model-selection evidence.
7. **No premature complex model.** Evidence graph must first prove provenance correctness and fail honestly before any powerful generator is adopted.

## 7. Authorizations and explicit HOLDs

- Research question and external-prior-art mapping: **SUPPORTED FOR FURTHER INVESTIGATION**.
- SPECTRE Blueprint v0.2: **RETAIN AS HYPOTHESIS**, not architecture authorization.
- Specific SPECTRE improvements: **UNTESTED / UNPROVEN**.
- Cycle-MS head-to-head replication: **HOLD** pending full methodological details, code/checkpoint/licensing audit and identical-data feasibility.
- SECS as direct CASMI comparator: **NOT COMPARABLE as published**, because its reported strength combines multiple modalities. Use conceptual challenge only unless a valid MS-only implementation and matching evaluation are established.
- MPEA as investigation: **AUTHORIZED FOR DESIGN**; assurance claims remain separate.
- Next authorized action: **S1.2C provenance/observation-origin benchmark design and legal-cleared baseline feasibility screen**.

## 8. Source documents

Refer to `SPECTRE_S1.2B_SOURCE_REGISTER_v0.1.0.csv` and the companion DOCX. The source register distinguishes direct MS/MS prior art from adjacent multimodal evidence and inaccessible full-method descriptions.

