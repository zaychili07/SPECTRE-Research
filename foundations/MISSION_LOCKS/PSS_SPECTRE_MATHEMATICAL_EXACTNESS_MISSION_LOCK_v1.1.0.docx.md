# PSS_SPECTRE_MATHEMATICAL_EXACTNESS_MISSION_LOCK_v1.1.0

Historical document transcription. Source: `PSS_SPECTRE_MATHEMATICAL_EXACTNESS_MISSION_LOCK_v1.1.0.docx`.

Paragraph text is preserved for reading; original layout, tables and Word equation objects may not survive this transcription. Use the curated mathematics guide for rendered equations. This historical document is evidence of the project's design at the time.

PSS-SPECTRE — Mathematical Exactness & Evidence Preservation Mission Lock

Document ID: PSS-SPECTRE-GOV-MATH-001  

Version: 1.1.0  

Issued: October 28, 2026  

Status: OWNER-DIRECTED / ISSUED FOR LOCAL ADOPTION  

Supersession: v1.0.0 prospectively only; no historical evidence is rewritten.  

Local v1.1.0 adoption: PENDING RETURNED EVIDENCE.

MISSION LOCK: Make the mathematics as simple and exact as the problem permits, and make every remaining approximation explain itself.

Revision purpose. Preserve the exactness/non-binary rules, explicitly record the owner-approved Windows-first execution policy, distinguish installation evidence from administrative adoption, and require evidence-backed exclusion closure before new cohorts. No experiment threshold or chemical model is changed.

1. Binding design principle

Prefer simpler exact discrete, rational or symbolic formulations when they preserve the intended scientific meaning. Investigate unnecessary numerical complexity. When exact evaluation is inappropriate or impractical, require a justified approximation, explicit error bounds where supported or clearly scoped sensitivity analysis, and bounded computation. Preserve unresolved evidence rather than forcing a decision.

Failure to find an exact reformulation is a reason to examine the formulation, not proof that the mathematics is wrong. Continuous measurements must not be forced into discrete categories merely to obtain neat values. A deliberate approximation is a separately evaluated change, not an equivalent rewrite by assertion.

2. Authority and non-authority

This owner-requested rule governs future SPECTRE planning. It supplements the Cumulative Scientific Advancement lock [I1], Operational Workflow lock [I2] and MPEA v1.1.0 [I3]. Existing scientific, data, legal, security and experiment-specific HOLDs remain controlling. This revision supersedes only GOV-MATH-001 v1.0.0 prospectively after recorded adoption. The earlier document and its evidence remain immutable; other governing documents are not superseded.

Issuance does not authorize a code change, numerical conversion, dependency installation, dataset read, protected EVAL access, new experiment, ranker adoption or submission. Existing results and thresholds remain frozen. Recording this document locally is a governance-only action, not a scientific deployment.

3. Three claims that must remain separate

Mathematical validity: a derivation establishes a relationship under stated assumptions; implementation tests provide scoped evidence, not a universal proof. Numerical reliability: a computation preserves the intended value or decision within its declared limits. Identification value: a method helps recover correct molecules on an appropriate evaluation. Evidence for one claim does not automatically establish either of the others.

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

12. Current evidence and preservation

As of the reviewed A0 return on October 28, 2026, local presence and byte identity of the v1.0.0 canonical Markdown and its manifest are supported. The adoption receipt was located and hashed, but its semantics were not read by A0. Do not claim administrative adoption was reconciled by that inventory. A separately authorized local step may verify it; retain the original receipt unchanged [I6].

E1-P2 remains a completed mixed/negative specificity result. E2's exact existential reformulation and measured improvement remain retained; its fixed 128-screen/16-full schedule remains stopped under the original cost contract after Linux and Windows measurements. E3-P1 earned scoped synthetic shared-fragment representation and diagnostic-cost qualification only. None establishes chemical validity or identification accuracy [I5,I7,I8].

A0 completed its existing-evidence inventory. C0, EH0 and E1-P0 contribute a reported union of 296 raw source keys; this is not canonical alias closure. The H3-A1 aggregate report retrieved for this revision links to the existing EH0 roster and is not itself another identity roster. Exact identity must still be confirmed against the local file. N1 lineage, prior-query coverage and canonical mappings require the specified local resolution, not another A0 inventory [I6,I9].

13. Windows-first scientific execution

Use D:\PSS-SPECTRE\.venv\Scripts\python.exe as the single default research executor. Verify the authorized environment on every release; the last qualified identity is standard GIL-enabled 64-bit CPython 3.14.0. No silent upgrade, fallback to a global interpreter, or copied virtual environment is allowed.

