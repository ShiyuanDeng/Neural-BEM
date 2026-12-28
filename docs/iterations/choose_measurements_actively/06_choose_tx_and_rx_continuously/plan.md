# Choose Tx and Rx continuously on the ring

Written 28 December 2026 by uncertainty-astra, before the comparison.

## Question and choices

The user said “Tx and Rx can be placed anywhere on the circle, not just
10 deg apart” and chose “Implement the rule and run a small comparison
here, without workers”. No new workers, branches or worktrees.

Does freeing both angles improve the recovered area at the same number of
pairs? How much comes from rotating a close pair freely, and how much from
letting its gap change? A higher predicted score alone cannot answer this.

## Comparison

Use the [ring study](../03_find_a_rule_for_the_next_pair_on_a_circle/results.md)
score, its first three pairs in degrees (0, 10), (120, 130), (240, 250),
and its five real frequencies from 0.4 through 1.2 GHz. The radius is
0.30 m. After each fit at three, four and five pairs, add one pair.

1. **Old grid.** All 630 unordered pairs of distinct sites at multiples
   of 10°, excluding measured pairs. Gaps can be 10° through 180°.
2. **Rotate.** Choose a continuous direction with the gap fixed at 10°.
3. **Free.** Optimise both angles continuously. Include the old grid
   winner, the rotated choice and a separate search along the line where
   both angles agree. Keep wide pairs eligible. Use direct model scores
   at the actual positions. Local refinement cannot certify a global best.

For each one-angle search, start from its best unused rotation at 10°
intervals. Start the two-angle search from the rotated winner and from
the old grid winner if different. Refine with BFGS in radians, symmetric
differences at 0.00001 rad, gradient tolerance 0.000001 and at most 20
steps. Keep the starting pair if the returned score is lower or the pair
is already measured. Save each return status and the competing scores.

Count a pair and its reversal once, including across 0°. No positive
lower limit on the gap. Read only the scattered field. The direct field
is singular at its source. The simulation assumes the echo can be isolated.

Use the [same gain](../../../../experiments/choose_next_pair/rules.py#L152)
averaged over the fit and both [linear estimates](../../../../experiments/choose_next_pair/rules.py#L209).
Keep the 12 halvings and count estimates outside the admissible range.
The selector receives only the fitted numbers, their misfit, measured
angles and the known noise level. It has no access to the true outline or
unmeasured signals.

## Cases and fits

I chose the first four [TG-002](../../../../experiments/benchmark/README.md)
outlines in order, circle, kite, peanut and star. Use their sealed shapes,
placements and one centred 65 mm start. Use contrast 4, the only TG-002
value within the ring fit's range. It is at the upper bound. The first two
outlines fit the ring family. The other two test its limits. These are new
measurements of TG-002 shapes. Do not change the sealed catalog.

For each shape, two independent noise draws. Draw each real and imaginary
component independently at the study's fixed standard deviation 0.0004445.
Match draws by shape, repeat, measurement number and frequency across
all three policies. Keep all older readings. Off-grid and same-site pairs
get exactly the same noise model. Never interpolate noisy data.

Compute clean scattered readings at the chosen angles with modal Müller
at trace cutoff 64 and workspace 128. Check at 96 and 192 respectively
and with 512 nodal points. The warm-up uses 24 and 48, the ring fit
uses 48 nodes and checks the end at 96.
Check the selected readings, including same-site and very close pairs,
against higher resolution and independent nodal Kress. Include explicit
same-site and near-site probes in the check even if no arm selects them.
Require agreement within 1e-8 relative to the signal norm at each frequency.
The probes are never supplied to the selector.

Rebuild each fit from the one start with contrast initially 2. Use
`modal_muller` and `slider` for a band-1 warm-up on 0.4 GHz with recovered
contrast and no localisation. Then use the ring study's circle-first
[ten-number fit](../../../../experiments/choose_next_pair/fitter.py) on all
available pairs, recovering contrast throughout. Its numbers are required by
the existing score. This last part is specific to the ring study, outside
the default inverse path. No start bank, grid of initial shapes, carried
answer or retries. The comparison isolates placement between these arms.
It does not repeat the earlier 512-shape study.

## Measures and limits

The primary measure is mean missing plus excess area divided by true
area, capped at 2, averaged over counts 4–6 for each shape and draw.
Count a missing fit as 2 and retain its failure. Report uncapped errors,
results by count, paired differences, wins, selected gaps, misfit checks
and elapsed fit and selection time. Show how often freeing both angles
beats each alternative on the same data budget. Report the counts at
exactly zero and strictly between zero and 10° separately.

Call a result promising here only if free placement lowers mean error
against both controls and wins against each on at least three of four
shape means. With four shapes, report descriptive differences only.
Stop after this small comparison regardless of the sign.

One serial CPU process, one numerical thread. Eight shared initial fits
and at most 72 subsequent fits, with 72 choices. Count a shared first fit
once. Allow 30 minutes for this comparison. Preserve failures and all
completed steps. No unopened confirmation seeds.

## Commands and evidence

From the repository root in the EMNerf environment, run

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_continuous.py
python -m experiments.choose_next_pair.compare_continuous --out results/active_sensing/2026-12-28_free_ring_angles
```

Keep settings, steps, checks and the summary in
[the run folder](../../../../results/active_sensing/2026-12-28_free_ring_angles/).
Write the findings in `results.md` here. No change to the maintained solver.
