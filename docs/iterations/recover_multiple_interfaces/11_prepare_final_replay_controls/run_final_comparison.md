# Run the locked single-transmitter comparison

Use the same replay selector for clean and stored 5% noise. Its two candidates are clipped April and bounded_raw. The standalone physics result is the bounded_raw map produced by that same fit. W6 controls historical-overlap reconciliation, release, independent comparisons and scoring. Method-side execution starts only on neutral files and hashes W6 releases after the lock.

**Method lock.** SHA-256 `e543af4a42d4601b70d1a84780984128900922fb2b28b182acadd7a49931907c`. The machine-readable manifest pins repository sources, release weights, external BIM sources, runtimes, both control settings and verification evidence. [Final method manifest](../../../../results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/final_method.json) · [Final protocol](plan.md)

From /home/drdeng/Neural_SDF_BEM_AD_organised, use the following once before the run. The entry points also verify the assets they consume.

```bash
set -euo pipefail
LOCK=results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/final_method.json
printf '%s  %s\n' e543af4a42d4601b70d1a84780984128900922fb2b28b182acadd7a49931907c "$LOCK" | sha256sum --check --status
jq -r '.repository_files_sha256 | to_entries[] | "\(.value)  \(.key)"' "$LOCK" | sha256sum --check --quiet
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
```

## Method owner

W6 supplies `OBS` and `INPUT_SHA` for each neutral NPZ. Use a new case-specific `OUT` directory. Set `APRIL_ROOT` to the folder containing the pinned April files. The package runs one fresh April network prediction, one bounded reconstruction and two TX0 forward replays, then saves the four method maps for reuse.

```bash
mkdir -p "$OUT"
"$PY" -B -m experiments.reconstruct_single_view.package_direct_selector \
  --input "$OBS" --input-sha256 "$INPUT_SHA" --release-dir "$APRIL_ROOT" --output "$OUT/method"
```

| Scored method or input for a control | Path beneath `$OUT/method/` |
|---|---|
| Lead selector, both conditions | `selector/prediction.npz` |
| Standalone bounded_raw | `bounded_raw/prediction.npz` |
| April as released, native float32 | `april/prediction.npz` |
| Clipped April | `prior09/april_clipped/prediction.npz` |

Publish the package, its manifest, failures and work receipts for W6. The single-output reference command is `"$PY" -B -m experiments.reconstruct_single_view.local_prior --input "$OBS" --input-sha256 "$INPUT_SHA" --release-dir "$APRIL_ROOT" --output "$NEW_DIR"`. The package supplies this finalist in the comparison. Use one fit per observation.

## Independent comparison owner

W6 runs frozen October and BIM once per released observation, then reuses those two NPZs and the method owner's native April NPZ. Use the existing file and trusted SHA when a required individual prediction is already frozen. For new baseline files, retain each CLI’s printed digest in the case log. The method package manifest supplies the native April digest.

```bash
BASE=experiments/single_view_development_baselines/neutral_comparators.py
python3 "$BASE" --method bim --input "$OBS" --input-sha256 "$INPUT_SHA" --output "$OUT/bim.npz" | tee -a "$OUT/bim.sha.log"
python3 "$BASE" --method october --input "$OBS" --input-sha256 "$INPUT_SHA" --output "$OUT/october.npz" | tee -a "$OUT/october.sha.log"

APRIL_SHA=$(jq -er '.endpoints.april.sha256' "$OUT/method/manifest.json")
BIM_SHA=$(awk 'END {print $NF}' "$OUT/bim.sha.log")
OCTOBER_SHA=$(awk 'END {print $NF}' "$OUT/october.sha.log")
POOL=experiments.reconstruct_single_view.candidate_selector
shared=(--input "$OBS" --input-sha256 "$INPUT_SHA" --april "$OUT/method/april/prediction.npz" "$APRIL_SHA"
        --bim "$OUT/bim.npz" "$BIM_SHA")
"$PY" -B -m "$POOL" "${shared[@]}" --output "$OUT/april_bim"
"$PY" -B -m "$POOL" "${shared[@]}" --october "$OUT/october.npz" "$OCTOBER_SHA" --output "$OUT/april_bim_october"
```

Score both pools' `prediction.npz`, standalone `bim.npz`, `october.npz`, the triple pool's `october_clipped.npz` and the four method-owner outputs. The finalist breaks exact replay ties toward clipped April. The control tie order is clipped April, BIM, clipped October. Each pool pays for all of its required source predictions and replay attempts. Preserve recorded costs for reused maps.

Across the reused 24, the selector cost 8.051 s clean and 9.486 s at 5% on one CPU thread. Clean c0002 took 18.065 s end to end, 16.238 s charged and 0.658 GiB peak. Its map matched all 4,096 frozen pixels. October and BIM also matched all 4,096 original pixels, with case times of 0.760 s and 0.670 s including setup. These are development timings. [Cold and development results](../10_test_local_contrast_updates/results.md) · [Pool arithmetic and measured costs](results.md)

W6 freezes outputs and their hashes before opening truth. Report each paired baseline-minus-finalist contrast for clean and stored noise separately. Include case failures and actual work. Neither final predictions nor scores may change the method, comparator pools, tie order or settings. [Original independent scoring contract](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md) · [Prespecified pool comparisons](plan.md)
