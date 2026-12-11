# SPECTRE

## Molecular structure identification from tandem mass spectra

**Original research, mathematics, source code, and experimental results.**

SPECTRE is Isaiah Washington's research project on using fragmentary mass-spectrometry evidence to retrieve and rank candidate molecular structures. The work combines molecular graphs, exact mass matching, controlled comparisons, candidate generation, learned compatibility scores, and detailed analysis of where identification fails.

This repository preserves the recovered research through the **December 2, 2026 archive snapshot**, including **R175**. It is the documented archive boundary used for this publication; the exact date that project control changed hands was not independently established. The original work was developed through AI-assisted research and software iteration. Published models and other upstream components retain their authors' credit.

## Start here

| What to explore | Where to go |
|---|---|
| What SPECTRE did, and the boundary of this release | [Research scope](docs/HANDOFF_SCOPE.md) |
| Equations connected to actual implementations | [Mathematics and source map](docs/MATHEMATICS_SOURCE_MAP.md) |
| Results, evaluation cohorts, and limitations | [Research results](docs/RESULTS.md) |
| Current and earlier research code | [Source guide](research/README.md) |
| Earlier release versions | [Historical release catalog](history/releases/README.md) |
| MIST and the other upstream models | [Model credits](docs/THIRD_PARTY_MODELS.md) and [integration references](integrations/README.md) |
| What can be verified or reproduced | [Reproducibility guide](docs/REPRODUCIBILITY.md) |
| File identities and publication changes | [Provenance and coverage](provenance/README.md) |

## The research problem

A tandem mass spectrum supplies product-ion masses and intensities rather than a complete molecular graph. Several structures may share a molecular formula, explain some of the same fragments, or occur in the same mass-compatible candidate pool. SPECTRE studies how to preserve the observed evidence while narrowing those possibilities.

The recovered work includes:

- **Graph evidence:** fragment relationships, feasible bond cuts, joint cut budgets, and retained structural witnesses.
- **Exact arithmetic and controls:** one-to-one mass matching, cyclic mass translations, and centered support scores.
- **Candidate generation and retrieval:** catalog search, chemically constrained edits, fragment recombination, and explicit identity checks.
- **Ranking:** source-order priors, fragment compatibility, learned comparison rules, and candidate-coverage diagnostics.
- **Spectrum translation:** water-loss to intact-spectrum experiments, mass-coordinate corrections, uncertainty analysis, and conditional use of measured companion spectra.
- **Experimental accounting:** masked and fresh panels, development replays, negative results, adoption criteria, and lineage records.

These are research components accumulated across versions. They are not a claim that every proposed layer was completed or that every branch improved performance. The [canonical handoff](history/handoff/HANDOFF.md) and [project history](history/handoff/PROJECT_HISTORY.md) explain what was retained.

## Results in context

At the archive boundary, **R168 wider remained the ordinary-ranking comparator**. Its last retained fresh ordinary result was **MRR@25 = 0.20903 on 48 AU molecules**. R175 contained further research and repairs, but no R175 study replaced that comparator or represented a competition submission. [Source: handoff and result review](docs/RESULTS.md).

| Experiment | Archived outcome | Evaluation context |
|---|---|---|
| R139 molecular ranking | 0.33587 → 0.36747 MRR@25 | Two disjoint Enveda confirmation panels; 400 molecules pooled. |
| R168 wider | 0.20903 MRR@25 | Fresh ordinary AU panel; 48 molecules. |
| R171 spectrum translation | 0.58973 → 0.63107 cosine similarity | 192 paired reference molecules; spectral improvement did not establish a molecular-ranking gain. |
| R175 mass-coordinate repair | 5,842 → 6,378 strong matches out of 7,270 | Clean-development alignment; the opened-panel molecular-ranking gain remained small. |

These outcomes use different cohorts and endpoints. They should be read with the [full results report](docs/RESULTS.md), which also labels the exposed-development and retrospective results. Historical perfect scores on opened panels are not presented as prospective generalization.

## What is included

The [curated archives](archives/README.md) contain **11,727 files**: recovered historical workspaces, R175 source and four small fitted project models, standalone research records and figures, early design documents, and selected source members from **481 historical release archives**. Key R175 and R168 code and the sources cited by the research summaries are also directly browsable in this repository. Those older releases contain **14,105 source paths**, stored as **7,477 distinct content objects** with a restoration index. Two additional original release records had no selected source members and are omitted from the public restoration catalog. [Coverage details](provenance/README.md).

Large standalone result receipts are losslessly compressed where needed. Historical source is preserved rather than rewritten into a new pipeline. Account-specific archive links are replaced with traceable placeholders; source and published SHA-256 values record that transformation.

**AS355 and later competitor-authored notebook pipelines are outside this release.** Their code and scores are not attributed to original SPECTRE. MIST, ICEBERG, GLACIER, FLARE, MS-AGG, JESTR, and FIORA are credited in a separate model catalog, with MIST-CF and DreaMS identified as prior art or conditional dependencies. This catalog supplies original authors, papers, upstream repositories, license notices, and official obtain/run instructions. It does not bundle their pretrained weights or claim that all of them ran before the archive boundary.

## Inspect the archive locally

The publication utilities require only Python's standard library. They automatically reconstruct the checksummed archive ZIPs from the small binary parts stored in the repository; no manual concatenation is required. They do not import or run scientific models.

```bash
git clone https://github.com/zaychili07/SPECTRE-Research.git
cd SPECTRE-Research
python tools/verify_release.py
python tools/unpack_archives.py list
python tools/restore_release.py list RCS1
```

Restore an exact release name or a unique archive-hash prefix into a new directory:

```bash
python tools/restore_release.py extract "PSS_SPECTRE_RCS1_WINDOWS_RELEASE_v0.1.1.zip" restored/rcs1
```

To unpack the complete curated source collection into a new directory:

```bash
python tools/unpack_archives.py extract all restored/full-source
```

The restoration recovers the selected public source files. Full experimental replay additionally requires each study's source datasets, candidate catalogs, fitted dependencies, pinned software environment, and original split records. See [reproducibility](docs/REPRODUCIBILITY.md) before attempting a historical runtime.

## Attribution

Project owner: **Isaiah Washington** — [zaychili07](https://github.com/zaychili07).

For external methods, cite the original researchers using [citations.bib](citations.bib) and the [model-credit guide](docs/THIRD_PARTY_MODELS.md). Recovered third-party chemistry scorers retain their embedded notices and are identified in [vendored components](docs/VENDORED_COMPONENTS.md). See [RIGHTS.md](RIGHTS.md) for the distinction between publication, authorship, and applicable licenses.

