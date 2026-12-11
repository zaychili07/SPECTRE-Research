# SPECTRE R168 evaluation

R167's policy, scoring limit and sources are pinned in `R167_frozen_limits.json`. The original 48-molecule AR panel was previously fresh and is now an examined historical transfer panel. AP and AQ are older development panels. AS is the new primary external panel; AT is the small comparator from the original holdout stratum. Counts and scores for these cohorts stay separate. The submission threshold is 0.50000 MRR@25 on AS.

The AS selection changes the historical connectivity hash stratum. Each primary candidate was eligible under the older hash assignment for training. Actual chemical identities, scan copies, fitted and donor archives and supervised candidate rosters are screened. Unpublished per-identity provenance for coefficient-only ancestors remains uncertain. The source protocol and selection receipts give the scope.

From the matched prior research environment, run `python spectre168/eval/freeze.py` to recheck the parent. `fingerprint_cache.py` warms spectral-data-independent catalog fingerprints from the anonymous precursor superset, and `baseline.py AS` or `AT` generates the prior R167 rankings from each selected mask. The new ranker must use masked inputs only. Its implementation, parameters and eligible domain are registered before opening new outcomes with `register.py`.

Use `judge.py seal` to bind original mask, R167 baseline, complete challenger top-25 CSVs, scored candidate pools and immutable method files. Its printed SHA-256 is the input to `judge.py grade`. The judge verifies every committed file and validates exactly 25 unique organizer identities per molecule. It then opens the selected answer file, calculates direct ranks, independently runs the organizer scorer and reports reachability, firsts, top-25 hits, conditional mean reciprocal rank and paired intervals by physical adduct group. `coverage_after.py` runs only after the official scorecard and verifies source containment against the actual catalog query blocks.

Only the evaluated AS/AT masks, split metadata, predictions, ranks and selected truth/provenance are needed after grading. Do not publish unused reserve nominations or any raw source working cache. The earlier R166/R167 artifacts supply the reusable model and archive dependencies.

## Reproduce the archived scores

From the extracted archive, run `python methods/archive.py verify /path/to/SPECTRE_R168_fresh_Enveda_confirmation.zip` in Python with NumPy, pandas and RDKit. This step uses the archive alone. It checks every member, executes the included organizer metric, reproduces the per-molecule ranks using the selected answers, rechecks the scored-pool union and regenerates the paired intervals. Each panel has a public source attribution and provenance for its scored queries. A supplied source-block witness identifies a concrete matching structure and its position in the original encoded query. The full PubChem catalog and the historical inference runtime are external dependencies for replaying a source-block witness or retraining.

The five-route, one-cut model has separate preregistration, predictions, scorecards and verification. Its results provide an independent scientific comparison. Only the single registered R168 conditional model on AS can meet the agreed submission threshold in this experiment.
