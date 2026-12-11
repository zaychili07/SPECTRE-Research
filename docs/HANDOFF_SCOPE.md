# SPECTRE research archive scope

This release preserves the original SPECTRE research through the **December 2, 2026 archive snapshot**, including the R175 research checkpoint. Its aim was to identify molecular structure from tandem mass spectra while keeping a traceable connection between observations, fragment hypotheses, candidate structures and ranking decisions.

December 2 is a documented **archive boundary**. It is not presented as a verified date on which project control changed hands. The canonical archive calls itself a research handoff and distinguishes current experimental work from the retained ranking baseline. [S01–S03]

## What the snapshot contains

The research lineage covers graph-based fragment evidence, joint cut-budget constraints, hydrogen-reference refinements, exact mass matching and cyclic controls, candidate retrieval, molecular ranking experiments, learned compatibility studies, and water-loss spectrum translation. It also preserves negative results, incomplete proposals and the reasons experimental changes were not adopted. The seven-layer architecture was a research plan; it was not a claim that every layer was complete. [S03–S04]

The key distinction at the archive boundary is:

| Component | Retained state |
|---|---|
| Ordinary molecular ranking | **R168 wider** remained the comparator. Its last retained fresh ordinary result was **0.20903 MRR@25 on 48 AU molecules**. |
| Current research | **R175**, including peak-processing consistency, mass-coordinate corrections, companion-spectrum experiments and candidate-source studies. |
| Water-loss-only translation | R171 point output with R173 uncertainty and R174 evidence tracing. |
| Measured intact companion available | A conditional R175 research implementation, with acquisition checks and fallback to the prior wet-only output. |

No R175 experiment in this snapshot replaced the ordinary R168 comparator. **The R175 results do not represent a competition submission.** [S01–S02]

See [RESULTS.md](RESULTS.md) for the cohort and exposure conditions behind the numbers, and [MATHEMATICS_SOURCE_MAP.md](MATHEMATICS_SOURCE_MAP.md) for equations tied to recovered implementations.

## Authorship and upstream methods

SPECTRE's contribution is the original research implementation, evidence handling, experiments, diagnostics and integration work preserved here. Published models, chemical catalogs, scientific methods and upstream software retain their original authorship and license terms.

The core archive contains an experimental **ICEBERG** adapter at R162: it uses public predictions of deprotonated spectra and explicitly records the limits of applying them to measured acetate spectra. The snapshot describes **MIST** and DreaMS as considered alternatives in a November 3 design, **MIST-CF** as literature precedent, **JESTR** as precedent for difficult negatives, and **GLACIER** as a considered external prediction source. A citation or proposed alternative is not evidence that its model was executed. [S05–S08, S17]

Acknowledgments for MIST and other models used in later work can be retained with their original authors' credit. Those acknowledgments do not make the models original SPECTRE inventions or backdate a later integration into this snapshot.

## Excluded later pipeline

The later **AS355 competition implementation and other authors' public notebook** are outside this original research release. Their implementation and performance should not be attributed to SPECTRE. The December 10 reports mixed the original research with that later pipeline; this release's research narrative and results use the earlier archive boundary.

This is a curated source release rather than a claim to contain all historical conversations or every external runtime asset. Large source datasets, upstream model weights, protected evaluation material and owner-specific account records are not part of the source-authorship claim.

## Evidence

Source labels refer to [the source evidence index](EVIDENCE.md), which records archival filenames, member paths and SHA-256 hashes. They identify the exact recovered evidence without requiring access to a private account. The principal boundary documents are `HANDOFF.md` [S01], `START_HERE.md` [S02] and `PROJECT_HISTORY.md` [S03] inside `SPECTRE_Master_Archive_2026-12-02.zip`.

