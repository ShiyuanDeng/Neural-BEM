# 53 · Separate size and material using a second angular separation

31 December 2026 · investigator-fresnel · before reporting [52][52]

Keep [the user's goal and limits][51], all measures and three fresh
availability tests. No target information, reference, withheld readings
or scores can drive a decision. No page or shared changes.

## Why change the angular coverage

Both [51][51] and [52][52] bought only 120° links. In [52's acquired
comparison][previous], the largest local shift improved, yet mean
disagreement rose from 0.57% to 1.41%. Mean relative residuals oscillate
together across frequencies on all three paths. At 2 GHz their imaginary
parts lie between −0.048 and −0.046, while at 3 GHz all are positive.
Repeating one separation cannot distinguish common response from an
angular correction. [41](../41_recover_fresnel_rod/results.md) also
identified a radius and material ambiguity.

Can we measure a second separation to constrain size and material while
retaining several bearings at each separation? Keep [50's fitting][50]
and adaptive smoothing unchanged. No added nuisance parameters.

## Choices

- For link four, use all available keys with a different signed separation
  from the start. Choose the largest local information gain on mean radius
  and log material after accounting for the other shape coordinates, centre
  and calibration. Use 50's actual priors and current measured scale. Record
  the pre- and post-purchase covariance and verify independently.
- For links five and six, select from the available bearings at the new
  separation. Refit and rank again each time from the current state.
  Minimise 50's worst prior-link deletion radial variance with the full
  nuisance model. Verify all eligible scores. Report ineligible keys, save
  each grid before opening a link. No forced bearings or further purchases.
- Fully available additions first, then 51's disjoint masks. Reuse the
  fixed return from 50. All share three starting links and a single
  centred start. At most nine new stages, one thread, 120 steps and 300
  trials per stage, same geometry and resolution checks as 50.
- Compare the local radius and material uncertainty, acquired link deletion
  error, position shifts, and mean area disagreement against 51. Evidence
  for improved separation requires reduced average log radius and material
  covariance determinant across masks. Report any loss of stability.
  Clocks include the shared start, exclude file work and independent checks.
  Keep failures. Show actual outlines through their saved coefficients,
  centroid, size, material, signed area differences and pairwise overlap.
- Freeze and push before the same 144-link report. Require every fresh
  path to pass for a repeatable claim on a given measure. Primary still
  means missing plus excess at publication, with no alignment. [43's][43]
  all-readings centre and centroid-aligned shape are separate reports.

Use [46's environment][46] and keep [all records][out].

```bash
python -m experiments.choose_next_pair.rod_two_angles freeze
python -m experiments.choose_next_pair.rod_two_angles score
```

[43]: ../43_update_measured_rod_film/results.md
[46]: ../46_recover_coarse_rod/plan.md
[50]: ../50_check_rod_phase_and_position/plan.md
[51]: ../51_test_matched_phase_choices/plan.md
[52]: ../52_target_observed_link_influence/plan.md
[previous]: ../../../../results/active_sensing/2026-12-31_target_observed_link_influence/comparison.json
[out]: ../../../../results/active_sensing/2026-12-31_separate_rod_size_and_material/
