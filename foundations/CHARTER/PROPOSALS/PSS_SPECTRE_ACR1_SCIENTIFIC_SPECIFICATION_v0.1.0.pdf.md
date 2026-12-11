# PSS_SPECTRE_ACR1_SCIENTIFIC_SPECIFICATION_v0.1.0

Historical PDF text extraction; original page layout is not reproduced.

## Page 1

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
1
PSS-SPECTRE / ACR1 / VERSION 0.1.0
Anchor-conditioned
residual support
Scientific definition, mathematical deductions, and first assessment contract
1 November 2026
Prepared scientific proposal
ACR1 asks whether residual observations have useful support within the heavy-atom
assignment of one saved X4 anchor witness. Its mathematical definition is specified here.
Identification value, native qualification, and affordability remain untested. This document is
not an executable release.
The scientific question
X4 retains paired atom assignments for selected observed relationships. Whole-candidate RCS1
asks whether additional observations match permitted fragments anywhere in the candidate.
ACR1 asks the more specific question: can one saved anchor assignment support the
whole residual pattern, and is that support greater than for the declared cyclic
controls?
The proposed connection is structural and conditional. It does not turn ordinary MS/MS peaks
into a measured MSn lineage, infer charge localization, conserve anchor hydrogen, or establish
a physically realized fragmentation pathway. MAGMa motivates studying internally consistent
assignments, while its hierarchical MSn information is stronger than the relationships available
here. [R1]
What this version fixes
Object
Definition carried forward
Anchor role
The unique shared observed endpoint of the two frozen X4 relationships; full
branch-referenced witnesses supply alternatives.
Support
Strict containment of original heavy-atom sets before exact mass deduplication.
Inherited whole-graph cuts and formula rules remain in force.
Score
Best single-witness matching for each phase; the same selection rule is applied to
the observed pattern and every cyclic control.
Assessment
ACR1 versus X4/X14 assesses the combined method. Paired ACR1 versus
unchanged RCS1 isolates conditioning within this exposed DEV population.
Scope and status
The same 10 exposed DEV queries, 468 candidate records, original/expanded pools, and
advancement gates remain fixed. RCS1 remains untested. Its launcher STOP establishes no
scientific result. [S3]
Preparation: source inspection, literature review, and mathematical reasoning only. No private-input access,
project code, scientific calculation, ranking, or native qualification was performed.


## Page 2

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
2
SCIENTIFIC SPECIFICATION / 02
Anchor role and saved witnesses
New ACR1 design choice: use the unique shared FR1 observed endpoint of the two already
frozen X4 relationships. The role is selected from that topology, before scoring residuals or
joining correctness labels. It is not a new witness search or a historical X4 ranking rule.
Query
Shared FR1 handle
Branch 0 role
Branch 1 role
p2_000
p1
middle
middle
p2_011
p0
middle
child
p2_013
p0
middle
middle
p2_014
p0
middle
middle
p2_015
p1
child
middle
p2_018
p2
child
middle
p2_019
p0
middle
middle
p2_020
p0
middle
middle
p2_022
p0
middle
middle
p2_023
p0
middle
child
These public handles are positions in the saved top32 peak arrays, not original raw-peak indices. Resolve
each handle through the saved original-index array, as the existing RCS1 admission source does. The shared
node is observed rather than the theoretical root; this does not add a new mass-based exclusion rule. [S1, S2,
S3]
The declared family WG
For each candidate, take the tagged union of the full saved witness lists from both fixed
branches. Preserve each branch index, witness handle, both paired endpoint assignments, and
their original atom IDs. For each witness w, project to the chosen endpoint and call its original
heavy-atom set Aw. The role can be middle on one branch and child on the other.
Both branch relations must be complete and reconciled. A complete empty branch contributes
no witnesses. An unresolved or missing branch does not contribute a silently empty set. The
family is fixed for the entire cyclic orbit. [S1]
Preserve what X4 actually saved
Use branches[].witnesses, not only frontier certificates or cost representatives. X4 saves
every retained paired witness, while a frontier certificate can name only one witness for a cost
point. Do not intersect the two branches, force equal assignments across them, or construct
Cartesian combinations. X4 explicitly preserves branch-referenced alternatives without global
equality. [S1]
Identical projected anchors may share calculation if every original witness remains traceable. Multiplicity
supplies no evidence weight. If an anchor covers all candidate heavy atoms, conditioning leaves whole
support unchanged; record this vacuity without substituting another anchor. The residual set R still excludes
all three inherited X4 observations, keeping the RCS1 comparison aligned. [S3]


