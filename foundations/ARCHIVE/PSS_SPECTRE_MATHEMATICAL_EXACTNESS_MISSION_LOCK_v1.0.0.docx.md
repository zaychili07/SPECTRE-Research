# PSS_SPECTRE_MATHEMATICAL_EXACTNESS_MISSION_LOCK_v1.0.0

Historical document transcription. Source: `PSS_SPECTRE_MATHEMATICAL_EXACTNESS_MISSION_LOCK_v1.0.0.docx`.

Paragraph text is preserved for reading; original layout, tables and Word equation objects may not survive this transcription. Use the curated mathematics guide for rendered equations. This historical document is evidence of the project's design at the time.

Mathematical Exactness &Evidence Preservation

PSS-SPECTRE | Mission Lock v1.0.0

Document ID: PSS-SPECTRE-GOV-MATH-001Issued: October 27, 2026Status: OWNER-DIRECTED / ISSUED FOR LOCAL ADOPTIONScope: Mathematical development, numerical implementation, evidence interpretation and advancement decisions.Local installation: NOT VERIFIED. No scientific execution authorized.

Make the mathematics as simple and exact as the problem permits, and make every remaining approximation explain itself.

1. Binding design principle

Prefer simpler exact discrete, rational or symbolic formulations when they preserve the intended scientific meaning. Investigate unnecessary numerical complexity. When exact evaluation is inappropriate or impractical, require a justified approximation, explicit error bounds where supported or clearly scoped sensitivity analysis, and bounded computation. Preserve unresolved evidence rather than forcing a decision.

Failure to find an exact reformulation is a reason to examine the formulation, not proof that the mathematics is wrong. Continuous measurements must not be forced into discrete categories merely to obtain neat values. A deliberate approximation is a separately evaluated change, not an equivalent rewrite by assertion.

2. Authority and non-authority

This owner-requested rule governs future SPECTRE planning. It supplements the Cumulative Scientific Advancement lock [I1], Operational Workflow lock [I2] and MPEA v1.1.0 [I3]. Existing scientific, data, legal, security and experiment-specific HOLDs remain controlling. No parent document is superseded.

Issuance does not authorize a code change, numerical conversion, dependency installation, dataset read, protected EVAL access, new experiment, ranker adoption or submission. Existing results and thresholds remain frozen. Recording this document locally is a governance-only action, not a scientific deployment.

3. Three claims that must remain separate

Mathematical validity: a derivation establishes a relationship under stated assumptions; implementation tests provide scoped evidence, not a universal proof. Numerical reliability: a computation preserves the intended value or decision within its declared limits. Identification value: a method helps recover correct molecules on an appropriate evaluation. Evidence for one claim does not automatically establish either of the others.

MATHEMATICAL CONTRACT

4. Prefer exactness where it is meaningful

Counts and structural predicates. Retain exact integers and discrete relations for atom counts, bond counts, connectivity, subset containment and completed witness counts. State the supported chemical and search model. A Boolean graph predicate may be correct without proving molecular identity. FR3 already separates direct witnesses from chemical rejection [I4].

Ratios and symbols. Use exact fractions or symbolic relationships when practical and decision-relevant. A finite exact representation need not have a terminating decimal expansion. Do not round merely for appearance. Exact rational arithmetic is a recognized numerical option [E1, E2].

Measurements and constants. Preserve original recorded values, units, provenance and available uncertainty. Exact arithmetic on recorded inputs does not make those inputs physically exact. Record the authority and precision of scientific constants; do not silently replace them [E3].

Floating-point and decimal arithmetic. Both are permitted when appropriate. Declare relevant precision, rounding, conversions and exceptional-value behavior. Decimal arithmetic is not automatically exact for every operation; its context and inexact signals matter. Converting a float to a decimal does not recover information lost before conversion [E2, E4].

5. Classify every material proposed change

Equivalent reformulation: preserves the specified quantity, ordering or decision over a stated domain. Name which of these is preserved; they are not interchangeable. Establish the derivation, edge conditions and implementation evidence before promotion.

Controlled approximation: changes numerical representation, resolution, search completeness or evaluation. Declare the approximation, its scope, the reason for it and its consequences. Quantization, binning and candidate pruning are not automatically equivalent simplifications.

Scientific model change: changes the chemical hypothesis, features, candidate policy or interpretation of evidence. Give it a separate hypothesis, version and PRE. Do not disguise it as a numerical repair.

