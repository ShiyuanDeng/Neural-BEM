#!/usr/bin/env bash
# Build the page from the saved runs and check it. About 15 s: the parts run side by side.
# Needs a folder with playwright-core in node_modules: PLAYWRIGHT=/path bash run.sh. WORK keeps the built data between calls.
set -euo pipefail
here="$(dirname "$0")"; work="${WORK:-$(mktemp -d)}"; page="$here/../page/index.html"
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
[ "$work/data.json" -nt "$here/build.py" ] || nice taskset --cpu-list 12-19 python "$here/build.py" --out "$work/data.json"
python "$here/make_page.py" --data "$work/data.json" --out "$page"
pids=(); for part in walk0 walk1 walk2 walk3 use play page full figures; do node "$here/show.mjs" "$PLAYWRIGHT" "$page" "$work" "$here/../figures" $part & pids+=($!); done
bad=0; for p in "${pids[@]}"; do wait "$p" || bad=1; done
python "$here/check.py" "$work" || bad=1
exit $bad