## Page 3

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
3
SCIENTIFIC SPECIFICATION / 03
Provenance first, then mass nodes
Let G be the original candidate heavy-atom graph. An annotated fragment record (S, f) retains
an original atom set S and an inherited admitted ion formula f. Let FG
annotated be the complete
whole-candidate support under the frozen RCS1 rules.
The second expression is a set of exact mass values. Retain all surviving atom/formula
preimages of each mass. Tolerance creates matching edges; it does not define mass-node
identity. Every conditional alphabet is a subset of the whole-candidate alphabet MG.
Why the order matters
Suppose the same exact mass has one annotation inside Aw and another outside it. The
conditional mass remains, with its inside provenance. An outside-only annotation does not
establish conditional support. A mass-only list cannot distinguish these cases. A complete
reverse index from mass to every annotated preimage is an equivalent representation,
provided no provenance is discarded before filtering.
Inherited chemistry and graph rules
Rule
Meaning for ACR1
Original graph
Retain connected, nonempty, proper masks admitted by the inherited original-graph
construction, with original boundary cuts of one or two. Do not recompute cuts as if the
anchor were a new root.
Heavy atoms
C, N, O counts come from S. The strict containment relation concerns original heavy atoms
only.
Hydrogen and
charge
For each composition, retain every inherited h from 0 through precursor-ion H, subject to
the existing formula validity rule and total-atom ceiling. Keep charge +1. The saved anchor
formula introduces no new H ceiling.
Exact masses
Use the frozen constants and inherited lossless arithmetic. Collapse only exactly equal
values; match within inclusive absolute tolerance 0.01.
This is heavy-atom-conditioned structural support, not full CHNO subformula descent from the anchor ion. No
per-atom hydrogen valence, charge localization, intensity model, or reaction probability is added. The formula
rules are inherited from RCS1 and its parent sources. [S3]
Equivalent factorization, not a performance result
Because the inherited H envelope depends on the precursor, a composition group contributes its formula
records exactly when at least one of its mask preimages lies strictly inside Aw. This can avoid materializing
every mask/H combination while preserving all surviving provenance. Equal anchor masks therefore yield
equal alphabets under this proposal. No implementation or affordability claim follows.


## Page 4

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
4
SCIENTIFIC SPECIFICATION / 04
One witness per pattern and phase
For one fixed query/candidate pair, let R be the unchanged residual observations, with distinct
observation IDs even when masses coincide. Let L and the integer scale T be inherited from
RCS1. Every shift starts from the original admitted values; d ranges from 0 through L - 1. For an
integer-scaled observation x:
The mass interval is [1, L + 1), with L = floor(P) - 1 from the admitted precursor value P.
Preserve inherited decimal/binary admission before exact conversion. Exact arithmetic
establishes identity and composition relative to those admitted values; it does not add
measurement precision. [S3]
Let ν be maximum-cardinality one-to-one matching between observation instances and exact
mass nodes, using inclusive linear absolute tolerance 0.01. Nodes have capacity one; several
observations cannot reuse a mass node. The inherited sorted matching reduction applies under
this common tolerance. [S3]
The family is fixed; the winner can change
Each inner matching uses one witness for the whole shifted residual pattern. The maximizing
witness may differ between phases. Pooling supports across witnesses inside a matching,
choosing the observed winner and reusing it for controls, or maximizing already-centered
witness scores defines a different statistic.
Proof of cyclic zero-average centering
Hold the anchor role, witness family, conditional alphabets, residual IDs, and all numerical rules
fixed. If the starting residual pattern is shifted by s, group composition gives hw
(s)(d) = hw(d + s
mod L). The same equality holds after taking the maximum over the unchanged family.
This finite-orbit identity needs neither independent controls nor distinct shifted patterns. It requires the
complete orbit and invariant eligibility. It is not a p-value, false-discovery rate, probability calibration, or proof
that graph-size effects have disappeared.


