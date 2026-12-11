# SPECTRE R170 | Can the correct molecule beat its strongest rival?

**R168 remains the ranking baseline. R170 is frozen as a failed development experiment.** Across 96 historical ordinary Enveda molecules, R170 changed mean MRR@25 by **−0.02540**. A paired molecule bootstrap stratified by panel gave a 95% interval of **−0.04903 to −0.00554**. The fresh panel remained unopened. No Kaggle submission was made.

## Why this experiment was worth running

On the last fresh panel, AU, the R168 wider ranker placed 16 of 48 correct molecules in the top 25. Ten additional answers were already in the candidate pool. Moving all ten to rank 21 would add at most 10/(48 × 21) = 0.00992 MRR. Moving three previously missed answers to first would add 0.06250. A method targeting a substantial gain has to correct the early ranks, recover new candidates and rank them near the front, or do both.

R170 searched the precursor-compatible catalogue before the old cutoff, proposed up to 256 distinct additional identities per molecule and let direct fragment comparisons affect first place. It learned from real measured spectra, using same-formula, nearby-mass and fingerprint-similar rivals. Published joint-embedding work provided a precedent for selecting difficult negatives. [JESTR, *Bioinformatics*, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12233093/)

## Development results

Each panel contributed 48 equally weighted molecules. The primary fusion was fitted on the opposite panel. We verified the exported top-25 SMILES predictions with the organizer metric for all 14 panel–method combinations.

| Development panel | R168 wider MRR@25 | R170 MRR@25 | Paired change | First places | Top-three hits | Top-25 hits | Correct identities in candidate pool |
|---|---:|---:|---:|---:|---:|---:|---:|
| AP | 0.51582 | 0.47232 | −0.04349 | 19 → 16 | 28 → 26 | 42 → 42 | 46 → 46 |
| AQ | 0.25503 | 0.24772 | −0.00731 | 9 → 8 | 13 → 14 | 21 → 21 | 33 → 33 |
| AQ water-loss-only subset, 25 molecules | 0.10067 | 0.09705 | −0.00362 | 2 → 2 | 2 → 2 | 5 → 5 | 13 → 13 |

Before scoring the primary, we specified a development screen of +0.0500 average MRR over the stronger parent, a gain of at least +0.0250 on AQ, no decline on AP, and more first places or top-three results in aggregate. This working standard for substantial improvement is separate from the user’s threshold of 0.50000 on a **fresh ordinary Enveda** panel.

## Where the mathematics failed

**Retrieval.** The three spectral routes added 12,288 identities per panel, counted as query–candidate pairs. They recovered zero additional correct answers. Continuing the five old retrieval routes at the same extra-candidate budget recovered two, one per panel. They finished at ranks 212 and 238. For all 17 answers the old pool missed, we independently verified an exact identity in the original compatible catalog. For the verified catalog identifiers, taking the best of the three spectral routes for each answer after seeing the label yielded a median rank of 5,028 among previously excluded candidates. This audit did not enumerate every alternative catalog identifier for the same molecule. The closest verified identifier ranked 191st on a route with 128 reserved places. The fixed-size, wider-size and legacy-continuation variants all produced the same primary reciprocal ranks.

**Distinguishing similar structures.** On 26 held-out water-loss reference observations with 1,000 nearby-mass candidates each, the learned spectral embedding scored 0.28628 MRR@25 against 0.02702 with adduct-preserving shuffled spectra. But on 62 AP/AQ cases in which the answer was already in the older top 25 and matched scan controls were available, the embedding beat the highest-ranked wrong candidate 28 times with authentic spectra. Swapping in suitably matched spectra from another molecule also produced 28 wins. The reference test detected chemical signal. The production-style comparison showed how little of that signal distinguished these particular rivals.

**First-place decisions.** The combined score displaced three correct leaders on AP and one on AQ. It gained no first places. In all three AP losses, the direct fragment comparison favored the correct incumbent, but the separate measured-reference term outweighed it. In the AQ failure, the direct comparison and the other terms favored the wrong challenger. The direct-comparison-only development diagnostic did gain one first on each panel, with MRR gains of +0.00654 and +0.01360. It did not meet the material-gain screen.

**Admission handicap.** The primary used five nonnegative fitted coefficients with a fixed log-rank prior. Candidates already admitted by R168 started at their old rank. I assigned every new candidate an initial prior equivalent to rank 251. Actual new entrants peaked at rank 46 on AP and 27 on AQ. Even giving an entrant the largest measured update observed anywhere in its own query would have allowed a top-25 placement in only one of the 96 cases, and a top-three placement in none. This limits conclusions about how a less restrictive admission rule would perform. The zero additional correct identities in the new spectral pools is a separate, directly observed result.

## Where to invest next

Test the information carried by the **water-loss precursor** itself. The frozen reference bank contains 193 positive-mode reference structures measured with both an intact protonated precursor and a water-loss precursor at a matching nominal collision energy. Of those, 151 have pairs at two or more energies. Only five negative-mode structures have a corresponding match.

Use those paired observations during training to learn which product ions change when the precursor loses water. Give the scorer only the water-loss spectrum at evaluation. Require it to distinguish an unseen reference structure from the highest-ranked wrong candidates produced by the actual R168 retrieval pipeline. Measure the same duels after swapping in another molecule’s spectrum matched on adduct, instrument and collision energy. Keep retrieval membership and the number of corrected and displaced firsts visible. The paired data establish feasibility. Whether they produce new ranking information remains open.

The replay kit contains the frozen primary, fitted weights, held-reference checks, per-molecule development ranks, audit scripts and 14 top-25 CSVs. It refits both policies and verifies all 672 molecule-level results with Python, NumPy and SciPy.