A monotone transformation may preserve ordering without preserving score values, averages, margins, calibration or fusion behavior. Cross-multiplication, squaring and cancellation require explicit sign, nonzero-denominator and domain conditions. Algebraic equivalence in exact arithmetic does not guarantee identical floating-point behavior.

6. Finite does not mean affordable

Declare runtime, memory, search-state and precision limits before a material computation. Exact enumeration and rational arithmetic can still be expensive. Preserve incomplete-search and resource-limited outcomes separately from completed negative results. Reuse the existing experiment limits unless a new PRE explicitly changes them [I1, I4].

UNCERTAINTY AND EVIDENCE

7. Require an honest numerical assurance level

For a material approximation, record the quantity, units, supported input domain, numerical representation, chosen method, error assessment and downstream decision affected. Distinguish representation/rounding error, approximation or truncation error, measurement uncertainty and model inadequacy. Do not combine them into an unexplained confidence percentage [E1, E3].

Certified bound: identify the mathematical basis and implementation assumptions. Interval enclosures require appropriate endpoint rounding and domain handling; an interval containing zero cannot be used as an ordinary divisor [E1].

Empirical sensitivity only: state exactly which inputs, precisions and operational conditions were challenged. Agreement across tested precisions is useful evidence, not proof of a global error bound. Where no justified bound exists, record it as unknown. Exploratory use may proceed only within its separately authorized scope; certification claims remain HOLD.

Bounded refinement: increase precision or change formulation only when numerical uncertainty could change a relevant decision and refinement is scientifically worthwhile. Precommit the ceiling and stopping rule. More digits are not a remedy for missing observations, unsupported chemistry or an absent candidate.

Illustrative decision certificate — not an adopted scorer

If |sA - a| <= eA and |sB - b| <= eB are valid bounds for the exact values of a specified calculation, then a - b > eA + eB is sufficient to establish sA > sB. Otherwise these bounds do not establish the order; they do not prove equality. This follows directly by comparing the lower bound for sA with the upper bound for sB. It certifies a numerical ordering, not chemical correctness.

8. Preserve non-binary scientific evidence

Keep the available underlying measurements, residuals, margins, control support, explanation opportunities, contradictions, dependencies and coverage alongside decision flags. Derived evidence from the same observation must not be presented as independent corroboration. Do not fabricate unavailable measurements or request private data merely to fill an evidence schema.

Keep these conditions distinguishable: supported within model; completed search with no direct witness within model; ambiguous competing support; missing observation or reference; outside supported chemistry; not evaluated because of the candidate budget; numerical order unresolved; search/resource incomplete; invalid input or provenance. They are descriptive states, not invented probabilities or a newly implemented software enum.

Hard integrity, leakage and authorization gates remain mandatory. A failed frozen advancement gate remains failed; richer evidence does not retroactively turn it into a PASS. A documented operational tie-break may order unresolved candidates when required, but must remain distinct from scientific evidence that one is better [I1, I3].

ASSURANCE AND ADVANCEMENT

9. Apply MPEA to the changed boundary

Freeze the exact baseline and claim before intervention. Isolate the changed calculation, test meaningful interactions, re-isolate failures and challenge the suspected cause. Test relevant boundaries: zeros, signs, near-ties, tolerance edges, invalid values, scale changes, overflow, underflow, precision changes and exhausted search budgets.

Reintegrate, replay and run focused plus affected-parent regression. Attack the successful state with invalid inputs and broken assumptions that it must reject. Define risk-proportionate scope; do not perform blind exhaustive tests or automatically repeat every historical suite. Reuse applicable frozen evidence and classify context-dependent failures correctly [I3].

For an equivalent rewrite, require the intended outputs or decisions to agree under the declared contract; investigate disagreements rather than silently widening tolerances. For an approximation or model change, precommit acceptable error, coverage/ranking effects, computational cost and failure behavior. Keep mathematical derivation separate from tested implementation coverage.

10. Complexity must earn its role

Engineering-only claim: a qualified simplification may be adopted for reliability, transparency, memory or runtime while preserving scientific behavior. Label it accordingly; it need not pretend to increase accuracy.

Coverage-only claim: a candidate-selection improvement must establish its own coverage and cost result. Inclusion is not correct ranking, and an absent candidate is not a chemically disproven candidate.

Identification claim: a new ranking or inference method must earn a precommitted paired evaluation against the unchanged baseline on appropriately isolated data, with coverage, adverse cases, limitations and cost reported separately. Use query-level denominators and Top-1/5/25 or MRR@25 where applicable. Protected EVAL remains governed, not automatically available [I1].

