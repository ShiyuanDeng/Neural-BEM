# 49 · Stabilize the outline when one link dominates

31 December 2026 · investigator-fresnel · set before scoring [48][48]

The user's target remains 5% at the published place. Keep [46's settings][46],
including all three area measures, six calibrated real links, separate
replays, same withheld keys, one centred start, recovered material and no
page or default changes. Retain [48's shared multiplier][48].

## Decision from the acquired fields

After 48's fresh fit the [linear link deletion shifts][fresh] reached
2.28 mm. On [fixed links][fixed] the largest shift was about 0.23 mm.
The two weakest projected shape directions gave only 0.13 and 0.10 working
units per prior width on the fresh path. A fitted order-three displacement
above 1 mm on fresh links was below 0.04 mm on fixed. Does choosing for
outline stability and estimating the extent of supported detail help?

## Two changes to separate

- Change the selector first. At the current state, predict mean squared
  radial boundary displacement averaged over angles in the linear model.
  Include centre projected onto radial directions, mean radius and all
  eight departures. Integrate out log material and shared gain. Recompute
  the covariance omitting each current link in turn, retaining the candidate.
  Minimise the worst of these traces over the same 1,617, 1,616 and 1,615
  candidates. Save every score before each reveal. Verify the maximum by
  an independent matrix inverse update. The prospective link cannot be
  omitted in this criterion since that case is identical for every candidate.
- Compare the original 48 smoothing against estimating one width for the
  eight shape departures. At entry to each stage, project the linearised
  residual at zero departure away from location, radius, material and gain
  columns. Under 48's working error model, integrate the likelihood over
  a positive width multiplier with a unit half-normal prior. Use its
  posterior root mean square to scale all eight 46 widths in the fit and
  design. This is one scalar integral, no fit search. Carry all coefficients.
  Weak signals can shrink, no order is removed, no shape is imposed.
  The 20% scale remains a working choice, so the widths are descriptive.

## Comparison and checks

Run both fresh paths first. Reuse 48 fixed and fresh for unchanged
smoothing. With inferred width run fixed and a separate replay of 48's
fresh links to isolate the fit change. Reuse exact prefixes. One batch,
one thread, four new paths at most, 14 distinct stages or fewer. Keep
48's stopping, bounds, verification, clocks and limits of 120 moves and
300 trials per stage. Verify the integral and compare acquired deletion
shifts and sensitivity of inferred departures. Record actual geometry,
clocks, steps and failures. Success requires a valid and settled fresh
general fit at 5% or below on primary error.

Freeze, commit and push before one report on the 144 withheld links.
No reference, withheld readings or scores enter fitting, tuning, choice
or method selection. Repeat all three area reports and the 48 and 96 node
field check. Keep the unscaled prediction error too. Use the same
environment as [46][46] and [save all records][out].

```bash
python -m experiments.choose_next_pair.stable_rod freeze
python -m experiments.choose_next_pair.stable_rod score
```

[46]: ../46_recover_coarse_rod/plan.md
[48]: ../48_separate_shared_field_error/plan.md
[fresh]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/online/return.json
[fixed]: ../../../../results/active_sensing/2026-12-31_separate_shared_field_error/fixed/return.json
[out]: ../../../../results/active_sensing/2026-12-31_stabilize_rod_outline/
