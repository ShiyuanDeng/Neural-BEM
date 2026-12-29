# Can the paired readings recover all six shapes with a wider outline?

29 December 2026 · The user first wrote “anything that can keep running without my input”.
The coordinator used the AGENTS.md follow-up rule to prepare this replay and time one fit.

The user then wrote **“go”** in response to the coordinator’s report that both runs
would follow reviewer-fable’s plan check. This approves the A-only run with that
check included. Apply and commit the required changes after the coordinator sends
the verdict, then run. Changing the default fit remains the user’s decision.

## What the outlines need

[Activity 15](../15_keep_every_ordered_reading/review.md) used nine shape numbers
(orders −2 through +2, with order +1 real) and one for contrast. Each extra signed
order adds two real numbers. The sets below suffice. Smaller sets may work.

| TG-002 shape | Current area error | Extra orders for this drawing | Extra numbers | New error | Common family error |
|---|---:|---|---:|---:|---:|
| Circle | 0% | None | 0 | 0% | 0% |
| Kite | <0.01% | None | 0 | <0.01% | <0.01% |
| Peanut | 11.59% | +3 | 2 | <0.01% | <0.01% |
| Star | 30.96% | −4, +6 | 4 | <0.01% | <0.01% |
| Asymmetric | 11.67% | −6, −3, +4, +5 | 8 | 1.92% | 0.98% |
| C shape | 18.63% | −6, −5, −4, −3, +5 | 10 | 1.14% | 0.82% |

Use **one family from −7 through +6** for every case, with 27 shape numbers and contrast.
Orders −6 through +6 gave 2.03% on C shape. Adding −7 cut it to 0.82%.
The per-shape choices are for drawing only.

Use [TG-002 truth curves](../../../../development_results/TG-002/inputs/).
Extend the order arrays in [nearest](../../../../experiments/quantify_shape_uncertainty/family.py)
to cover the listed orders. Start with those coefficients, match 512 outline points to
4,096 drawing points and update coefficients by arc-length weighted least squares 40 times.
Fix the phase of +1 and score [missing plus excess area](../../../../experiments/choose_next_pair/score.py)
on 512-point polygons. This measures drawing accuracy only.

| Pairs | A complex readings over five frequencies | A real values | A values minus unknowns | B or C real values |
|---:|---:|---:|---:|---:|
| 3 | 15 | 30 | 2 | 90 |
| 4 | 20 | 40 | 12 | 160 |
| 5 | 25 | 50 | 22 | 250 |
| 6 | 30 | 60 | 32 | 360 |

Nearby frequencies and reciprocal links can carry similar information. Counts alone
cannot tell how many shape changes the readings resolve.

## What changes

[Activity 07](../07_check_fits_on_saved_readings/results.md) added −3, −4 and −5.
Conditional use cut peanut's six-pair error from 11.84% to 5.35%. All 20 wider star
fits stalled and failed. The drawing with those orders still misses 14.18% on star.
Using detail everywhere hurt circle and kite. Keep passing fits unchanged.

On the [maintained default path](../../../reference/inverse_information_chain.md#a1-stored-cartesian-fourierlaurent-geometry),
A1 stores a [Cartesian Fourier curve](../../../../solvers/bem_inverse/continuation/geometry.py#L56).
At B6 [slider](../../../../solvers/bem_inverse/geometry_update_methods/slider.py#L92) maps normal
moves to coefficient changes. The update and storage bands are separate. This proposed
[ring continuation](../../../../experiments/choose_next_pair/checked_fit.py#L147) varies coefficients
directly outside that path. Leave the maintained solver unchanged.

## Proposed first test on A alone

Reuse the 48 [saved A records](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)
[verified by 15](../15_keep_every_ordered_reading/results.md). Freeze sites and readings.
Keep 0° starts, draws 2 and 3, recovered contrast (truth 4), five real frequencies
from 0.4 to 1.2 GHz, noise 0.0004445 per component and one centred modal Müller
and slider band-1 warm-up at the lowest frequency. No localisation.

1. Continue only the 32 failures once, new coefficients initially zero. Keep 07's
   penalty (5 mm at absolute order 3, falling with inverse squared order), speed
   limit and 48/96 node checks. Accept only valid, stationary improvements at both
   resolutions. Test unpenalised misfit against the 95% limit at both.
2. Compare with saved A by shape and count, separating circle and kite. Predict the
   next pair before opening it on all 36 transitions. Use truth only for scoring.
   Require both draws of each remaining shape to settle and pass at six pairs,
   with lower mean six-pair area error and next-reading squared error in noise units
   per shape. Stop after A.
3. **Budget** — 07 took 36.16 seconds for 80 wider fits, about 15 seconds for 32
   at that rate. Allow a few minutes for 28 unknowns and checks. Cap at 10 minutes
   on one CPU thread, 120 accepted steps and 300 trials per fit.

EMNerf command after the review changes are committed. Save progress, fits,
failures, forecasts and timings under the dated path. Write `results.md` here.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.replay_wider_a --out "results/active_sensing/$(date -u +%F)_replay_wider_a"
```
