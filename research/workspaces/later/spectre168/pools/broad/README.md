# Five-route structural ranking

This explicitly secondary R168 model takes the original R167 top 25, the augmented 280-candidate pool and the full union of five top-1,000 mass-compatible PubChem lists. The sealed model was fitted on AP and AQ after testing transfer in both directions with held-panel target chemistries removed from training. It may rank original candidates and previously excluded molecules anywhere in the top 25.

For a fresh mask with R167 and R168 slates available, run from the project root. Replace AS and the mask directory together when using a different panel.

```bash
source spectre168/pools/broad/env.sh
python spectre168/pools/broad/extract.py AS --input spectre168/eval/fresh/work --workers 2
python spectre168/pools/broad/rank.py AS --input spectre168/eval/fresh/work
```

Linux distributions with the included compatible shared library can run inference directly. On a different architecture, use `g++ -O3 -std=c++17 -fPIC -shared spectre168/pools/broad/bridge.cpp -o spectre168/pools/broad/bridge.so`, record the new compiled hash, and retain the source hash from the secondary commitment. Inference reads the masked scans, the old projected CID streams, the measured-reference streams and the compact 280 slate. No answer file is read in inference. The precommitted result is `AS/orders/selected.csv`. Its adjacent `commitment.json` binds the ranker and predictions. The optional `wide_proposals.json.gz` retains up to 50 candidates from outside the compact pool per molecule. Its `union_rank` is one-based.

The ranker uses an original-rank log prior and adds coefficients for forward projections, measured-only rank, minimum agreement, and directly observed structural evidence. Product-ion features come from breaking each nonring single bond, assigning positive and negative sides around a ±0.043-Da mass offset, and comparing to rivals of the same formula. `policy.json` contains the exact coefficients and the opposite-panel development results. `protocol.json`, `ranking_protocol.json`, and `secondary_prelock.json` specify the experimental commitments. Historical AP/AQ coverage is in each panel's `development_coverage.json`. The primary R168 model and submission threshold are independently controlled.
