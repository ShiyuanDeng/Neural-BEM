# Freeing both angles improved the score but gave no area advantage

**Keep the old grid for now.** In this small comparison, free placement
raised mean area error from 13.13% to 13.49% and took longer to choose.
The difference was small. Four shapes cannot establish which policy wins
in general.

The clearest check is pair four. All three policies started from identical
data and the same fit. In all eight cases the free pair scored higher
than the grid winner. It reduced the actual area error in only two.
At pairs five and six the earlier choices had already changed the data.

![Predicted gain and area error reduction at pair four](figures/fourth_pair.png)

## What changed

Run on 28 December 2026, 15:50:07–15:51:09 UTC, by uncertainty-astra.
[Plan](plan.md) · [settings and hashes](../../../../results/active_sensing/2026-12-28_free_ring_angles/run.json)
· [summary](../../../../results/active_sensing/2026-12-28_free_ring_angles/summary.json)
· [all readings, fits and choices](../../../../results/active_sensing/2026-12-28_free_ring_angles/steps.jsonl).

Area error is missing plus excess area as a percentage of true area. Each
entry averages the same four TG-002 shapes and two noise draws. All 80
fits returned valid shapes. The cap at twice the true area affected none.

| Placement for pairs 4–6 | Four pairs | Five | Six | Mean | Mean time to choose one pair |
|---|---:|---:|---:|---:|---:|
| Old grid, any unused pair of 36 sites | 14.04% | 13.21% | 12.13% | **13.13%** | 64 ms |
| Continuous rotation, 10° gap | 14.11% | 13.30% | 12.55% | 13.32% | 57 ms |
| Both angles free | 14.25% | 13.29% | 12.92% | 13.49% | 266 ms |

Free placement missed the [planned criterion](plan.md#measures-and-limits).
It cost 0.357 percentage points against the grid and 0.162 points against
rotation. It beat the grid in one of eight draw averages and zero of four
shape averages. It beat rotation in six draws and three shapes, but the
loss on the star outweighed those wins.

| Mean across counts 4–6 and both draws | Grid | Rotate | Free |
|---|---:|---:|---:|
| Circle | 1.169% | 1.195% | 1.181% |
| Kite | 2.933% | 3.000% | 2.971% |
| Peanut | 12.802% | 13.626% | 13.409% |
| Star | 35.610% | 35.470% | 36.381% |

## Where the sensors went

- **Grid** chose 10° gaps 22 times and 160° gaps twice.
- **Free** chose 10 exact coincidences. Another 12 gaps were positive but
  below 0.000002°. Their scores differed from the best same-site choice
  by at most 0.00000000000056. There is no evidence for a useful small
  positive gap in those choices.
- The two remaining free choices were pair six on the peanut, with gaps
  of 157.15° and 164.62°. Both the grid and free search switched to a
  wide pair there. Forcing coincidence would miss those choices.

## Limits and failures

The ring family can draw the circle and kite. Their fitted data passed
the study's 95% misfit check at every count. Their mean area errors were
2.051% on the grid and 2.076% with free angles.

The family lacks the higher harmonics of the peanut and star. Neither
shape passed the misfit check at any count in any arm. Together they
accounted for 96.5% of the free-minus-grid difference. This comparison
cannot separate model error from a fit that stopped in a poor place.

At 8 of the 24 choices in each arm, one of the two estimated nearby
states was still outside the permitted material range after 12 halvings.
The study's unchanged score used it. All angle refinements returned
success. No fit was omitted or restarted.

The immediate question for improving the rule is how to recognise when
its predicted gain is trustworthy. In particular, check the fit and the
two proposed states against the data before relying on them. This run
did not test a change to the score.

## How it was measured

- [Implementation](../../../../experiments/choose_next_pair/continuous.py#L132).
  The [score](../../../../experiments/choose_next_pair/continuous.py#L35)
  averages the original information gain at the fit and two nearby linear
  estimates. The search moves both angles independently and also checks
  the same-site line. It uses the fitted model only. The search is local.
- [Acquisition](../../../../experiments/choose_next_pair/continuous_data.py#L22).
  Radius 0.30 m. First pairs at 0° and 10°, 120° and 130°, 240° and 250°.
  Five real frequencies from 0.4 to 1.2 GHz in 0.2 GHz steps. Absolute
  noise standard deviation 0.0004445 per real or imaginary component.
  Each arm got the same draw by shape, repeat, measurement number and
  frequency. Every earlier reading was retained exactly.
- [Fits](../../../../experiments/choose_next_pair/continuous_data.py#L103).
  Sealed TG-002 outlines at contrast 4, the upper limit of the ring fit.
  A single centred 65 mm circle started each fit at contrast 2. A band-1
  modal Müller and slider warm-up at 0.4 GHz recovered contrast without
  localisation. Then the ring study's ten-number fitter recovered shape
  and contrast on all readings. This second step is outside the default
  inverse path. The earlier 512-shape study used a different population
  and many starts. Its reported 9% improvement is a separate comparison.
- [Field checks](../../../../results/active_sensing/2026-12-28_free_ring_angles/checks.json).
  All selected positions and extra checks at zero, near-zero and
  fractional gaps agreed to within 2 in 10 trillion in relative norm
  across the checked groups. Modal cutoffs were 64 and 96 with workspaces
  of 128 and 192, compared with nodal Kress at 512 points. This assumes
  the scattered echo can be isolated from the direct field.
- [Serial run](../../../../experiments/choose_next_pair/compare_continuous.py).
  One CPU process, one compute thread, no workers. Total 61.83 seconds
  including data generation and checks. The eight shared fits took 2.60 s.
  Later fits took 7.61 s, 7.56 s and 7.90 s for grid, rotation and free
  angles. Selection took 1.53 s, 1.36 s and 6.39 s respectively.
- [Eight tests](../../../../experiments/choose_next_pair/test_continuous.py)
  passed. The saved rows were checked for completeness, preserved readings,
  distinct reciprocal pairs, the initial comparison and the reported means.
  The [figure script](../../../../experiments/choose_next_pair/plot_continuous.py)
  reads only the saved steps. Its draw labels 1 and 2 correspond to
  repeat indices 0 and 1.
