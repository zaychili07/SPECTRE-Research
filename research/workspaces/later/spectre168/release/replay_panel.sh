#!/usr/bin/env bash
# Use the two earlier development panels in a disposable clone of the verified research workspace.
set -eo pipefail
panel=${1:?Supply AP or AQ}
case "$panel" in
    AP) work=spectre166/panel; heads=spectre167/adduct/orders/internal/strong.csv ;;
    AQ) work=spectre166/external/full_panel; heads=spectre167/adduct/orders/external/strong.csv ;;
    *) echo 'This development replay accepts AP or AQ.' >&2; exit 2 ;;
esac
mask=$work/masked.parquet
study=spectre168
if ! test -f "$work/fp/index.json"; then
    (source "$study/pools/env.sh" && python "$study/eval/fingerprint_cache.py" "$mask" "$work/fp")
fi
(source "$study/pools/env.sh" && python "$study/pools/build.py" "$panel")
(source "$study/wide/env.sh" && python "$study/wide/apply_wide.py" --masked "$mask" --baseline "$heads" --fp-cache "$work/fp" --output "$study/wide/$panel")
(source "$study/pools/env.sh" && python "$study/pools/augment.py" "$panel")
for variant in core augmented; do
    extra=()
    sub=''
    if [ "$variant" = augmented ]; then extra+=(--augmented); sub='augmented/'; fi
    (source "$study/contrast/env.sh" && python "$study/contrast/extract.py" --mask "$mask" --pool "$study/pools/$sub$panel" --out "$study/contrast/$sub$panel" --cache "$study/contrast/cache/$panel" --workers 1)
    (source "$study/dehydrated/env.sh" && python "$study/dehydrated/export.py" "$panel" "${extra[@]}" && python "$study/dehydrated/ranking.py" "$panel" "${extra[@]}")
done
(source "$study/wide/env.sh" && python "$study/wide/slates.py" --masked "$mask" --cache "$work/fp" --slates "$study/pools/augmented/$panel" --output "$study/wide/slates/$panel")
