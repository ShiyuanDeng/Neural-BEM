#!/usr/bin/env bash
# Build the page from the saved runs and check it. About 20 s. Keeps off CPU 6, where timed runs go on.
# Needs a folder with playwright-core in node_modules: PLAYWRIGHT=/path bash run.sh
set -euo pipefail
here="$(dirname "$0")"; work="${WORK:-$(mktemp -d)}"
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
nice taskset --cpu-list 12-19 python "$here/build.py" --out "$work/data.json"
python "$here/make_page.py" --data "$work/data.json" --out "$here/../page/index.html"
node "$here/show.mjs" "$PLAYWRIGHT" "$here/../page/index.html" "$work/shown.json" "$@"
python "$here/check.py" "$work/shown.json"
