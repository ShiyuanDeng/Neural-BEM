# Lock the final comparison against replay-selected independent baselines

Written 1 December 2026 before independent evaluation or reserve release. W6 owns both sets, historical-overlap reconciliation, release and scoring. This protocol adds two mandatory comparisons to the [standing final protocol](../06_reconstruct_single_view/plan_inputs_baselines_scoring.md). The user requested the same replay rule on independent candidates to test what the boundary reconstruction adds. The [activity 10 rule](../10_test_local_contrast_updates/plan.md) chooses one finalist across both noise conditions.

## Final arms and deterministic rule

Compare the finalist to each individual endpoint, including the released April and October models, clipped April, clipped October, independent bounded BIM and standalone bounded_raw. Report the two extra BEM-free selectors on the same locked cases and arrays.

| Control | Eligible candidates in exact-tie order |
|---|---|
| April + BIM | Clipped April, native independent BIM |
| April + BIM + October | Clipped April, native independent BIM, clipped October |

The two-candidate control replaces the boundary estimate with the frozen independent BIM estimate. The three-candidate pool gives replay selection access to both release models and BIM. A paired contrast measures the advantage of the finalist over each specified pool. Neither contrast establishes that minimum-residual selection itself is new. [Frozen comparator commands](../09_correct_learned_images_with_boundary_fits/neutral_comparators.md)

Use verified predictions from the identical neutral observation. Convert the native maps to float64. Clip April and October to the public interval [1, 1.5]. Use the independent BIM output as returned. Compute each candidate's TX0 field with the same activity 09 native operator. Compare the normalized complex residual on **all 32 supplied rows**, against the actual clean or stored-noisy observation. Existing original16 records are development evidence. Truth and unused transmitters enter independent scoring only. [Replay rule](../../../../experiments/reconstruct_single_view/prior_correction.py)

Take the first minimum in the listed order, with exact numeric ties. Use the lowest successful replay when a numerical replay fails. If every replay fails on verified candidate maps, return clipped April under the original fallback and record every failure. A missing or invalid required candidate makes the comparator fail. An identity or hash mismatch must be reconciled before truth release. Background-score a frozen missing prediction under the standing all-case rule. Preserve every attempted cost and failure receipt.

## Cost and scoring

Charge each selector the original inference cost of every candidate it needs, plus map preparation, one native operator setup and its actual replay attempts. Include the cost of candidates that lose. Report partial failures, native work and timings, and the scope of each source clock. Distinguish the stand-alone charged cost of each control from any actual compute saved by sharing predictions between arms.

Before each independent truth release W6 freezes both noise conditions, each individual map and both selector outputs, inputs, source and settings, candidate identities, bytes, errors and costs. Report each paired mean difference as control relative contrast error minus finalist relative contrast error. Use the standing 10,000 paired scene resamples with seed 20261201 and percentile 95% intervals. Report clean and stored 5% separately. Support for a named advantage requires a strictly positive lower endpoint in that condition. Report field, support and cost separately. Keep the individual endpoint comparisons even if a pool wins.

## Development arithmetic check and budget

Use the saved original 16 clean and stored 5% observations and their prior April, BIM and October maps. Budget zero new source predictions, one pair and one pool selection per observation, 64 selector outputs total. Record each input and source digest, every candidate residual, the winner, returned-map equality, work and charged seconds. Independently check the minimum, tie semantics and selected bytes. Check against saved native-field scores where those used the same image and observed rows. Report any unavailable comparisons and all failures. A manufactured exact tie and replay failure exercise the two rare branches.

Use one EMNerf CPU thread. The following two commands consume the verified April, BIM and October prediction files already produced for the neutral observation. Each SHA is the expected full file digest. Use distinct new output locations.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
CLI=experiments.reconstruct_single_view.candidate_selector
"$PY" -B -m "$CLI" --input "$OBS" --input-sha256 "$INPUT_SHA" \
  --april "$APRIL" "$APRIL_SHA" --bim "$BIM" "$BIM_SHA" --output "$OUT/april_bim"
"$PY" -B -m "$CLI" --input "$OBS" --input-sha256 "$INPUT_SHA" \
  --april "$APRIL" "$APRIL_SHA" --bim "$BIM" "$BIM_SHA" \
  --october "$OCTOBER" "$OCTOBER_SHA" --output "$OUT/april_bim_october"
```

P6 owns the new single-observation control and its source pins. P3 owns the independent arithmetic check on saved original16 inputs. Publish those outputs under results/multiple_interfaces/2026-12-01_prepare_final_replay_controls/original16/ and report them in this activity's results.md. Pass the development evidence and runnable commands to W6 before release. The coordinator and W6 decide when the historical-exposure check permits independent evaluation.
