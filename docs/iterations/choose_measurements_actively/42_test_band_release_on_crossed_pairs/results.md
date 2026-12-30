# Keep the scheduled release on these crossed starts

30 December 2026 · Activity 42 · investigator-policy · [Plan](plan.md)
· [Driver][driver] · [Run and timings][state] · [All ten paths][raw]

**The proposed rule lost the star and left C shape unfinished.** Both
fits bought pair four at 0.6 GHz. Neither opened the full shape or
update band. Keep the existing crossed schedule for now.

| At six links | Star area error | Star fit + choice | C area error | C fit + choice |
|---|---:|---:|---:|---:|
| Existing crossed baseline | 2.98% | 1.50 s | 2.70% | 1.60 s |
| Scheduled slider, chosen angles | 2.98% | 3.67 s | 2.70% | 2.63 s |
| Combined policy | 27.61% | 4.58 s | 3.06% | 1.54 s |

The two scheduled fits passed the star data check but did not settle.
Both passed and settled on C. The combined policy lost the C success
and failed the planned comparison. These are two shapes on one new
noise draw. We cannot separate moving the fourth acquisition earlier
from changing the band rule in this comparison.

## What changed during fitting

All starts used 0°→120°, 120°→240°, 240°→0°. The original and matched
scheduled paths fitted five cumulative frequency sets on these three
links before buying link four. The measured paths split the second
stage. Twelve real values left no spare rows for twelve free numbers.

The table follows the combined paths. Each entry shows free stored
numbers including material, then the normal update order M. The last
two columns give raw misfit at 48 nodes. The unaltered three-link
0.6 GHz entry is a request for data, with no fitted step.

| Highest GHz | Links | Star free / M | C free / M | Star misfit | C misfit |
|---:|---:|---:|---:|---:|---:|
| 0.4 | 3 | 6 / 2 | 6 / 2 | 6.41 | 0.01 |
| 0.6 | 3 | 6 / 2 | 6 / 2 | 39.00 | 1,095.86 |
| 0.6 | 4 | 12 / 5 | 12 / 5 | 21.27 | 11.72 |
| 0.8 | 4 | 12 / 5 | 12 / 5 | 471.91 | 22.38 |
| 1.0 | 4 | 12 / 5 | 16 / 7 | 725.77 | 30.13 |
| 1.2 | 4 | 16 / 7 | 16 / 7 | 1,151.30 | 15.53 |
| 1.2 | 5 | 16 / 7 | 16 / 7 | 1,895.27 | 31.06 |
| 1.2 | 6 | 22 / 7 | 16 / 7 | 2,540.47 | 39.32 |

### Star

- At [0.8 GHz][star08] the proposed 16-number, M 7 step predicted
  a 1,438 cost drop against 844 for holding. Its change outside the
  current data columns was only **0.815 noise units**. The proposed
  threshold of one kept 12 numbers and M 5. At [1.0 GHz][star10]
  that candidate again fell short at 0.95.
- At [1.2 GHz][star12] the fit opened 16 numbers with M 5, then
  raised M to 7. It hit 120 accepted steps. At [six links][star6]
  it opened 22 with M 7. The trial opening 28 crossed itself and was
  refused. The final predicted drops were 70.09 and 80.39.
- Across that path slider refused 36 crossing trials. The finer check
  rejected another 37 after cost decreased, 21 at five links and 16
  at six. No accepted outline crossed at 16,384 points.
- With [fixed additions][star-fixed] the first four attempts to open
  12 numbers failed to lower cost. That path held six through the
  entire four-link ladder and ended at 12 with M 5, also failing.

This identifies where the rule withheld detail. It does not establish
that the rejected 0.8 GHz proposal would have worked. A large predicted
drop was also followed by an actual increase on the fixed path.

### C shape

At [four links and 1.2 GHz][c4] the strongest proposed move beyond
16 numbers produced only 0.16 noise units outside the current columns.
At [five links][c5] both candidates were below 0.05. At [six][c6]
the entering misfit was 49.84, already below the 72.6 noise target.
The fit continued on all rows but the controller kept the same bands.

