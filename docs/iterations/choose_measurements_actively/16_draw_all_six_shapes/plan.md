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

## First test on A alone after review

Reuse the 48 [saved A records](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)
[verified by 15](../15_keep_every_ordered_reading/results.md). Freeze sites and readings.
Keep 0° starts, draws 2 and 3, recovered contrast (truth 4), five real frequencies
from 0.4 to 1.2 GHz, noise 0.0004445 per component and one centred modal Müller
and slider band-1 warm-up at the lowest frequency. No localisation.

The coordinator accepted all nine [review changes](review_plan.md) before this batch.
The acceptance rule changed after we saw the area error of [one timed row](../../../../results/active_sensing/2026-12-29_time_one_wider_a/scores/peanut_2_3_A.json).
Rerun that row with the corrected step solver. No placement or mixing comparison.

1. For a failed saved fit, accept a valid wider fit only when measured misfit plus
   penalty beats the saved misfit at **both** 48 and 96 nodes. Settling is separate.
   Initialise new coefficients at zero. Keep 07’s penalty (5 mm at order 3, falling
   with inverse squared absolute order), speed limits and unpenalised 95% data check.
2. Report the old rule alongside it. Require a valid, settled fit with lower measured
   misfit at both resolutions. Score every wider answer even when discarded. Predict
   the next frozen pair before opening its readings for all 36 transitions. Report
   squared error in noise units by count, with three pairs separate from six.
3. Use the [reviewed least-distance solve](review_plan_check_rule.py) for constrained
   steps and both settle checks in a private copy of the continuation. Save predicted
   drops. Both must be at most 0.000001 to settle. A missing check means “not tested”.
4. By shape and count, distinguish passes that settled, passes that did not settle and
   failures. Flag untested cases separately. Keep every row in the means. Split the
   32 failures by whether their saved starts settled (25) or did not (7).
5. Beside each misfit give the real value count and the effective number of parameters
   fixed locally by the readings against the penalty. After fitting, score saved and
   wider answers on all unused off-diagonal ordered B readings at A’s sites at 96
   nodes. Use the 95% cutoff only at six pairs (300 real values). Never fit these.
6. Call a shape improved at a count if its mean area error over the two draws at
   least halves against saved A. Also show each draw. Call it recovered if improved
   at six and both six-pair answers also pass the unused cross-reading check.
   Give each rule its own verdict per shape. No pooled pass decision.
7. Continue all 32 failures and, for diagnosis, all 16 passing circle and kite rows.
   Never adopt the latter. Report their costs separately, including accuracy and time.
8. Use truth for scoring only. Compare each cost with the nearest allowed outline
   from the drawing check at true contrast, at both resolutions. A higher cost proves
   the search stopped short. Save penalties by order. Inspect star’s +6 contribution.
9. No time stop. Run 48 independent continuations on at most eight one-thread CPU
   workers, with 120 accepted steps and 300 trials per row. Keep every failure.

EMNerf command after the review changes are committed. Save progress, fits,
failures, forecasts and timings under the dated path. Write `results.md` here.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.replay_wider_a --workers 8 --out "results/active_sensing/$(date -u +%F)_replay_wider_a"
```
