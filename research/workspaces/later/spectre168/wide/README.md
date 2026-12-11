# R168 measured-neighbor catalog scoring

This branch scores all PubChem CIDs admitted by the frozen precursor windows. The reference bank consists of 65,627 real July Enveda spectra from 14,434 molecules in the earlier approved training partition, including 797 measured water-loss spectra from 259 molecules. Evaluation identities never enter reference construction. The scorer reads nine experimental fields and the candidate structures. Supplier annotations and accessions do not enter the score.

Each query scan supplies three sparse spectral signatures: physical product masses, losses from its measured precursor ion, and losses relative to the neutral precursor using its declared adduct. Peaks are split between adjacent 0.05-Da bins and weighted by reference inverse frequency. A donor match rewards agreement in both product and loss channels. Similarity is compared across distinct donor molecules under compatible polarity, collision energy and adduct. The retrieved donors supply two kinds of structural evidence: similarity between the candidate Morgan fingerprint and each donor fingerprint, and the logarithmic change in structural-bit odds compared with the full training bank. Every direct-window CID receives the same measured-evidence test. The combined broad order also includes the earlier R167 forward/reverse spectral projection and observed mass residual.

In the separate protected-admission control, a water-loss query can admit as many as three new structures at evidence-supported ranks. Each entry displaces a molecule from the bottom of the original R167 list. Surviving incumbents are reordered with the weaker head evidence. Measurements without water loss retain their complete R167 order.

On the earlier 48-molecule external development panel (AQ), this control raised MRR@25 from 0.20216 to 0.21524, preserved all 18 prior hits and added one at second place. Internal AP stayed at 0.37770. The admission rule was fixed after those development observations and before receiving AR or new confirmation scores. The always-active arms, including regressions, are in development.json. Development improvements must be assessed independently on separately sealed molecules.

To run this incremental experiment with the existing R167 installation, use the real masked molecule spectra, its R167 head and the lossless direct-window catalog fingerprint cache.

```bash
source spectre168/wide/env.sh
python spectre168/wide/apply_wide.py --masked panel/masked.parquet --baseline panel/r167.csv --fp-cache panel/fp --output results/wide
```

The final protected ordering is `results/wide/admission.csv`. Each case NPZ stores its top-1,000 measured-only and combined CID orders, exact sorted all-CID score arrays and continuous incumbent scores. To align every candidate of an arbitrary supplied slate with the complete catalog, use `slates.py --masked panel/masked.parquet --cache panel/fp --slates candidate_npz_folder --output results/slate_evidence`. The output includes modeled scores, catalog ranks, analog support, forward/reverse projection evidence, and donor quality.

The included shared library implements population count on 1,024-bit Morgan fingerprints. Build on compatible 64-bit Linux if needed with `g++ -O3 -mpopcnt -fPIC -shared near.cpp -o near.so`. The release lock contains the hash of the original binary.
