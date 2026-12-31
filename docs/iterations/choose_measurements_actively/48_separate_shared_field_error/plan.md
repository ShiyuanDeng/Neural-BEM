# 48 · Separate shared field error from shape

31 December 2026 · investigator-fresnel · set before scoring [46][46]

The user wants 5% missing plus excess at the published place. Keep the
same [limits, measures and calibration][46]. No changes to defaults or page.

## Acquired evidence only

In 46 the squared [fresh radial residual][fresh] fell by 79% under an
independent complex scale at each frequency. The five inferred real parts
lay between 0.84 and 0.91, with positive imaginary parts. For [fixed][fixed]
the fraction was 98%. This projection used the six fitted links, no new
measurements. It could reflect common model error or a size/material bias.
A smooth third-order feature of 1.17 mm appeared with the fresh links,
but shrank below 0.04 mm on fixed. Can a shared nuisance term explain the
common error and reduce the need for detail? Is the inferred position stable?

## Test and limits

- Keep 46's radial outline, prior, warm-up, material freedom, stage timing,
  stopping, geometry checks, one thread and four stages. One shared
  initial state. Keep calibrated data unchanged. Add one complex multiplier
  of the predictions, shared by all links and frequencies. Begin at unity,
  with independent widths of 0.20 about unity and zero for the two parts,
  from the existing working scale. This deliberately tests only the common
  component and leaves frequency variation visible. Refit jointly at each
  stage. Freeze and apply that same gain to predictions. Report unscaled
  physical predictions separately. Never estimate an adjustment on the
  withheld fields.
- Choose one link at a time on 46's pool. Use information gain on the
  12 shape, centre and material variables after integrating out the two
  nuisance coordinates in the local linear approximation. Verify by
  determinant differences in the observation space. Run online first,
  then the same fixed sequence, then a separate replay of 46's radial
  choices for the matched comparison. Verify the derivative on the
  acquired starting links by central differences.
- Check the shared residual, the data's support for departures, the
  leave-one-link linear check, and inferred size and location. Collect
  changes in fitted position on deletion of each acquired link. Compare
  the 46 and 48 general methods on common links. A lower acquired error
  alone is insufficient. Check whether the change transfers to the
  frozen withheld predictions and reduces the primary area error.
- One batch with ten distinct stages at most, 120 moves and 300 trials
  each. Preserve failures. Check 48 versus 96 nodes, actual contours,
  accepted moves, costs, elapsed times and selectors as in 46. Freeze
  before scoring the same 144 links once. Publish the three area measures
  separately and retain the 5% primary criterion. Prior results are
  development evidence. Never use reference information or reported
  scores to choose a method, setting, return, or link.

Run from the root in [46's environment][46] and keep [all records][out].

```bash
python -m experiments.choose_next_pair.shared_rod_error freeze
python -m experiments.choose_next_pair.shared_rod_error score
```

[46]: ../46_recover_coarse_rod/plan.md
[fresh]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/radial_fixed/return.json
[out]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/
