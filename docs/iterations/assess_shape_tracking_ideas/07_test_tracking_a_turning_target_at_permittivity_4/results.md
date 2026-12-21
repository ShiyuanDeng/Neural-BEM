# Tracking a turning target at permittivity 4

**Reviewed with fixes.** Written 21 December 2026 by `investigator-claude` (Opus 5.5, Herdr w6:p1). [Results review](review_results_reviewer_claude.md) by `reviewer-claude` at `be442f2fb`: every number recounts; its three fixes and its seven notes are applied, as the coordinator asked. [Plan](plan.md) · [Plan review](review_reviewer_claude.md) · [Raw run](../../../../results/bem/turning_target_c4/2026-12-20/)

At contrast 4, carrying the last answer tracked every 5° and 15° step on clean data. For asymmetric and hook the first frame was **fitted**; c_shape was given its true first frame. Every sequence that reached the 45° step lost it: five of six, as noisy hook stopped earlier. Under 1% noise the result held for asymmetric and c_shape, but hook lost its first 15° step. On a 5° step the carried fit was within 5% area error after its **first accepted step**: 76 work units, 0.65 to 0.80 s with the GPU alone. That is the runner's fit clock: each carried fit with the GPU alone also spent 0.8 to 3.2 s on setup (most near 3 s), which a tracker that stays running would likely pay once. Within a stage, a step's time is estimated from its share of work units. The cold fit took 177 to 201 units on clean asymmetric and 565 to 722 units on clean hook to get there, and never got there on c_shape. A whole clean fit costs about the same either way, because the schedule runs to its end.

