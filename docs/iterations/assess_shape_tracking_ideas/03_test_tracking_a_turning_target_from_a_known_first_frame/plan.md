# Can a known first outline be tracked as the target turns?

Planned 20 December 2026 for Monday's presentation. On clean TG-002 cases at contrast 13.3, does carrying the previous fit keep every moving frame within 5% area error? How large a translation or turn can a warm fit correct, and how much does knowing the turn help?

The cold centred fit recovered one of ten cases. In the earlier start study, 15 of 15 exact starts held, as did three of three starts within 2.2% area error. Only exact starts were tested on entry to the full catalog. Part A tests that gap. Part B tests whether errors accumulate when the starting outline comes from the preceding fit. Both assume access to a known first frame. [Start study](../../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/results.md) · [Tracking assessment, ideas 2 and 3 and the filter view](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md)

## Part A — recover from one known move

Use the sealed real observations for kite, peanut, star, asymmetric, c_shape, hook, cross, cog and aphex_twin. For each case, take the full truth outline and move **only the start**. Translate along laboratory +x by 1, 2, 4 or 8 mm, or rotate clockwise by 5°, 15° or 45° about its polygon area centroid. A clockwise start lags the counterclockwise target in Part B. Apply each move independently in physical coordinates. Keep scale, the acquisition and data fixed. Nine cases times seven moves gives 63 fits. Reuse the saved zero-move full-catalog records as anchors.

Use the start driver's `one_fit('full', ...)` with `RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, frequency_schedule='simultaneous')`. The first fit is `full_1_M11`, with stored band 192. Check the supplied coefficients against the recorded entry after zero padding. The ladder initially offers one frequency and stores band 8. Its first stage increased error for 21 of 26 inexact starts in the earlier study. Giving the dense start all 19 frequencies from the outset retains both its detail and the information available to correct it. [Start driver](../../../../experiments/comparison/check_truth_band_starts.py)

Use recovered contrast throughout, initialized at 13.3 for the moved known state. A held-contrast repeat answers a separate material question and would take time from the frame comparisons. All fits use real data only, `modal_muller`, `slider`, localization `none`, `MaterialUnknown()`, benchmark execution and the 120 s per-fit wall.

Report start and end area error for every move. For each case and move family, scan steps in increasing order. Skip held steps. Give the largest corrected step before the first miss or unavailable endpoint, and report that first miss or gap. If there is no corrected pass in this prefix, report none. At 1 mm seven cases already meet 5%, leaving only hook and aphex_twin as correction tests. Show isolated larger successes, particularly turns of symmetric shapes. Give pass counts out of nine at each step. The assessment's 2 mm claim holds across this panel only if all nine return within 5% at 2 mm. These discrete moves in one direction give a tested range.

## Part B — follow a sequence and draw it

Fix two cases before seeing Part A. Asymmetric has an unambiguous orientation and its 9.7% outline start previously missed. Hook has a visible curl and its 2.2% start held. Use six frames per case, at 0°, 5°, 10°, 25°, 40° and 85° relative to the sealed pose. The repeated small and medium steps reveal drift before the final 45° challenge. Use a fixed area centroid and no translation so the comparison isolates turning.

Frame 0 uses sealed observations. Supply its known outline and contrast to both trackers and label it **given**. Use the matching saved default cold frame-0 result if its inputs and settings match, otherwise run it. For each later frame, rotate the original TG-002 truth to its absolute angle. Keep the frozen CI-001 24-pair acquisition fixed in the lab. Generate fresh noiseless data at contrast 13.3 over the 19 real frequencies, preserving both quadratures.

Reuse the real branch of the benchmark generator, including its acquisition template, CPU reference `nodal_kress` solve, observation format and per-frequency N1024/N2048 check (maximum relative difference at most 1e-8, retain N2048). Its per-catalog loop takes a supplied curve and can be factored under `experiments/`. Write only in the run folder. At frame zero require identical frequencies and a relative field difference at most 1e-8 at every frequency against the sealed catalog. A failed control stops Part B. If this requires a change under `solvers/`, report the dependency, deliver Part A with its figure and stop there. [Benchmark](../../../../experiments/benchmark/README.md) · [Generation code](../../../../experiments/benchmark/campaign.py)

| Arm on each new frame | Start and fit |
|---|---|
| Previous answer | Carry this arm's last returned curve and contrast directly into the full catalog. |
| Known turn | Apply the commanded rigid rotation about the supplied fixed pivot to this arm's last returned curve. Rotate all Fourier coordinate coefficients, including the constant term about the pivot, preserving parameter order. Carry its fitted contrast and enter the full catalog. This arm receives exact motion. |
| Cold | Start independently from the benchmark's single centred 65 mm circle and default initial contrast. Use the default real band-1 warm-up at 0.25 GHz, ladder and full stages. |