## Page 5

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
5
SCIENTIFIC SPECIFICATION / 05
Selection order and the corrected falsifier
Do not maximize after centering
For a fixed witness let Zw(s) = Lhw(s) - Σdhw(d). Each witness trace has zero cyclic mean. The
pointwise maximum of these centered traces has nonnegative cyclic mean; for a finite
nonempty family it is strictly positive unless all centered traces coincide. The maximum
dominates every trace, and a zero sum of the nonnegative differences forces equality at every
phase.
Hand-derived example: L = 2
Phase 0
Phase 1
h for witness 1
1
0
h for witness 2
0
1
u = max h
1
1
Correct ACR score at each starting phase
0
0
max of the already-centered witness scores
1
1
Realizable as an abstract matching example with R = {1.25}, conditional mass sets {1.25} and {2.25}, and
tolerance 0.01. These are illustrative numbers, not molecular masses from this project, a simulation, or an
experimental result.
Losing an observed match is not sufficient to reject ACR1
Write nG(d) = ν(τdR, MG) for unchanged whole-candidate RCS1. Conditional support is a subset,
so uG(d) ≤ nG(d). Define kd = nG(d) - uG(d) ≥ 0. Then:
The conditional score improves precisely when the mean loss over nonidentity controls exceeds
the observed loss. Here k compares optimal cardinalities after rematching; it is not a literal
count of deleted matching pairs or uniquely lost peaks.
Hand-derived example: L = 3
d = 0
d = 1
d = 2
Whole counts n
2
2
2
Conditional counts u
1
0
1
Count loss k
1
2
1
Take R = {1.25, 2.25}, whole support {1.25, 2.25, 3.25}, and one conditional support {1.25}. The whole
score is 0; the ACR score is 1 despite losing one observed match. This is a hand-derived abstract
counterexample to the proposed match-loss-only falsifier. A candidate score increase still need not improve
its rank if competitors gain more.


## Page 6

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
6
SCIENTIFIC SPECIFICATION / 06
Explain where a score difference comes from
The first assessment should identify which atom-provenance records survive inside one anchor,
which occur only elsewhere, and whether the resulting count changes favor useful or
misleading candidates. Cardinality and provenance answer different questions; preserve both.
A diagnostic between whole support and one witness
The pooled alphabet U is used only for explanation. Each conditional alphabet is a subset of U,
and U is a subset of whole support. Matching monotonicity proves the inequalities. Define:
Quantity
Interpretation after optimal rematching
a: support restriction
Net cardinality loss when whole support is restricted to masses available
within at least one saved anchor.
b: single-witness
consistency
Net cardinality loss when one witness must supply the whole pattern
instead of pooling supports across saved anchors.
Each term can be positive, zero, or negative. The decomposition attributes score differences
within this mathematical model, not causal fragmentation mechanisms. A positive b establishes
that no individual saved witness attains the pooled cardinality. A zero b does not prove that
every pooled optimal matching has a common-witness explanation.
Why pooling would change the scientific question
For R = {1.25, 2.25}, L = 3, and conditional supports {1.25} and {2.25}, the per-witness traces
are (1, 0, 1) and (1, 1, 0). Thus u = (1, 1, 1) and ACR has score 0. Pooling gives v = (2, 1, 1),
with centered score 2. A pooled explanation can combine matches no single saved assignment
supplies. This is another hand-derived abstract example, not a project result.
Read provenance without overinterpreting it
For each anchor, distinguish exact masses with inside-only, outside-only, or both kinds of
annotated support. A mass with both kinds survives once. Record the deterministic observed
matching and its alternative surviving provenance. Label it as one maximum matching;
different maximum matchings can use different observation IDs. Zero count loss does not mean
no structural explanations changed.
Diagnostic only: the pooled comparison never replaces the ACR score. No sign or threshold for a, b, or either
centered contribution becomes an additional ranking gate.


## Page 7

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
7
SCIENTIFIC SPECIFICATION / 07
Completeness, bounds, and availability
Evidence state
Required treatment
Complete, nonempty family
Use every declared saved witness and the complete support/phase trace. The
result is relative to this saved collection and the inherited bounded support
model.
Complete, known empty
family
Define u(d) = 0 for every phase and Z = 0. This is a specified null-corroboration
convention, not a proof the molecule is impossible.
Known empty support for a
witness
Its entire matching trace is zero. Keep the witness and its
completion/provenance record.
Missing or unresolved
evidence
The candidate score is unavailable. Never substitute an empty family, zero
score, partial maximum, or completed result.
Residual R is empty
Retain inherited whole-pool X4 fallback and applicability HOLD. This cannot
support advancement.
Completeness covers both saved branches, their identity and original-atom mapping,
conditional support, every required witness and phase, and the retained evidence needed to
substantiate the score. Complete bounded source evidence is not exhaustive chemistry. A
representative collection could define another collection-relative proposal, but it cannot silently
replace this version's full saved family.
Partial computation has no general conservative score
Adding omitted support or witnesses can increase each phase count, but changes the centered
score by Lδ0 - Σδd, whose sign is unrestricted. A partial-family centered score is not generally a
lower or upper bound on the completed score. Neither it nor an unfinished phase sum can be
ranked as the completed ACR score.
The same bound (L - 1)r applies to the magnitude of the ACR-minus-whole score difference
because 0 ≤ kd ≤ r. These are exact arithmetic bounds, not bounds on runtime or predictive
value.
Inherited limits are not an affordability result
Retain the whole-support ceilings: 18 heavy atoms, 48 bonds, 160 formula atoms, 4,000
component states, 4,000 distinct masks, 341 composition groups, and 54,560 formula/mass
states per candidate. Residual observations remain at most 29. The historical 4,096
target-specific opportunity guard retains its original counting meaning; it is not a replacement
alphabet cap. [S3]
Conditional alphabets cannot be larger than whole support. Evaluating multiple witnesses can
still multiply matching and capture work. Historical RCS1 representation bounds do not
establish an ACR1 capture bound, and a smaller alphabet does not establish affordability.
Freeze witness/phase accounting and capture limits before an executable implementation is
admitted, within the existing 2 GiB child Job and 900-second overall ceiling. [S3]
Use inherited failure classes: integrity drift or operational exhaustion stops; scientific incompleteness yields
unavailable scores and whole-pool X4 fallback for affected required pools, with HOLD. No fallback qualifies for
advancement, and no partial result is relabeled complete.