**Clean hook's 15° steps read corrected only on reruns with the GPU alone, and both reruns still stopped at the 120 s wall.** The first tries, on a shared GPU, missed both (5.24% and 9.27%); by them hook's largest tracked step would be 5°. See [Reruns](#reruns). Six cold fits that also stopped at the wall on a shared GPU were kept, not rerun: clean c_shape frames 1 to 5 and noisy c_shape frame 0. "The cold fit never got within 5% on c_shape" rests on these for clean frames 1 to 5.

**Readings.** Each fit is scored by area error: missing plus extra area over true area, in lab coordinates, unaligned.
- **held (H):** start and end within 5%;
- **corrected (C):** start above 5%, end within 5%;
- **missed (M):** end above 5%;
- **no usable state:** the fit returned no valid outline. The later frames of that arm are **unavailable**.

## Answers to the plan's questions

1. **Does the last answer track from a fitted frame 0?** On clean data, yes for every 5° and 15° step of asymmetric and hook, whose frame 0 came from the cold fit (0.015% and 0.18% error). Hook's 15° steps count only on the reruns with the GPU alone, both stopped at the wall; the first tries missed. Neither held all five moving frames: both lost the 45° step. c_shape, given its true frame 0, behaved the same.
2. **Work per frame.** Clean fits run their whole schedule, so a carried fit costs about as much as a cold one: asymmetric 2149 to 3061 units against 2466 to 2564. By the plan's rule, the last answer was cheaper only on c_shape, where it used fewer units on every moving frame, clean and noisy. On c_shape the cold fit misses anyway.
3. **Largest step tracked:** 15° in five of the six sequences, and 5° for noisy hook. For clean hook the 15° comes from the reruns; its first tries would give 5°. The 45° step was lost in all five sequences that reached it; noisy hook stopped at frame 3. No step between 15° and 45° was tested.
4. **How soon within 5%.** The carried fit needs 1 accepted step on a 5° step and 2 to 4 on a 15° step: 76 to 247 units. One exception is noisy c_shape at 40° (2356 units). The cold fit needs 167 to 1286 units on asymmetric and hook, and never gets within 5% on c_shape. With the GPU alone, and apart from that exception, that is 0.65 to 3.8 s for the carried fit, against 1.4 to 6.2 s for the cold fit, on the fit clock: setup is not included.
   **How soon it stays within 5%.** In every fit that got within 5% but one, it stayed within 5% from that step on. The exception is clean hook frame 3, the rerun: within 5% at 247 units (3.8 s, 4.45%), above 5% again from 1881 to 2263 units (42 to 54 s, peak 5.24%), and within 5% for good only from 2358 units (57.6 s). The tables below give both times for every fit.

## Clean data

Each cell: **start → end area error (%)**. Frame 0 of the last answer is the cold fit's frame-0 endpoint ("fitted"), except for c_shape, where it is given. Cells marked (rerun) are reruns with the GPU alone; see [Reruns](#reruns).

![Hook, clean: both arms frame by frame](figures/sequence_clean_hook.png)

**asymmetric**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | fitted (cold fit) · 0.0154 | 137 → 0.0154 C |
| 1 | 5° | 5° | 8.22 → 0.0203 C | 139 → 0.015 C |
| 2 | 10° | 5° | 8.22 → 0.0171 C | 141 → 0.0156 C |
| 3 | 25° | 15° | 23.3 → 0.11 C | 144 → 0.0155 C |
| 4 | 40° | 15° | 23.3 → 0.187 C | 145 → 0.0157 C |
| 5 | 85° | 45° | 46.8 → – no usable state | 135 → 0.0171 C |

**hook**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | fitted (cold fit) · 0.184 | 203 → 0.184 C |
| 1 | 5° | 5° | 7.64 → 0.301 C | 203 → 0.00987 C |
| 2 | 10° | 5° | 7.64 → 0.453 C | 203 → 0.00924 C |
| 3 | 25° | 15° | 22.6 → 1.45 C (rerun) | 206 → 0.007 C |
| 4 | 40° | 15° | 22.6 → 2.02 C (rerun) | 207 → 0.167 C |
| 5 | 85° | 45° | 61.5 → 43.6 M (rerun) | 199 → 0.149 C |

**c_shape**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | 0 → 0 given | 152 → 44 M |
| 1 | 5° | 5° | 8.55 → 0.00407 C | 152 → 44.3 M |
| 2 | 10° | 5° | 8.55 → 0.00366 C | 152 → 34.3 M |
| 3 | 25° | 15° | 25.3 → 0.0725 C | 151 → 38.2 M |
| 4 | 40° | 15° | 25.3 → 0.169 C | 150 → 46.9 M |
| 5 | 85° | 45° | 68.9 → 20 M (rerun) | 153 → 64.5 M |

- **Hook's 15° steps ended within 5% only on the reruns, and at the time wall.** Both reruns had the GPU alone and still stopped at 120 s: frame 3 at 1.45% and frame 4 at 2.02%. The first tries, on a shared GPU, missed: 5.24% and 9.27%. Frame 3's rerun went back above 5% between 42 and 54 s before settling. Hook's carried ends (0.30% to 2.02%) are larger than asymmetric's (0.02% to 0.19%).
- **The 45° losses:**
  - asymmetric's outline was invalid after a completed schedule;
  - hook ended at 43.6% with a numerical failure;
  - c_shape ended at the wall at 20%.
  Their contrasts drifted to 3.18, 3.73 and 3.93. Every tracked frame stayed at contrast 4.000 ± 0.002.

[Asymmetric](figures/sequence_clean_asymmetric.png) · [c_shape](figures/sequence_clean_c_shape.png) · [Step traces](figures/trace_clean_hook.png) · [Records](../../../../results/bem/turning_target_c4/2026-12-20/clean/sequence/)

## 1% noise, draw 0 (preliminary: one draw)

**asymmetric**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | fitted (cold fit) · 0.184 | 137 → 0.184 C |
| 1 | 5° | 5° | 8.21 → 0.251 C | 139 → 0.251 C |
| 2 | 10° | 5° | 8.23 → 0.267 C | 141 → 0.262 C |
| 3 | 25° | 15° | 23.3 → 0.472 C | 144 → 0.239 C |
| 4 | 40° | 15° | 23.3 → 0.72 C | 145 → 0.293 C |
| 5 | 85° | 45° | 46.7 → 47.7 M (rerun) | 135 → 0.291 C |

**hook**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | fitted (cold fit) · 0.484 | 203 → 0.484 C |
| 1 | 5° | 5° | 7.68 → 0.712 C | 203 → 0.145 C |
| 2 | 10° | 5° | 7.71 → 1.89 C | 203 → 0.128 C |
| 3 | 25° | 15° | 22.7 → – no usable state (rerun) | 206 → 0.0962 C |
| 4 | 40° | 15° | unavailable (rerun) | 207 → 0.19 C |
| 5 | 85° | 45° | unavailable (rerun) | 199 → 0.563 C |

**c_shape**

| Frame | Pose | Step | Last answer | Cold |
|---:|---:|---:|---|---|
| 0 | 0° | — | 0 → 0 given | 152 → 45.5 M |
| 1 | 5° | 5° | 8.55 → 0.076 C | 152 → 43.1 M |
| 2 | 10° | 5° | 8.56 → 0.124 C | 152 → 50.3 M |
| 3 | 25° | 15° | 25.3 → 0.747 C | 151 → 49 M |
| 4 | 40° | 15° | 25.3 → 3 C | 150 → 45.3 M |
| 5 | 85° | 45° | 68.9 → – no usable state | 153 → 63.6 M |

- **Noise raises the carried ends.** Asymmetric reached 0.25% to 0.72%, against 0.02% to 0.19% on clean data. c_shape reached 0.08% to 3.0%, against 0.004% to 0.17%.
- **Hook frame 3 (rerun, GPU alone).** The schedule completed, but the returned outline crosses itself. No accepted state was ever within 5%: the stage ends fell from 8.19% to 5.45% and stayed valid up to `full_5_M31`, and the outline crossed itself from `full_6_M37` on, at 5.11%. So frames 4 and 5 of that arm were not fitted.
- **Stops.** Carried fits that tracked stopped at the noise level after 627 to 1368 units. The exception is c_shape at 40°, which completed its schedule after 4904 units. The cold fits on asymmetric and hook also stopped at the noise level.

[Figures](figures/) · [Records](../../../../results/bem/turning_target_c4/2026-12-20/d0/sequence/)

## Work and time

Work units are the runner's ledger and do not change with GPU load. Seconds are given only for fits that had the GPU alone (coordinator's decision of 21 December). Archived frame-0 fits come from 19 November.

