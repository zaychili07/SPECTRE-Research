set -eo pipefail
tag="$1"
work="$2"
base=spectre168/pools/broad
source "$base/env.sh"
until test -s "spectre168/pools/augmented/$tag/manifest.json"; do sleep 4; done
mkdir -p "$base/$tag"
exec 9>"$base/.fresh-compute.lock"
flock 9
until test -s "$base/$tag/manifest.json"; do
  until awk '/MemAvailable/ {exit ($2 < 2752512)}' /proc/meminfo; do sleep 6; done
  if compgen -G "$base/$tag/$tag*.npz" > /dev/null; then
    python "$base/resume.py" "$tag" --checkpoint
    run="$base/resume.py"
  else
    run="$base/extract.py"
  fi
  rc=0
  python "$base/guard.py" python "$run" "$tag" --input "$work" --workers 2 || rc=$?
  if test "$rc" != 0 && test "$rc" != 75; then exit "$rc"; fi
  if test "$rc" = 75; then sleep 12; fi
done
python "$base/rank.py" "$tag" --input "$work"
