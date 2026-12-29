# Does adding frequencies from a circle reach the right valley?

29 December 2026. The coordinator opened this follow-up under the AGENTS.md
Iterations rule after the user wrote “anything that can keep running without my input”.
Their later “go” covered activity 16 only. The coordinator specified this run.
No default changes, placement search or mixing comparison.

## Question and cases

Can the frequency ladder avoid the high costs in [activity 16](../16_draw_all_six_shapes/results.md)?
The main check covers **30 rows**. The [reviewer already tried](../16_draw_all_six_shapes/review_check_ladder.txt)
star draw 2 at six pairs and asymmetric draw 3 at four. List those two separately.
Also fit all 16 passing circle and kite rows for diagnosis only. Never adopt them.

Use all 48 frozen [A histories](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)
verified by 15. TG-002 shapes, draws 2 and 3, three to six sites, 0° initial gaps,
contrast 4 estimated, noise 0.0004445 per real component. Reuse the saved ten-number
answers from one centred modal Müller and slider band-1 warm-up, no localisation.

## One search per row

Keep the saved centre, radius and material. Zero every other shape number. Fit
all 28 numbers at 0.4 GHz, then add 0.6, 0.8, 1.0 and 1.2 GHz in order, retaining
all lower frequencies. Each stage starts at the previous end. No rescue starts.
Only the paired prefix is available. No truth, unused values or future readings
enter the search. Freeze the result, choices and next-pair prediction before diagnosis.

Use [16’s private continuation](../../../../experiments/choose_next_pair/replay_wider_a.py),
orders −7 through +6, the same order penalties, 10% speed floor, least-distance
step and 48/96 node checks. At the end require the unpenalised 95% paired check
at both resolutions for a data pass. Report passes settled at both (predicted
drop at most 0.000001), passes unsettled, untested checks and failures separately.

Report raw answers and both 16 rules. On a failing saved start, the cost rule
adopts a valid answer with lower penalised cost at both resolutions. The old
rule requires settlement and lower raw misfit at both. Otherwise retain saved A.
Compare with 16’s all-at-once fits, including the seven unsettled saved starts.
Score mean area error (missing plus excess over truth, capped at 200%, invalid
charged 200%), data and next-pair errors by shape and count. Keep every failure.

## Decisions fixed before running

- **Primary comparison.** After freezing the search, separately continue the
  nearest 28-number drawing at true contrast on all five frequencies, as in
  [the review](../16_draw_all_six_shapes/review.md). Only this diagnostic may start
  from truth. It cannot replace or alter an answer. Compare final penalised costs
  at both resolutions. Call the costs matched if within one squared noise unit
  at both, small against 30–60 values. List materially cheaper answers separately.
  A match suggests the same valley. Check the difference between predicted
  paired signals and outlines too, since equal costs alone cannot prove it.
- **Unused readings.** Score the original ordered off-diagonal readings at A’s
  sites at 96 nodes, in mean squared noise units. Decide only at six pairs.
  Keep the original 95% line **1.138** for 300 real values alongside an independent
  calculation for each answer. At that answer, use the 48-node paired sensitivities
  and the same penalty to propagate unit component noise through local least
  squares into the unused predictions. Add independent unit noise on those
  readings. Compute the 95th percentile of the resulting weighted sum of squared
  independent standard normals by numerical inversion, divided by 300. This
  local approximation ignores active bounds and penalty bias. No cutoff trained
  on the scores. Recalculate the earlier answers on the same basis.
- **Improved** means mean area error at least halves against saved A at that
  count. **Recovered** also requires both draws to pass their own corrected
  unused lines at six pairs. Show the plain-line result too. Flag shape means
  that include either previously tried row. Keep them out of the main 30.

## Budget and command

48 independent ladders of five stages plus 48 one-stage diagnostic continuations.
Per stage allow 120 accepted steps and 300 trials. No time stop. Up to six
one-thread CPU workers. Save progress, settings, stage results, failures, forecasts,
diagnoses and scores in the dated directory below. Write results here in `results.md`.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_ladder_a.py
python -m experiments.choose_next_pair.ladder_a --workers 6 --out results/active_sensing/2026-12-29_add_frequencies_from_a_circle
```
