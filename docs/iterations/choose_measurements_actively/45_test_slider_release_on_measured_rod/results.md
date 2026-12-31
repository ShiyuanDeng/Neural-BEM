# Slider improved the recorded adaptive fit and worsened the fixed fit

31 December 2026 · Activity 45 · investigator-policy · [Plan](plan.md)
· [Frozen paths][closed] · [Scores and effects][scores] · [Driver][driver]

**Late scheduled release did not transfer uniformly to the measured rod.**
With the same six links as [41][prior], withheld error fell from 31.11%
to **24.33%** on its adaptive sequence and rose from 29.36% to **41.65%**
on its fixed sequence. Both new fits hit the step limit and missed
settlement. The fixed case lost accuracy particularly at 5 and 6 GHz.

**Choosing again gave 24.96%**, with 6.084 s fitting and 0.377 s
ranking. This was an online decision test on archived measurements.
The slightly lower 24.33% used the old choices supplied in advance.
The difference is 0.63 percentage points on one rod.

## What changed from 41

[41][prior] already finished the 2–6 GHz ladder on three links before
adding link four. It opened 6, 12, 16, 22 and 28 free numbers including
material. Its nodal stages moved Cartesian coefficients directly.

Here the late scheduled path kept that timing and those counts. It used
[slider][prepare] to ask for normal motion of orders 2, 5, 7, 10 and 13
within each stored shape. Material remained free. The damping, speed
constraints and six-link constrained moves now act in these coordinates.
This changes the numerical path even with the same objective.

### Same links, separate comparison with the finished 41 fits

The primary score is the root mean square of five relative complex
field errors at 96 nodes on the same 144 withheld links. Lower is
better. Area error is missing plus excess area divided by the nominal
disk area without alignment. Times below exclude selecting links.

| Recorded links | Return | Withheld | Area | Radius mm | Permittivity | Fit s | Steps |
|---|---|---:|---:|---:|---:|---:|---:|
| Fixed | [41 finished][oldfixed] | 29.36% | 36.36% | 14.37 | 3.873 | 3.928 | 256 |
| Fixed | [45 late scheduled][fls] | 41.65% | 62.70% | 11.02 | 5.327 | 11.873 | 333 |
| Adaptive | [41 finished][oldactive] | 31.11% | 55.80% | 10.83 | 5.073 | 6.618 | 118 |
| Adaptive | [45 late scheduled][als] | 24.33% | 42.05% | 16.02 | 3.143 | 6.139 | 274 |

On fixed links the changes were +12.29 points withheld and +26.34
points area. On recorded adaptive links they were −6.78 and −13.76.
Neither 41 endpoint settled. Its adaptive choices took another 0.347 s.
Its six-link continuation was added after a stall. We specified the
same opportunity in advance for every path here.

## Timing and release within slider

**Early** adds link four before fitting 2–3 GHz. **Late** adds it after
fitting 2–6 GHz with three links. All paths then fit four at 2–6 GHz,
add five and fit, then add six and fit. **Scheduled** opens both bands
at each ceiling. **Measured** requires support in the current readings
and an actual decrease before opening a band.

Both tables reuse exact [fixed][fixed] or [adaptive][active] readings
from 41. No choices were made in these eight replays. The fitted error
uses the acquired links at 48 nodes. The working scale is 20%. The
measurement noise is unknown. No statistical pass threshold applies.

| Links | Link four | Release | Withheld | Fitted | Area | Fit s | Steps / trials | Settled |
|---|---|---|---:|---:|---:|---:|---:|---|
| Fixed | Early | [Measured][fem] | 29.41% | 23.62% | 36.22% | 5.305 | 317 / 476 | No |
| Fixed | Early | [Scheduled][fes] | 29.37% | 23.48% | 36.38% | 3.351 | 201 / 333 | No |
| Fixed | Late | [Measured][flm] | 29.41% | 23.62% | 36.22% | 5.567 | 340 / 499 | No |
| Fixed | Late | [Scheduled][fls] | 41.65% | 25.24% | 62.70% | 11.873 | 333 / 556 | No |
| Adaptive | Early | [Measured][aem] | 24.65% | 21.56% | 44.39% | 1.219 | 81 / 80 | Yes |
| Adaptive | Early | [Scheduled][aes] | 24.31% | 20.95% | 41.86% | 5.541 | 344 / 490 | Yes |
| Adaptive | Late | [Measured][alm] | 24.65% | 21.56% | 44.39% | 1.071 | 62 / 63 | Yes |
| Adaptive | Late | [Scheduled][als] | 24.33% | 20.96% | 42.05% | 6.139 | 274 / 403 | No |

