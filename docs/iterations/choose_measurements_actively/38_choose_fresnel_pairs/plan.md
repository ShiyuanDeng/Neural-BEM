# 38 · Choose measured pairs on the Fresnel cylinder

30 December 2026 · investigator-fresnel · Before opening any target field for this comparison

The user approved [37's measured test](../37_check_fresnel_pair_geometry/results.md)
and the standard visualisation (activity 39). This exception to TG-002
covers one rod, one start and two paths. Can our information score choose
three extra links that predict unseen readings better than preset links?

## Freeze before selection

- Use the pinned 2001 `dielTM_dec8f.txt` at 2, 3, 4, 5 and 6 GHz.
  Follow the [rod reader](../../../../experiments/bem_on_baseline_data/csi_data.py).
  Air, Tx 720 mm with −2.5° correction, Rx 760 mm. One conjugation of
  total minus incident, divided by the incident-only complex scale per
  Tx and frequency from the nominally opposite receiver. Keep order.
- Reserve all links from nominal Tx 10°, 70°, …, 310° to Rx ending in
  5°. These 144 spread across the arc and have no reversed Tx on the grid.
  No fit or choice may use their target values. Score them once both
  paths are frozen. The paper's nominal geometry enters only after that.
- Start together at 0°→120°, 120°→240°, 240°→0° by label. Preset adds
  60°→180°, 180°→300°, 300°→60°. Active selects one unused, available
  key at a time. Store each decision before decoding the new total field.
  Run active first. Never fill a gap or reuse a reversed reading.

## Method choices

Keep [35's nodal approach](../35_compare_nodal_reception/plan.md) and
[X's information gain](../../../../experiments/choose_next_pair/frozen_placement/adaptive_pairs.py).
The following adaptations are mine.

- Start at contrast 2 on a centred 26 mm circle, no localisation. The
  wavelength in air at 2 GHz is 0.4 times the old one at 0.4 GHz in
  background 4. This ratio holds across the ladder. Scale the old
  65 mm start, length priors and geometry limits by 0.4. Use equivalent
  units inside the old nodal code and check against physical fields.
- Share one band-1 modal Müller and slider warm-up at 2 GHz, then one
  cumulative 48-node fit freeing 6, 12, 16, 22, 28 numbers including
  log material. Continue with all 28 at each addition. Retain the shape
  penalty, speed and contrast floor, 120 accepted steps or 300 trials
  per nodal stage and numerical stops. No simulated noise stop.
- Weight frequencies equally by current measured norm. For the penalty
  and information score use a working 20% relative field scale, near the
  [earlier full-data discrepancies](../../adapt_bem_to_baseline_data/11_test_measured_cylinder_schedule/results.md).
  Split over real and imaginary components. This is a tuning scale only.
  Use the same scales for unseen candidates. Average gain at the fit
  and two opposite local states, one regularised unit away along the
  most uncertain map direction, halving jointly until valid. Use the
  highest score on the measured grid, first label pair on ties.
- Check picks independently, each stage at 96 nodes, outline crossings,
  timing, calibration, carries and hidden keys. Preserve failed stages.
  Continue valid stalled states with flags. Stop an invalid path.

## Decision and budget

Primary comparison at six links is the root mean square of five relative
complex norm errors on identical withheld links at 96 nodes. Lower wins
on this replay only. Report intermediate errors, numerical sensitivity
and area error against nominal placement separately. No noise pass line.

One CPU thread, one shared warm-up and 11 nodal stages at most, three
grids. From the repository root in `gf5` with its lib on LD_LIBRARY_PATH

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.fresnel_pairs
```

Write frozen calibration, observations, picks, stage records, checks,
held-out predictions, `film.json` and hashes to
[`results/active_sensing/2026-12-30_choose_fresnel_pairs`](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs/).
Write the outcome in `results.md` here. Keep incomplete attempts separately.

## First execution stopped, 30 December 2026

The [failed attempt](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_geometry/state.json)
used driver `a3552996b`. The 44-step shared warm-up reached relative
permittivity 66.55. The 2 GHz stage hit 120 steps. At 2–3 GHz the
first accepted crossing at 16,384 points was step 26, despite passing
the inherited 512-point check. The stage stopped after 51 steps and
failed the final geometry check. [Stage records](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_geometry/fits/shared_3.json)
and [access log](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_geometry/reveals.json)
show one three-link start. No choice or withheld reveal occurred.

## Amendment before resuming, 30 December 2026

Coordinator approved one continuation from the last valid state with
the same damping. Keep the failed suffix separately at `51f9df4a6`.
First cross-check incident factors and air/length units against prior
evidence and physical predictions at the high warm-up permittivity.
No change to fit parameters, score, budget or reserved set.

Resume 2–3 GHz after accepted step 25, trial 43, next damping
84.72886094429997. Copy the original start and complete earlier stages.
Require a simple polygon at 16,384 samples for each proposed update
in addition to the old checks. Carry forward the original step and
trial counters. Stop a path that cannot produce a valid geometry.

Film frames retain the prefix through step 25, then the guarded suffix
with its own elapsed clock added to the prefix. Charge both paths that
shared work, including guard costs. Report the excluded failed suffix
separately (26 accepted steps, 0.091918 s). With the same environment
run `python -m experiments.choose_next_pair.fresnel_pairs --resume`.

## Receipt failure and correction

The first [continuation](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_damping/state.json)
at `76b6020d2` restored the damping but a duplicate assignment then
overwrote it. [Trial 44](../../../../results/active_sensing/2026-12-30_choose_fresnel_pairs_failed_damping/fits/shared_3.json)
used 0.001. No active choice occurred. Preset reached six. Its scoring
already opened the withheld readings. Keep this execution as failed.
The only fit correction is removing the duplicate reset and asserting
trial 44 uses the requested value. No tuning or split changes. Repeat
the originally specified continuation and run
`python -m experiments.choose_next_pair.fresnel_review` afterwards to
check the saved prefix, damping, and outlines up to 131,072 samples.
