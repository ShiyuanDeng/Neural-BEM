# Keep every ordered reading

29 December 2026, investigator-placement. Written before the run. The coordinator accepted
reviewer-fable's fixes. Remove the 0.001° merge rule and give each ordered Tx to Rx link
its own independent noise. The user chose the 0° starts. Keep the theoretical scattered field.

## Questions and controls

1. Does A repeat [activity 14](../14_start_with_coincident_sensors/results.md) exactly? Rerun
   it first. Compare all readings, choices, fits, scores and errors excluding timing. Stop on any change.
2. Does cross-reception B help beyond repeating A at the same reading count? Does joint placement
   C improve B when both have the same count? Does the search still warn? Count gaps above 1° and 90°.
3. Compare three connected against six paired by readings, distinct reciprocal links and firings.

A takes one reading per pair. B keeps A's positions. C chooses freely for joint gain.
B and C keep all ordered links once, including reciprocal twins. With n pairs there are n squared
readings per frequency. Score and fit one row per reading, including all rows in the data check.
Distinct links count exact unordered angle pairs for reporting only. Old transmitters fire for the
new receiver alone. Cumulative firings start at three then increase by the current pair count.
R repeats each A reading n times including the original, with independent noise. Map slot (i,j)
to pair i in R. Keep earlier readings unchanged in all arms. Match noise by slot across B, C and R.

Keep activity 14's six TG-002 shapes, contrast 4, draws 2 and 3, one centred start, no localisation,
modal Müller and slider band-1 warm-up at the lowest real frequency with recovered contrast,
then the same ten-number fit. Same five frequencies and noise 0.0004445 per real component.
Check fields as before. Report mean area error (missing and excess over truth, capped at 200%,
invalid charged 200%), contrast error, passes and placement. Equal weights by shape, draw and count.
Call a reduction promising with lower area error and four of six shape wins over counts 3–6 for
B vs A, R vs A and B vs R, 4–6 for C vs B, and separately for three connected vs six paired.

## Budget and commands

One detached CPU process, one numerical thread, 30 minutes. 48 A checks, 48 repeats and
84 cross fits sharing the first B/C answers, 180 total. Save progress, fits, fields checks and
scores under the output folder. Report here in results.md with figures in figures/.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_{continuous,cross_pair,checked_rule,checked_fit,provisional_grid}.py
python -m experiments.choose_next_pair.cross_pair --out results/active_sensing/2026-12-29_ordered_readings
python -m experiments.choose_next_pair.report_cross_pair results/active_sensing/2026-12-29_ordered_readings
```