### Effects in percentage points

Changes use unrounded values. Negative means lower error. The interaction
subtracts the timing effect with measured bands from the timing effect
with scheduled bands. Values below 0.001 points in magnitude show as zero.

| Change | Fixed withheld | Adaptive withheld | Fixed area | Adaptive area |
|---|---:|---:|---:|---:|
| Late minus early, measured | 0.000 | 0.000 | 0.000 | 0.000 |
| Late minus early, scheduled | +12.284 | +0.019 | +26.323 | +0.181 |
| Scheduled minus measured, early | −0.046 | −0.337 | +0.152 | −2.525 |
| Scheduled minus measured, late | +12.238 | −0.318 | +26.474 | −2.344 |
| **Interaction** | **+12.284** | **+0.019** | **+26.323** | **+0.182** |

The large timing cost appears only with scheduled bands on fixed links.
For the recorded adaptive links, early scheduled was the only replay
that both opened all bands and settled. The two measured versions
settled in a smaller space, giving up about 0.3 points of withheld
accuracy while saving more than four seconds each.

### Where the paths separated

- **2–3 GHz.** All fits carried the same warm result without a move.
  Error was 18.91% with three links, 18.13% with the early fixed link
  and 19.08% with the early recorded adaptive link. All were within
  scale. Scheduled release opened 12 and order 5. Measured held 6
  and order 2. Early arrival was imposed independently of that test.