Scientific calculations, fixture generation/enumeration, tests of newly issued scientific code, chemistry/identity normalization, data experiments and performance benchmarks run locally under a separately frozen release. The assistant performs literature research, derivations, source/static inspection, packaging, and review of returned evidence. Hash checks, archive inspection, document preparation and arithmetic reconciliation of already-returned records do not constitute a new molecular experiment. The assistant must not rerun scientific modules, reference oracles, tests or benchmarks without explicit separate authorization.

Cross-environment work is an exception with a named purpose, frozen comparison and owner approval. The owner may revise Windows-first when controlled evidence demonstrates a necessary capability gap or material end-to-end disadvantage. Slightly slower timing or a failed scientific hypothesis alone does not establish a failed execution workflow. Assess correctness, capability, runtime/resources and operator effort separately.

Measure a candidate and its baseline in the same target environment. Preserve historical environment-specific evidence. Require deterministic outputs to reproduce within their explicit contract; investigate discrepancies rather than changing tolerances. Timing, memory and platform fields are not deterministic scientific identity. An operating-system effect is not isolated when hardware, interpreter and host load change together.

14. Exclusion and freshness discipline

Before selecting a new cohort, identify the actual prior-query/protected authorities, their provenance, exposure scope and the exact normalization used by the new selector. Equal raw keys, present structure fields, filenames and aggregate exclusion counts are not a verified canonical closure. Reuse the frozen normalization and provider versions; do not introduce a new tautomer/charge/stereochemistry transformation to make a mapping convenient.

Use existing records and source lineage first. A newly needed metadata projection must have its own column whitelist, source pin, bounds, privacy contract and approval. Protected identifiers/structures may be handled only within the separately authorized exclusion boundary, never as scored observations or tuning outcomes. Unresolved mappings and conflicting source representations stay visible; a missing mapping is not silently dropped.

Certification must identify its horizon and scope. Distinguish a complete mapping of named rosters from coverage of all prior query exposure. A successful metadata resolver cannot certify unknown or unreviewed history. Selection and peak analysis remain HOLD until the declared exposure authorities are accounted for. Preserve the fixed 72-case study, its tiers, pair selection, controls and gates; do not recruit a favorable replacement population.

15. Versioned adoption and operational record

The canonical text is this Markdown; the DOCX is its reading companion. Archive the issued version and manifest under D:\PSS-SPECTRE\packages\GOV_MATH_001_v1.1.0, and copy them to D:\PSS-SPECTRE\docs\governance. Exact existing files may be reused; differing files cause STOP. Keep v1.0.0 files, receipts and all earlier failure evidence unchanged.

A new append-only decision record must state document/version, hashes, owner-requested scope, local timestamp, and its own execution limitations. Reconcile the original v1.0.0 adoption receipt separately; never rewrite it to reflect this revision. Return only the sanitized governance/result receipt and hashes. Issued, installed, locally recorded and independently reconciled are different states.

This document does not authorize a dataset read, cohort selection, new scientific release, ranking adoption, protected evaluation or dependency change. Any executable A1 resolution has a separate PRE. Installing this lock does not imply the exclusion gaps are closed.

16. Lineage and references

Sections 1–11 retain v1.0.0 numerical and evidence-preservation obligations, except the explicit prospective supersession clarification in section 2. Sections 12–15 update disposition and add the owner-approved execution/freshness clauses. This is normative project governance, not a claim that external sources validate SPECTRE.

[I1] Cumulative Scientific Advancement Mission Lock v1.0.0 (2026-10-25). [I2] Operational Workflow Mission Lock v1.0.0 (2026-10-14). [I3] MPEA v1.1.0. [I4] FR3 Scientific PRE v0.1.0. [I5] H3-E1-P2 Independent Scientific Review (2026-10-27).

[I6] H3-E3-P2-A0 Independent Return Review v1.0.0, run ee9aabf5 (2026-10-28). [I7] H3-E2-P2-W1 Independent Return Review v1.0.0. [I8] H3-E3-P1 Independent Return Review v1.0.0. [I9] Existing N2_H3_A1_DEV_EXCLUSIONS_20261026T025209Z.json: aggregate report, linked EH0 roster. These records are prior evidence, not rerun here.

[E1] NIST DLMF §3.1, https://dlmf.nist.gov/3.1

[E2] Python 3.14 floating-point tutorial, https://docs.python.org/3.14/tutorial/floatingpoint.html

[E3] JCGM 100:2008, https://www.iso.org/sites/JCGM/GUM-JCGM100.htm

[E4] Python 3.14 decimal, https://docs.python.org/3.14/library/decimal.html

[E5] RDKit backwards-incompatible changes, https://www.rdkit.org/docs/BackwardsIncompatibleChanges.html (consulted October 28, 2026 for representation/version caution only; does not change the pinned local RDKit version).

[E6] Microsoft Windows Job objects, https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects (execution mechanism, not host attestation).

Standing rule: Preserve the proof and the failure. Simplify without losing meaning. Measure value in the declared environment. Resolve exclusions before calling a cohort fresh.