The final raw misfit passed. The predicted drop rose from 1.00e-9 at
48 nodes to 5.13e-5 at 96, above the 1e-6 settlement limit. The
[fixed additions][c-fixed] also ended at 16 with M 7 and missed
settlement. Lower raw misfit than the baseline did not improve area.

## Pair choices

All 18 new choices by information gain put transmitter and receiver
within 0.000008° of each other. Angles below give the transmitter.
Fixed paths added same-site links at 60°, 180° and 300° after the
same crossed start. All additions bought one ordered link each.

| Shape | Choice rule and timing | Fourth | Fifth | Sixth |
|---|---|---:|---:|---:|
| Star | [Existing][star-old] | 270.401° | 335.477° | 359.282° |
| Star | [Scheduled slider][star-scheduled] | 270.401° | 335.477° | 359.280° |
| Star | [Combined][star-choice] | 285.477° | 326.892° | 262.602° |
| C shape | [Existing][c-old] | 208.267° | 187.135° | 282.162° |
| C shape | [Scheduled slider][c-scheduled] | 208.267° | 187.135° | 282.162° |
| C shape | [Combined][c-choice] | 102.043° | 210.580° | 177.045° |

The early fourth choices saw two frequencies and the 12-number
design mask. Choices five and six saw all frequencies. Within each
slider schedule, chosen angles gave smaller area errors on both
shapes than fixed additions. On the measured schedule this reduced
star error from 42.99% to 27.61% but left it far above baseline.

## Endpoint checks

Area error is missing plus excess area as a share of true area.
The data check requires both raw misfits at most 79.082 rounded for
60 real values. Settlement requires both predicted drops at most 1e-6.
Every final curve passed the geometry checks. Only the three scheduled
C paths passed all conditions including the full band.

| Shape | Path | Area | Contrast | Raw 48 | Raw 96 | Data | Settled | Full |
|---|---|---:|---:|---:|---:|---|---|---|
| Star | [Existing][star-old-score] | 2.98% | 3.9871 | 36.59 | 36.59 | Yes | No | Yes |
| Star | [Scheduled fixed][star-sf-score] | 3.26% | 3.9795 | 43.03 | 43.04 | Yes | No | Yes |
| Star | [Scheduled chosen][star-sc-score] | 2.98% | 3.9871 | 36.59 | 36.59 | Yes | No | Yes |
| Star | [Measured fixed][star-mf-score] | 42.99% | 3.7882 | 4,697.17 | 4,697.39 | No | No | No |
| Star | [Combined][star-score] | 27.61% | 3.7395 | 2,540.47 | 2,556.90 | No | No | No |
| C | [Existing][c-old-score] | 2.70% | 3.9897 | 41.62 | 41.62 | Yes | Yes | Yes |
| C | [Scheduled fixed][c-sf-score] | 3.98% | 3.9948 | 37.05 | 37.05 | Yes | Yes | Yes |
| C | [Scheduled chosen][c-sc-score] | 2.70% | 3.9897 | 41.62 | 41.62 | Yes | Yes | Yes |
| C | [Measured fixed][c-mf-score] | 3.18% | 3.9970 | 38.71 | 38.72 | Yes | No | No |
| C | [Combined][c-score] | 3.06% | 4.0173 | 39.32 | 39.32 | Yes | No | No |

## Timing and limits

Seconds on one CPU thread. Fit includes the shared warm-up and band
decisions. Total adds placement. Wall adds acquisition, I/O and
post-run checks, charging the shared start to every path. Wall values
sum each path's measured execution and later replay durations. Steps
count accepted moves including warm-up. Totals use unrounded times.

| Shape | Path | Fit | Choose | Total | Wall | Steps |
|---|---|---:|---:|---:|---:|---:|
| Star | Existing | 0.925 | 0.575 | 1.499 | 3.476 | 114 |
| Star | Scheduled fixed | 3.404 | 0 | 3.404 | 6.389 | 302 |
| Star | Scheduled chosen | 3.105 | 0.563 | 3.669 | 6.460 | 265 |
| Star | Measured fixed | 1.661 | 0 | 1.661 | 3.840 | 129 |
| Star | Combined | 4.155 | 0.426 | 4.582 | 7.698 | 352 |
| C | Existing | 1.036 | 0.566 | 1.602 | 4.322 | 209 |
| C | Scheduled fixed | 2.528 | 0 | 2.528 | 5.808 | 271 |
| C | Scheduled chosen | 2.106 | 0.528 | 2.634 | 5.737 | 222 |
| C | Measured fixed | 0.985 | 0 | 0.985 | 3.502 | 85 |
| C | Combined | 0.985 | 0.559 | 1.544 | 4.028 | 82 |

