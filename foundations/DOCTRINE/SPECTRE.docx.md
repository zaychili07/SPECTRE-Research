# SPECTRE

Historical document transcription. Source: `SPECTRE.docx`.

Paragraph text is preserved for reading; original layout, tables and Word equation objects may not survive this transcription. Use the curated mathematics guide for rendered equations. This historical document is evidence of the project's design at the time.

CASMI 2026 — PSS Scientific Research Program Handoff

Handoff version: 0.1Prepared: 2026-09-19Competition: Enveda CASMI 2026 — Molecule ID From Mass SpectraState: Planning / governance reconnaissance only; no architecture authorized yet.

1. Project sequencing and compute priority

The active PSS priority remains:

CIOS → finish completely → RAVEN becomes primary → CASMI enters its formal research program.

CASMI should not compete with CIOS/RAVEN for meaningful local GPU/CPU resources right now. Until its activation point, work on CASMI should be restricted primarily to low-compute activities such as rules analysis, licensing, literature review, methodology design, governance, documentation architecture, and research planning.

When CASMI becomes active, we want to use it as a serious computational-science research project rather than simply a Kaggle model-building exercise.

2. Verified competition reality

The task is to identify the 2D molecular structure corresponding to LC-MS/MS spectra. Predictions are submitted per molecule_id, with up to 25 ranked SMILES candidates. Evaluation is MRR@25, and only the first correct candidate contributes to a molecule's score. Kaggle canonicalizes predictions using RDKit tautomer handling and compares the first 14 characters of the InChIKey, meaning the competition evaluates atom connectivity rather than stereochemical or tautomeric representation differences. 

The current training dataset contains about 2.5 million spectra covering ~275,000 unique structures. The hidden test is expected to contain about 1,500 spectra from roughly 400 molecules, with 1–16 spectra per molecule and a median of three. All hidden-test spectra are from a Bruker timsTOF instrument. 

The hidden molecules belong to three increasingly difficult novelty classes: structures that have public reference spectra, known structures without public spectra but present in structure databases such as PubChem/COCONUT, and novel structures absent from PubChem that must effectively be solved de novo. The class membership and mixture are intentionally hidden. 

This means a single solution family is not automatically sufficient. Library matching can address some Class 1 cases, database retrieval can address some Class 2 cases, and Class 3 creates a genuine structure-generation/generalization problem. That is a research implication, not yet an architecture decision.

The visible test.parquet is explicitly composed of examples from the training data and is replaced by the real hidden test when Kaggle reruns the notebook. Therefore the visible test must not become the basis of our validation strategy. 

Training data are heterogeneous across source libraries: instruments, preprocessing, collision-energy conventions, precision, and metadata differ. Compounds can also appear in multiple libraries even though exact duplicate spectra were removed. The instrument-matched enveda-180 portion resembles the test instrument but comes largely from synthetic drug-like compounds, creating another possible chemistry-domain shift. 

Kaggle staff have already updated the training data once after launch to add water-loss adducts and explicitly asked competitors to re-download it. Therefore CASMI must operate under a dataset-version and checksum lock from the first local acquisition. 

Final submissions must run as Kaggle notebooks with internet disabled, within 9 hours for CPU or GPU, and produce submission.csv. Freely and publicly available external data and pretrained models are allowed subject to the competition rules. 

3. PSS framework for this project

CASMI will operate under a reusable PSS scientific-governance framework:

PSS-SRGF — Project Sixth Sense Scientific Research Governance Framework

This framework is deliberately different from the operational/runtime governance used by CIOS. CASMI is primarily a scientific research program.

The framework exists to protect:

scientific validity, reproducibility, provenance, licensing, honest validation, continuous documentation, resource discipline, and research traceability.

CASMI will be the first project where this framework is applied from the beginning rather than reconstructed later.

4. Permanent Continuous Documentation Mission Lock

This is binding:

No material dataset, external asset, dependency, model, method, experiment, result, remediation, scope change, or advancement decision may proceed without contemporaneous documentation. Every major research stage requires PRE, DURING, and POST documentation. If implementation materially outpaces its research record, the project enters DOCUMENTATION HOLD until synchronization is restored.

