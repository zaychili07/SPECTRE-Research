set -euo pipefail
panel="$1"
work="$2/work"
heads="$2/predictions/r167.csv"
measured="spectre168/wide/$panel"
source spectre168/pools/env.sh
while ! test -s "$heads" || ! test -s "$work/index/fronts.json.gz"; do sleep 3; done
python spectre168/pools/prefetch.py core "$panel" --input "$work" --head "$heads"
while ! test -s "$measured/manifest.json" && ! test -s "$measured/index.json"; do
  missing=0
  for required in spectre168/pools/"$panel"/"$panel"*.npz; do
    test -s "$measured/$(basename "$required")" || missing=1
  done
  if test "$missing" = 0; then break; fi
  sleep 3
done
python spectre168/pools/prefetch.py augmented "$panel" --input "$work" --measured "$measured"
