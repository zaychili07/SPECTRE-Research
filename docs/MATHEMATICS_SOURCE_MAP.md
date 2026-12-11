# Mathematics tied to the recovered SPECTRE source

This map explains several mathematical mechanisms that can be located in the original code. It distinguishes implemented arithmetic from experimental success: an exact implementation can still fail to improve molecular identification. Source labels identify the original archive paths and SHA-256 hashes in [the source evidence index](EVIDENCE.md).

## 1. Joint graph-cut evidence

Let $G=(V,E)$ be a candidate molecular graph. A retained witness selects a middle fragment $M\subseteq V$ and a child fragment $C\subseteq M$. The two costs are

$$
r(w)=|\delta(M)|,
\qquad
t(w)=|E(C,M\setminus C)|.
$$

For budget $(R,T)$, the support cell is

$$
B_{R,T}(G)=\mathbf{1}\{\exists w:\ r(w)\le R\ \text{and}\ t(w)\le T\}.
$$

The **same witness** must satisfy both inequalities. Witnesses with costs $(1,2)$ and $(2,1)$ do not establish support at $(1,1)$. X4 retains the Pareto frontier of joint cost pairs and evaluates the four budgets $(1,1),(1,2),(2,1),(2,2)$.

**Implemented in:** `review/src/x4_core.py`, functions `_bond_sets`, `pareto_frontier`, `budget_response`, `build_branch_evidence`, within `PSS_SPECTRE_H3_E3_X4_BRANCH_EVIDENCE_CORE_v0.1.0.zip`. [S14]

The source explicitly treats greater budget feasibility as descriptive support, not a calibrated chemical likelihood or automatic correctness preference. An unknown relation produces unresolved cells; a complete empty relation produces false cells.

## 2. Exact one-to-one mass matching

For observed peaks $i$ and distinct theoretical mass nodes $j$, define binary assignments $x_{ij}$. The RCS1 match count solves

$$
n=\max_x\sum_{i,j}x_{ij},
\quad
\sum_jx_{ij}\le1,
\quad
\sum_ix_{ij}\le1,
\quad
x_{ij}=0\ \text{when}\ |m_i-\mu_j|>\epsilon.
$$

The implementation uses exact scaled integer masses and an inherited tolerance $\epsilon=0.01$ Da. Original observation identities remain distinct. Theoretical masses are grouped only by exact equality, then sorted. A smallest-compatible-pair reduction finds the maximum cardinality for this fixed-tolerance, unit-capacity problem. It is not a minimum-error or arbitrary weighted assignment.

**Implemented in:** `science/src/rcs1_core.py`, functions `_match_sorted` and `maximum_matching`, within `PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip`. [S15]

## 3. Cyclic controls and the centered score

With exact integer scale $S$, cycle length $L$, and scaled mass $m$, the shift is

$$
\tau_d(m)=S+\big((m-S+dS)\bmod LS\big),
\qquad d=0,\ldots,L-1.
$$

Let $n(d)$ be the maximum match count after shift $d$. RCS1 evaluates the complete orbit and returns

$$
Z=L\,n(0)-\sum_{d=0}^{L-1}n(d).
$$

If $p$ observed peaks are admitted, then

$$
-(L-1)p\le Z\le(L-1)p.
$$

The source checks this bound and rejects incomplete control orbits. Summing the corresponding centered score over every possible origin gives zero by cyclic reindexing. That centering identity does not make $Z$ a probability or eliminate every candidate-alphabet size effect.

**Implemented in:** the same `rcs1_core.py`, functions `translate_mass` and `score_support`. [S15] The arithmetic was retained even though the initial RCS1 ranking branch did not establish advancement; see the historical results and decisions.

## 4. Reciprocal rank and the retrieval ceiling

The implemented ranking calculation is

$$
\mathrm{MRR@25}=\frac1N\sum_{i:\,1\le r_i\le25}\frac{1}{r_i},
$$

with missing or invalid ranks explicitly assigned zero. If only $K$ queries contain an accepted answer anywhere in the available candidate set, each contributes at most one and the rest contribute zero, so

$$
\mathrm{MRR@25}\le\frac KN.
$$

**Implemented example:** `R175/ranking/centers/intervals.py`, the reciprocal-rank function and paired rank comparisons. [S13] The ceiling is a mathematical deduction from that metric and the candidate sets; it is not an estimated accuracy guarantee.

## 5. Correct mass coordinates without crossing peaks

For ordered predicted masses $m_1<\cdots<m_p$, R175 learns a correction $f_\theta(x_i)$ in millidaltons and first clips it:

$$
\tilde d_i=\operatorname{clip}\big(10^{-3}f_\theta(x_i),-0.012,0.012\big).
$$

It then limits the correction using neighboring peak gaps:

$$
d_i=\operatorname{clip}\!\left(
\tilde d_i,
-0.49(m_i-m_{i-1}),
0.49(m_{i+1}-m_i)
\right),
\qquad m_i'=m_i+d_i,
$$

with the absent outer neighbor represented by an unbounded gap. Two neighboring peaks retain at least 2% of their original separation even when both move toward one another. Heights and peak counts remain unchanged. The scored tight-mass tolerance is $\max(0.004,16\times10^{-6}m)$ Da.

**Implemented in:** `R175/ranking/centers/centers.py`, `predict_rows` and `result`. [S12] The geometric bound explains the order-preservation property; the observed ranking gain is a separate empirical result.

## 6. Conditional use of measured companion spectra

For an eligible intact measurement $j$, the R175 conditional API compares the current collision-energy program $E$ with its program $E_j$ through Wasserstein distance:

$$
w_j=\frac{1}{1+W_1(E,E_j)/20},
\qquad
s=\frac{\sum_jw_jt_j}{\sum_jw_j},
$$

where $t_j$ is the measured companion signal mapped onto the candidate output masses. The locked mixture uses $\alpha=0.75$:

$$
h=(1-\alpha)h_{\mathrm{R171}}+\alpha s,
\qquad
\hat h=\frac{h}{\max_i h_i}.
$$

The implementation retains at most 40 positive peaks. It checks that the supplied companion is an appropriate measured intact observation of the same analyte, including precursor relation and acquisition provenance. Without an eligible companion it returns the R171 point prediction. It does not fabricate a measured companion from a catalog entry.

**Implemented in:** `R175/proposal/paired_api.py`, `check_release` and `predict`. [S16] The released-panel tradeoff included additional unsupported intensity; this conditional estimator was research evidence, not a universally adopted replacement.

## 7. Uncertainty at the correct experimental unit

For mass diagnostics, R175 aggregates numerator and denominator contributions by scaffold, resamples scaffold clusters, and computes the ratio within each bootstrap replicate. For paired molecular ranking it resamples query-level reciprocal-rank differences:

$$
\Delta=\frac1N\sum_i
\left(\mathrm{RR}_{25}(r_i^{\mathrm{new}})-
\mathrm{RR}_{25}(r_i^{\mathrm{base}})\right).
$$

The implementation uses 10,000 replicates and percentile endpoints at 0.025 and 0.975. These intervals characterize the stated archived comparison; they do not remove previous exposure of development panels.

**Implemented in:** `R175/ranking/centers/intervals.py`. [S13]

## Reading the source references

`SOURCE_EVIDENCE.json` gives the original member paths and byte hashes. The source packages contain older experimental branches and their original dependency assumptions. This mathematical map verifies correspondence to recovered source; it is not a claim that every historical package is a self-contained, freshly rerun application.

