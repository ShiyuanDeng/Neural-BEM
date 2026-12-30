# Choose pairs during each fit

30 December 2026. The user said “sensor location are picked along the way
(after the first three) and is part of a fit” and “make sure this way same
location and mixed uses the same rule and starting locations and starting circle.”

## Records for the visualiser

Use `results/active_sensing/2026-12-30_choose_pairs_during_each_fit/`.
The file name in each directory is `{shape}_2_{n}_{arm}.json`, e.g.
`star_2_3_C.json`. Shapes are `star` and `c_shape`, n is 3–6, arms A and C.
C has its own three-pair file. Never read earlier activities for sites.

- `fits/` uses [21’s format](../21_continue_one_fit_to_six_pairs/results.md)
  with `case`, `start`, `warmup` at three, `stages` including q, misfits,
  checks and step counts, cumulative iterations and seconds, and `complete`.
- `observations/` uses 15’s `stations` (ordered Tx, Rx degrees), `slots`
  (zero-based Tx, Rx indices), `pairs` (canonical angles for the reciprocal
  field calculation), `real` and `imag` (five rows by link count).
  Use stations and slots to draw. Store sites separately per arm.
- `picks/` at n = 4–6 holds the choice for pair n, its input state,
  candidate scores and refinements. `pair` gives ordered Tx, Rx degrees.
- `scores/` includes `area_pct`, `errors`, `passed`, `valid`, `limit` and
  fine outline checks. No truth-start reference fits. `state.json`
  records status, failures and sha256 keyed by repo-relative paths,
  including observations, fits, scores, picks and TG-002 truth files.

## Question and comparison

What pairs do the four continuing fits select and what checks do they
pass? The coordinator specified the two filmed shapes, draw 2 and
paired-only A against all ordered readings C for the replacement films.
Activity 25 owns the videos. Star stays unranked. No causal comparison.

Both arms start at (0°, 0°), (120°, 120°), (240°, 240°) on the same
ring. One centred 65 mm circle at contrast 2 per fit. TG-002, true
contrast 4 estimated, real frequencies, noise 0.0004445 per real
component using the same draw by ordered slot. Use 21’s fresh band-1
modal Müller and slider warm-up, no localisation. Release 6, 12, 16,
22 and 28 numbers at 0.4, 0.6, 0.8, 1.0 and 1.2 GHz, keeping earlier
frequencies. Keep 21’s penalty, speed floor, noise stop on the first
four stages and full final stop at every five-frequency stage.

Use one continuous information-gain rule and one search for both arms.
At each choice score the new links together using the current 28 numbers,
the measured links and the same two nearby states as in the continuous
policy, extended to all orders. Both angles are free. A adds the new
pair only. C adds every new ordered link, including reciprocal readings.
Choose before acquiring, then carry the exact outline and material into
the next stage with all numbers and frequencies active. No saved choices,
ten-number state, restart or truth in selection. Truth supplies simulated
measurements and, after all four fits, scoring only.

## Checks and budget

Four fits, 12 picks, 16 recorded counts and 32 stages after warm-up.
Verify common starts, each chosen score, angles, readings and unchanged
prefixes, holds, carries and the 48/96-node checks. Record failures and
fine outline crossings without changing the fits. Success means a traceable
choice and continuation at each addition, even if the data check fails.
Write findings in results.md here. No other fits.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
out=results/active_sensing/2026-12-30_choose_pairs_during_each_fit
python -m unittest experiments.choose_next_pair.test_adaptive_pairs
python -m experiments.choose_next_pair.adaptive_pairs --out "$out"
```

## Implementation choices before fitting

Use activity 15’s ordered search on **both** sides. Score all 36 by 36
ordered positions at 10° spacing, then refine from the best overall,
10° gap and co-located seeds, removing duplicate seeds. Both angles
remain free in the same periodic BFGS refinement. Retain the best grid
or refined answer. Save the grid by Tx row and Rx column and every
refinement evaluation. Check the winning score separately in reading space.

Use the full model’s existing prior widths for all 28 columns and
the original information rule’s arc-length-weighted normal motion and
material change, 95% reach with a minimum of one squared noise unit
and up to twelve halvings for allowed neighbours. This affects placement
only. No fallback to stored locations. Check polygons at 512, 1,024
and 16,384 points, including the circle, warm-up and all stages.
Use the standard library test runner available in the gf5 environment.

## Interruption before the fifth pair

The 02:16 UTC launch stopped in the paired star choice after four
pairs. One neighbour still crossed after twelve halvings. I had added
a stop there. [The continuous rule](../../../../experiments/choose_next_pair/continuous.py)
records both endpoint problems and uses both endpoints at the
[halving limit](../../../../experiments/choose_next_pair/rules.py#L216).
Restore that behaviour for both arms. Keep the [failure record](../../../../results/active_sensing/2026-12-30_choose_pairs_during_each_fit/failed_before_pair_5.json)
and the unchanged prefix. Resume from the four-pair star state with
the command above plus `--resume`. No choice was made for pair five.
No repeat fit or additional budget. Record any outstanding endpoint
issues alongside the decisions and check the fitted outlines separately.
