#!/usr/bin/env bash
# Independent comparators on the released final observations: frozen BIM and October, once each.
# Commands are those of docs/iterations/recover_multiple_interfaces/11_prepare_final_replay_controls/run_final_comparison.md.
# A failed call is logged and kept; an existing output is never overwritten.
set -uo pipefail
cd "$(dirname "$0")/../.."
RUN=results/multiple_interfaces/2026-12-01_run_final_single_view_comparison
MANIFEST=$RUN/release_manifest.json
BASE=experiments/single_view_development_baselines/neutral_comparators.py
printf '%s  %s\n' "${1:?expected sha256 of the release manifest}" "$MANIFEST" | sha256sum --check --status || { echo "release manifest hash mismatch"; exit 2; }
for CONDITION in evaluation evaluation_noise05; do
  for CASE in $(jq -r ".conditions.$CONDITION.order[]" "$MANIFEST"); do
    OBS=$RUN/inputs/$CONDITION/$CASE.npz
    INPUT_SHA=$(jq -er ".conditions.$CONDITION.files.$CASE" "$MANIFEST")
    OUT=$RUN/cases/$CONDITION/$CASE
    mkdir -p "$OUT"
    for METHOD in bim october; do
      if [ -e "$OUT/$METHOD.npz" ]; then echo "$CONDITION $CASE $METHOD: output exists, not rerun"; continue; fi
      if python3 "$BASE" --method "$METHOD" --input "$OBS" --input-sha256 "$INPUT_SHA" --output "$OUT/$METHOD.npz" >> "$OUT/$METHOD.sha.log" 2>> "$OUT/$METHOD.err.log"; then
        echo "$CONDITION $CASE $METHOD: ok $(tail -n 1 "$OUT/$METHOD.sha.log" | awk '{print $NF}')"
      else
        echo "$CONDITION $CASE $METHOD: FAILED (exit $?)" | tee -a "$RUN/cases/comparator_failures.log"
      fi
    done
  done
done
