# SPECTRE R168 secondary evidence

The five-route model is a preregistered scientific comparison. The separately registered primary controls the submission gate. AR reopens a historical transfer panel. AS and AT are distinct external cohorts with separate denominators. The source and fitting receipts describe the acquisition campaign, the independently checked training records and the known limitations of older coefficients.

## Reproduce the result

Extract `archive_secondary.py` next to this ZIP. In an environment with Python, NumPy, pandas, PyArrow and RDKit, run `python archive_secondary.py verify SPECTRE_R168_five_route_secondary.zip`. The original recording used Python 3.12, NumPy 2.3.5, pandas 2.2.3, PyArrow 26.0.0 and RDKit 2026.03.3. Verification requires no network. It prints the archive digest, member count, panel scores and independently recovered stage counts. Compare the digest with the adjacent JSON receipt.

Each panel contains the original compressed per-query feature arrays, masked spectra, answer records for the evaluated cases, and three final prediction files. `sm` is the original candidate SMILES. `key` is the organizer-normalized connectivity. `augmented` tags candidates in the earlier augmented slate; its size may exceed 280. `rank` contains the five source ranks with zero for absence. `head_rank` is the frozen R167 prior within the incumbent predictions. The verifier reconstructs all 25 selected slots directly from the features and frozen coefficients, reads target membership from the candidate structures, confirms the rank-one and top-25 counts and replays the organizer score and paired intervals. The original feature-file and order hashes bind these records to the sealed predictions.

The acquisition data are from [Enveda-180](https://doi.org/10.5281/zenodo.21346580), by Christoph A. Krettler and coauthors, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The masked representation renames identifiers and normalizes fragment intensity. Additional release and attribution details appear under `selection`.