**What the seconds leave out.** All seconds here are the runner's fit clock. Setup before the fit (elapsed minus fit seconds) was 0.76 to 3.23 s for the 17 carried fits with the GPU alone, 16 of them between 2.8 and 3.2 s. For the 11 cold fits with the GPU alone it was 0.43 to 0.46 s, probably because the weak-contrast start had already started the GPU backend before the clock began. Within a stage, a step's seconds are placed by its share of the stage's work units, so the times to within 5% are exact only at stage edges.

**What a work unit costs.** Most fits with the GPU alone cost 7.6 to 11.4 ms per unit, including the cold c_shape fits that ended in numerical failure. Fits that struggled cost 19 to 70 ms per unit even with the GPU alone: the 45° steps, hook's 15° steps at the wall, and noisy c_shape at 40°. So work units understate the time of a hard fit.

**Clean, asymmetric** (GPU alone throughout):

| Frame | Last answer: units · s | First within 5%: units · s | Cold: units · s | First within 5%: units · s |
|---:|---:|---:|---:|---:|
| 1 | 2149 · 17.0 | 76 · 0.69 | 2548 · 19.4 | 183 · 1.45 |
| 2 | 2206 · 17.6 | 76 · 0.65 | 2467 · 19.2 | 178 · 1.43 |
| 3 | 2529 · 20.9 | 133 · 1.08 | 2547 · 20.3 | 201 · 1.70 |
| 4 | 3061 · 27.0 | 133 · 1.12 | 2466 · 19.2 | 177 · 1.41 |
| 5 | 3061 · 111.7 | never | 2564 · 19.7 | 180 · 1.40 |

