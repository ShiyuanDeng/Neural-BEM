# The star needs both changes to pass the data check

31 December 2026 · Activity 44 · investigator-policy · [Plan](plan.md)
· [Driver][driver] · [All effects and times][state] · [Raw records][raw]

**Neither change alone rescued the star.** On the exact links and noisy
readings from [42's combined run][previous], delaying link four alone
left 22.91% area error. Restoring scheduled release alone made it worse
at 32.68%. Both together cut error from 27.61% to **2.73%**.

Only the last of these four passed the star data check. It still missed settlement
at both resolutions, so **no star fit met all four requirements**.
C passed every requirement with scheduled release at either arrival time.

## Matched results on the combined links

Area error counts missing plus excess area as a share of true area.
Fit time includes the warm-up. Each cell uses six links and five real
frequencies. A data pass alone does not imply settlement.

| Link four | Bands | Star area | Star data | Star fit | C area | C settled | C fit |
|---|---|---:|---|---:|---:|---|---:|
| Early | Measured | [27.61%][sem] | Fail | 4.155 s | [3.06%][cem] | No | 0.985 s |
| Early | Scheduled | [32.68%][ses] | Fail | 1.541 s | [2.53%][ces] | Yes | 1.233 s |
| Late | Measured | [22.91%][slm] | Fail | 4.371 s | [3.06%][clm] | No | 1.539 s |
| Late | Scheduled | [2.73%][sls] | Pass | 3.274 s | [2.53%][cls] | Yes | 2.273 s |

**Timing and release interacted strongly on the star.** With early
acquisition, scheduled release increased area error by 5.07 points.
With late acquisition it decreased error by 20.18 points. That reversal
gives the −25.25 point interaction. Restoring both reduced error by
24.88 points overall.

### Effect of each change

Signed changes in area error, in percentage points, from unrounded
values. Negative means less error. The interaction subtracts the
measured timing effect from the scheduled timing effect.

| Change | Star combined | C combined | Star fixed | C fixed |
|---|---:|---:|---:|---:|
| Late minus early, measured | −4.70 | 0.00 | 0.00 | 0.00 |
| Late minus early, scheduled | −29.95 | 0.00 | −12.44 | 0.00 |
| Scheduled minus measured, early | +5.07 | −0.53 | −27.29 | +0.80 |
| Scheduled minus measured, late | −20.18 | −0.53 | −39.72 | +0.80 |
| **Interaction** | **−25.25** | **0.00** | **−12.44** | **0.00** |

Averaging over the other factor on the combined star gives −17.33
points for later arrival and −7.55 for scheduled release. Neither
average describes what happens when just one change is made from 42.

## Where the fits split

The common star start had 31.60% error after 0.4 GHz. At 0.6 GHz
early paths fitted four links and late paths fitted three. The raw
misfits below use **only the same original three links** at each
frequency prefix. Scoring used truth only after all paths returned.

| Star, combined | 0.6 GHz area | Raw on three | 0.8 GHz area | Raw on three | 1.2 GHz area with four links |
|---|---:|---:|---:|---:|---:|
| [Early measured][sem] | 36.06% | 16.58 | 37.21% | 316.52 | 28.16% |
| [Early scheduled][ses] | 36.06% | 16.58 | 32.68% | 189.96 | 32.68% |
| [Late measured][slm] | 31.57% | 20.85 | 31.94% | 167.92 | 34.69% |
| [Late scheduled][sls] | 30.90% | 14.38 | 18.64% | 21.78 | 5.06% |

**Early acquisition on star**

Both paths took the same 20 moves at [0.6 GHz][early06].
At [0.8 GHz][early08] measured release kept 12 free numbers and normal
order 5. Opening 16 and order 7 gave 0.815 noise units outside the
current columns, below the threshold of one.

[Scheduled release][sched08] opened 16 and order 7. Its four-link
misfit fell to 269.15 against 471.91 for measured release. Then it
accepted **zero** further moves. From [1.0 GHz][sched10] through
[link six][sched6], slider rejected 31 trials for self-intersection
and the finer crossing check rejected the other 29.

**Late acquisition on star**

At [0.6 GHz][late06] the measured rule had 12 real
readings for 12 proposed numbers and required two spare. It kept six
and order 2. At [0.8 GHz][late08] and [1.0 GHz][late10] opening 12
failed to lower cost. At [1.2 GHz][late12] the trial failed geometry.

Adding [link four][late4] still gave no decrease on the release trial.
The first successful opening came at [five links][late5]. By [six][late6]
the path reached only 22 and order 7. The [scheduled fit][prior5]
had already reached 28 and order 13 with 6.05% error before link four.
Links four, five and six reduced that to 5.06%, 3.01% and 2.73%.

**C shape**

The early fits also first split by release at 0.8 GHz. They
ended that stage at 13.38% and 12.04% error for measured and scheduled
release. Late fits split at 0.6 GHz, ending at 76.44% and 63.63%.
By the four-link 1.2 GHz fit the early and late results nearly agreed
within each rule, at 5.90% measured and 5.82% scheduled.

At six links both measured C fits kept 16 and order 7. Their entry
misfit of 49.84 was already under the 72.6 release threshold.
Both scheduled fits reached 28 and order 13. The earlier one took
109 fewer steps and saved 1.04 s with effectively equal final area.

### Fixed additions

With 60°, 180° and 300° same-site additions, only late acquisition
with scheduled release passed star data. It missed settlement. Here scheduled release
helped even when early. At [0.6 GHz][fixed06] the first wider trial
raised cost. Measured release held six, while [scheduled release][fixedsched]
retried at 12. The early scheduled star finished at 15.70% error.

The fixed measured star paths both ended at 42.99%. On C, the fixed
scheduled paths settled but had 0.80 points more area error than the
measured paths. These controls show why the direction of the accuracy
change should be reported for the specific links.

## Final checks and cost

All 16 final outlines were valid. Full success also requires 28 free
numbers and normal order 13, both raw misfits at most 79.082 rounded,
and both predicted drops at most 1e-6. These are [42's ring checks][rules].
Only the four scheduled C paths passed all of them.

Each pair of values lists 48 then 96 nodes. Bands give free numbers
including material, then normal order. Steps include warm-up, trials
start after it. Times are seconds. Each path links to stage scores.

### Star at six links

| Links and path | Area | Contrast | Bands | Raw | Drops | Data / settled | Fit s | Steps / trials |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Combined, early measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_measured/score.json) | 27.61% | 3.7395 | 22/7 | 2540.47 / 2556.90 | 70.1 / 80.4 | No / No | 4.155 | 352 / 609 |
| [Combined, early scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_scheduled/score.json) | 32.68% | 3.7397 | 28/13 | 8629.28 / 8693.95 | 4.71e+03 / 4.76e+03 | No / No | 1.541 | 64 / 159 |
| [Combined, late measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/score.json) | 22.91% | 3.8645 | 22/7 | 768.56 / 775.62 | 124 / 119 | No / No | 4.371 | 272 / 446 |
| [Combined, late scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_scheduled/score.json) | 2.73% | 3.9759 | 28/13 | 41.67 / 41.67 | 6.32e-06 / 2.54e-05 | Yes / No | 3.274 | 257 / 431 |
| [Fixed, early measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/fixed/early_measured/score.json) | 42.99% | 3.7882 | 12/5 | 4697.17 / 4697.39 | 1.68e-05 / 9.65e-05 | No / No | 1.661 | 129 / 218 |
| [Fixed, early scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/fixed/early_scheduled/score.json) | 15.70% | 3.8733 | 28/13 | 1439.91 / 1336.65 | 1.23e+03 / 1.13e+03 | No / No | 3.263 | 243 / 435 |
| [Fixed, late measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/fixed/late_measured/score.json) | 42.99% | 3.7882 | 12/5 | 4697.17 / 4697.39 | 1.68e-05 / 9.65e-05 | No / No | 2.925 | 184 / 306 |
| [Fixed, late scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/fixed/late_scheduled/score.json) | 3.26% | 3.9795 | 28/13 | 43.03 / 43.04 | 4.82e-07 / 2.84e-05 | Yes / No | 3.404 | 302 / 481 |

### C at six links

| Links and path | Area | Contrast | Bands | Raw | Drops | Data / settled | Fit s | Steps / trials |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| [Combined, early measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/early_measured/score.json) | 3.06% | 4.0173 | 16/7 | 39.32 / 39.32 | 1e-09 / 5.13e-05 | Yes / No | 0.985 | 82 / 110 |
| [Combined, early scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/early_scheduled/score.json) | 2.53% | 4.0238 | 28/13 | 36.15 / 36.15 | 5.76e-09 / 2.59e-08 | Yes / Yes | 1.233 | 114 / 112 |
| [Combined, late measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/late_measured/score.json) | 3.06% | 4.0173 | 16/7 | 39.32 / 39.32 | 1e-09 / 5.13e-05 | Yes / No | 1.539 | 125 / 158 |
| [Combined, late scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/late_scheduled/score.json) | 2.53% | 4.0238 | 28/13 | 36.15 / 36.15 | 5.76e-09 / 2.59e-08 | Yes / Yes | 2.273 | 223 / 279 |
| [Fixed, early measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/fixed/early_measured/score.json) | 3.18% | 3.9970 | 16/7 | 38.71 / 38.72 | 2.16e-10 / 3.51e-05 | Yes / No | 0.985 | 85 / 108 |
| [Fixed, early scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/fixed/early_scheduled/score.json) | 3.98% | 3.9948 | 28/13 | 37.05 / 37.05 | 9.21e-09 / 1.31e-08 | Yes / Yes | 1.689 | 161 / 157 |
| [Fixed, late measured](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/fixed/late_measured/score.json) | 3.18% | 3.9970 | 16/7 | 38.71 / 38.72 | 2.16e-10 / 3.51e-05 | Yes / No | 1.597 | 133 / 161 |
| [Fixed, late scheduled](../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/fixed/late_scheduled/score.json) | 3.98% | 3.9948 | 28/13 | 37.05 / 37.05 | 9.21e-09 / 1.31e-08 | Yes / Yes | 2.528 | 271 / 327 |

Fit clocks include reused stages, even the original comparison work
in the shared early prefix (under 0.003 s per scheduled path). No
replay chose a link. Original choice time in 42 was 0.426 s for star
and 0.559 s for C on the combined paths, zero for fixed links. The
clocks mix saved and new work and are single observations.

## Run and evidence

- Ran 31 December 2026, 01:01:56–01:02:21 UTC on one CPU thread,
  source `e5da4c91d`. All paths returned by 01:02:13 before truth
  scoring. [Raw records][raw] including rejected trials and incomplete
  recoveries were pushed in `1a3c1f33f`.
- TG-002 star and C, draw 40. True contrast 4 fitted from 2, one
  centred 65 mm start, no localisation or grid search. Noise scale
  0.0004445 per real component. Reused 42's 0.4 GHz band-1 modal
  Müller and slider warm-up, then 48-node nodal slider, checked at 96.
- Early means link four arrived before the first fit at 0.6 GHz.
  Late means after the three-link fit at 1.2 GHz. Both fitted four at
  1.2 GHz before adding five, then fitted five before adding six.
  The [driver][replay] passes only the [visible prefix][prefix] to
  fitting. No new choice or observation was made.
- All began 0°→120°, 120°→240°, 240°→0°. The [star][starobs] additions
  were near 285.477°, 326.892°, 262.602°. The [C][cobs] additions
  were near 102.043°, 210.580°, 177.045°. The replay checked both
  angles at full precision and exact equality of all noisy readings
  within each design. Each path used 30 complex readings.
- In the [inverse chain][chain] this experimental path uses [B6][b6]
  to map normal motion to the stored shape, [B8–C9][atlas] to compare
  releases, [C11][trial] to test the actual move and [C12][loop] to
  carry the fit. [Arrival times][schedule] were set in advance. This
  replay is outside the default path. No shared settings changed.
- [Three unit checks][tests] passed. All 28 inputs and 164 outputs from
  [42][prior] matched their hashes. Six whole paths and 25 other stages
  came from 42, including [three matching first releases][match].
  Eight more stages reused the new measured three-link fits.
  [Replay][check] checked 47 new stages and 1,212 accepted moves.
- Each path used eight stages after warm-up. Combined early measured
  star hit 120 steps with four links. Both late scheduled star paths
  used the saved 120-step three-link stage. No stage hit 300 trials.
  The largest time charged here was 6.02 s against 300 s. That charge
  adds the saved warm-up wall time and reused stage fit clocks to
  current execution and checks. It excludes previous I/O and checking.

This is one draw, conditional on links originally chosen by the early
measured path. It supports keeping late acquisition with scheduled
release for these star readings. It cannot say which links another
online policy would have picked, or establish a general timing rule.

[driver]: ../../../../experiments/choose_next_pair/replay_link_timing.py
[replay]: ../../../../experiments/choose_next_pair/replay_link_timing.py#L96
[prefix]: ../../../../experiments/choose_next_pair/replay_link_timing.py#L39
[schedule]: ../../../../experiments/choose_next_pair/replay_link_timing.py#L27
[match]: ../../../../experiments/choose_next_pair/replay_link_timing.py#L46
[check]: ../../../../experiments/choose_next_pair/replay_link_timing.py#L151
[tests]: ../../../../experiments/choose_next_pair/test_replay_link_timing.py
[state]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/state.json
[raw]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/
[previous]: ../42_test_band_release_on_crossed_pairs/results.md
[rules]: ../42_test_band_release_on_crossed_pairs/plan.md
[prior]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/state.json
[starobs]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/readings_6.json
[cobs]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/readings_6.json
[sem]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_measured/score.json
[ses]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_scheduled/score.json
[slm]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/score.json
[sls]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_scheduled/score.json
[cem]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/early_measured/score.json
[ces]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/early_scheduled/score.json
[clm]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/late_measured/score.json
[cls]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/c_shape/combined/late_scheduled/score.json
[early06]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_3.json
[early08]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_4.json
[sched08]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_scheduled/stage_4.json
[sched10]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_scheduled/stage_5.json
[sched6]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/early_scheduled/stage_8.json
[late06]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_2.json
[late08]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_3.json
[late10]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_4.json
[late12]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_5.json
[late4]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_6.json
[late5]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_7.json
[late6]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/combined/late_measured/stage_8.json
[prior5]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/scheduled_fixed/stage_5.json
[fixed06]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/measured_fixed/stage_3.json
[fixedsched]: ../../../../results/active_sensing/2026-12-31_separate_link_timing_from_band_release/star/fixed/early_scheduled/stage_3.json
[chain]: ../../../reference/inverse_information_chain.md
[b6]: ../../../../experiments/choose_next_pair/crossed_release.py#L130
[atlas]: ../../../../experiments/choose_next_pair/crossed_release.py#L175
[trial]: ../../../../experiments/choose_next_pair/crossed_release.py#L222
[loop]: ../../../../experiments/choose_next_pair/crossed_release.py#L254
