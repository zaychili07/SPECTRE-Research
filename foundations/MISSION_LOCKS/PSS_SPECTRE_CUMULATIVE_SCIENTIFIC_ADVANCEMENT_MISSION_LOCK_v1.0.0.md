# PSS-SPECTRE — Cumulative Scientific Advancement Mission Lock

**Document ID:** `PSS-SPECTRE-GOV-CSA-001`  
**Version:** `1.0.0`  
**Issued:** 2026-10-25  
**Status:** Owner-directed; issued for local adoption (not yet installed on the user's D: drive)  
**Applies to:** All SPECTRE research planning, mathematical development, experiments, recovery work, validation, decisions, and research handoffs.

> **MISSION LOCK — ADVANCE, DO NOT RESTART:** SPECTRE develops cumulatively from its strongest independently reviewed evidence. Preserve what has been demonstrated, record and learn from every limitation, and derive the next falsifiable scientific capability from those findings. Expand the research graph; do not repeatedly rebuild it, camouflage failures, or change the meaning of success after results are seen.

## 1. Authority and meaning

This lock supplements the PSS/SPECTRE scientific mission, global doctrine, experiment-specific PRE contracts, and `PSS-SPECTRE-GOV-OPS-001` operational lock. It never overrides a stronger data, legal, security, evaluation, or experiment HOLD. It does not independently authorize code execution, dependency changes, new data access, model adoption, or Kaggle submission.

The owner's phrase **“move the goalpost forward”** means **advance SPECTRE's capabilities and scientific understanding**, **not** revise a frozen benchmark, cohort, outcome, or success threshold after seeing results.

A limitation is not ignored, excused, or automatically repaired. It is an evidence-bearing boundary from which a justified new hypothesis may grow.

## 2. The cumulative-research rule

1. **Retain the working foundation.** Every independently reviewed result has a stated scope, exact source/data/environment identity, and reproducible baseline. A result validated on synthetic or TRAIN-derived DEV data is not silently promoted to unseen real-world or hidden-test generalization.
2. **Preserve the failure record.** STOP, null, negative, and adverse results remain traceable to the original artifact. A later recovery does not rewrite or erase its predecessor.
3. **Derive the next vertex.** A new experiment must name the specific prior observation or failure that motivated it and state what new scientific capability it tests.
4. **Reuse applicable evidence.** Keep functioning mathematics and controls unchanged where possible; reuse validated components only inside their demonstrated domains. Do not carry forward a disproven assumption merely to preserve continuity.
5. **Branch before blending.** Test a new candidate-generation, explanation, uncertainty, or ranking hypothesis independently before combining it with an existing scorer. No invented fusion weights or arbitrary score improvements.
6. **Change the model honestly.** Where evidence contradicts a component, version and replace or retire it explicitly, retaining the old result as historical evidence. Cumulative development does not require defending a wrong formula.
7. **Keep evaluation goals fixed.** Freeze cohorts, candidate universes, truth firewalls, metrics, exclusions, and acceptance criteria before a confirmatory run. Distinguish exploratory development, independent evaluation, and official CASMI performance.

## 3. Required scientific value gate — before *every* new experiment

An experiment is **GO** only when its PRE states:

- **Parent evidence:** Which reviewed result, mathematical identity, failure, or unresolved limitation does this build on?
- **Falsifiable hypothesis:** What exact mechanism or capability is being challenged, against what null and unchanged baseline?
- **Decision value:** What will success, failure, or insufficient coverage cause us to do differently? Why is that worth the compute and time?
- **Measured endpoint:** What denominator, metric, negative control, uncertainty/coverage breakdown, and independent holdout will be used?
- **Allowed changes:** Which single primary scientific factor is varied? Multiple changes require an explicit factorial or isolation design.
- **Cost and STOP:** What is the bounded runtime/resource budget? Under what conditions will work stop rather than continuing through infrastructure-only releases?

If these cannot be answered, **HOLD**, not automatic execution.

## 4. Technical failure and time protection

- A unit-test PASS, checksum PASS, dependency fix, or successful launcher is **engineering evidence**; it is not chemical identification improvement.
- Fix a code error only when the failing boundary is grounded, the change is narrow, and unblocking it has clear expected scientific value. Preserve old STOPs and original hashes.
- **After two consecutive non-informative engineering STOPs in the same scientific stage**, pause automatic recovery packages. Reassess whether a known working baseline and a different scientific branch would yield more useful information. A further recovery requires a concrete causal diagnosis, a narrow correction, and an explicit expected scientific payoff.
- Avoid repeated full preflights when a prior verified artifact can be reused safely. Never bypass a safety/data-integrity gate merely to improve throughput.
- Do not automatically issue another patch, JSON organizer, dependency installer, or rerun because a previous run failed. Require a named scientific reason.

## 5. Research-graph states and advancement

Each capability or experiment is a traceable **vertex** with version, parent(s), hypothesis, source/data/environment hashes, scope, measurable outcomes, limitations, and disposition. Edges state whether a later vertex *reuses, challenges, corrects, extends, or supersedes* an earlier one.

Permitted scientific states include **PROPOSED**, **SYNTHETICALLY DEMONSTRATED**, **DEV-MEASURED**, **INDEPENDENTLY VALIDATED**, **ADOPTED WITH SCOPE**, **UNSUPPORTED/HOLD**, and **RETIRED/SUPERSEDED**. A label applies to an explicit claim, not an entire system indiscriminately.

At each POST, record: what worked; what did not; what remains unknown; which earlier finding remains reusable; one strongest next hypothesis; and its GO/HOLD/STOP decision. Keep negative controls and adverse cases visible. Claims of generalization require separate protected evidence.

## 6. Evidence and measurement integrity

- Preserve raw LC-MS/MS observations, precursor/adduct context, candidate provenance, missing-reference state, and uncertainty. **No reference available** is not equivalent to **an observed bad spectral match**.
- Keep TRAIN labels and structure truth outside the inference scorer; retain molecule/source-isolated evaluation where applicable, prevent exact query/reference leakage, and never open sealed EVAL merely to fix a model.
- Report correct-candidate coverage separately from conditional rank quality; report Top-1/5/25 and MRR@25 where appropriate, including denominator and reference-availability breakdown.
- Separate a TRAIN-derived proxy metric from official CASMI scoring and from independent hidden-test generalization.
- Maintain frozen source/configuration and before/after data hashes, environment evidence, precommitment, console/output receipt, and independent review in line with the operational mission lock.

## 7. Current evidence example — snapshot, not a permanent benchmark

As of 2026-10-25, the **S2-M3-B0** hard-DEV baseline completed 64/64 TRAIN-derived Class-1 cases; its 1.00 Da proxy MRR@25 was approximately **0.752415**. **S2-M3-S1**, on the same frozen 64 identities with same-source references excluded, observed proxy MRR@25 approximately **0.647457**, and **8/64** correct candidates lost all eligible cross-source reference support. These values are cohort-scoped evidence, not official CASMI performance or proof of generalization.

The next justified **proposed** vertex is **reference-independent structure candidate coverage** on a separately isolated DEV cohort, first testing whether the correct structure can be found without reference spectra. This does not erase the separate cross-source-ranking problem or automatically authorize FR3 adoption. An absent reference does not establish chemical impossibility.

## 8. Standing handoff / anti-drift check

Before proposing or running any SPECTRE stage, answer, in order:

1. **Where is our last scientifically usable, independently reviewed baseline?**
2. **What new fact did the most recent experiment establish, and what limitation remains?**
3. **Which exact new vertex is justified, and what would falsify it?**
4. **What fixed measurement will determine whether we advance, revise, preserve as HOLD, or stop?**

If a proposed step does not clearly connect a parent result to a valuable new measurement, it is **not** the next SPECTRE experiment.

> **ONE-LINE MISSION LOCK:** **Preserve the proof. Preserve the failure. Extend the hypothesis. Measure the gain. Never confuse motion with advancement.**

## 9. Operational handling

- Draft/review in **VS Code**. Run only separately authorized and bounded stages in **Windows PowerShell**, invoking `D:\PSS-SPECTRE\.venv\Scripts\python.exe` explicitly.
- Intended local governance path: `D:\PSS-SPECTRE\docs\governance\PSS_SPECTRE_CUMULATIVE_SCIENTIFIC_ADVANCEMENT_MISSION_LOCK_v1.0.0.md`.
- Local adoption requires a checksum and an entry in the project's governance/decision log; do not overwrite a differing governed file. This document's issuance does **not** mean it has already been installed or logged on D:.
- Subsequent changes must be versioned with an explicit reason and lineage, not silently substituted.

## Scientific-practice basis (context, not independent SPECTRE validation)

- National Academies of Sciences, Engineering, and Medicine, *Reproducibility and Replicability in Science* (2019): https://www.nationalacademies.org/read/25303/chapter/3
- National Academies, computational methods, code, data, and environment reporting: https://www.nationalacademies.org/read/25303/chapter/7
- Center for Open Science, connected research planning, deviations, and results: https://www.cos.io/lifecycle-open-science
- Center for Open Science, preregistration and planned-versus-exploratory work: https://www.cos.io/initiatives/prereg

