# Can one frequency ladder reach 15 of 21 new rows?

29 December 2026. The coordinator requested this follow-up under the
AGENTS.md Iterations rule after “anything that can keep running without my
input”. The later “go” covered activity 16 only. The coordinator set the
scope from [review section 5](../17_add_frequencies_from_a_circle/review.md#5-one-next-test).
No change to defaults, placement search or mixing comparison.

## Rows and comparisons fixed before fitting

Use all 48 frozen [paired histories](../../../../results/active_sensing/2026-12-29_zero_gap_start/fits/)
checked in activity 15. TG-002, one centred start, modal Müller and slider,
band-1 warm-up, no localisation. Initial gap 0°, contrast 4 estimated,
noise 0.0004445 per real component. Six shapes, draws 2 and 3, three
through six pairs. Compare each arm alone with all at once (16) and the
original ladder (17). Never choose between the two arms.

- **14 reviewed** include draw 2 at six pairs and draw 3 at three for every
  shape, plus star draw 3 at six and draw 2 at four. Report separately.
- **34 untouched by this review** include 12 circle and kite controls and
  asymmetric draw 3 at four, tried before 17. The other earlier probe,
  star draw 2 at six, already belongs to the 14.
- **21 new** among the 34 are the main test on peanut, star, asymmetric and
  C shape. The review counts 11 matches for all at once, 8 for the original
  ladder and 15 for the cheaper of those two earlier answers.

## What would prove it wrong

Use the review’s tests independently. A match is strict. Report lower
costs separately, including on the 14 where the review sometimes grouped
them with matches.

1. Neither arm matches more than **11 of 21**. The stop is not the fix
   and the 14 rows misled.
2. From the saved answer, miss **three or more of the 34** that all at
   once matches, or from its circle, miss **three or more of the 34**
   that the original ladder matches. The stop costs more than the 14
   showed. There it cost none of these. Also show losses on the 21.
3. **Any** untouched circle, kite, peanut or asymmetric row ends with
   every trial refused in either arm. The trap has another cause. Check
   actual refusals on nonempty stages and show the review’s flag too
   (at most one step and at least 15 refusals), identifying final stages.

**What would settle the path.** One arm alone matches **15 of 21 or more**.
That arm is a single search reaching the earlier two-search count. If each
arm again loses only its own shape (C shape from the circle, star from the
saved answer), the start remains open. The user decides whether to keep
two searches from one start. No combined method will be tested.

## Two independent paths

- **From the saved answer**, extend the saved ten numbers with zeros.
  Free all 28 from the first frequency.
- **From its circle**, keep only centre, radius and material. Move only
  these four numbers in stage one. Free all 28 thereafter.

In each arm start once per prefix. Fit 0.4 GHz, then append 0.6, 0.8, 1.0,
1.2 GHz cumulatively. Carry each end forward even if stalled. In stages
one through four stop as soon as the 48-node misfit excluding penalty is
at most **1.21 per real value**, including at entry. Run the last stage
as in [17](../17_add_frequencies_from_a_circle/plan.md). Keep the same
least-distance step, orders −7 through +6, squared penalty on added
coefficients with scales 5 mm times (3 / absolute order) squared and
10% speed floor. Count a singular trial solve as a failed trial, increase
damping as usual and record untestable drop checks separately.

Use only the paired prefix. No truth, unused or later readings, rescue
starts or grid search. Freeze decisions and forecasts at the recorded
next angles before diagnosis. Reuse [17’s diagnostic fits](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/diagnostic/)
from the nearest allowed drawing at true contrast. Compare raw final
misfit plus penalty to their cost within one squared noise unit at **both**
48 and 96 nodes. Check paired predictions and outline distances too.

## Scoring

Follow 17. Report raw and retained outcomes by shape and count, including
all failures and the seven unsettled saved starts. Paired pass requires
unpenalised misfit below or at the 95% line at both resolutions. Settled
requires predicted drops at most 0.000001 at both. Keep **every passing
saved answer**. Circle and kite wider fits are diagnostic only. For a
failed start adopt a valid fit only if its cost beats saved misfit at
both resolutions. The old rule separately requires settlement and lower
raw misfit at both. Neither rule consults the other arm.

Area error counts missing plus excess area over truth, capped at 200%
and charged 200% if invalid. Average both draws and flag reviewed rows.
Report next-pair and unused ordered off-diagonal errors at 96 nodes,
mean squared in noise units. At six pairs compare all 300 unused real
values with the plain **1.138** line and each answer’s own 95% line.
Use 17’s local penalised least squares at 48 nodes to carry paired noise
into predictions, add independent unused noise and invert the weighted
chi-square distribution. This ignores active bounds and penalty bias.
Recovery requires at least halving saved mean area error and both draws
passing their own lines. Show recovery under the plain line too.

## Budget and command

96 paths, 480 stages, 72 forecasts, no new diagnostic fits. At most 120
accepted steps and 300 trials per stage. Eight one-thread CPU workers,
no time stop. Save stages, failures, decisions, forecasts, scores and
measurements under the dated output below. Report here in `results.md`.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m unittest -q experiments.choose_next_pair.test_noise_ladder
python -m experiments.choose_next_pair.noise_ladder --workers 8 --out results/active_sensing/2026-12-29_stop_at_the_noise_level
```

### Interrupted search on 29 December, before scoring

With the three checks passing, the first launch completed 95 paths and
71 forecasts. From its circle, C shape draw 2 at five pairs stopped in
the first stage when the field solve for a proposed trial returned an
infinite residual. The [failure record](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/failed_search.json)
retains the traceback. No stage was saved for that row. No scores were read.

Keep all 95 completed paths. Replay only the unfinished first stage from
the identical input, rejecting the failed field trial and raising damping
as for a singular step. Continue the same path, then score both arms.
No changed start, cost, noise line or budget for the path. The additional
work repeats only the interrupted prefix. Use the same environment and
test command, then the run command above with `--resume` appended.