Adoption is a separate owner/governance decision after review. A test count, exact arithmetic, prettier formula, lower runtime or MPEA completion does not compensate for a failed non-compensatory scientific gate [I1, I3].

11. Time protection and failure attribution

Investigate arithmetic only when a named instability, derivation gap, unnecessary computational cost or decision-sensitive approximation makes the work worthwhile. This lock is not a repository-wide rewrite instruction. Preserve all failed releases and scientific counterevidence. The existing pause after two consecutive non-informative engineering STOPs remains in force [I1].

Do not attribute poor molecular specificity to numerical error without evidence. A mathematically correct implementation can remain scientifically insufficient. When an addition fails to earn its proposed role, preserve it as scoped research evidence, revise it in a new branch or retire it explicitly; do not force it into the active ranker.

CURRENT APPLICATION AND HANDOFF

12. SPECTRE disposition at issuance

The October 27 P2 review records completed execution but a failed scientific advancement gate. Within its conditional DEV cohort, correct-candidate inclusion was 24/24 in the first 128 and 17/24 in the diagnostic set, including only 2/8 crowded cases. Robust favorable-only and adverse-only counts were 2 and 2. These are prior reviewed findings, not a new replay or generalization result [I5].

Nothing in that review establishes arithmetic precision as the cause. Preserve E0, P0, P1, P2, their code, limitations and frozen gates. First-16 inclusion and structural specificity remain separate unresolved problems. The exact exclusion cause for every omitted candidate is not established by the sanitized summaries [I5].

The next supported work is a bounded read-only failure-attribution and mathematical-design review using already exposed evidence. A future H3-E2 candidate-selector experiment remains DESIGN ONLY until a specific selector, unscored cohort, controls, numeric acceptance criteria, resource budget and authorization are separately frozen. This document does not issue that PRE or authorize a run.

13. Minimal change record and local adoption

For a material change, one compact PRE/POST record must name: parent and exact version; mathematical object and assumptions; change class; equivalence argument or approximation/error basis; retained evidence and unresolved states; matched baseline, endpoints and controls; resource/STOP limits and targeted MPEA scope; outcome, limitations and adoption disposition. Reuse existing records instead of creating paperwork without decision value.

Canonical content is the issued Markdown; the DOCX is its reading companion. Archive the issued files and their checksum manifest under D:\PSS-SPECTRE\packages\GOV_MATH_001_v1.0.0 and copy verified documents to D:\PSS-SPECTRE\docs\governance. Never overwrite a differing governed file. Record adoption with document/version, hashes and local timestamp in an append-only decision record; a new record under docs\governance\decisions may be used without modifying an existing ledger.

Local adoption is unverified until operator evidence is returned. No dataset, source-code, environment or scientific-run change is part of this delivery. Future revisions require a new version, reason and lineage; never mutate a completed hashed document.

14. Sources and authority boundaries

Internal sources establish SPECTRE obligations and the prior state; external sources explain numerical practice, not SPECTRE performance. Web sources checked October 27, 2026. The normative clauses above implement the owner-approved design principle; they are not quotations from external standards.

[I1] PSS-SPECTRE-GOV-CSA-001, Cumulative Scientific Advancement Mission Lock v1.0.0 (2026-10-25), sections 2–6 and 9.

[I2] PSS-SPECTRE-GOV-OPS-001, Operational Workflow Mission Lock v1.0.0 (2026-10-14), sections 4–6 and 9–12.

[I3] PSS-GD-MPEA-001, Progressive Multi-Pass Evidence Assurance Doctrine v1.1.0, sections 4–10, 17 and 20–22.

[I4] FR3 Scientific PRE v0.1.0 (2026-10-24), sections 2 and 4–6. [I5] H3-E1-P2 Independent Scientific Review (2026-10-27), sections 2–5.

[E1] NIST DLMF, §3.1: rational arithmetic, interval enclosures and error measures. https://dlmf.nist.gov/3.1

[E2] Python 3.14, Floating-Point Arithmetic: Issues and Limitations. https://docs.python.org/3.14/tutorial/floatingpoint.html

[E3] JCGM 100:2008, §3 and Annex F.2.2: measurement uncertainty, digital resolution and finite-precision effects. ISO-hosted official HTML: https://www.iso.org/sites/JCGM/GUM-JCGM100.htm

[E4] Python 3.14, decimal: representation, precision, rounding and signals. https://docs.python.org/3.14/library/decimal.html

