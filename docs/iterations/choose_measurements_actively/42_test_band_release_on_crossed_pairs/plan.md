# Test band release from three crossed links

30 December 2026 · Activity 42 · investigator-policy

The user approved [activity 40](../40_combine_pair_choice_with_band_release/results.md)
with crossed pairs. The assignment asks for focused TG-002 tests against
the existing crossed baseline, nodal where applicable, preserved failures
and timing. No shared defaults or changes to other activities.

## Questions and comparison

Does asking for information earlier and releasing the stored shape and
normal updates separately help on star and C shape? Does the choice of
angles matter at the same reading budget? How much work does it cost?

Use star and C shape at contrast 4, one new noise draw 40 as proposed.
Every path starts with **0°→120°, 120°→240°, 240°→0°**. Six ordered
links buy 30 complex values. One new link buys all five frequencies.
Use the same noise by arrival slot and 0.0004445 per real component.

| Path per shape | Scheduling | Angles after three | Steps after warm-up |
|---|---|---|---|
| Existing crossed | Five prefixes then links | Information gain | Original nodal Cartesian |
| Scheduled, fixed | Same | 60°, 180°, 300° same-site | Nodal slider |
| Scheduled, chosen | Same | Information gain | Nodal slider |
| Measured, fixed | Activity 40 | Same fixed additions when requested | Nodal slider |
| Combined | Activity 40 | Information gain when requested | Nodal slider |

I added the existing [nodal crossed method](../35_compare_nodal_reception/results.md)
as a separate reference on draw 40. Its Cartesian fit has no independent
normal band. The four slider paths keep the same updated geometry checks.
Compare combined with both crossed references and with measured, fixed.
No repeats of the old draw-2 fits.

## Locked choices

One centred 65 mm start at contrast 2. Fit contrast. No localisation.
Share the real 0.4 GHz band-1 modal Müller and slider warm-up within a
shape. Charge its time and steps to each path. Continue the accepted
state. After warm-up use nodal fields and derivatives at 48 nodes,
check at 96. One CPU thread. No grid search for an initial shape.

Keep the ring prior, fit penalty, speed floor, bounds, damping, five
prefixes through 0.4, 0.6, 0.8, 1, 1.2 GHz and ceilings of 6, 12, 16,
22, 28 free numbers. The corresponding normal bands are 2, 5, 7, 10,
13. Use the [slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py)
at B6 and the geometry update, with the ring limits and a 16,384-point
crossing check before accepting a decrease. Keep the original Cartesian
reference unchanged and check its accepted states afterwards.

For measured scheduling use the decision order in 40.

1. Use the first six-number stage unchanged. Admit one frequency at a
   time for all links. Mask unopened rows. At entry hold within 1.21
   raw misfit per real value. Otherwise try opening storage, update or
   both one level within the current ceilings.
2. Require two spare real rows, a predicted change of at least one
   noise unit outside the current data columns, and a larger predicted
   penalised drop than holding. Use unit columns, relative SVD cutoff
   1e-10. Compare at the same damping. Prefer fewer free numbers, then
   lower M. Commit only with a valid drop on unchanged rows.
3. When no wider choice passes and room remains, allow one extra link
   before 1.2 GHz. Score on the current prefix in the next stored mask
   or current mask if only M can grow. Use the original three-state
   gain, 36 by 36 ordered grid, refinement and direct gain check. Save
   each decision before acquisition. Recheck on the enlarged prefix.
4. Continue within budget. Recheck after a release if stalled above
   noise. Keep both bands on a refused release. At full frequency fit
   the current links and add all remaining links singly, checking the
   bands again each time. No restart or forced final release.

Use the usual partial-stage noise exit, predicted drop below 1e-8,
damping exhaustion and work limits. Omit the noise exit at full
frequency. Record all fit stops and choice warnings. Halt a path on
an invalid base, failed warm-up, failed gain check, invalid neighbours
after 12 halvings, bad observation or wall limit. Retain the safe state.

## Budget and decision

One batch, ten paths, at most eight post-warm-up stages per path,
120 accepted steps and 300 trials per stage. A release trial counts
towards these caps. Split prefixes count as two stages. Stop at 300 s
per path including choices and diagnostic work. Preserve all attempts.
Charge shared work in each reported total. Separate fitting (including
band decisions), placement, and elapsed time including I/O and checks.

Check prescribed start, same measured prefix, objective, holds, actual
choice before acquisition, carry, final raw misfit at both resolutions
and simple geometry. Score truth only after returns. Full success needs
all bands released, a simple outline, both raw misfits at most the
95% limit (79.082 rounded for 60 values), and predicted drops at most
1e-6 at both. Report each condition separately. The Cartesian reference
uses its own full 28-coordinate check.

Compare failure counts first, then missing plus excess area over true
area, contrast, steps and time. Require no lost success and a new success
or smaller area error on both shapes against each single-change control
for a favourable signal. One draw supports a feasibility result only.

## Commands and records

From the repository root run

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m unittest experiments.choose_next_pair.test_crossed_release
python -m experiments.choose_next_pair.crossed_release
```

The [driver](../../../../experiments/choose_next_pair/crossed_release.py) writes
[raw records](../../../../results/active_sensing/2026-12-30_test_band_release_on_crossed_pairs/)
for all paths, including choices, trials, observations, hashes and
scores. Report results in [results.md](results.md) here.
