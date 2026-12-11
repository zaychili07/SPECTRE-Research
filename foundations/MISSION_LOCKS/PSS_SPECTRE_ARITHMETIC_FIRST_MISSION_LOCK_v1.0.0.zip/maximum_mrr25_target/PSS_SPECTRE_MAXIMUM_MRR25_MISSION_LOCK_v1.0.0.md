# PSS SPECTRE Maximum MRR25 Mission Lock

Document ID: PSS-SPECTRE-GOV-MRR25-001  
Version: 1.0.0  
Effective date: October 30, 2026  
Authority: Explicit owner instruction in this conversation  
Status: ACTIVE TARGET — ATTAINMENT NOT DEMONSTRATED

## Standing performance target

**PSS-SPECTRE's mission target is the maximum possible official competition score: exact MRR@25 = 1.0000.**

The target is attained when the correct structure occupies rank 1 for every molecule in the official final scored population, under the competition's own structure-matching procedure. A rounded leaderboard display alone is insufficient to establish exact attainment. A score below 1.0 leaves this mission target unmet.

This is the adopted performance bar. Its adoption is not evidence that the score has already been achieved.

## Metric meaning

For N evaluated molecules, MRR@25 is the average of each molecule's reciprocal rank. A correct structure at position r within the first 25 receives 1/r; absence from that list receives zero. The average equals exactly 1 only when every contribution equals 1.

The official matching rule compares atom connectivity after RDKit tautomer canonicalization, using the first InChIKey block. The published evaluation pins RDKit 2026.03.3. Follow the official scorer rather than literal SMILES text equality or an invented substitute metric.

Official source checked October 30, 2026: [Enveda CASMI 2026 evaluation](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview/evaluation).

## Research continuity

Progress toward 1.0 remains cumulative. Improvements below the target are valid intermediate evidence when their evaluation is sound. Existing mathematical experiments retain their frozen hypotheses, cohorts, candidate limits, denominators, acceptance criteria and resource ceilings. Their local gates support the next justified research step; they are not automatically replaced by a demand for a perfect score in every subexperiment.

Preserve verified baselines, failed gates, limitations, provenance and HOLD states. The fresh 72-case study remains on HOLD, the incomplete identity-map route remains stopped, and the earlier E1-P2 specificity failure remains failed. The completed X1 graph-applicability finding retains its exploratory DEV scope.

## Evidence required for attainment

Identify the evaluation population, split, scorer and candidate policy whenever reporting a score. Keep development diagnostics, local held-out results, public leaderboard results and official final evaluation distinct. A perfect result on a limited local subset does not establish the official mission target or universal molecular identification.

Keep the full predeclared molecule denominator. Missing correct candidates remain failures of coverage in ranking evaluation. Do not remove difficult molecules, replace cases after results, insert the known answer into inference candidates, leak evaluation truth, or relabel a proxy result to obtain the target.

Graph applicability, path support, formula consistency, atom-subset consistency, candidate coverage, confidence and AUC can inform research. They do not establish an official MRR@25 of 1.0. Candidate inclusion and final ordering must ultimately be evaluated together under the official scoring definition.

## Carry forward

Carry this target into subsequent SPECTRE research plans and releases while preserving existing scientific and operational locks. The next shared-assignment diagnostic continues to investigate the mathematical basis for candidate discrimination. Weighting or ranking changes still require their own justified implementation and evaluation.

This document adds the owner-directed performance goal. It does not retrospectively rewrite frozen results or claim that any experiment or official score has met the goal. A revision of the standing target requires a new explicit owner instruction and a versioned record.