The purpose is to avoid the documentation drift experienced on earlier large PSS projects.

Documentation is not post-project paperwork.

Documentation is part of the evidence required to advance.

5. Core CASMI mission lock

CASMI's mission is:

Develop the strongest scientifically defensible and competition-compliant system we can for ranking molecular structures from LC-MS/MS evidence, while preserving reproducibility, uncertainty, provenance, legal compliance, and rigorous validation.

The competition score is important, but leaderboard improvement alone does not establish scientific advancement.

Every major capability should satisfy the PSS Advancement Gate:

Does it address a real limitation?Can the improvement be measured?Can the hypothesis be falsified?Does it preserve scientific integrity?Does it comply with licensing and competition rules?Can it run under final Kaggle constraints?

If not, it does not advance.

6. Required governance states

CASMI uses:

PASS — evidence supports advancement.

HOLD — evidence is incomplete or an unresolved dependency exists.

FAIL — the tested claim or requirement was not satisfied.

SUPERSEDED — later evidence or design replaced the previous decision while preserving its historical record.

A HOLD is not failure.

It means the research is not yet authorized to claim what it wants to claim.

7. Legal / licensing gate comes before modeling

This is one of the highest-priority CASMI requirements.

The competition host explicitly states that a winning solution cannot depend on external data, models, or tools whose licensing prevents required commercial use or redistribution. External resources must also be publicly accessible to competitors. The host warns that otherwise-valid solutions may be disqualified or become ineligible to win. 

Therefore every external component receives an independent audit.

Never infer:

open-source code = open weights = open training data = competition-safe asset.

These are separate objects.

Each receives its own license decision:

codedatasetpretrained weightscandidate databasederived databasemodel artifactonline serviceAPIrepositorypaper implementation

The competition-supplied dataset itself is currently displayed by Kaggle under CC BY-NC 4.0. Because it is official competition data, its competition use is obviously contemplated by the event, but we should not generalize that permission into unrelated commercial reuse outside the competition. 

Initial external-asset risk examples

RDKit: BSD-3-Clause; comparatively straightforward permissive software license. 

matchms: Apache-2.0. 

MassBank: every record carries a license; permitted record licenses can include CC0, CC BY, CC BY-SA, CC BY-NC, and others. Therefore the library cannot simply be treated as one globally permissive dataset. Record-level filtering/provenance may be required. 

COCONUT: COCONUT itself places no additional restriction on its online data, but restrictions from the original data owners remain in effect. That means COCONUT requires source/provenance inspection rather than a blanket PASS. 

PubChem: PubChem is broadly free to access/download, but it aggregates hundreds of contributors and explicitly advises users to check contributor-specific licenses. 

MassSpecGym / DreaMS ecosystem: their code is valuable research material and relevant repositories use permissive licenses, but code, released datasets, pretrained weights, and source spectra must still receive independent entries in our asset ledger. 

MIST-CF: especially useful as a warning example. The project makes a public-data model available while separately noting that stronger NIST20-trained models require users to possess an appropriate NIST license. Code availability does not make every weight artifact equally usable. 

Anything unclear receives:

LEGAL/LICENSE HOLD — no adoption until resolved.

If prize eligibility could depend on interpretation, ask the competition host rather than inventing our own legal conclusion.

This is a compliance workflow, not legal advice.

8. Mandatory legal / asset ledger

Create:

docs/legal/EXTERNAL_ASSET_REGISTER.csv

Minimum fields:

asset_id

asset_name

asset_type

version

source_url

provider

intended_use

license_name

license_text_location

commercial_use_allowed

redistribution_allowed

derivative_terms

original_data_sources

publicly_accessible_to_all_competitors

offline_kaggle_compatible

requires_network_service

requires_separate_account

pretrained_weights_license

training_data_license

prize_eligibility_evidence

status

hold_reason

date_reviewed

review_notes

Status must be one of:

PASS / HOLD / REJECT / SUPERSEDED