**Elsewhere, in work units.** First within 5%:
- **Clean hook:** the carried fit 76 to 247 units; the cold fit 565 to 722.
- **Noisy asymmetric:** 76 to 133 against 167 to 198.
- **Noisy hook:** 76 against 591 to 1286.
- **Noisy c_shape:** 76 to 247, except 2356 at 40°. The cold fit never got within 5%.

With the GPU alone, noisy c_shape's carried fits took 5.7 s at 5° and 10.6 s at 25°. The cold fits took 48 to 61 s and missed.

[Every fit's work, stop and contrast](#tables-of-work) · [Step traces](figures/)

## Comparisons

1. **Last answer against cold.**
   - The cold fit recovered every frame of asymmetric and hook, clean and noisy, including 85°. It missed every c_shape frame.
   - On asymmetric and hook, the carried fit was within 5% 1.3 to 8.7 times sooner, in work units. The gain is largest on 5° steps of hook.
   - It lost every 45° step.
2. **Fitted against given frame 0.** Asymmetric and hook started from 0.015% and 0.18% fitted outlines, and c_shape from the truth. All three tracked 5° and 15° steps on clean data. This activity did not run any case both ways, so it cannot separate the start from the case.
3. **Contrast 4 against activity 03's 13.3.**
   - At 13.3, with a given frame 0, both cases also tracked every 5° and 15° step and lost 45° ([activity 03](../03_test_tracking_a_turning_target_from_a_known_first_frame/results.md)).
   - At contrast 4, hook's carried ends are larger: 0.30% to 2.02%, against 0.0006% to 0.022%. Asymmetric's are 0.02% to 0.19%, against 0.019% to 0.108%.
   - Contrast is not the only difference for hook. Its frame 0 was fitted at 0.18% here, but exact at 13.3, and its two 15° fits here stopped at the wall. Either could also enlarge its ends.
   - The step limit is the same at both contrasts.
4. **Clean against 1% noise.** Noise raised every carried end and cost hook its 15° steps. Asymmetric and c_shape kept the same step limit.

## Reruns

Five last-answer fits stopped at the wall while another user's jobs shared the GPU. The coordinator approved rerunning them, and the three fits that depend on them, on a free GPU. The first tries are kept as `record_first_try.json`, beside their attempt folders.

| Slot | First try (GPU shared) | Rerun (GPU alone) |
|---|---|---|
| clean hook 3 | 22.6 → 5.24 M, wall, 1910 units | 22.6 → 1.45 C, wall, 4734 units |
| clean hook 4 | 23 → 9.27 M, wall, 457 units | 22.6 → 2.02 C, wall, 3062 units |
| clean hook 5 | 61.6 → – no usable state, 857 units | 61.5 → 43.6 M, numerical failure, 1959 units |
| clean c_shape 5 | 68.9 → 24.1 M, wall, 2737 units | 68.9 → 20 M, wall, 3592 units |
| noisy asymmetric 5 | 46.7 → 47.6 M, wall, 1027 units | 46.7 → 47.7 M, wall, 1711 units |
| noisy hook 3 | 22.7 → 7.65 M, wall, 1387 units | 22.7 → – no usable state, 3213 units |
| noisy hook 4 | 23.9 → – no usable state, 1085 units | unavailable (no predecessor) |
| noisy hook 5 | unavailable | unavailable |

The shared GPU turned two clean hook frames from corrected into missed. The other six slots did not track either time.

**Cold fits not rerun.** The reruns covered last-answer fits only. Six cold fits also stopped at the wall on a shared GPU and were kept as they are: clean c_shape frames 1 to 5, and noisy c_shape frame 0. So "the cold fit missed every clean c_shape frame" rests on fits the wall cut short. Other c_shape cold fits point the same way: the archived clean frame 0 (19 November) and the five noisy cold fits of frames 1 to 5, all with the GPU alone, ended in numerical failure at 43% to 64%.

## Settings, checks and failures

- **Run dates.**
  - Checks: 20 December 2026, 23:13 to 23:38 UTC.
  - Production started at 23:39:02 (`034ab9dbb`) and paused as planned at 00:31:36 on 21 December, at the noisy c_shape base check.
  - It resumed at 00:35:21 (`afb93ce08`), waited for a free GPU until 00:47:52, and finished at 01:09:50.
- **Attempts:** 70 of the 119 allowed.
  - Two base checks and 52 first-pass production fits.
  - 6 rerun fits: two of the eight rerun slots were unavailable and ran no fit.
  - 10 noisy c_shape fits.
  - [Tickets](../../../../results/bem/turning_target_c4/2026-12-20/attempts/)
- **Method.** `modal_muller` + `slider`, real data only, recovered contrast, localization none, the 120 s wall checked between trials, one fit at a time on the RTX 5090.
  - Carried fits entered the full catalog at `full_1_M11`, stored band 192.
  - Cold fits started from the centred 65 mm circle with the weak-scatterer contrast, then the warm-up, ladder and full stages.
  - Noisy fits were told each frequency's noise level.
- **Checks.**
  - **Base check:** run twice, under the first driver and the reviewed one. Both repeated the 19 November `asymmetric__c4` fit exactly (same stages and outcome, area-error difference 0) in 20.2 and 19.5 s.
  - **Frame-0 control:** matched the sealed catalog to 1.1 × 10⁻¹⁵.
  - **Frames:** the 15 new frames passed N1024 vs N2048 at worst 1.8 × 10⁻¹³, against 10⁻⁸, in 88 to 90 s each on the CPU.
  - **Noise check:** frame-0 noise equals the shared arrays, and realised levels were 0.72% to 1.41%.
  - **Truth check:** the 10 contrast-4 frame truths equal activity 03's byte for byte.
  - [Checks](../../../../results/bem/turning_target_c4/2026-12-20/checks/)
- **Noisy base check.** Asymmetric and hook matched their saved noisy fits exactly. c_shape did not, and the coordinator cleared it as a **disclosed mismatch**: "the mismatch is where the wall fell, not a code change."
  - Both c_shape fits stopped at the wall, with the same settings and declared noise.
  - Today's reached `full_3_M19` in 120.1 s; the saved one reached `full_6_M37` in 229.6 s.
  - Area errors: 45.5% against 42.4%.
  - [Decision record](../../../../results/bem/turning_target_c4/2026-12-20/coordinator_decisions.json)
- **Shared GPU.** From clean hook frame 2 on, another user's jobs held the GPU at up to 97% use. Of the 61 fit records in use, 28 had the GPU alone; all 10 noisy c_shape fits did, because the launcher waited.
  - "Alone" means no compute process but the driver's own, in snapshots before and after the fit. A job that started and ended within a fit would not show.
- **Deviations from the plan.**
  - The figures show work units, not seconds, per the coordinator's decision.
  - The checks base-check record does not copy the new `gpu_alone` field; its fit's `endpoint.json` has it (true).
- **Code.**
  - [Driver](../../../../experiments/comparison/track_turning_target_c4.py), [launcher](../../../../experiments/comparison/launch_turning_target_c4.sh) and [tests](../../../../experiments/comparison/test_track_turning_target_c4.py) (13 tests).
  - [Figures](plot_tracking.py), [tables](summarise_results.py).
  - Activity 03's and 06's drivers and everything under `solvers/` are unchanged.

## What this does and does not show

- **Shows:** at contrast 4, on these three cases and this turn sequence, a carried fit tracks 5° and 15° steps from a fitted first frame on clean data, and gets within 5% after one to four accepted steps. For clean hook's 15° steps this holds only on the reruns with the GPU alone, both stopped at the wall. In all but one fit the rest of a clean fit is refinement; clean hook frame 3 went back above 5% between 42 and 54 s.
- **Does not show:**
  - steps between 15° and 45°;
  - any stopping rule that would end a carried fit once it is within 5% (only the trace shows when that happens);
  - more noise draws;
  - smooth deformation;
  - other cases.

## Tables of work

From [`summarise_results.py`](summarise_results.py). "–" in a seconds column means the GPU was shared. "Stays within 5%" is the first step from which every later step is within 5%.

**Clean**

| Case | Frame | Arm | Stop | Work units | First within 5% (work units) | Stays within 5% (work units) | Seconds (GPU alone) | First within 5% (s, GPU alone) | Stays within 5% (s, GPU alone) | Steps | Contrast | GPU |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| asymmetric | 0 | cold | COMPLETED_SCHEDULE | 2572 | 188 | 188 | 19.4 | 1.55 | 1.55 | 68 | 4.0000 | archived; trace from the base check |
| asymmetric | 1 | last answer | COMPLETED_SCHEDULE | 2149 | 76 | 76 | 17.0 | 0.69 | 0.69 | 29 | 4.0000 | alone |
| asymmetric | 1 | cold | COMPLETED_SCHEDULE | 2548 | 183 | 183 | 19.4 | 1.45 | 1.45 | 69 | 4.0000 | alone |
| asymmetric | 2 | last answer | COMPLETED_SCHEDULE | 2206 | 76 | 76 | 17.6 | 0.65 | 0.65 | 30 | 4.0000 | alone |
| asymmetric | 2 | cold | COMPLETED_SCHEDULE | 2467 | 178 | 178 | 19.2 | 1.43 | 1.43 | 68 | 4.0000 | alone |
| asymmetric | 3 | last answer | COMPLETED_SCHEDULE | 2529 | 133 | 133 | 20.9 | 1.08 | 1.08 | 34 | 4.0000 | alone |
| asymmetric | 3 | cold | COMPLETED_SCHEDULE | 2547 | 201 | 201 | 20.3 | 1.7 | 1.7 | 69 | 4.0000 | alone |
| asymmetric | 4 | last answer | COMPLETED_SCHEDULE | 3061 | 133 | 133 | 27.0 | 1.12 | 1.12 | 35 | 4.0000 | alone |
| asymmetric | 4 | cold | COMPLETED_SCHEDULE | 2466 | 177 | 177 | 19.2 | 1.41 | 1.41 | 68 | 4.0000 | alone |
| asymmetric | 5 | last answer | COMPLETED_SCHEDULE | 3061 | – | – | 111.7 | – | – | 39 | 3.1839 | alone |
| asymmetric | 5 | cold | COMPLETED_SCHEDULE | 2564 | 180 | 180 | 19.7 | 1.4 | 1.4 | 67 | 4.0000 | alone |
| hook | 0 | cold | COMPLETED_SCHEDULE | 2843 | – | – | 26.7 | – | – | 107 | 4.0000 | archived |
| hook | 1 | last answer | COMPLETED_SCHEDULE | 1712 | 76 | 76 | 17.8 | 0.8 | 0.8 | 19 | 4.0000 | alone |
| hook | 1 | cold | COMPLETED_SCHEDULE | 2452 | 645 | 645 | 22.2 | 6.22 | 6.22 | 107 | 4.0000 | alone |
| hook | 2 | last answer | COMPLETED_SCHEDULE | 1997 | 76 | 76 | – | – | – | 21 | 4.0001 | shared |
| hook | 2 | cold | COMPLETED_SCHEDULE | 2216 | 580 | 580 | – | – | – | 95 | 4.0000 | shared |
| hook | 3 | last answer | TRIAL_WALL_LIMIT | 4734 | 247 | 2358 | 120.1 | 3.79 | 57.56 | 45 | 4.0007 | alone |
| hook | 3 | cold | COMPLETED_SCHEDULE | 2315 | 565 | 565 | – | – | – | 93 | 4.0000 | shared |
| hook | 4 | last answer | TRIAL_WALL_LIMIT | 3062 | 190 | 190 | 121.1 | 2.94 | 2.94 | 24 | 4.0014 | alone |
| hook | 4 | cold | COMPLETED_SCHEDULE | 2686 | 708 | 708 | – | – | – | 104 | 4.0000 | shared |
| hook | 5 | last answer | NUMERICAL_FAILURE | 1959 | – | – | 104.4 | – | – | 26 | 3.7266 | alone |
| hook | 5 | cold | COMPLETED_SCHEDULE | 2757 | 722 | 722 | – | – | – | 109 | 4.0000 | shared |
| c_shape | 0 | cold | NUMERICAL_FAILURE | 5116 | – | – | 45.7 | – | – | 167 | 3.8821 | archived |
| c_shape | 1 | last answer | COMPLETED_SCHEDULE | 1598 | 76 | 76 | – | – | – | 21 | 4.0000 | shared |
| c_shape | 1 | cold | TRIAL_WALL_LIMIT | 4580 | – | – | – | – | – | 160 | 3.8306 | shared |
| c_shape | 2 | last answer | COMPLETED_SCHEDULE | 1655 | 76 | 76 | – | – | – | 22 | 4.0000 | shared |
| c_shape | 2 | cold | TRIAL_WALL_LIMIT | 2789 | – | – | – | – | – | 128 | 3.8979 | shared |
| c_shape | 3 | last answer | COMPLETED_SCHEDULE | 1921 | 247 | 247 | – | – | – | 27 | 4.0000 | shared |
| c_shape | 3 | cold | TRIAL_WALL_LIMIT | 3026 | – | – | – | – | – | 134 | 3.8372 | shared |
| c_shape | 4 | last answer | COMPLETED_SCHEDULE | 3536 | 247 | 247 | – | – | – | 42 | 4.0000 | shared |
| c_shape | 4 | cold | TRIAL_WALL_LIMIT | 4509 | – | – | – | – | – | 159 | 3.7471 | shared |
| c_shape | 5 | last answer | TRIAL_WALL_LIMIT | 3592 | – | – | 123.9 | – | – | 57 | 3.9324 | alone |
| c_shape | 5 | cold | TRIAL_WALL_LIMIT | 4986 | – | – | – | – | – | 167 | 3.3565 | shared |

**1% noise**

| Case | Frame | Arm | Stop | Work units | First within 5% (work units) | Stays within 5% (work units) | Seconds (GPU alone) | First within 5% (s, GPU alone) | Stays within 5% (s, GPU alone) | Steps | Contrast | GPU |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| asymmetric | 0 | cold | NOISE_DISCREPANCY_REACHED | 1261 | 190 | 190 | – | – | – | 51 | 3.9996 | shared |
| asymmetric | 1 | last answer | NOISE_DISCREPANCY_REACHED | 798 | 76 | 76 | – | – | – | 10 | 4.0000 | shared |
| asymmetric | 1 | cold | NOISE_DISCREPANCY_REACHED | 1302 | 183 | 183 | – | – | – | 52 | 4.0001 | shared |
| asymmetric | 2 | last answer | NOISE_DISCREPANCY_REACHED | 969 | 76 | 76 | – | – | – | 13 | 4.0012 | shared |
| asymmetric | 2 | cold | NOISE_DISCREPANCY_REACHED | 1238 | 167 | 167 | – | – | – | 49 | 4.0012 | shared |
| asymmetric | 3 | last answer | NOISE_DISCREPANCY_REACHED | 1368 | 133 | 133 | – | – | – | 20 | 3.9994 | shared |
| asymmetric | 3 | cold | NOISE_DISCREPANCY_REACHED | 1269 | 198 | 198 | – | – | – | 54 | 3.9999 | shared |
| asymmetric | 4 | last answer | NOISE_DISCREPANCY_REACHED | 1197 | 133 | 133 | – | – | – | 17 | 3.9998 | shared |
| asymmetric | 4 | cold | NOISE_DISCREPANCY_REACHED | 1021 | 178 | 178 | – | – | – | 48 | 3.9991 | shared |
| asymmetric | 5 | last answer | TRIAL_WALL_LIMIT | 1711 | – | – | 120.1 | – | – | 26 | 3.1138 | alone |
| asymmetric | 5 | cold | NOISE_DISCREPANCY_REACHED | 1092 | 192 | 192 | – | – | – | 50 | 3.9983 | shared |
| hook | 0 | cold | NOISE_DISCREPANCY_REACHED | 2008 | 1286 | 1286 | – | – | – | 100 | 3.9994 | shared |
| hook | 1 | last answer | NOISE_DISCREPANCY_REACHED | 798 | 76 | 76 | – | – | – | 10 | 4.0001 | shared |
| hook | 1 | cold | NOISE_DISCREPANCY_REACHED | 1496 | 660 | 660 | – | – | – | 88 | 4.0002 | shared |
| hook | 2 | last answer | NOISE_DISCREPANCY_REACHED | 1026 | 76 | 76 | – | – | – | 13 | 4.0007 | shared |
| hook | 2 | cold | NOISE_DISCREPANCY_REACHED | 1556 | 606 | 606 | – | – | – | 90 | 4.0009 | shared |
| hook | 3 | last answer | COMPLETED_SCHEDULE | 3213 | – | – | 90.8 | – | – | 29 | 4.0066 | alone |
| hook | 3 | cold | NOISE_DISCREPANCY_REACHED | 1484 | 591 | 591 | – | – | – | 84 | 3.9996 | shared |
| hook | 4 | cold | NOISE_DISCREPANCY_REACHED | 1562 | 612 | 612 | – | – | – | 85 | 3.9998 | shared |
| hook | 5 | cold | NOISE_DISCREPANCY_REACHED | 1876 | 1154 | 1154 | – | – | – | 95 | 3.9989 | shared |
| c_shape | 0 | cold | TRIAL_WALL_LIMIT | 4568 | – | – | – | – | – | 160 | 3.7892 | shared |
| c_shape | 1 | last answer | NOISE_DISCREPANCY_REACHED | 627 | 76 | 76 | 5.7 | 0.75 | 0.75 | 8 | 3.9998 | alone |
| c_shape | 1 | cold | NUMERICAL_FAILURE | 5327 | – | – | 60.8 | – | – | 169 | 3.9601 | alone |
| c_shape | 2 | last answer | NOISE_DISCREPANCY_REACHED | 627 | 76 | 76 | 5.7 | 0.74 | 0.74 | 8 | 4.0008 | alone |
| c_shape | 2 | cold | NUMERICAL_FAILURE | 5169 | – | – | 57.4 | – | – | 168 | 3.6880 | alone |
| c_shape | 3 | last answer | NOISE_DISCREPANCY_REACHED | 1197 | 247 | 247 | 10.6 | 2.29 | 2.29 | 16 | 3.9991 | alone |
| c_shape | 3 | cold | NUMERICAL_FAILURE | 5325 | – | – | 54.1 | – | – | 169 | 3.7444 | alone |
| c_shape | 4 | last answer | COMPLETED_SCHEDULE | 4904 | 2356 | 2356 | 94.7 | 38.74 | 38.74 | 46 | 3.9998 | alone |
| c_shape | 4 | cold | NUMERICAL_FAILURE | 5150 | – | – | 50.7 | – | – | 168 | 3.8381 | alone |
| c_shape | 5 | last answer | TRIAL_WALL_LIMIT | 2985 | – | – | 120.1 | – | – | 41 | 3.8252 | alone |
| c_shape | 5 | cold | NUMERICAL_FAILURE | 5184 | – | – | 48.0 | – | – | 169 | 3.4805 | alone |