Each arm fits only the current observations. After frame zero, the two trackers receive only their own endpoint and, for the known-turn arm, the commanded transform. Save the predicted outline before fitting. In particular, its start error shows what exact motion alone already explains. A usable endpoint has a simple valid outline and a finite positive contrast, and the runner recorded the supplied start on entry. Continue from usable endpoints even above 5%. If a fit returns no usable state, mark the gap and subsequent dependent frames unavailable. Continue the independent arms.

## Reading the figures

Use the earlier driver's `area_score` in lab coordinates, with no alignment. Area error is missing plus excess area divided by true area. Score the returned outline, including a valid endpoint at the wall, and record the stop reason separately. Show start and end area errors together. For unrounded end error at or below 0.05, label the fit held if its start was at or below 0.05 and corrected otherwise. Keep absent endpoints visible in denominators as unavailable. RMS against the 1 mm line is diagnostic only.

For each case and arm report each frame’s start and end errors, the first threshold crossing, and whether every post-initial frame passed. Mark an incomplete series as such. The previous-answer arm answers the tracking question. The known-turn arm tests only whether a 0% start stays at 0% on new data, to reporting precision. Report any drift. This control supplies no tolerance for error in the motion. Part B's step readings depend on the preceding frames.

Publish a Part A case-by-move heatmap with a saved zero-move anchor column, start → end errors in each cell, and held and unavailable cells marked. Refresh after each case. As soon as the first sequence has scored frames, render its preliminary slide. For each Part B case use one landscape figure with three filmstrip rows, columns labelled by frame and angle, truth dashed and recovery solid, equal aspect and common physical limits. Below, plot the three area-error traces with a 5% line, visible missing frames and the given frame marked. Use the same legend throughout. Save slide-size PNG and vector PDF under this activity's `figures/`.

## Run order, checks and budget

1. Coordinator checks this plan. Then reviewer-claude reviews it. Resolve findings before building the experiment driver and focused tests. Push driver and tests before the base check.
2. Test rigid motion in physical coordinates on sampled curves, including area, centroid, and inverse rotation. Test arm-specific state carry, cold settings, catalog qualification and frame-0 scoring. Run the centred cross base check against the saved 19 November record using the start driver's comparison of stages, outcome and area error. Resolve mismatches before production.
3. Time the base fit and one complete frame of CPU data generation first (use frame zero for the sealed-data check). Record elapsed seconds, peak memory and fit stop. Update the estimate for 63 Part A fits, ten new data frames and 30 moving-frame fits, allowing up to two fresh cold frame-0 fits. Including the base, at most 96 planned fits. Count every attempt, including checks, failures and retries. Ask the coordinator before fit 200.
4. Run Part A first, then finish asymmetric before hook so a complete slide is available early. Use one GPU fit at a time on the RTX 5090, keep the existing memory guard active and check headroom before each job. Save nvidia-smi before each fit. Run the CPU frame timing separately to measure its memory use. Aim for 3–4 hours of work. At eight hours record progress and the remaining estimate. The rough budget does not terminate a running job.
5. Use a detached, restartable launcher with PID, log and per-slot state. Resume from complete outputs and record retries separately. Keep the run date fixed across midnight. Commit and push the raw data, qualifications, transforms, observations or sealed references, start and end outlines, contrasts, area scores, RMS, statuses, hashes, timings and logs, including failed runs. Keep the runner configuration and initial accepted state per production fit using the start driver’s KEPT list. Save the endpoint and stage summary before pruning duplicates. Write `results.md` with actual settings, dates, counts, failures and links to the raw evidence and figures.

Proposed commands for the later driver, from the repo root in EMNerf. The launcher runs Part A, then Part B, and refreshes the figures after each case.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
run_date=$(date -u +%F)
run_dir="results/bem/turning_target/$run_date"
python -m pytest -q experiments/comparison/test_track_turning_target.py
python -m experiments.comparison.track_turning_target --run-dir "$run_dir" --base-and-frame-check
nohup bash experiments/comparison/launch_turning_target.sh "$run_dir" > "$run_dir/launch.log" 2>&1 < /dev/null &
```

The coordinator specified the move sizes, data, three arms, score, fit wall, review order and fit-count limit. This plan fixes direction, pivot, two cases, turn sequence and reporting rules before results are seen.


## Resolutions of the Opus review

Accepted by the coordinator before production. [Review](review_opus_diagnostic.md)

- **Must fix 1.** Show start → end, distinguish held from corrected, derive the range from corrected passes only, include the saved zero-move anchor and label the exact-motion control.
- **Frame-zero control.** Require matching catalog frequencies and agreement within 1e-8 at every frequency.
- **Turn direction.** Use clockwise starts in Part A to match the sign of the previous frame’s lag.
- **Failed entry.** Record “no usable state” when entry is missing or differs and continue independent slots.
- **Runner records.** Keep the configuration and initial accepted state, plus a compact endpoint and a list of pruned files.
- **Usable state.** Require verified entry, a simple valid outline and finite positive contrast.
- **GPU sharing.** Save a dated nvidia-smi snapshot for each new fit alongside its start.
