# Does carrying the last fit track a turning target at permittivity 4, and how fast?

Planned 20 December 2026 by `investigator-claude` (Opus 5.5, Herdr w6:p1), from the coordinator's brief. Amended the same day after the plan review (see the end). The base check ran before the review, as the coordinator allowed.

## Questions

At TG-002 contrast 4, on clean data and then under 1% noise:

1. Does starting each frame from the last answer track a turning target, when frame 0 is itself a **fitted** outline rather than the truth?
2. How much work does each tracked frame take, compared with the usual fit from the centred circle?
3. What is the largest step it tracks?
4. For the real-time question: how soon in each fit is the outline within 5% area error?

**Why contrast 4.** At 13.3 the usual fit recovered 1 of 10 cases, so [activity 03](../03_test_tracking_a_turning_target_from_a_known_first_frame/results.md) had to give frame 0. At 4 the usual fit recovers 9 of 10. The saved 19 November fits took 7 to 56 s, and all nine ended at most 0.23% area error. `c_shape__c4` misses at 44% ([saved fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)). So frame 0 can now be fitted, and the open questions are speed per frame and step size.

**What contrast 4 means.** TG-002 contrast is the body's permittivity over the background's (`ki = k*sqrt(contrast)`). The catalog's background wavenumber uses relative permittivity 6 ([`benchmark.py:153`](../../../../experiments/cleaned_interface/benchmark.py#L153)). Only that ratio and the electrical size enter the fit. So contrast 4 is the same problem as a permittivity-4 body, such as plastic, in air at √6 ≈ 2.45 times the catalog frequencies.

## Data

- **Cases.** `asymmetric__c4` and `hook__c4`, as in activity 03, plus `c_shape__c4`, the one case the usual fit misses at 4.
- **Frames.** Frames 0 to 5 at 0°, 5°, 10°, 25°, 40° and 85° from the sealed pose (steps 5°, 5°, 15°, 15°, 45°). The target turns counterclockwise about the area centroid of its sealed truth. The pivot is fixed and the target does not translate.
- **Frame 0** is the sealed TG-002 contrast-4 catalog.
- **Frames 1 to 5** (15 new catalogs) are generated at contrast 4 on the turned truth. The benchmark generator's real branch is used unchanged (`campaign.generate_catalog`):
  - the frozen CI-001 24-pair acquisition, fixed in the lab;
  - the 19 real frequencies, 0.25 to 2.5 GHz, both quadratures, no noise;
  - the CPU reference `nodal_kress` solve;
  - the N1024 vs N2048 check: largest relative difference at most 1e-8 at every frequency, keeping N2048.
- **Frame-0 control.** Once, asymmetric frame 0 is regenerated the same way and compared with its sealed catalog. It must have the same frequencies and differ by at most 1e-8 at every frequency. A failed control stops the run.
- **Noise.** One draw (draw 0) at 1%, with activity 06's model unchanged ([plan](../06_test_tracking_under_measurement_noise/plan.md#data), [`noise.draw_noise`](../../../../experiments/comparison/noise.py)):
  - complex Gaussian noise per frequency, with standard deviation 1% of that frequency's clean norm over √48;
  - frame 0 uses the shared array `results/_shared/noise/n1d0/<scene>__c4.npz`;
  - frame f uses `SeedSequence(0, spawn_key=(i, f))`, where i is the case's index in `scenes.CASES`: 13 for asymmetric, 19 for hook, 16 for c_shape;
  - each noisy catalog is written once, never overwritten, with its clean hash and realised level.

## Arms

Every fit uses the default method:
- `modal_muller` with `slider`, real data only;
- recovered contrast (`MaterialUnknown()`), localization `none`;
- the 120 s fit wall, on the GPU, one fit at a time.

Noisy fits are also told each frequency's noise level, as in activity 06. The policy then weights by it, crops at band 64 and stops at the noise level.