- **2–4 GHz.** On three links the measured proposal to open 12 and
  order 5 produced only [0.814 working units][late4] outside the old
  columns. It stayed at 6 and order 2. The [scheduled path][sched4]
  used 16 and order 7. Its radius was 9.77 mm and permittivity 5.32,
  versus 9.93 mm and 5.13 for [41's Cartesian step][shared41].
- **2–6 GHz before link four.** The [scheduled path][sched6] hit 120
  steps at 9.02 mm and 6.39. The [measured path][meas6] finished at
  14.37 mm and 3.86. Its 2–5 and 2–6 GHz release trials failed to
  lower cost. Across all measured paths only 12 and order 5 eventually
  opened. On [late adaptive][lastmeas] even that waited until link six.
- **Fixed, scheduled.** With early acquisition, the [five-link fit][early5]
  had 10.19 mm and 5.53. [Late acquisition][late5] left 8.89 mm and
  6.70. At six, the early path moved through all 120 ordinary steps.
  Late stalled after 30. The remaining constrained moves lowered its
  fitted error from 38.54% to 25.24%, but it remained small and dense.

## Fresh choices on the measured grid

The [online path][online] ran first. Its only shared inputs were the
start, calibration, allowed keys, objective and settings. At each
choice 36 transmitters and 72 receivers supplied 1,764 measured links.
Removing 144 reserved keys left 1,620 before subtracting used links.
Angles below are nominal. Subtract 2.5° from each transmitter label
for its physical angle. Transmitter and receiver radii are 720 and 760 mm.

| Addition | 41 recorded | Fresh winner | Available | Gain, nats | Ranking s |
|---|---|---|---:|---:|---:|
| [4][pick4] | 180°→120° | 170°→110° | 1,617 | 3.347 | 0.138 |
| [5][pick5] | 10°→310° | 300°→240° | 1,616 | 2.032 | 0.133 |
| [6][pick6] | 290°→230° | 10°→310° | 1,615 | 1.578 | 0.106 |

Each grid was saved [before its reveal][reveals]. Independent gains
agreed within 1.14e−13 nats. Ranking took 0.377 s using 41's clock,
or 1.184 s including the independent checks. Fit plus ranking took
6.461 s with 274 accepted steps and 402 nodal trials.

The fresh path gave 20.12% fitted error, 24.96% withheld error and
43.30% area error. It beat 41's adaptive return by 6.15 points on
withheld data but changed both fitting and selection. It finished
4.40 points below 41's fixed return on withheld error while its area
error was 6.93 points higher. The nominal reference position is approximate.

### Withheld error by frequency

| Path | 2 GHz | 3 GHz | 4 GHz | 5 GHz | 6 GHz |
|---|---:|---:|---:|---:|---:|
| 41 fixed | 28.90% | 22.70% | 30.62% | 25.23% | 37.24% |
| 45 fixed late scheduled | 22.01% | 21.23% | 33.94% | 48.16% | 65.33% |
| 41 adaptive | 19.54% | 22.25% | 24.02% | 34.03% | 47.20% |
| 45 adaptive late scheduled | 18.75% | 23.50% | 21.83% | 21.76% | 33.25% |
| 45 fresh late scheduled | 18.67% | 24.22% | 22.05% | 22.76% | 34.29% |

## Geometry, settlement and failures

The approximate nominal disk has radius 15 mm, centre (0, 30) mm and
relative permittivity 3 ± 0.3. Radius below is area-equivalent and
the position is the centroid. No alignment was applied. The last
column is the larger predicted drop across 48 and 96 nodes. Settlement
requires at most 1e-6. It is checked even on a step-limit exit.

| Links | Timing and release | Radius mm | Centre mm | Permittivity | Final steps / trials | Stop | Max drop |
|---|---|---:|---|---:|---:|---|---:|
| Fixed | Early measured | 14.39 | (1.91, 26.13) | 3.867 | 120 / 181 | Limit | 3.16e−6 |
| Fixed | Early scheduled | 14.37 | (1.88, 26.11) | 3.873 | 120 / 185 | Limit | 0.0251 |
| Fixed | Late measured | 14.39 | (1.91, 26.13) | 3.867 | 120 / 181 | Limit | 3.13e−6 |
| Fixed | Late scheduled | 11.02 | (1.78, 26.53) | 5.327 | 120 / 200 | Limit | 57.7 |
| Adaptive | Early measured | 16.17 | (2.04, 25.98) | 3.112 | 14 / 14 | Drop | 3.45e−9 |
| Adaptive | Early scheduled | 16.02 | (2.09, 25.94) | 3.144 | 120 / 166 | Limit | 1.74e−8 |
| Adaptive | Late measured | 16.17 | (2.04, 25.98) | 3.112 | 14 / 14 | Drop | 3.30e−9 |
| Adaptive | Late scheduled | 16.02 | (2.09, 25.93) | 3.143 | 120 / 137 | Limit | 0.0176 |
| Fresh | Late scheduled | 16.09 | (2.10, 26.06) | 3.127 | 120 / 136 | Limit | 0.197 |

Limit means 120 accepted steps. Drop means the ordinary proposal
predicted a decrease no larger than 1e-8. All nine paths kept simple
outlines and passed the geometry and resolution checks. None reached
the 20% working scale at six. Seven hit the step limit and six missed
settlement. The measured returns had 12 free numbers and order 5.
Scheduled returns had 28 and order 13.

**The three late scheduled paths needed the constrained continuation.**
The recorded adaptive and fresh paths each took zero steps at five links. At six
all 15 initial proposals on each failed the positive chord check.
The fallback ran only after the no-decrease stop, with the remaining
allowance. No reading, band or acceptance rule changed.

| Late scheduled at six | Ordinary steps | Constrained steps | Local limit on accepted moves | Failed local solves | Fitted error before → after |
|---|---:|---:|---:|---:|---:|
| [Fixed][fixed6] | 30 | 90 | 51 | 49 | 38.54% → 25.24% |
| [Recorded adaptive][active6] | 0 | 120 | 117 | 2 | 50.35% → 20.96% |
| [Fresh][fresh6] | 0 | 120 | 118 | 1 | 51.71% → 20.12% |

These local iteration limits are warnings. Each accepted trial still
passed the independent geometry checks and decreased penalised cost.
The proposal solves were approximate. The late scheduled fixed endpoint
had just 8.66e−12 clearance in squared internal units. The smallest
accepted bound across stages was 4.06e−17. This floating-point check
is conservative and sensitive near zero.

## Reproduction and limits

- On 31 December 2026, the [batch][state] started at 02:19:34 UTC.
  All paths and predictions were [frozen][closed] at 02:20:22 and
  pushed in `3f937f508`. [Scoring][scoring] decoded the 144 withheld
  columns once at 02:20:38. The values matched 41 exactly. The
  [results][scores] were pushed in `1e4d33f67`. No later fit.
- [Plan](plan.md) `1e09870c0` and [source][driver] `c8d91225c`.
  [Three checks][tests] covered the sealed warm-up, masking, prior,
  slider map, chord derivative and the old missed crossing. All passed.
  The [reader][reader] used incident-only calibration on the original
  2001 table. Ordered geometry, air units and the 0.4 m conversion
  between physical and internal lengths match 41.
- One centred 26 mm circle at permittivity 2, no localisation or grid
  search. [Shared warm-up][start] used band-1 modal Müller and slider
  on real 2 GHz, three steps in 0.301 s. The 2 GHz transfer had no
  moves. We reused the three-link fits across paths. Each took eight
  stages after warm-up, counting an imposed arrival as one stage.
- In the [inverse chain][chain], the [nodal fields][fields] replace
  modal fields after warm-up. [B6][prepare] maps normal directions,
  [B8][local] includes 41's low-order shape smoothing and log material
  prior about the start. [B8–C9][atlas] compare openings. [C9][fallback]
  includes the chord bound after a six-link stall. [C11][attempt]
  checks the trial. [C12][fit] carries the accepted state. This is
  experimental. No maintained defaults or pages changed.
- The 20% scale comes from the current acquired field norm at each
  frequency. Measured release requires two spare real rows, one
  working unit of predicted change outside existing data columns,
  more predicted decrease than holding, and a valid decreasing trial.
  No measured noise estimate or chi-squared cutoff was used.
- [Replay checks][checks] covered 47 distinct stages and 1,926 new
  accepted moves. Of 2,887 trials, 589 failed to decrease cost, 320
  failed the chord bound and 52 failed the local solve. We kept all.
  Guards used 48 points for the bound (96 on neighbours), 16,384
  samples and two shifted 65,536 grids. No endpoint triggered the
  small-radius, high-material collapse check.
- The maximum acquired field difference between resolutions was
  1.36e−8 relative, below the 1% limit. Repeating the withheld score
  at 48 nodes changed it by less than 0.000001 percentage points.
  Model error can still affect both resolutions.
- One CPU thread. Clocks include shared fitting, rejected trials and
  the six-link continuation. Steps include warm-up, trials start after
  it. As in 41, separate verification, file work and scoring are outside
  fit and ranking times. The largest charged path time was 13.72 s
  against 300 s. No stage exceeded 200 of 300 allowed trials.

**Interpretation.** The fixed failure rules out treating late scheduled
slider as a general improvement. Replaying 41's adaptive sequence and
choosing afresh both improved withheld prediction over its adaptive
fit. Only the replay keeps links identical. Prior work had exposed
aggregate scores and nominal geometry. These results on one rod cannot
establish a new default or isolate the value of a different selector.

[prior]: ../41_recover_fresnel_rod/results.md
[chain]: ../../../reference/inverse_information_chain.md
[driver]: ../../../../experiments/choose_next_pair/rod_slider_release.py
[tests]: ../../../../experiments/choose_next_pair/test_rod_slider_release.py
[prepare]: ../../../../experiments/choose_next_pair/crossed_release.py#L130
[atlas]: ../../../../experiments/choose_next_pair/crossed_release.py#L175
[reader]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L73
[fields]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L151
[fixed]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/observations/preset_6.json
[active]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/observations/active_6.json
[shared41]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/fits/shared_3.json
[oldfixed]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/scores/preset_6.json
[oldactive]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/scores/active_6.json
[local]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L51
[fallback]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L62
[attempt]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L112
[fit]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L159
[checks]: ../../../../experiments/choose_next_pair/rod_slider_release.py#L309
[state]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/state.json
[closed]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/closed.json
[reveals]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/reveals.json
[start]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/start.json
[scoring]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/scoring.json
[scores]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/results.json
[fem]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/early_measured/score.json
[fes]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/early_scheduled/score.json
[flm]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_measured/score.json
[fls]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_scheduled/score.json
[aem]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/early_measured/score.json
[aes]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/early_scheduled/score.json
[alm]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/late_measured/score.json
[als]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/late_scheduled/score.json
[late4]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_measured/stage_3.json
[sched4]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/stage_3.json
[sched6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/stage_5.json
[meas6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_measured/stage_5.json
[lastmeas]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/late_measured/stage_8.json
[early5]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/early_scheduled/stage_7.json
[late5]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_scheduled/stage_7.json
[online]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/score.json
[pick4]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/choice_4.json
[pick5]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/choice_5.json
[pick6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/choice_6.json
[fixed6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/preset/late_scheduled/stage_8.json
[active6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/active/late_scheduled/stage_8.json
[fresh6]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/stage_8.json
