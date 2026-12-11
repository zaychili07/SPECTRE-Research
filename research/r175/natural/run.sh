#!/bin/sh
set -eu
project=${SPECTRE_PROJECT:-/workspace/scratch/55dc287f2409}
export SPECTRE_PROJECT="$project"
export PYTHONPATH="/tmp/r162deps:$project/spectre163:$project/spectre162:$project/spectre170/champion:$project/spectre170/champion/replay:$project/spectre148/src:$project/spectre148/kit:$project/spectre148/prior147/reference"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")"
python np_study.py project
python controls.py
python mass_control.py
python exposure.py
python commercial_control.py
python verify_np.py
