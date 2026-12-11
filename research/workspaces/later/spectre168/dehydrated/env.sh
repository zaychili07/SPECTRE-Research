base168="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$base168/spectre167/projection/env.sh"
export PYTHONPATH="$base168/spectre168/dehydrated:$base168/spectre167/projection:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
