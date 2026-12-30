# Continue one fit from three pairs through six

30 December 2026. The user first wrote

> 'Why not start the new fit from the circle too?' IDK why not maybe because we should. i meant we start new fits from the circle. do that for ALL new fits.

The user then corrected the fit boundary

> no no no delete any results or runs you just did. we DO NOT start from circles once we add a sensor. at each time we add frequency we also gradually release shape band limit, just do so uniformly, so devide 28/5. the algorithm ends at six pairs. hence we have finished a fit

> Keep all five frequencies and all 28 numbers active once released.

Activity 20’s [outputs were removed](../../../cleanup/retire_restarted_fits.md).
Use none of them. The coordinator specified the four setups, diagnostics
and report. The user determines the start, release and continuation.

## One fit

1. At three pairs only, initialise from the centred 65 mm TG-002 circle
   at contrast 2 (permittivity 8). The fresh 0.4 GHz band-1 modal Müller
   and slider warm-up moves centre, radius and material. No localisation.
2. On the three pairs, use 0.4 GHz, then add 0.6, 0.8, 1.0 and 1.2 GHz.
   Retain all lower frequencies and the current state. Release **6, 12,
   16, 22, 28** real numbers. These are the nearest even cumulative
   shares of 28 over five frequencies. Always include centre, radius and
   material. Add complex orders by increasing magnitude, negative first
   on ties, keeping real and imaginary parts together. The bands are
   −1 to +1, −3 to +2, −4 to +3, −5 to +5, −7 to +6.
3. Add pair four, then five, then six. Carry the complete previous
   outline and material into each stage. All five frequencies and all
   28 numbers remain active. Only the end at six pairs completes a fit.
   Record intermediate states for comparisons. No other start or fallback.

Use 18’s noise stop for the first four frequency stages (raw misfit at
most 1.21 per real value). Each all-frequency stage uses 18’s full final
stage rule. Keep its penalty, 10% speed floor, 48/96 nodes, 120 iterations
and 300 trials per stage. Count an accepted update as one iteration.
Report cumulative iterations and time including warm-up for every fit.
B and C share their identical three-pair prefix. Charge it to both for
per-fit timing and once for actual work.

## Data, comparison and test

Use [activity 15’s saved readings](../15_keep_every_ordered_reading/results.md),
zero-gap initial angles 0°, 120° and 240°, then the original pairs 4–6.
Six TG-002 shapes, draws 2 and 3, contrast 4 estimated, noise 0.0004445
per real component, all ordered slots including reciprocal and repeated
values. A ordinary, B mixed at A, C mixed at joint positions, R ordinary
repeated to the mixed count. No new placement, rescoring of 14, default
change or use of ten-number answers in the search.

Before timing, check the prefixes and noise slots and all 28 derivative
columns against centred differences, plus predictions against independent
modal fields for B, C and R at six pairs. Relative tolerance 0.001.
Check every band and carry. Preserve failed trials and flagged states.

- Flag invalid states or raw misfit above the 95% line at either resolution.
  [Review section 6](../18_stop_at_the_noise_level/review.md#6-one-next-test)
  rejects the comparison if B, C or R has more flags than A over the 18
  peanut, asymmetric and C shape rows at four through six pairs. Show
  star apart without a ranking. Inspect failures even if counts tie.
- After all fits, compare penalised cost with the diagnostic from the
  nearest allowed true outline at true material, within one unit at
  both resolutions. Use 17’s A diagnostic references only and compute
  132 separate diagnostic continuations for B, C and R. No truth before
  diagnosis. Compare ordinary states with 18’s raw from-saved results.
- Report area missing or added over true area (cap 200%, invalid 200%),
  by shape and pair count, then circle and kite, other four and star
  separately. Show all and passing-only means, saved ten-number results,
  passes and matches. Compare B with A and R over 3–6, C with B over
  4–6, including common passing rows. Plot both draws at three and six.

## Budget and commands

48 fits, 180 distinct recorded states, 36 fresh warm-ups. Time one mixed
fit first (B, peanut draw 2), retaining its prefix for C. If projected
time fits a few minutes, finish on eight one-thread CPU workers. Save
measurements, timings, failures and checks below. Report in results.md
and figures/ here.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
out=results/active_sensing/2026-12-30_continue_one_fit_to_six_pairs
python -m experiments.choose_next_pair.mixed_circle --out "$out" --check-and-time
python -m experiments.choose_next_pair.mixed_circle --out "$out" --finish
python -m experiments.choose_next_pair.report_mixed_circle --out "$out"
```
