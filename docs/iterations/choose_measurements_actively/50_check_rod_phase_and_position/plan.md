# 50 · Check separation-dependent phase and the position in the starting links

31 December 2026 · investigator-fresnel · before scoring [49][49]

The user's goal is 5% area error at the published place. Keep the general
shape, six calibrated real links, estimated material, one shared warm start
and measurements in [46][46]. Keep [48's term][48], [49's inferred width
and acquisition objective][49], frozen returns before reports, no changes
to defaults or page. Stop if the evidence establishes a positioning limit.

## Diagnostic from acquired links

The [inferred-width fresh return][fresh] moved up to 2.24 mm under local
link deletion. The imaginary parts of the complex factors projecting the
predicted columns onto the acquired columns are +0.083, +0.111 and +0.047
on the starting trio, then −0.088, −0.085 and +0.019. On [fixed][fixed]
all are within 0.017 of zero. A phase common to one angular separation
could leak into shape and position when a different separation is added.

## Test before seeing any new report

- Keep the common complex gain and add an imaginary correction shared by
  links of identical signed nominal separation. Give it the 0.20 working
  width about zero. This is a first-order phase term, applied additively
  to the complex multiplier. Retain one coefficient per possible separation,
  with unobserved ones at zero. Use the same row scaling. Include those
  nuisance columns in both the shape support projection and the local
  covariance. Design still targets radial outline uncertainty. Check
  derivatives, score grids, timing, held-out and raw physical predictions.
  Never learn a term from a withheld reading.
- Run fresh choices first, then fixed and a separate replay of 49's
  inferred-width fresh links. Compare 49 and 50 on common keys, especially
  the deletion shifts. Reuse the initial state from 41. Keep the same
  120 accepted steps and 300 trials per stage, one thread, at most ten
  distinct stages. Record every failure. Check simple outlines, fine
  resolution, monotone cost and the selected gains independently.
- Independently calculate a position diagnostic from just the three
  original acquired columns. For a compact target with the same angular
  response under those three rotations, translation adds a phase from
  the sum of the transmit and receive directions in the far field.
  Take ratios across links to remove the common complex response.
  Unwrap from 2 GHz through 6 GHz, use all three pair differences and
  the plane-wave slope. Record per-frequency estimates and a second
  estimate from adjacent-frequency phase changes. Check the closure
  of the phases. This conditional diagnostic never initialises, chooses,
  constrains or corrects a fit. A non-rotationally-symmetric response,
  finite distances, noise and branch ambiguity may bias it.
- Freeze all returns, predictions and the separate diagnostic first.
  Commit and push before reading the 144 held-out columns once. Report
  unaligned missing plus excess against publication, [43's estimate][43]
  and centroid-aligned shape separately. No reference, nominal data,
  withheld readings or scores drive a choice. No translation of a fit.
  Compare location evidence with [47][47] only after freezing. If several
  independent methods stay displaced and the phase diagnostic agrees,
  report the gap and limits without claiming a mathematical impossibility.

Use [46's environment][46] and save [all records][out].

```bash
python -m experiments.choose_next_pair.rod_phase_position freeze
python -m experiments.choose_next_pair.rod_phase_position score
```

[43]: ../43_update_measured_rod_film/results.md
[46]: ../46_recover_coarse_rod/plan.md
[47]: ../47_check_fresnel_rod_reference/results.md
[48]: ../48_separate_shared_field_error/plan.md
[49]: ../49_stabilize_rod_outline/plan.md
[fresh]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/inferred_fixed/return.json
[out]: ../../../../results/active_sensing/2026-12-31_check_rod_phase_and_position/

## Follow-up requested before the run

The coordinator asks to pursue supported fixes for residual shape and
position instability even if 50 confirms the positioning limit. Keep all
measures separate. Judge repeatability on fresh choices. No tuning on
either alternative score, favourable trial selection or translation.
