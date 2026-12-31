# 55 · Count the coherent field error once per frequency

31 December 2026 · investigator-fresnel · before reporting [54][54]

Keep [the user's limits and three references][51]. No changes to shared
defaults or page. No tuning against any reference, withheld or area score.
This final check changes fitting weights, with no new ranking rule.

## Evidence

[51's measured fits][51data] agreed within 0.81% of mean area across
availability masks. [52][52] confirmed an oscillating frequency residual
common to all six readings. It persists among the five same-separation
links in [54][54data]. The mean imaginary relative residual at 2 GHz is
−0.053 on full, −0.046 on odd. At 5 GHz it is +0.034 and +0.040. Counting
a common response error as independent evidence for size on every link
can distort the radius and material fit. This is a supportable sensitivity
test, not evidence for a known noise distribution.

## Test and decision

- Take [51's selector][51] unchanged. It had the lowest mean disagreement
  on acquired fits among [51–54][comparison]. Retain its full and disjoint
  transmitter tests, existing warm-up, general shape, recovered material,
  fitted calibration terms, 20% working scale, and signed separation.
- For each frequency project the residual onto the measured complex
  column across links. This component represents a common multiplicative
  discrepancy. Give that component the weight of one link by dividing its
  amplitude by the square root of link count. Retain the orthogonal part.
  Apply the same linear transformation to the derivative, shape support and
  deletion calculation. Rebuild the projection on retained rows for each
  deletion. No extra fitted parameters. Report original field errors.
- Recompute fixed with the same weights. Verify the derivative on the
  measured start, saved masks and gains, actual geometry, field resolution,
  clock totals and steps. Compare the common residual energy fraction,
  mean disagreement, fixed versus fresh and worst local shift against
  51. Before scoring prefer the new weights only if mean disagreement
  and largest shift both fall. Record that decision. No favourable
  trial selection. Report limitations of the retained rule.
- For the preferred rule check deletion sensitivity beyond linearisation.
  From each distinct final fresh state, continue with one acquired link
  removed at a time, retaining the final regularisation widths. No new
  start or choices. These are diagnostics only, never eligible returns.
  Compare centre, shape and pre-deletion versus post-deletion predictions
  on the removed acquired link. Nothing here uses the 144 reserved readings.
- At most 13 new main stages and 18 short deletion checks. One thread,
  same 120 accepted moves and 300 trials per stage. Keep failure records.
  Freeze and push all outputs before scoring on the same 144 reserved
  links. Require every fresh path at 5% or less to claim repeatability
  on a measure. No translation. Stop after this check unless it exposes
  a concrete new fault. Explain remaining uncertainty and actual times.

Use [46's environment][46] and [save all records][out].

```bash
python -m experiments.choose_next_pair.rod_common_residual freeze
python -m experiments.choose_next_pair.rod_common_residual score
```

[46]: ../46_recover_coarse_rod/plan.md
[51]: ../51_test_matched_phase_choices/plan.md
[54]: ../54_protect_position_and_size/plan.md
[51data]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/repeatability.json
[52]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/comparison.json
[54data]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/full/online/return.json
[comparison]: ../../../../results/active_sensing/2026-12-31_protect_position_and_size/comparison.json
[out]: ../../../../results/active_sensing/2026-12-31_count_shared_error_once/

## 03:36 UTC · Reporting failure after the four returns

[The failed batch](../../../../results/active_sensing/2026-12-31_count_shared_error_once/state.json)
saved all four six-link returns, then the inherited terminal print tried
to read a renamed deletion field. No deletion fits, predictions or
withheld read occurred. Keep these exact fits, receipt errors and first
manifest. Verify the carried states, counts, costs, chosen keys and
reveal receipts. Resume only the reporting, comparison and deletion
checks with `complete`, then freeze before `score`. No method changes.
