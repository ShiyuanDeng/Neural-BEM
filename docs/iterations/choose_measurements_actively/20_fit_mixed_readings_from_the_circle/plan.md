**Withdrawn on 30 December 2026.** The user rejected restarting at each pair count. [Outputs removed](../../../cleanup/retire_restarted_fits.md). This plan is historical.

# Can a wider fit from the centred circle handle mixed readings?

30 December 2026. The user wrote

> 'Why not start the new fit from the circle too?' IDK why not maybe because we should. i meant we start new fits from the circle. do that for ALL new fits.

The coordinator specified the four setups, all six shapes, diagnostics,
comparisons and run budget. The 28-number fit always supplies the answer,
even on a data failure. No ten-number answer may initialise, replace or
select it. In 17 and 18 “from circle” kept the fitted centre, radius and
material of the ten-number answer. This start is different.

## Inputs and one start

Use only [15’s frozen histories](../15_keep_every_ordered_reading/results.md).
Start stations are 0°, 120° and 240° with Tx and Rx together. Keep the
recorded pairs 4–6. Use draws 2 and 3, true contrast 4 unknown to the
search, five real frequencies from 0.4 to 1.2 GHz at 0.2 GHz intervals,
scattered fields and noise 0.0004445 per real component. Preserve all
ordered slots, including reciprocal and repeated values.

| Setup | Readings per frequency at n pairs | Counts | Fits |
| --- | --- | --- | ---: |
| A ordinary | n on the saved free placements | 3–6 | 48 |
| B mixed | n squared on A’s positions | 3–6 | 48 |
| C mixed, placed jointly | n squared on joint positions | 4–6, shares B at 3 | 36 |
| R ordinary repeated | n repeats per A link, n squared total | 3–6 | 48 |

A uses the exact files verified and referenced by 15. No other activity
14 results are scored. No new placement or default change.

Restart each count at [the TG-002 circle](../../../../development_results/TG-002/inputs/start.json),
centre (0,0), radius 65 mm, contrast 2 (permittivity 8 in background 4).
Run the default band-1 warm-up afresh on 0.4 GHz only, modal Müller with
slider and no localisation. Only the two centre coordinates, radius and
material move. Carry these four numbers into the wider fit, setting all
other shape coefficients to zero. No saved warm-up or answer is needed.

Use [18’s stages](../../../../experiments/choose_next_pair/noise_ladder.py).
On 0.4 GHz still move only those four numbers. Add one frequency at a
time, keeping all earlier ones, with all 28 free from 0.6 GHz on.
Stages 1–4 stop at raw misfit at most 1.21 per real value, including at
entry. The last uses the original drop, stall and iteration limits.
Same orders −7 through +6, penalties, 10% speed floor, 48 and 96 nodes,
120 accepted updates and 300 trials per stage. Carry a stalled end
forward. Reject failed trial solves. No rescue or alternative starts.

A **fit** covers the warm-up and five stages. An **iteration** is one
accepted update. Save iterations and elapsed seconds for each fit, including
the warm-up, excluding input and output, scoring and separate diagnosis.

## Checks and decisions fixed before fitting

- Before timing, check predictions at the starting circle against independent
  modal predictions and all 28 derivative columns against centred differences
  on six-pair B, C and R layouts. Require relative errors below 0.001.
  Verify the saved slots, prefixes and repeated or paired readings. Stop
  on failed checks.
- Flag a fit if invalid or if its raw misfit exceeds the 95% chi-square
  line for all real components at either resolution. Report flags and
  settlement (predicted drop at most 0.000001 at both) separately.
- **Unfit for mixed comparisons** under [review section 6](../18_stop_at_the_noise_level/review.md#6-one-next-test)
  if any of B, C or R has more flags than A on peanut, asymmetric and
  C shape at 4–6 pairs (18 per setup). Compare against A from the same
  centred start. Also show the earlier reference of zero flags in 18
  from the saved answer. A tied count with many failures would still
  limit interpretation. Show star separately and never rank it.
- Freeze every answer before diagnosis. Compare misfit plus penalty
  within one squared noise unit at both resolutions to the cost reached
  from the nearest allowed outline at true material, all frequencies at
  once. Use 17’s saved diagnostic references for identical A readings,
  and 132 separate diagnostic continuations for B, C and R. These are
  benchmarks only. No truth enters the 180 searches.
- Report missing plus excess area as a percentage of truth, capped at
  200%, invalid charged 200%. Give all and passing-only means and
  denominators, by shape and count then circle and kite, other four,
  star separately. Show saved ten-number scores alongside. Compare
  B with A, B with R and C with B (4–6 for joint placement), using
  common passing rows for paired differences. Keep all failures visible.
  Compare A with 18’s raw from-saved fits separately. Show both draws
  at three and six pairs in one figure.

## Budget and commands

Time peanut draw 2, six pairs, B first. Count it once in 180. If projected
time stays within a few minutes using eight one-thread CPU workers, run
the remaining 179 and then diagnose. Save evidence in the dated directory,
report in results.md and the outline figure under figures/ here.

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
out=results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle
python -m experiments.choose_next_pair.mixed_circle --out "$out" --check-and-time
python -m experiments.choose_next_pair.mixed_circle --out "$out" --finish
python -m experiments.choose_next_pair.report_mixed_circle --out "$out"
```
