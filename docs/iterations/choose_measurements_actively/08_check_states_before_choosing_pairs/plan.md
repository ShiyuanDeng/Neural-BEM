# Check states before choosing pairs

28 December 2026. Written by uncertainty-astra before measuring new pairs.

The user asked for independent Tx and Rx angles and a small comparison
here without workers. After discussing the proposed fixes with Claude
Opus 5.6 at xhigh, the user said “go”. I chose the limits below.
The [replay](../07_check_fits_on_saved_readings/results.md) found that
the wider fit missed its planned test. Keep ten numbers in all arms.

## Questions and rule

Will checking the fit and nearby predictions lower area error? Does
freeing Tx and Rx help once we score only plausible alternatives?
When the fit fails, how does using a previously chosen fixed pair
compare with continuing to rely on the fit?

Use the same mean information score over the retained states.
If the ten-number fit stalls, continue it along the existing speed
and material limits as in the replay. All arms get the same fitter.
A usable centre must be physically allowed, stationary, and below
or on the original 95% data line at both 48 and 96 nodes.

- For a usable centre, take the original direction of greatest map
  change per unit cost. Start each side at the remaining distance
  predicted from the worse of the two measured misfits. No minimum
  allowance. Check each side independently, halving at most 12 times.
  Require both geometry checks and recomputed measured misfit below
  or on the original line at both resolutions. Drop a candidate
  within one millionth of a prior unit in every coordinate of a kept
  state. Give each survivor one vote, including the centre. The
  centre alone is enough.
- For an unusable centre, take the first unused pair in the
  [saved sequential layout](../../../../experiments/choose_next_pair/fixed_layouts.json).
  After the three initial pairs the order is (80°, 90°), (150°, 160°),
  (40°, 50°). Check again after every new fit.
- The selector sees the fit, earlier pairs, their noisy readings and
  the known noise. No truth, shape label, future signals or area errors.

## Controls

Compare five policies. The two old selectors are controls and keep
their original unchecked alternatives. An unavailable fit falls back
to the saved pair for all policies.

1. Saved sequential layout at every step.
2. Original selector on the 36-site grid.
3. Original selector with both angles free.
4. Checked selector on the same grid.
5. Checked selector with both angles free.

The grid contains every unused unordered pair of distinct sites.
Free placement uses the [same search as before](../06_choose_tx_and_rx_continuously/plan.md)
including coincidence, wide separation, the grid winner and independent
continuous refinement of both angles. No minimum gap. Both routes use
the scattered signal alone. Keep reciprocal pairs unique.

Use the first six [TG-002 shapes](../../../../experiments/benchmark/README.md)
in order at contrast 4. Asymmetric and C shape are new to this ring
comparison. Use two fresh draws per shape, repeat indices 2 and 3
from the original generator. Match noise by shape, draw, measurement
number, frequency and component. Start with (0°, 10°), (120°, 130°),
(240°, 250°). Share identical ordered histories. One centred 65 mm
start per history, no search for a start or localisation. Use
modal Müller and slider with recovered contrast, starting at 2,
for the lowest real frequency band-1 warm-up. Follow with the ring
fit outside the default inverse, using the same five real frequencies
from 0.4 to 1.2 GHz and noise size 0.0004445. Generate data at the
chosen positions with modal cutoff 64. Check against 96 and nodal
Kress with 512 nodes, including same-site and close probes, to the
same relative tolerance of 1e-8.

## Measures, limits and decisions

Use missing plus excess area over true area. Cap at 2 and charge 2
for an invalid fit. Retain failures. Give equal weight to each shape,
draw and count 4–6. Compare each checked policy with its original
selector and the fixed sequence. Report the difference in percentage
points, wins by shape, choice time and how often the fallback, one
or both alternatives are used. Separate pair four, where every
policy sees exactly the same history. Report failing and passing
starts separately. Later histories can differ.

The requirement for the checked rule is zero inadmissible states
scored and the specified fallback on every failed check. Call an
accuracy gain promising for a given placement only if it lowers
overall error and wins on at least four of six shape means against
its unchecked version. Report the comparison with fixed separately.

Keep the checked grid as the reference unless free angles save at
least 0.25 percentage points on average at pair four among usable
starts, improve mean area error over 4–6 and have usable starts on at
least three distinct shapes. Ties from shared fallback say nothing
about continuous placement. No population claim from this test.

One serial CPU process and one numerical thread. At most 12 shared
initial fits and 180 further selections and fits, fewer when paths
coincide. Limit the run to 30 minutes. No new start, worker or
confirmation study. Stop after this comparison.

## Commands and evidence

From the repository root in EMNerf run

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_checked_rule.py experiments/choose_next_pair/test_continuous.py
python -m experiments.choose_next_pair.compare_checked --out results/active_sensing/2026-12-28_checked_ring_pairs
```

Save settings, hashes, readings, decisions, fits, checks and summary in
[the run folder](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/).
Report findings in `results.md` here.

## Diagnostic added after seeing the peanut at six pairs

The two fixed-path peanut fits reached the cap at pair six. To check
whether the new fit is worse on its own data than an answer already
available, evaluate each previous fit unchanged on the enlarged
measured prefix at both resolutions. Reuse the saved positions and
readings. Count a clear reversal only if the previous fit beats the
new fit by more than one unit of misfit at **both** resolutions.
This is a post hoc diagnostic. Do not refit, change a choice, replace
an outcome or count repeated paths twice. Allow at most 180 forward
checks per resolution and no new measurements.

```bash
python -m experiments.choose_next_pair.check_previous results/active_sensing/2026-12-28_checked_ring_pairs
```
