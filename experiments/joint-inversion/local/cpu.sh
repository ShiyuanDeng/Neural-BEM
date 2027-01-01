#!/usr/bin/env bash
set -eu
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
export VECLIB_MAXIMUM_THREADS=1 BLIS_NUM_THREADS=1
driver="$1"
shift
exec taskset --cpu-list 6 python -u "experiments/joint-inversion/local/$driver" "$@"