No external resource enters the modeling environment without an asset ID.

9. Dataset provenance lock

Every local copy of training/test/supporting data should have:

source

download_date

upstream_version

file_size

SHA-256

competition page revision/announcement reference

preprocessing state

derived-from relationship

license status

The recent water-loss-adduct update demonstrates why this is mandatory. 

No result should simply say:

“trained on train.parquet.”

It should identify which train.parquet.

10. Literature-before-architecture rule

CASMI must not start from a favorite architecture.

Research first.

The initial literature survey should map at least these families:

classical spectral-library search

spectral similarity metrics

formula/adduct inference

fragmentation-tree approaches

spectrum embeddings

self-supervised spectral representation learning

spectrum → molecular fingerprint prediction

candidate database retrieval

candidate reranking

contrastive spectrum/molecule learning

graph neural networks

spectrum transformers

SMILES language models

graph generation

de novo molecular generation

multi-spectrum evidence aggregation

multi-adduct aggregation

natural-product priors

molecular-formula-constrained generation

metric-aware top-k ranking

uncertainty/calibration

hybrid retrieval + generation systems

Important seed literature includes MassSpecGym, which explicitly formalizes retrieval, de novo generation, spectrum simulation, and generalization-oriented evaluation. 

MIST-CF is directly relevant to formula/adduct inference and demonstrates learned ranking of candidate formulas from spectra. 

MSNovelist is highly relevant to Class 3 because it combines spectrum-derived fingerprints with molecular generation and was explicitly designed for structures not retrievable from structural databases. 

Spec2Mol provides another end-to-end encoder/decoder line of research translating spectral evidence toward molecular structures. 

DreaMS and related self-supervised spectral representation work should also be part of the literature map, especially for learned embeddings and unlabeled-spectrum pretraining. 

No paper earns adoption simply because it reports strong performance.

That remains subject to the PSS External Evidence Challenge Rule.

11. Literature ledger

Create:

docs/literature/LITERATURE_LEDGER.csv

Recommended fields:

paper_id

citation

year

doi

task

dataset

train_size

test_design

instrument_domain

novelty_definition

representation

architecture

candidate_source

metric

reported_result

external_data

license_relevance

strengths

limitations

replication_status

CASMI_relevance

PSS_decision

notes

And:

docs/literature/METHOD_COMPARISON.md

The comparison must distinguish reported performance from evidence we reproduced ourselves.

12. Validation is a research problem, not a random split

The visible test set cannot be trusted as a proxy for hidden performance because Kaggle says it is made from training examples and is replaced at rerun. 

Random spectrum-level splitting is likely inadequate because one molecule may have many spectra and identical structures can occur in multiple source libraries.

Validation must therefore be designed at the molecular structure level, not merely the row/spectrum level.

At minimum investigate:

InChIKey14 isolationexact-structure isolationscaffold separationmolecular-similarity separationsource-library separationinstrument separationadduct separationcollision-energy distributionmolecule-spectrum grouping

We should eventually construct internal proxy validation regimes corresponding roughly to the competition's three hidden novelty classes:

Proxy Class 1 — spectral retrieval: structure has another spectrum/reference accessible to the model.

Proxy Class 2 — structure retrieval: spectra for the held-out molecule are absent, but the structure exists in the candidate structure universe.

Proxy Class 3 — de novo novelty: structure removed from the candidate universe and held out under strong structural-similarity constraints.

These will not perfectly reproduce Kaggle's hidden classes, but they create falsifiable internal tests aligned with the competition's stated challenge. 

13. PRE-EDA

PRE-EDA occurs before substantive modeling.

It should characterize:

dataset dimensions

unique molecules

spectra per molecule

ingest library

instrument distribution

timsTOF coverage

precursor m/z

neutral mass

adduct distribution

ion mode

collision energy

collision-energy units

precursor error

peak count

base-peak intensity

molecular formula

element distribution

molecular mass distribution

training structure duplication

cross-library structure overlap

exact spectrum duplicates

near-spectrum similarity

formula duplication

SMILES validity

InChIKey14 duplication