## Page 8

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
8
SCIENTIFIC SPECIFICATION / 08
The first assessment and its attribution
Run a fixed paired comparison only after a separately admitted implementation has native
qualification and complete evidence. Keep the same 10 exposed DEV queries and 468
candidate records (124 original, 344 added), pool membership, residuals, shift orbit, mass
constants, tolerance, matching, and tie order across the two new scoring rules. [S3]
Comparator or arm
Purpose and allowable interpretation
Recorded X4
Preserved foundation and same-pool tie order. Comparison measures the
combined effect of residual scoring plus anchor conditioning.
Recorded X14
Frozen additional comparator in the existing per-query/per-pool guard. Its
unadopted status does not change.
Unchanged RCS1
Whole-candidate residual scoring on exactly the same inputs and controls. This
supplies the paired contrast needed to isolate conditioning.
ACR1 v0.1.0
The best-single-witness, heavy-atom-conditioned statistic defined here. No new
retrieval, learned intensity model, or chemistry rules.
Preserve the advancement gates
The second condition applies to every fixed query q and each original/expanded pool p. Report
full ranks, exact rational metrics, all contribution changes, and all applicability states. No
compensated per-query regression, candidate insertion, coverage change, denominator
filtering, or fallback-based advancement is allowed. The absent correct candidate for p2_014
remains absent and contributes zero. Ranking adoption remains separately governed. [S3]
The incremental contrast is not a new advancement gate
Report this paired contrast together with every query/pool rank difference. A positive contrast
would support incremental value of this conditioning rule on these exposed DEV cases, subject
to complete evidence and the unchanged gates. It would not establish generalization. If ACR1
passes the X4/X14 gates but equals or trails RCS1, do not attribute the gain to anchor
conditioning. No additional per-query RCS1 guard is silently introduced.
Freeze before correctness-label join
Freeze eligibility, witness families, support/provenance, full phase counts, scores, applicability
flags, and both pool orders before joining correctness labels. Rank by descending exact Z, then
stored same-pool X4 position, then the existing candidate handle. Do not select roles, witness
subsets, diagnostics, or examples to optimize a known correct-candidate outcome. [S3]


## Page 9

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
9
SCIENTIFIC SPECIFICATION / 09
Evidence to retain and decisions it can support
Record
Minimum scientific content
Fixed identities
Query, candidate and pool; residual observation IDs; L and numeric commitments;
shared-endpoint mapping; complete tagged witness membership and source identity.
Structural support
Original anchor atom sets; every retained fragment/formula preimage; exact mass-node
mapping; inside/outside/both classification; completion and vacuity flags.
Complete phase
counts
Whole n(d), each witness h(d), ACR u(d), and k(d). If the pooled mechanism diagnostic is
used, also v(d), a(d), and b(d), with complete provenance.
Observed
explanations
Winning witness or ties; a stable deterministic tie representative for presentation;
matching certificates for claims about observed cases, preserving alternative
provenance.
Frozen result
Observed counts, full control sums, exact scores and differences; every rank/RR25 in
both pools; fallback/HOLD/STOP flags; unchanged candidate coverage.
Capture volume for these records must be bounded before implementation. Do not promise
that a new per-witness trace fits an old per-candidate capture bound. If a diagnostic cannot be
completed within the frozen limits, mark that diagnostic unavailable; never invent its
mechanism explanation. Mandatory scoring evidence must remain complete.
Interpret the result at the right level
Possible finding
Conclusion justified by that finding
All k(d) are zero
No matching-count effect on these cases; provenance may still
differ.
Some k(d) change; every ΔZ is zero
Restriction is active but cancels under the chosen centering.
Scores change; orders do not
A score effect without a ranking gain on this population.
Full ranks change; RR25 does not
A rank effect, not an improvement in the primary metric.
ACR1 improves X4 but not RCS1
Evidence for the combined method only, not conditioning alone.
ACR1 improves RCS1 and passes existing
gates
Incremental exposed-DEV support for this fixed conditioning
rule; no independent generalization claim.
A negative k, failed centering identity, or pooled score substituted for ACR indicates a
mathematical/implementation defect. Missing witness evidence makes the score unavailable.
An observed match lost by the correct candidate alone is not a scientific falsifier. Failure of an
advancement gate prevents advancement; incomplete evidence is an applicability limitation,
not proof that the scientific hypothesis is false.
No automatic tuning follows a negative outcome. Preserve X4 and the results. X16 stays closed;
CFM-ID/intensity, confidence, and (g,t) work remain parked; the fresh-72 study is not reopened. The next
scientific deliverable is a complete paired candidate/phase readout, not another launcher-recovery cycle.


