#!/usr/bin/env bash
# The two replay-selected pools on the final observations: April + BIM, and April + BIM + clipped October.
# Commands are those of docs/iterations/recover_multiple_interfaces/11_prepare_final_replay_controls/run_final_comparison.md.
# A failed call is logged and kept; an existing output folder is never overwritten.
set -uo pipefail
cd "$(dirname "$0")/../.."
RUN=results/multiple_interfaces/2026-12-01_run_final_single_view_comparison
MANIFEST=$RUN/release_manifest.json
printf '%s  %s\n' "${1:?expected sha256 of the release manifest}" "$MANIFEST" | sha256sum --check --status || { echo "release manifest hash mismatch"; exit 2; }
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
POOL=experiments.reconstruct_single_view.candidate_selector
for CONDITION in evaluation evaluation_noise05; do
  for CASE in $(jq -r ".conditions.$CONDITION.order[]" "$MANIFEST"); do
    OBS=$RUN/inputs/$CONDITION/$CASE.npz
    INPUT_SHA=$(jq -er ".conditions.$CONDITION.files.$CASE" "$MANIFEST")
    OUT=$RUN/cases/$CONDITION/$CASE
    APRIL_SHA=$(jq -er '.endpoints.april.sha256' "$OUT/method/manifest.json") || { echo "$CONDITION $CASE: no April digest, pools FAILED" | tee -a "$RUN/cases/pool_failures.log"; continue; }
    BIM_SHA=$(awk 'END {print $NF}' "$OUT/bim.sha.log")
    OCTOBER_SHA=$(awk 'END {print $NF}' "$OUT/october.sha.log")
    shared=(--input "$OBS" --input-sha256 "$INPUT_SHA" --april "$OUT/method/april/prediction.npz" "$APRIL_SHA" --bim "$OUT/bim.npz" "$BIM_SHA")
    for NAME in april_bim april_bim_october; do
      if [ -e "$OUT/$NAME" ]; then echo "$CONDITION $CASE $NAME: output exists, not rerun"; continue; fi
      extra=(); [ "$NAME" = april_bim_october ] && extra=(--october "$OUT/october.npz" "$OCTOBER_SHA")
      if "$PY" -B -m "$POOL" "${shared[@]}" "${extra[@]}" --output "$OUT/$NAME" > "$OUT/$NAME.log" 2>&1; then
        echo "$CONDITION $CASE $NAME: ok"
      else
        echo "$CONDITION $CASE $NAME: FAILED (exit $?)" | tee -a "$RUN/cases/pool_failures.log"
      fi
    done
  done
done