category/source missingness

spectrum quality

peak-intensity distributions

spectrum lengths

multi-adduct molecules

multi-energy molecules

training/test observable domain shift

The training data page specifically warns that preprocessing and instrument conventions differ across libraries, making this EDA scientifically necessary rather than cosmetic. 

14. DURING-EDA

EDA does not stop after preprocessing.

During modeling track:

performance by adduct

performance by ion mode

performance by mass

performance by peak count

performance by collision energy

performance by source library

performance by spectrum count per molecule

performance by structure novelty

formula prediction accuracy

candidate recall@K

true-structure candidate coverage

rank distribution

InChIKey14 duplication among predictions

invalid SMILES frequency

candidate diversity

embedding neighborhoods

retrieval failure classes

generation failure classes

calibration

uncertainty

OOD indicators

training instability

GPU utilization

memory pressure

I/O throughput

inference latency

Each experiment should produce a DURING-EDA record.

15. POST-EDA

After a major method or model family:

error taxonomy

failure clusters

success clusters

novelty sensitivity

adduct sensitivity

mass sensitivity

instrument sensitivity

candidate-set limitations

formula bottlenecks

retrieval ceiling

generation ceiling

ablation results

uncertainty behavior

compute cost

reproducibility

CV ↔ leaderboard disagreement

A score without failure analysis is incomplete evidence.

16. Mechanics EDA

CASMI should have a separate mechanics track.

PRE mechanics

Investigate:

parquet load time

RAM footprint

GPU memory requirements

spectrum tokenization/storage

peak truncation strategies

candidate database footprint

candidate lookup complexity

RDKit canonicalization throughput

InChIKey generation throughput

nearest-neighbor index size

batching

mixed precision

CPU/GPU boundaries

Kaggle disk constraints

offline dependencies

DURING mechanics

Record:

wall-clock runtime

VRAM peak

RAM peak

GPU utilization

data-loader stalls

index-search latency

candidate generation latency

RDKit bottlenecks

NaN/overflow events

batch failures

checkpoint footprint

POST mechanics

Validate:

clean-session rerun

offline execution

environment reproducibility

determinism where required

final runtime

submission generation

submission validation

recovery from interruption

Kaggle 9-hour feasibility

The 9-hour offline notebook contract is a hard architectural constraint, not something to solve the night before submission. 

17. Current architecture hypothesis — NOT LOCKED

A reasonable research hypothesis is that CASMI may ultimately benefit from a hybrid system, because its hidden population explicitly contains retrieval-solvable, database-solvable, and novel molecules. 

Potential research topology:

RAW MS/MS

   ↓

spectrum cleaning / representation

   ↓

multi-spectrum + multi-adduct aggregation

   ↓

precursor/adduct/formula inference

   ↓

 ┌─────────────────────┬─────────────────────┐

 │                     │                     │

spectral retrieval   candidate retrieval   de novo generation

 │                     │                     │

 └───────────── candidate union ─────────────┘

                       ↓

            spectral / structural scoring

                       ↓

                 learned reranker

                       ↓

        canonicalize / deduplicate by InChIKey14

                       ↓

               calibrated Top-25 ranking

                       ↓

                 submission.csv

This is only a hypothesis to investigate.

No architecture receives authorization before the literature, EDA, validation, legal, and compute gates are complete.

18. MRR@25 design implications

The metric strongly rewards getting the correct answer high in the ranking:

rank 1  → 1.000

rank 2  → 0.500

rank 5  → 0.200

rank 10 → 0.100

rank 25 → 0.040

absent  → 0

Therefore our analysis must separate:

candidate recall — did the correct structure enter the candidate set?

from

reranking quality — once present, how high did we place it?

A reranker cannot recover a structure that candidate generation never produced.

For Class 3, database recall is intrinsically insufficient and generation becomes especially relevant.

Metric-aware work should therefore track:

candidate recall@25

candidate recall@100

top-1

top-5

top-10

MRR@25

conditional MRR given candidate presence

