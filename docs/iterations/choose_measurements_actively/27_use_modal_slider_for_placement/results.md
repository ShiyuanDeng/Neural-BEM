# Modal slider fit with physical placement neighbours

30 December 2026. The [planned check](plan.md) passed on the saved
TG-002 C-shape draw 2, mixed links. Both five-frequency fits passed the
95% data check at both resolutions. The four-pair fit carried all 28
numbers exactly and reached contrast 4.0231.

## What changed

The experimental [stage](../../../../experiments/choose_next_pair/modal_fit.py)
uses the default modal Müller service for A1–A4 and B7. B6 prepares slider
directions in the released Cartesian components. C9 applies the ring
penalty and speed, radius and material limits in those directions. Every
geometry trial uses the [slider check](../../../../solvers/bem_inverse/geometry_update_methods/slider.py)
and the ring checks. C11 accepts a lower penalised cost. C12 retains the
experimental damping and stopping rules. This schedule belongs to
[placement](../../../../experiments/choose_next_pair/mixed_circle.py).

[Placement scoring](../../../../experiments/choose_next_pair/adaptive_pairs.py)
uses modal derivatives in the stored coordinates. It adds each full x/y
arrow to the point with the same label and changes log permittivity
separately. It keeps the prior, 95% reach and joint halvings. After twelve
halvings an invalid neighbour stops modal scoring with its reason.
The check here needed no halving. It does not establish that this move
prevents crossings.

## One continuing fit

We used only the [three-pair](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/observations/c_shape_2_3_C.json)
and [four-pair](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/observations/c_shape_2_4_C.json)
observations from activity 24. No new noise, truth input, site search or
films. One centred 65 mm circle, starting contrast 2, no localisation.
The lowest real frequency band-1 warm-up accepted nine steps, ending
at contrast 2.9024 when no step decreased the loss.

The table gives cumulative frequency sets by their highest GHz.
Misfits use noise 0.0004445 per real component. Columns 24 and 48 are
trace cutoffs with coefficient windows 48 and 96. The penalty is separate.

| Pairs | GHz | Free | Accepted / tried | Start misfit | Misfit 24 | Misfit 48 | Penalty | Stop |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3 | 0.4 | 6 | 5 / 5 | 1403.6771 | 141.2686 | 141.2686 | 0 | Small predicted drop |
| 3 | 0.6 | 12 | 10 / 13 | 2282.7436 | 38.6656 | 38.6656 | 0.0966 | Noise |
| 3 | 0.8 | 16 | 4 / 4 | 420.8646 | 52.7944 | 52.7944 | 1.5037 | Noise |
| 3 | 1.0 | 22 | 1 / 1 | 143.2310 | 79.5569 | 79.5569 | 1.8625 | Noise |
| 3 | 1.2 | 28 | 47 / 48 | 315.1524 | 71.3608 | 71.3608 | 4.1962 | Small predicted drop |
| 4 | 1.2 | 28 | 60 / 60 | 190.1508 | 126.1773 | 126.1773 | 3.5571 | Small predicted drop |

The six-number stage stopped above its noise limit of 21.78. The next
three stopped at or below 1.21 per value. The two full fits ran to a
predicted drop below 1e-8 and met the stationarity check at both
resolutions. The data limits were 113.1453 for 90 values and 190.5165
for 160. Recovered contrasts were 4.0065 and 4.0231.

The [check driver](../../../../experiments/choose_next_pair/check_modal_fit.py)
verified the nine ordered links and unchanged prefix as seven links
arrived. It scored only the recorded fourth location (198.239819°,
205.292239°). The gain was 11.662299977210 in parameter space and
11.662299977193 in reading space. This says nothing about which
location a fresh search would pick.

## Checks and failures

- All 127 accepted slider moves replayed exactly. Held numbers stayed
  bit-for-bit equal. The largest accepted normal displacement was
  27.375 mm. All six stage outlines were simple at 16,384 points.
  Four trials failed to improve the cost. No geometry refusal, failed
  field evaluation or singular local solve occurred.
- Independent modal cost replay used the saved states and complex
  residuals. The largest relative difference was 2.20e-16 or less
  against a 1e-6 limit. Final penalised costs were 75.557040 and
  129.734351. The two fit segments took 7.39 and 6.23 seconds.
  Including replay and scoring, the check used 16.55 of 600 CPU seconds.
- The first unit run had two failures against the old 48-node derivative
  comparison. The largest mismatch among failing entries was 1.95e-9.
  The modal rows passed against the independent 96-node calculation at
  unchanged tolerance. The 48-node tests remain for the original code.
  All 13 [fit](../../../../experiments/choose_next_pair/test_modal_fit.py)
  and [placement](../../../../experiments/choose_next_pair/test_adaptive_pairs.py)
  checks passed, including signed moves at uneven labels and both
  historical manifests. CPU only.
- The [frozen drivers](../../../../experiments/choose_next_pair/frozen_placement/)
  match the original SHA-256 values. The historical replay reads these
  drivers and still checks all recorded files. No old fit or pick was
  rewritten. The test checked hashes and the old gain logic without
  running a full film replay.

[Run record and checks](../../../../results/active_sensing/2026-12-30_modal_slider_placement/state.json)
· [Three-pair steps](../../../../results/active_sensing/2026-12-30_modal_slider_placement/fits/c_shape_2_3_C.json)
· [Four-pair steps](../../../../results/active_sensing/2026-12-30_modal_slider_placement/fits/c_shape_2_4_C.json)