## Page 10

PSS-SPECTRE  /  ACR1 SCIENTIFIC PROPOSAL
v0.1.0  |  Prepared 1 Nov 2026  |  No scientific execution
10
SCIENTIFIC SPECIFICATION / 10
Source basis and review boundary
The archive identities below bind the source material used to define this proposal. They do not
bind a future executable ACR1 release, prove native qualification, or show that private inputs
were admitted. The mathematical identities and examples in this document are deductions
from the definitions, not measurements.
[S1] Preserved X4 source
PSS_SPECTRE_H3_E3_X4_BRANCH_EVIDENCE_CORE_v0.1.0.zip
594,242 bytes
SHA-256: 17A57B9D25B9960CE66B415464084A69
A81DFC3E394CBF7F4ADC5D45A487E36E
review/src/x4_core.py, lines 131-182 and 231-253: full paired witness retention, frontier certificate
selection, inherited completion, branch-referenced alternatives, and no forced equality.
review/dependencies/e3/src/e3_shared.py, lines 53-59: shared-endpoint projection.
review/dependencies/x3/src/x3_core.py, lines 167-218: complete/empty/unresolved relations and unique
shared endpoint.
[S2] Preserved public X4 return
SPECTRE_H3_E3_X4_RETURN_SPECTRE_H3_E3_X4_20261030T185537Z_6601c3d1.zip
42,279 bytes
SHA-256: 0130CDEB45426AC30997FBEF465F9ED4B
C8D0C1FC7F363665064BC58BC310302
x4/X4_REPORT.json, fixed_relationships for the 10 declared queries: public endpoint/role map on page 2.
Other cases in the historical report do not enlarge this proposal's population.
[S3] Preserved corrected native RCS1 package
PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip
768,294 bytes; reviewed local upload has the same archive identity.
SHA-256: C470CA9725985A9DB14652EC513CA4B1A
07AE797C59786709231071D581485BA
science/src/rcs1_support.py: annotated support, masks, composition groups, exact masses, and bounds.
science/src/rcs1_inputs.py, lines 379-401: FR1-to-original-index mapping.
science/contracts/RCS1_PRE.json and science/evidence/RCS1_IMPLEMENTATION_SPEC_v0.1.0.json:
numeric admission, matching, score, population, limits, ordering, failure semantics, and gates. Parent
formula/ion sources define the permissive H envelope.
Existing input pins identify the original and expanded private X4 witness records. Their contents were not
opened for this preparation. Public summaries cannot substitute for their atom assignments; actual local
admission remains a later execution prerequisite.
Primary literature and its limited role
[R1] Ridder L, van der Hooft JJJ, Verhoeven S. Automatic Compound Annotation from Mass Spectrometry Data
Using MAGMa. Mass Spectrometry, 2014. DOI: 10.5702/massspectrometry.S0033. Full text: PMC4321337.
Supports investigation of internally consistent substructure assignments; it does not validate ACR1 or supply
missing measured MSn relationships.
[R2] MolDiscovery: learning mass spectrometry fragmentation of small molecules. Nature Communications,
2021. DOI: 10.1038/s41467-021-23986-0. Full text: PMC8211649. Reports limitations of naive matching-count
scores. Its learned model and graph representation are not imported into this proposal, and it supplies no
validation of the cyclic correction.
This specification incorporates the user's approved provenance, witness-selection, centering, and falsifier
corrections. The shared-endpoint role, tagged-union family, complete-empty convention, and pooled
diagnostic are explicit v0.1.0 proposal choices. No scientific result or execution authority is established.