The competition's canonicalization to InChIKey14 also means outputs should be deduplicated at the connectivity level before ranking, so multiple tautomer/stereo representations do not waste candidate slots. 

19. Documentation layout

Recommended local structure:

CASMI/

│

├── README.md

│

├── notebooks/

│   ├── 00_Mission_Governance.ipynb

│   ├── 01_Legal_License_Policy.ipynb

│   ├── 02_Literature_Methods.ipynb

│   ├── 03_PRE_EDA.ipynb

│   ├── 04_Validation_Design.ipynb

│   ├── 05_Mechanics.ipynb

│   ├── 06_Baselines.ipynb

│   ├── 07_Model_Research.ipynb

│   ├── 08_DURING_EDA.ipynb

│   ├── 09_Validation_Stress.ipynb

│   └── 10_POST_EDA_Final.ipynb

│

├── docs/

│   ├── mission/

│   │   ├── MISSION_LOCK.md

│   │   ├── RESEARCH_QUESTIONS.md

│   │   └── SCOPE_BOUNDARIES.md

│   │

│   ├── governance/

│   │   ├── PSS_SRGF.md

│   │   ├── ADVANCEMENT_GATES.md

│   │   ├── HOLD_REGISTER.md

│   │   ├── DECISION_LOG.md

│   │   └── CHANGE_LOG.md

│   │

│   ├── legal/

│   │   ├── COMPETITION_RULES_AUDIT.md

│   │   ├── LICENSE_REGISTER.csv

│   │   ├── EXTERNAL_ASSET_REGISTER.csv

│   │   └── DATA_PROVENANCE_LEDGER.csv

│   │

│   ├── literature/

│   │   ├── LITERATURE_LEDGER.csv

│   │   ├── METHOD_COMPARISON.md

│   │   └── OPEN_QUESTIONS.md

│   │

│   ├── eda/

│   │   ├── PRE_EDA.md

│   │   ├── DURING_EDA.md

│   │   └── POST_EDA.md

│   │

│   ├── mechanics/

│   │   ├── PRE_MECHANICS.md

│   │   ├── DURING_MECHANICS.md

│   │   └── POST_MECHANICS.md

│   │

│   ├── experiments/

│   │   ├── EXPERIMENT_REGISTER.csv

│   │   ├── ABLATION_LEDGER.csv

│   │   ├── FAILURE_REGISTER.csv

│   │   └── RESULT_SUMMARIES/

│   │

│   └── final/

│       ├── REPRODUCIBILITY_MANIFEST.md

│       ├── MODEL_CARD.md

│       ├── SUBMISSION_AUDIT.md

│       └── FINAL_RESEARCH_REPORT.md

│

├── data/

│   ├── raw/

│   ├── external/

│   ├── interim/

│   └── processed/

│

├── src/

├── tests/

├── models/

├── outputs/

└── environment/

The notebook tells the scientific story.

The local documentation preserves the research history.

Both should reference each other through stable experiment, decision, hold, dataset, and asset IDs.

20. Notebook status header

Every major notebook should begin with something like:

## PSS Research Status

**Framework:** PSS-SRGF v1.x

**Project:** Enveda CASMI 2026

**Current Phase:** <phase>

**Mission Lock:** PASS / HOLD

**Legal / License Gate:** PASS / HOLD

**Dataset Gate:** PASS / HOLD

**Evidence Gate:** PASS / HOLD

**Validation Gate:** PASS / HOLD

**Compute Gate:** PASS / HOLD

**Documentation Sync:** PASS / HOLD

**Active Dataset Fingerprint:** <SHA-256>

**Active Environment Fingerprint:** <hash>

**Active Holds:** <IDs>

**Last Documentation Sync:** <UTC timestamp>

**Next Authorized Step:** <one explicit action>

That becomes the project's documentation heartbeat.

21. Experiment doctrine

Every material experiment should have three records.

PRE

experiment ID

research question

hypothesis

scientific rationale

literature basis

baseline

dataset/split

expected failure mode

success criterion

falsification criterion

compute estimate

license dependencies

DURING

actual configuration

environment

seed

runtime

resource usage

