source spectre167/confirmation/env.sh
source spectre166/external/env.sh
export PYTHONPATH="$PWD/spectre166/external:$PWD/spectre167/next_holdout:$PWD/spectre165/fresh:$PYTHONPATH:$PWD/spectre163"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