The combined local band comparisons took 0.021 s on star and 0.010 s
on C inside fit time. Star spent 609 trials after warm-up against
217 for the existing path. Both scheduled slider paths on star hit
the 120-step limit at three links. No path hit the 300 s limit.

## Reproduction and checks

- Ran 22:32:26–22:33:15 UTC with [the frozen plan](plan.md) and
  source `d831f76eb`. All paths returned by 22:32:57 before truth
  scoring. [The manifest][state] keeps input and output hashes.
- TG-002 star and C, true contrast 4 estimated from 2. One centred
  65 mm start, no localisation. Draw 40 shared by arrival slot.
  Each real and imaginary component has noise scale 0.0004445.
  The [star][warm-star] and [C][warm-c] 0.4 GHz band-1 modal Müller
  and slider warm-ups took four and nine accepted steps respectively.
- In the [inverse chain][chain] the experimental [nodal rows][rows]
  replace the default modal calculation after warm-up. [B6][prepare]
  maps normal steps into the stored mask. [B8–C9][atlas] compare
  moves. [C11][trial] checks a finite decrease. [C12][loop] carries
  the state and decides whether to ask for a link. No defaults changed.
- [Three unit checks][tests] passed with unittest. The environment
  lacked a runnable pytest module. [Replay][check] checked all 80
  stages and 1,966 accepted post-warm-up moves. The largest reading
  difference was 1.37e-16 or less. No accepted fine crossing appeared.
- Every [choice][picker] was saved before its new observation. Direct
  gain checks differed by less than 1.4e-12. One of 36 refinements
  warned of precision loss on [C link five][warning]. The winner had
  the best recorded gain. No path or failure was discarded.

The test changed the timing of acquisition and the release decisions
together. The matched scheduled slider followed the baseline closely.
The evidence supports keeping the scheduled releases while retaining
the atlas as a diagnostic. It gives no general ranking across noise draws.

[driver]: ../../../../experiments/choose_next_pair/crossed_release.py
[state]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/state.json
[raw]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/
[star08]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_4.json
[star10]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_5.json
[star12]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_6.json
[star6]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/stage_8.json
[star-fixed]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/measured_fixed/
[c4]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/stage_6.json
[c5]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/stage_7.json
[c6]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/stage_8.json
[c-fixed]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/measured_fixed/
[star-old]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/existing/
[star-scheduled]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/scheduled_chosen/
[star-choice]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/choice_4.json
[c-old]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/existing/
[c-scheduled]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/scheduled_chosen/
[c-choice]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/choice_4.json
[star-old-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/existing/score.json
[star-sf-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/scheduled_fixed/score.json
[star-sc-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/scheduled_chosen/score.json
[star-mf-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/measured_fixed/score.json
[star-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/combined/score.json
[c-old-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/existing/score.json
[c-sf-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/scheduled_fixed/score.json
[c-sc-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/scheduled_chosen/score.json
[c-mf-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/measured_fixed/score.json
[c-score]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/score.json
[warm-star]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/star/warmup.json
[warm-c]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/warmup.json
[chain]: ../../../reference/inverse_information_chain.md
[rows]: ../../../../experiments/choose_next_pair/crossed_release.py#L117
[prepare]: ../../../../experiments/choose_next_pair/crossed_release.py#L130
[atlas]: ../../../../experiments/choose_next_pair/crossed_release.py#L175
[trial]: ../../../../experiments/choose_next_pair/crossed_release.py#L222
[loop]: ../../../../experiments/choose_next_pair/crossed_release.py#L254
[tests]: ../../../../experiments/choose_next_pair/test_crossed_release.py
[check]: ../../../../experiments/choose_next_pair/crossed_release.py#L422
[picker]: ../../../../experiments/choose_next_pair/crossed_release.py#L37
[warning]: ../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/c_shape/combined/choice_5.json