unexpected behavior

intermediate EDA

deviations

POST

result

uncertainty

comparison to baseline

failure analysis

limitations

whether hypothesis survived

whether adoption is justified

next action

No:

“Score went up, keep it.”

Instead:

What changed, why, where did it improve, where did it regress, and what evidence authorizes adoption?

22. First formal CASMI research sequence

When the project activates:

0.1  Mission Lock

0.2  PSS-SRGF adoption

0.3  Competition Rules Audit

0.4  Legal / License Audit

0.5  External Asset Register

0.6  Dataset Re-download

0.7  Dataset SHA-256 Freeze

0.8  Environment / Dependency Baseline

1.1  Literature Search Protocol

1.2  Literature Ledger

1.3  Method Taxonomy

1.4  External Evidence Challenge

1.5  Method Comparison

2.1  PRE-EDA Plan

2.2  Data Reality Audit

2.3  Leakage Audit

2.4  Domain-Shift Audit

2.5  Spectrum / Structure Relationship Audit

3.1  Validation Research

3.2  Novelty Proxy Design

3.3  Molecule-Level Split

3.4  Scaffold / Similarity Split

3.5  Instrument / Source Stress Splits

3.6  Metric Reproduction

4.1  PRE-Mechanics

4.2  Compute Benchmark

4.3  Storage / I/O Benchmark

4.4  Candidate DB Feasibility

4.5  9-Hour Runtime Budget

5.1  Baseline Authorization

5.2  Classical Retrieval Baseline

5.3  Formula Baseline

5.4  Candidate-Ranking Baseline

5.5  De Novo Baseline

6.x  Advanced capability research

7.x  DURING-EDA / Experimentation

8.x  Ablation / Adversarial / Novelty Stress

9.x  Kaggle offline runtime qualification

10.x POST-EDA / Final Freeze

No advanced architecture work before Validation Gate 3.x passes.

23. Immediate holds going into the new chat

HOLD — external datasets: no third-party dataset is authorized yet.

HOLD — pretrained models: no pretrained weights are authorized until code, weight, and training-data licenses are separately reviewed.

HOLD — structure databases: PubChem/COCONUT/MassBank-derived assets require provenance and licensing review.

HOLD — public leaderboard optimization: visible test and leaderboard are not considered sufficient scientific validation.

HOLD — final architecture: no model family has earned selection.

HOLD — heavy compute: CASMI training waits for the project sequencing described above.

24. Current PASS items

PASS — competition scope understood.

PASS — MRR@25 and InChIKey14 matching understood.

PASS — hidden novelty classes recognized.

PASS — notebook runtime/offline constraint recognized.

PASS — continuous-documentation doctrine established.

PASS — licensing is recognized as a first-order engineering constraint.

PASS — PSS-SRGF framework concept established.

25. First task for the new chat

The new chat should not start coding.

Its first assignment should be:

Perform CASMI Phase 0: establish the PSS-SRGF research framework, freeze the CASMI Mission Lock, build the Competition Rules Audit, create the Legal/License Register and External Asset Register, identify all currently plausible external data/model/software candidates, classify each as PASS/HOLD/REJECT based on primary-source licensing evidence, and create the first formal research roadmap. Do not authorize model implementation yet.

Then:

Phase 1 should perform a deep literature review of modern MS/MS molecular identification, formula inference, retrieval, representation learning, molecular fingerprint prediction, candidate ranking, and de novo molecular generation before selecting any modeling architecture.

That is where the new chat begins.

There are already signs the competition is evolving quickly — training data were changed after launch, host licensing clarifications are actively appearing, and new external-data questions are being answered in Kaggle discussions. I’d therefore treat the rules/licensing register as a living artifact, not a one-time review.

I also surfaced the GitHub connector for you. Once you connect it, it will be useful for directly inspecting repository licenses, release assets, dependency files, and model provenance during our legal/software audits instead of relying only on web snapshots.

And once this new thread is running, I can monitor the CASMI host announcements for rule changes, data revisions, licensing clarifications, or submission-policy changes and alert you when something material changes.

