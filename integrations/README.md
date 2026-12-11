# External model references and credits

This is an attribution and integration-reference catalog. It records upstream authors, publications, source licenses, asset terms, and official instructions for obtaining and running the models. It does not bundle their implementation or pretrained weights, install them automatically, or claim to reproduce their published performance.

The project archive confirms reuse of public ICEBERG simulation shards at R162. MIST is explicitly retained as an external model documented in later SPECTRE work and requested by the project author. GLACIER, FLARE, MS-AGG, JESTR, and FIORA retain their documented roles and chronology. MIST-CF and DreaMS are credited as prior art or conditional dependencies.

**2 December 2026 is the recovered archive boundary, not a verified handoff date.** The actual handoff date remains unestablished. A model's presence in this catalog does not establish execution before either boundary.

## Contents

- [models.json](models.json): authors, papers, official obtain/run links, code and asset terms, use confidence, and current inspected upstream revisions.
- [Third-party model notes](../docs/THIRD_PARTY_MODELS.md): model identities and attribution details.
- [Citations](../citations.bib): machine-readable paper references.
- [Upstream license notices](../licenses/README.md): inspected license texts.

Unverified historical checkpoints remain `"checkpoint_used": null`, and unverified historical revisions remain `"commit_used": null`. Current inspected upstream commits are stored separately. A license-file Git blob SHA identifies that file's contents, not the repository commit.

## Using an upstream model

Follow the model's official obtain/run links. Match the model version, preprocessing, expected input format, environment, and checkpoint together. Record the source URL, filename, version, and SHA-256 of any asset selected for a new experiment. A modern download should not overwrite unknown historical provenance.

Original SPECTRE integration and analysis remain distinct from upstream research. Public simulations should be credited to both the generator and the dataset release. Cached scores passed to an aggregator do not by themselves prove that SPECTRE directly executed every constituent network.

## Asset terms

The model catalog separates code from weights and datasets. FLARE explicitly licenses the source and checkpoints in its official repository under MIT. The improved MIST NOTICE identifies its linked releases. The DreaMS Zenodo checkpoint record referenced by MS-AGG is CC BY 4.0, while DreaMS source is MIT. NIST-related materials and unidentified historical simulation bundles require their own source-specific terms.