| Arm | Frame 0 | Frames 1 to 5 |
|---|---|---|
| Last answer | asymmetric, hook: the cold arm's frame-0 endpoint and contrast, **fitted**. c_shape: the true outline at contrast 4, labelled **given** | Carry this arm's own last returned outline and contrast into the full catalog (`one_fit('full', …)`, entering at `full_1_M11`, stored band 192), as in activity 03 |
| Cold | The usual fit: the centred 65 mm circle, the weak-scatterer contrast, then the band-1 warm-up at 0.25 GHz, ladder and full stages | The same, independently on each frame |

- **Clean cold frame 0** reuses the saved 19 November fit if its data hash, start hash, solver, update, localization, wall, material and damping match, as activity 03's `archived_cold` checks. Otherwise it is fitted.
- **Noisy cold frame 0** is fitted, so that it has a trace. Saved noisy `slider` fits of all three cases on draw 0 exist ([19 November](../../../../results/bem/stage_scheduling/2026-11-19/noisy_tg002/warmup_n1d0/)), but they store no data hash, so the archive rule cannot accept them. They serve as the noisy base check instead (below). The noisy last-answer arm starts from the fresh noisy fit, not the clean one. For c_shape it starts from the given truth again.
- **Fitted against given frame 0.** The fitted clean frame-0 ends are 0.015% (asymmetric) and 0.18% (hook), so the fitted start differs little from a given one.
- **Entry rule.** A carried fit is usable if the runner received the exact start, the outline is simple and valid, and the contrast is finite and positive. Under noise, activity 06's rule also admits a first state that equals the start after the policy's band-64 crop, exactly ([`entry_after_cleanup`](../../../../experiments/comparison/track_turning_target_noisy.py)).
- **No usable state.** If a carried fit returns no usable state, later frames of that arm are unavailable. Cold frames are independent and always fitted.
- There is no known-turn arm.

## What each fit records

