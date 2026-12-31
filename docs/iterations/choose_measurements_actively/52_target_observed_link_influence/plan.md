# 52 · Reduce the measured influence of any single link

31 December 2026 · investigator-fresnel · set before reporting [51][51]

The user asks for a credible repeatable result with fresh choices, keeping
primary and secondary measures distinct. The 5% primary test and limits
of [46][46] remain. No tuning on nominal information, withheld or area
scores. All fits retain [50's method][50]. Change only the selector.

## Evidence and hypothesis

The [three 51 returns][repeat] agreed within 0.81% of mean area. In all
three, [removing the second starting link][data] shifted the centre
0.37–0.41 mm in the endpoint linear model. On the full pool that link had
the largest leverage and its average relative phase residual was about
0.023 radians. Minimising predicted variance gave repeatable choices
but left one measurement unusually important. Can we directly reduce
the effect that the acquired residuals have on the outline?

## Test

- Keep the current state, measured residuals, derivative and penalties.
  In turn drop each acquired link in the local linear model. For each
  candidate assume zero innovation at the current return. Add only the
  part of the candidate information that survives [51's cancellation][51]
  against the remaining measurements. This keeps a new separation at
  zero information. Predict the resulting deletion motion in centre,
  size and departures, using the same mean squared radial measure.
  Choose the greatest reduction in worst motion, verifying the direct
  solve independently. If none is positive fall back to 51 and flag it.
  Never read a candidate before saving the grid.
- Use the same full and two complementary transmitter pools for three
  fresh six-link paths. Use the saved fixed comparison. Check actual
  geometry, clock sums, resolution, gain and every stage as in 51.
  Reuse exact prefixes including whichever older states are identical.
  Up to nine new stages, 120 moves and 300 trials each, one thread.
- Compare maximum local shifts and actual returned polygon differences
  with 51. Check the common residual across frequency for each path.
  Before opening the 144 reserved links, compare the two methods using
  worst shift and mean pairwise disagreement. A credible improvement
  should reduce the worst shift without increasing mean disagreement.
  Keep all results regardless of direction. The choice of method must
  not depend on which side of a reported threshold any path falls.
- Freeze and push before scoring. As in 51 test each reference separately
  and require all three fresh paths to pass for repeatability. The second
  reference includes withheld readings and the third removes translation.
  Neither measures primary success. Prior reports were seen.

Run in [46's environment][46], keep [all records][out] and write results
here. No change to shared defaults or page.

```bash
python -m experiments.choose_next_pair.rod_link_influence freeze
python -m experiments.choose_next_pair.rod_link_influence score
```

[46]: ../46_recover_coarse_rod/plan.md
[50]: ../50_check_rod_phase_and_position/plan.md
[51]: ../51_test_matched_phase_choices/plan.md
[repeat]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/repeatability.json
[data]: ../../../../results/active_sensing/2026-12-31_test_matched_phase_choices/full/online/return.json
[out]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/
