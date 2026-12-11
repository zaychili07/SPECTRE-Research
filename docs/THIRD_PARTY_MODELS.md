# Third-party model credits for the SPECTRE release

**Upstream attribution reference — checked 11 December 2026.**

See [the model catalog](../integrations/models.json), [official obtain/run references](../integrations/README.md), [paper citations](../citations.bib), and [upstream license notices](../licenses/README.md).

This document credits upstream research and distinguishes it from Isaiah Washington's SPECTRE contribution. A model's appearance here does not establish that its checkpoint was executed before handoff. The archive manifest and dated run evidence determine that history.

SPECTRE's original candidate-generation logic, mathematical analysis, experimental protocols, and orchestration should be described separately from upstream neural architectures, trained weights, public simulations, and software. Attribution does not transfer authorship. Neither a personal message permitting use nor an MIT license establishes that an upstream method is original SPECTRE work.

This reference catalog includes upstream license notices, model metadata, citations, and official obtain/run links. It includes no upstream model implementation, weights, simulation shards, or training datasets.

## 1. What the archive evidence currently supports

The project archive provenance manifest controls the chronology below. Current upstream documentation is used to verify attribution and license information, not to infer historical execution.

| Model | Evidence currently reported from the SPECTRE archive | Appropriate release description |
|---|---|---|
| ICEBERG | R162 used 48 public deprotonated simulation shards; R162B designed a reuse protocol. | Upstream simulation data used in an original SPECTRE analysis. This alone does not prove SPECTRE ran or trained the upstream network. |
| GLACIER | Named as an optional route in R162; also listed in the later expanded mathematics document. | Optional external model; no pre-handoff execution claim without run evidence. |
| MIST | The 3 November first-learned-layer design treats MIST as a future reference and does not select a pretrained checkpoint. The later expanded document lists MIST. The user explicitly requests retaining its credit. | Retain a clearly attributed reference/integration entry; do not turn the earlier plan into a completed training result. |
| MIST-CF | Reviewed as prior art in chemistry notes. | Cite separately from MIST: chemical-formula prediction is a different model and task. |
| DreaMS | Future reference in the 3 November design. Also an upstream feature dependency in the current MS-AGG artifact instructions. | Cite as prior art or an indirect dependency only when the relevant feature path was used. |
| JESTR | R170 cites it as a hard-negative precedent. The later expanded document lists it among the scores aggregated by MS-AGG. | Distinguish mathematical precedent, indirect score dependency, and directly executed model. |
| FLARE, MS-AGG, FIORA | Listed as upstream models/judges in the 10 December expanded mathematics document. | A separate attributed integration/reference area is appropriate; the later list does not prove pre-handoff execution. |

The release retains original SPECTRE material and clearly credited outside-model references. External model research is not represented as original SPECTRE research.

## 2. MIST and the augmented variants

**Original research authors:** Samuel Goldman, Jeremy Wohlwend, Martin Stražar, Guy Haroush, Ramnik J. Xavier, and Connor W. Coley.