Per frame and arm:
- start and end area error, and the reading;
- final contrast and stop reason;
- fit seconds (the runner's own clock) and elapsed seconds (with setup);
- accepted steps (summed over stages) and work units (the runner's ledger, which does not depend on GPU load);
- whether the fit had the GPU alone. The driver records its own process ID and takes a compute-process snapshot (`nvidia-smi --query-compute-apps=pid,process_name,used_memory`) before and after each fit. **Alone** means no compute process other than the driver's own in either snapshot. Graphics processes are ignored. The driver itself is on the GPU before a cold fit, from the weak-contrast estimate, so it must not count.

**Per-step trace.** The runner already writes every accepted state to `accepted.json`: its stage, step, loss, work units and outline. Activity 03 deleted that file after each fit. This driver first reduces it to a small trace per fit: one row per accepted state with stage, step, loss, work units, area error against the frame's truth and seconds. Then it prunes the file as before. Each stage's outline, seconds and work snapshot are kept in a `stages.json` per fit. Activity 03's fit records kept only each stage's steps, loss, contrast and area error.

The runner does not stamp a time on each accepted state. Stage start and end times are exact: the runner's `decisions.json` records the ledger's seconds on stage entry, and each stage row records them on exit. Within a stage, the trace places each step by its share of the stage's work units. So the seconds are exact at stage edges and estimated within a stage, which lasts 0.1 to 12 s in the saved contrast-4 fits. An exact time per step would need a one-line, record-only change to `solvers/bem_inverse/runner.py`. That is not planned and needs the coordinator's approval.

From the trace, each fit reports:
- the first time the outline is within 5%;
- the time after which it stays within 5%.

On clean data the fit runs its whole schedule, as nothing stops it earlier. Its fit seconds therefore measure the schedule, not the time needed; the trace shows the time needed. Archived cold frame-0 fits have no trace, except asymmetric's: the base check is that same fit run again, so its trace stands for that frame's cold trace.

## Reading

- **Score.** Activity 03's `area_score` in lab coordinates against each frame's truth, unaligned: missing plus extra area, over true area. Unrounded errors decide the reading.
- **Readings,** stated in results.md and on every figure:
  - **held:** start within 5% and end within 5%;
  - **corrected:** start above 5% and end within 5%;
  - **missed:** end above 5%;
  - **no usable state** or **unavailable**, kept in the denominators.
- **Tracking holds** on a case if the last-answer arm reads held or corrected on all five moving frames.
- **Largest step tracked.** The largest step before the arm's first miss or gap. If all five moving frames hold or correct, the answer is "at least 45°". No larger step is tested here.
- **Work per frame.** For each case, give each arm's fit seconds, accepted steps and work units per frame, with medians and the last-answer/cold ratio. Call the last answer cheaper on a case only if it used fewer work units than the cold fit on every moving frame. Compare seconds only between fits that had the GPU alone.
- **Real time.** Give each frame's first time within 5% and its time to stay within 5%, for both arms.
- **Context.** Put the clean last-answer readings beside activity 03's at 13.3, where frame 0 was given. Put the noisy readings beside the clean ones at contrast 4. With one draw, the noisy readings are **preliminary**.

## Comparisons

1. Last answer against cold, frame by frame: readings, end errors, work.
2. Fitted frame 0 (asymmetric, hook) against given frame 0 (c_shape) within this activity.
3. Contrast 4 against activity 03's 13.3, for the same frames. This mixes contrast with fitted against given frame 0; the fitted ends above (0.015% and 0.18%) bound the second effect.
4. Clean against 1% noise, at contrast 4.

## Driver, tests and checks

- **Code.** A new module `experiments/comparison/track_turning_target_c4.py` reuses activity 03's and 06's driver functions where they take no contrast (`moved`, `pivot_of`, `scores`, `reading`, `check_catalog`, `prediction`, `entry_after_cleanup`). It reimplements the few that hard-code `__c13.3` or 13.3, with the case's contrast as an argument. `fit_slot` is rewritten as a wrapper around activity 03's: during the call it widens activity 03's keep list, so the runner's step records survive its pruning. It then writes the trace and `stages.json`, records work units and the GPU snapshots, and prunes. Activity 03's code still writes `returned_outline.json` for an unusable fit, which `entry_after_cleanup` reads. A new launcher `launch_turning_target_c4.sh` copies activity 03's detached, locked, memory-guarded loop. Activity 03's and 06's drivers stay unchanged, and nothing under `solvers/` changes.
- **Tests** (`experiments/comparison/test_track_turning_target_c4.py`):
  - every path, row and contrast is the case's contrast-4 one; none is `__c13.3`;
  - the 19 November archive is accepted for matching settings and refused when one field differs;
  - the last-answer arm's frame 1 starts from the cold frame-0 endpoint for asymmetric and hook, and from the given truth for c_shape;
  - the frame seeds are fixed and differ by frame, and frame-0 noise equals the shared arrays;
  - the trace's seconds equal the stage edges exactly and rise with work units; its first row's area error equals the start's on clean data, or the band-64-cropped start's under noise;
  - the GPU rule ignores the driver's own process and counts another in either snapshot;
  - the noisy base check passes a matching record and fails on a different stage list, outcome or area error;
  - the driver refuses a 120th attempt;
  - the slot order is right.
- **Checks before production** (all before the go, as the brief allows):
  - The tests pass.
  - **Base check, which is also the timing fit.** The cold fit of `asymmetric__c4` from the centred circle must repeat its saved 19 November stages, outcome and area error (within 1e-4), using the start driver's `base_check`. This tests the current code at contrast 4. It is what justifies reusing the 19 November frame-0 fits, which a check at 13.3 would not. It is the only fit before the go: 1 attempt. It records elapsed seconds, peak memory, stop reason and the trace.
  - The frame-0 control and the 15 new frame catalogs pass (CPU, no fit). The CPU timing is recorded per frame.
  - **Noise check** (no fit). Draw 0's frame-0 noise equals the shared arrays, and realised levels lie between 0.5% and 1.5% on every frame.
  - **Truth check** (no fit). The contrast-4 truths of asymmetric and hook, frames 1 to 5, must equal activity 03's frame truths byte for byte: same truth file, same pivot. This tests `moved` and the pivot.
- **Noisy base check, during production.** Each fresh noisy cold frame-0 fit is compared with its saved 19 November noisy fit: same stages, same outcome, area error within 1e-4, and the same settings and declared noise. This checks the noise weighting, the band-64 crop and the noise stop at contrast 4. A mismatch is reported and **pauses the noisy half** until the coordinator looks; the clean half, which runs first, goes on. The saved c_shape fit stopped at the wall after 229.6 s, so its stages depend on speed: a c_shape mismatch may come from timing alone.

## Budget and run

- **Fits.**
  - Base check: 1.
  - Clean: 15 last-answer + 15 cold = 30. Cold frame 0 reuses the archives.
  - Noise, draw 0: 15 last-answer + 15 cold + 3 cold frame-0 fits = 33.
  - Base check, run again under the reviewed driver: 1.
  - Total: 65 planned. Every attempt counts by ticket, including failures and retries. The driver refuses a 120th attempt. The spare is room for one rerun of either half, and any rerun needs the coordinator's OK.
- **Time.** The CPU frames take about 90 s each: about 25 minutes for 16 catalogs, before the go. The 63 production fits, at 7 to 56 s each plus setup, should take about 1.5 hours: the saved noisy c_shape fit ran 229.6 s, past the 120 s wall, which is checked between trials. A time estimate never stops a running fit.
- **GPU.** One fit at a time on the RTX 5090. Check the GPU before launching, save `nvidia-smi` before each fit and the compute-process snapshots before and after, and leave other projects' jobs alone. Keep the launcher's memory guard.
- **Order.** Clean asymmetric, hook, c_shape; then noisy in the same order. Refresh each case's figures after it finishes.
- **Run folder.** `results/bem/turning_target_c4/<UTC date of the first frame>`, kept across midnight.

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
run_dir=results/bem/turning_target_c4/<date>      # fixed at the first frame
mkdir -p "$run_dir"
python -m pytest -q experiments/comparison/test_track_turning_target_c4.py
nohup bash experiments/comparison/launch_turning_target_c4.sh "$run_dir" --checks > "$run_dir/checks.log" 2>&1 < /dev/null &
# after review and the coordinator's go:
nohup bash experiments/comparison/launch_turning_target_c4.sh "$run_dir" --production > "$run_dir/launch.log" 2>&1 < /dev/null &
```

## Outputs

- **Raw** (`results/bem/turning_target_c4/<date>/`):
  - `checks/` (base, frame 0, noise, truths) and `frames/<scene>/<frame>/` (truth, observations, qualification);
  - `clean/sequence/<scene>/<frame>/<arm>/` and `d0/sequence/…`, with `d0/noise/<scene>/<frame>.npz`;
  - per fit: start, endpoint, trace, stages, configuration, first accepted state and GPU snapshots;
  - `attempts/`, `launch.state` and logs.
  - All are committed and pushed, failed runs included.
- **Figures** in this activity's `figures/`, slide-size PNG and PDF, in activity 03's style. For each case and data set (clean, noisy):
  - a filmstrip with one row per arm and one column per frame, labelled by angle: truth dashed, fit solid, equal aspect, common limits;
  - below it, area error per frame for both arms with the 5% line, and fit seconds per frame;
  - the readings' definitions in a footnote; given and unavailable frames marked.
  - Also, per case, a trace figure: area error against seconds for every fit, both arms, with the 5% line.
- **Report.** `results.md`: run dates, actual settings, counts, measurements, failures and links to the raw evidence and figures.

## Who chose what

- **The user** chose lower contrast ("now do tracking on scenes with less contrast, for example plastic in air") and permittivity 4 ("use 4 as permittivity. go"), and set the goal: "test whether we can workout something to detect movement in real time".
- **The coordinator** chose the cases, frames, arms, fitted frame 0 (given for c_shape), the one noise draw and its entry rule, the recorded fields, the readings, the per-step trace, the budget, the figures and the review order.
- **This plan** fixes, before any fit: the contrast-4 base check, the trace and its timing method, the noisy frame-0 source, the work and real-time rules, the slot order and the attempt stop.

## Resolutions of the plan review

[Review](review_reviewer_claude.md) at `6add53f82`: verdict fix. The coordinator accepted both must-fix items and all nine notes, and decided three points.

1. **Saved noisy fits** (must fix 1). The sentence is corrected. The three saved noisy fits are the noisy base check. **Coordinator's decision:** a mismatch in stages, outcome or area error (beyond 1e-4) is reported and pauses the noisy half until the coordinator looks; the clean half goes on.
2. **GPU alone** (must fix 2). **Coordinator's decision:** no compute process other than the driver's own process ID, graphics ignored, with snapshots before and after each fit.
3. **`fit_slot`** (note 1). Named among the rewritten functions. It wraps activity 03's call rather than copying it, and keeps stage outlines, seconds and work in `stages.json`.
4. **Trace test under noise** (note 2). Reworded: the first row equals the start, or the cropped start under noise.
5. **Base-check trace** (note 3). Used as asymmetric's clean frame-0 cold trace.
6. **Time** (note 4). About 1.5 hours.
7. **0.23%** (note 5). Corrected.
8. **Truth check** (note 6). Added, no fit.
9. **Attempt stop** (note 7). **Coordinator's decision:** keep the stop at 120 as room for one rerun of either half; any rerun needs the coordinator's OK.
10. **Comparison 3** (note 8). The fitted frame-0 ends are now stated.
11. **`mkdir -p`** (note 9). Added to the commands.
12. **Base check run again.** The base check passed under the first driver (`c857eea12`): same stages and outcome, area-error difference 0, 20.2 s. It runs once more under the reviewed driver, so the production code is the checked code. The first record is kept in `checks/base_driver_c857eea12/`.

**Go.** The coordinator gave the go for production, clean first and then noisy, once the clean base check matches and the frame, frame-0, noise and truth checks pass.

## Changes during the run · 21 December 2026

No `results.md` exists yet, so the changes are recorded here. The coordinator's words are kept in the run's [`coordinator_decisions.json`](../../../../results/bem/turning_target_c4/2026-12-20/coordinator_decisions.json).

- **The pause.** Production paused at 00:31 UTC, as planned, when the noisy c_shape frame-0 fit failed its base check. Both that fit and the saved one stopped at the 120 s wall, with the same outcome, settings and declared noise. Today's stopped at `full_3_M19` after 120.1 s; the saved one ran 229.6 s to `full_6_M37`. Both miss: 45.5% against 42.4%. Asymmetric and hook matched exactly.
- **Shared GPU.** From clean hook frame 2 on, another user's jobs shared the GPU. 40 of the first 52 fits did not have it alone. Stages that take about 2 s alone took 20 to 80 s, and five last-answer fits stopped at the wall early.
- **Decision 1 (coordinator).** The noisy c_shape half goes on, and the mismatch is recorded as a disclosed mismatch: "the mismatch is where the wall fell, not a code change." The driver now reads cleared checks from `coordinator_decisions.json`.
- **Decision 2 (coordinator).** Eight last-answer fits are run again, with the first tries kept as `record_first_try.json` beside their attempt folders. These are the five that stopped at the wall on a shared GPU, and the three that depend on them:
  - clean: hook frames 3 to 5 and c_shape frame 5;
  - noisy: asymmetric frame 5 and hook frames 3 to 5.
  About 72 attempts in all.
- **Free GPU.** The noisy c_shape fits and the reruns start only when the GPU lists no compute process: the launcher's `--wait-for-free-gpu`. It waits and never stops another job. A job that starts during a fit is still caught by the after-fit snapshot.
- **Time to within 5%.** For fits that shared the GPU, this is given in work units from the trace, which the shared load does not change. Seconds are reported only for fits that had the GPU alone.
