# Delay shape modes on the six fixed pairs

30 December 2026. The user wrote “fixed pairs star fit failure is caused by
wrong continuation policy, such that high frequency shape modes accumulated
too early. play around this schedule and youshould fix it”.

## Question

Does delaying the release of shape modes alone rescue the fixed star?
[The original fit](../29_compare_adaptive_and_fixed_reception/results.md)
missed its data limit at 0.6 GHz. At 0.8 GHz its outline crossed.
Check the first crossing among the saved moves. Keep the failed trajectory.

## Comparison and budget

Use activity 29's fixed TG-002 star, draw 2. Reuse all six measured
links from the start, the identical noise and the saved prefix from
the one centred 65 mm circle at contrast 2. Check the input hashes.
Keep real frequencies 0.4 to 1.2 GHz, band-1 warm-up, recovered contrast,
no localisation, modal Müller and slider on one CPU thread. Keep the
prior, stop rules, 120 accepted updates or 300 trials per stage, five
frequency prefixes and all 28 parameters in the last fit. No restarts,
new observations or edits to the shared solver.

The original releases 6, 12, 16, 22, 28 parameters. I chose these
sequential tests. Stop at the first valid, passing, settled star.

1. Hold 6 at 0.6 GHz. Keep 16, 22 and 28 unchanged to isolate that stage.
2. If needed, delay the next releases too, using 6, 6, 10, 16, 28.
3. If the large jumps still cause trouble, try 6, 10, 14, 18, 28.

Use the successful schedule once on the same fixed C shape as a check.
At most three star continuations and one C shape. Decide from the measured
data and geometry alone. After fitting, report area error and contrast.
Keep all trials, failures included. No change to the default schedule.

## Checks and evidence

Require both final misfits at trace cutoffs 24 and 48 below the original
95% limit, a valid outline at 512, 1,024 and 16,384 points, and the
existing settlement test. Check the held coefficients, decreasing cost
and carry. Report intermediate crossings separately. Check that the end
area error improves on the failed star as a separate benchmark result.

Run from the repository root with the environment in activity 29.
Use `python -m experiments.choose_next_pair.delay_shape_modes star hold`,
then `gradual` or `moderate` only as needed. Use `c_shape` with the first
passing schedule. Records go under
`results/active_sensing/2026-12-30_delay_shape_modes_on_fixed_pairs/`.
Write results and links here. Keep the original film unchanged.