**Paper:** *Annotating metabolite mass spectra with domain-inspired chemical formula transformers*. Nature Machine Intelligence 5, 965–979 (2023). [DOI: 10.1038/s42256-023-00708-3](https://doi.org/10.1038/s42256-023-00708-3).

**Upstreams:**

- [Original implementation](https://github.com/samgoldman97/mist), observed branch `main_v2`.
- [Improved implementation](https://github.com/coleygroup/MIST), observed branch `main`.
- [Improved implementation's NOTICE](https://github.com/coleygroup/MIST/blob/main/NOTICE.md) and [CITATION.cff](https://github.com/coleygroup/MIST/blob/main/CITATION.cff).

**License:** Both inspected code licenses are MIT, with copyright (c) 2022 Samuel Goldman. The improved repository's NOTICE separately identifies its current dataset/model downloads as MIT and points to [Zenodo record 24964821](https://zenodo.org/records/24964821). The original repository explicitly says it cannot redistribute the CSI2022 dataset; that statement should not be erased by a blanket claim that all related datasets are MIT.

**Variant identity matters:** Current improved MIST recipes include `msg-noaug`, `msg-aug`, `canopus-noaug`, and `canopus-aug`. The documented checkpoint filenames are respectively `mist_msg_noaug.ckpt`, `mist_msg_aug.ckpt`, `mist_canopus_noaug.ckpt`, and `mist_canopus_aug.ckpt`. “MIST-aug” should be identified as an upstream augmented-training variant, with its actual recipe and checkpoint hash. The label alone is insufficient to identify it.

The current improved NOTICE also attributes optional GLACIER-derived generation code to `coleygroup/ms-pred`. Where that path was used, preserve the additional upstream credit.

**Release approach:** Link the appropriate upstream, cite the original paper, and record the archived commit, recipe, and checkpoint source. Do not substitute today's improved repository for a historical original-MIST dependency.

## 3. ICEBERG and GLACIER

Both are implemented in [coleygroup/ms-pred](https://github.com/coleygroup/ms-pred). The inspected [code license](https://github.com/coleygroup/ms-pred/blob/main/LICENSE) is MIT, copyright (c) 2023 Samuel Goldman.

### ICEBERG version-specific credit

**ICEBERG 1.0:** Samuel Goldman, Janet Li, and Connor W. Coley. *Generating Molecular Fragmentation Graphs with Autoregressive Neural Networks*. Analytical Chemistry 96(8), 3419–3428 (2024). [DOI: 10.1021/acs.analchem.3c04654](https://doi.org/10.1021/acs.analchem.3c04654).

**ICEBERG 2.0 / current 2.1 reference:** Runzhong Wang, Mrunali Manjrekar, Babak Mahjour, Julian Avila-Pacheco, Joules Provenzano, Erin E. Reynolds, Magdalena Lederbauer, Eivgeni Mashin, Samuel Goldman, Mingxun Wang, Jing-Ke Weng, Desirée L. Plata, Clary B. Clish, and Connor W. Coley. *Neural spectral prediction for structure annotation with tandem mass spectrometry*. Nature Methods, published 9 December 2026. [DOI: 10.1038/s41592-026-03376-4](https://doi.org/10.1038/s41592-026-03376-4).

The earlier preprint is *Neural Spectral Prediction for Structure Elucidation with Tandem Mass Spectrometry*, [bioRxiv 2025.05.28.656653](https://www.biorxiv.org/content/early/2025/06/01/2025.05.28.656653). Use the citation associated with the actual model/shard release; the newest article's publication date does not date SPECTRE's earlier experiment.

The current repository distinguishes `iceberg_1.0`, `iceberg_2.0`, and current main/2.1. A legacy public simulation bundle may require both model credit and a separate dataset-release attribution.

### GLACIER credit

**Authors:** Rui-Xi Wang, Runzhong Wang, and Connor W. Coley.

**Paper:** *GLACIER: Rethinking Mass Spectrum Prediction as an Object Detection Problem*. [arXiv:2606.29161](https://arxiv.org/abs/2606.29161) (2026). The current repository also cites the work as NeurIPS 2026.

### Asset conditions

The official ms-pred README distinguishes open MassSpecGym-trained ICEBERG/GLACIER weights from NIST-trained pretrained weights for which it requests proof of a NIST license. Its code's MIT license is not evidence that every NIST dataset or every separately delivered asset can be redistributed.

For SPECTRE's reused simulation shards, retain the actual source record, release version, filename/hash, and stated dataset terms. The software license does not establish the license of an unidentified simulation archive. This release can credit and document the analysis while leaving the large assets at their original host.

## 4. FLARE

**Paper authors:** Yan Zhou Chen, Blake Rushing, and Soha Hassoun.

**Paper:** *FLARE: Fine-grained Learning for Alignment of spectra-molecule REpresentation Enhances Metabolite Annotation*. bioRxiv (2026). [DOI: 10.64898/2026.01.27.702086](https://doi.org/10.64898/2026.01.27.702086).

**Official upstream:** [HassounLab/FLARE on Hugging Face](https://huggingface.co/spaces/HassounLab/FLARE). The lab's [official research page](https://www.cs.tufts.edu/~soha/) links to this implementation. The similarly named GitHub route was not accessible during this audit; use the verified Hugging Face URL.

**License:** The inspected [LICENSE](https://huggingface.co/spaces/HassounLab/FLARE/blob/main/LICENSE) contains MIT terms and copyright (c) 2026 Yan Zhou Chen and Soha Hassoun. The current [README](https://huggingface.co/spaces/HassounLab/FLARE/blob/main/README.md) explicitly applies MIT to FLARE source and pretrained checkpoints distributed in that repository, while retaining separate terms for outside materials.

**Citation correction:** Older indexed README text contained a provisional 2025, two-author BibTeX. The current paper and live README identify the three authors above. The software copyright holders and research-paper author list are different attribution fields.

**Release approach:** Credit FLARE as an external fine-grained spectrum/molecule scorer. Pin the actual repository revision and `flare.ckpt` source if used. Also credit MIST subformula tooling and other dependencies when those components were actually invoked.

## 5. MS-AGG

**Upstream:** [HassounLab/MS-AGG](https://github.com/HassounLab/MS-AGG).

**Research author metadata:** Yinkai Wang, Yan Zhou Chen, and Soha Hassoun; *MS-AGG: Learning to Aggregate Tandem Mass Spectrometry Annotation Scores and Features for Improved Molecular Retrieval*, [arXiv:2611.40614](https://arxiv.org/abs/2611.40614) (2026).

**Verification qualification:** The official source repository and license were read directly. The arXiv canonical endpoints were not retrievable in this session. The manuscript title/author metadata was corroborated through indexed copies of the original manuscript, but should be checked against an archived title page or the canonical paper when the canonical manuscript becomes available. No technical or performance claim in this catalog depends on those copies.

**Code license:** [MIT](https://github.com/HassounLab/MS-AGG/blob/main/LICENSE), copyright (c) 2026 MS-AGG contributors. A recalled personal permission from Professor Hassoun is not a replacement for the actual license or for citation of the work.

**Dependencies and assets:** The official [annotation-score guide](https://github.com/HassounLab/MS-AGG/blob/main/docs/ANNOTATION_SCORES.md) describes JESTR, FLARE, and ICEBERG adapters. Its [artifact guide](https://github.com/HassounLab/MS-AGG/blob/main/docs/ARTIFACTS.md) documents separately distributed fingerprint/ranker weights and points to DreaMS weights on Zenodo. The source license alone does not establish terms for every external checkpoint or feature array. The [manuscript map](https://github.com/HassounLab/MS-AGG/blob/main/docs/MANUSCRIPT_MAP.md) explicitly notes that complete reproduction needs separately versioned artifacts.

**Release approach:** Describe any SPECTRE wrapper or combination experiments as integration work. The learned aggregation method, provided rankers, and feature-generation models retain upstream authorship. Do not assume that a score supplied by MS-AGG proves SPECTRE separately executed each constituent model.

## 6. JESTR

**Journal authors:** Apurva Kalia, Yan Zhou Chen, Dilip Krishnan, and Soha Hassoun.

**Paper:** *JESTR: Joint Embedding Space Technique for Ranking candidate molecules for the annotation of untargeted metabolomics data*. Bioinformatics 41(7), btaf354 (2025). [DOI: 10.1093/bioinformatics/btaf354](https://doi.org/10.1093/bioinformatics/btaf354).

**Upstream:** [HassounLab/JESTR1](https://github.com/HassounLab/JESTR1). Its [MIT license](https://github.com/HassounLab/JESTR1/blob/main/LICENSE) is copyright (c) 2024 Hassoun Lab: Computational Systems + Synthetic Biology.

The [README](https://github.com/HassounLab/JESTR1/blob/main/README.md) provides NPLIB1 and MassSpecGym model-weight locations and notes that other datasets cannot be publicly released under their agreements. No separate all-assets license was established by this audit; keep checkpoints tied to their actual upstream release.

**Citation correction:** The older arXiv listing has a different author list. For the published journal work, include Yan Zhou Chen.

**Release approach:** Credit the contrastive/joint-embedding method when used as precedent, and separately record any directly executed checkpoint or cached score dependency.

## 7. FIORA

**Authors:** Yannek Nowatzky, Francesco Friedrich Russo, Jan Lisec, Alexander Kister, Knut Reinert, Thilo Muth, and Philipp Benner.

**Paper:** *FIORA: Local neighborhood-based prediction of compound mass spectra from single fragmentation events*. Nature Communications 16, 2298 (2025). [DOI: 10.1038/s41467-025-57422-4](https://doi.org/10.1038/s41467-025-57422-4).

**Upstream:** [BAMeScience/fiora](https://github.com/BAMeScience/fiora); the paper also archives code at [Zenodo DOI 10.5281/zenodo.14651773](https://doi.org/10.5281/zenodo.14651773).

**License:** [MIT](https://github.com/BAMeScience/fiora/blob/main/LICENSE), copyright (c) 2022 Yannek Nowatzky, Bundesanstalt für Materialforschung und -prüfung (BAM). The current README identifies default packaged models as open-source and places them under `fiora/resources/models`; the paper's code-availability statement includes open-source weights. This should not be generalized to the commercial NIST'17 training library discussed in the paper.

The R package `fioRa` is a separate wrapper maintained by Jan Lisec. Do not cite that wrapper as the origin of the Python FIORA model unless the wrapper was also used.

**Release approach:** Credit FIORA's forward spectral prediction. If SPECTRE uses predictions within its own formula-reranking procedure, distinguish that wrapper from FIORA's model architecture and weights.

## 8. Additional prior art: MIST-CF and DreaMS

### MIST-CF

Samuel Goldman, Jiayi Xin, Joules Provenzano, and Connor W. Coley. *MIST-CF: Chemical Formula Inference from Tandem Mass Spectra*. Journal of Chemical Information and Modeling 64(7), 2421–2431 (2024; online 19 September 2023). [DOI: 10.1021/acs.jcim.3c01082](https://doi.org/10.1021/acs.jcim.3c01082).

[Official repository](https://github.com/samgoldman97/mist-cf); inspected [MIT license](https://github.com/samgoldman97/mist-cf/blob/main/LICENSE), copyright (c) 2023 Sam Goldman. The paper states that the optional NIST subset requires a license and cannot be shared publicly. It ranks formulas and adducts; it must not be conflated with MIST fingerprint prediction.

### DreaMS

Roman Bushuiev, Anton Bushuiev, Raman Samusevich, Corinna Brungs, Josef Sivic, and Tomáš Pluskal. *Self-supervised learning of molecular representations from millions of tandem mass spectra using DreaMS*. Nature Biotechnology 44, 630–640 (2026; online 23 May 2025). [DOI: 10.1038/s41587-025-02663-3](https://doi.org/10.1038/s41587-025-02663-3).

[Official repository](https://github.com/pluskal-lab/DreaMS); inspected [MIT code license](https://github.com/pluskal-lab/DreaMS/blob/main/LICENSE), copyright (c) 2024 Roman Bushuiev.

**Important asset distinction:** The [exact Zenodo record referenced by MS-AGG](https://zenodo.org/records/10997887), containing `embedding_model.ckpt` and `ssl_model.ckpt`, is labeled **CC BY 4.0**. The author's separate [Hugging Face model card](https://huggingface.co/roman-bushuiev/DreaMS) is labeled MIT. Preserve the terms of the exact asset source used; do not silently replace one source's license with another's.

## 9. Fields to retain with each actual integration

Keep the following in the release's provenance manifest:

1. Upstream repository and exact commit or archived release.
2. Role: prior-art citation, planned integration, reused predictions, direct inference, fine-tuning, or training.
3. Original paper and complete verified author list.
4. Checkpoint/simulation/data source URL, filename, version, and SHA-256 if the file is present locally.
5. License for code, weights, and data separately.
6. Original SPECTRE wrapper/protocol files and their dated archive evidence.
7. Any local modifications, with retained upstream notices for copied or adapted portions.

Link-only integrations and citation records can be included now without vendoring source or weights. Upstream installation and asset downloads should remain optional and use the authors' official locations. Exact model versions and historical execution claims remain controlled by the archive evidence, not by today's upstream documentation.


