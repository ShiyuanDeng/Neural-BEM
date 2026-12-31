# Test slider release on the measured Fresnel rod

31 December 2026 · Activity 45 · investigator-policy

The user said “do so, meanwhile brief me whats the changed policy”.
The coordinator requested [44's comparison][44] on the measured 2001
TM rod, a separate comparison with [41][41], and fresh late scheduled
choices if feasible. The table and selector are available. Include both
replay and fresh selection. No page or shared default changes.

## What changes

[41][prior] already waited through 2–6 GHz on the first three links.
It opened 6, 12, 16, 22, 28 free numbers including material, with
Cartesian steps after warm-up. Keep those counts for scheduled release.
This time use [slider][slider] to move the boundary along its normal
with orders 2, 5, 7, 10, 13 respectively, and a separate material step.

Does this late scheduled version beat the saved 41 returns on the
same readings? Within slider, how much does arrival time matter, how
much does the rule for opening both bands matter, and do they interact?
Would actually choosing again change the sequence or outcome?

## Locked comparisons

- Replay 41's [fixed][fixed] and [adaptive][active] sequences separately
  in their original order, using identical calibrated readings in each
  table. Replay makes no choices. The three nominal crossed links
  are 0°→120°, 120°→240°, 240°→0°. Fixed adds 60°→180°, 180°→300°,
  300°→60°. Recorded adaptive adds 180°→120°, 10°→310°, 290°→230°.
  Use the original keys and actual positions, including the −2.5°
  transmitter offset.
- Cross early versus late link four with scheduled versus measured
  release. Early means before fitting 2–3 GHz, after a zero-move arrival
  event. Impose it even if the three-link entry is inside the working
  scale. Late means after fitting 2–6 GHz on three. Fit 2–6 GHz with
  four before adding five, and with five before adding six. No restarts.
- Run one fresh late scheduled path first. Rank only the unused keys
  in 41's pool with the same [three-state gain][gain], prior, unit
  reach, 32 neighbour attempts and independent determinant check.
  Keep all 144 reserved keys and unmeasured pairs out. Save each grid,
  carried fit and winning key before decoding its column. Do not give
  the selector the other sequences or readings. Reuse identical fits
  across paths. Rank again only from the accepted online state.
- Each purchase covers all five real frequencies. Use only released
  rows of acquired keys for fitting and band tests. No withheld or
  nominal reference information in decisions. Earlier reports exposed
  aggregate errors and approximate geometry. This is development
  evidence, not a fresh blind test. No tuning or retries by score.

## Inherited settings and adaptations

Use 41's pinned real file, incident-only air calibration, 720/760 mm
transmit/receive radii, physical conversion of 0.4 m per internal
length, one centred 26 mm circle, initial relative permittivity 2,
recovered material, no localisation or grid search. Share the saved
band-1 modal Müller and slider warm-up and zero-move 2 GHz transfer.
Use 48-node nodal fields after that, checked at 96, on one CPU thread.

- Keep 41's [objective][objective]. Its shape penalty covers the lower
  orders too. Keep the log material prior about the starting value
  and the unchanged design prior. Move the gradient, curvature, speed
  and bounds into slider coordinates. Require lower penalised cost
  on the same data. Keep the original damping, predicted drop exit
  at 1e-8 and no-decrease stop.
- Noise is unknown. Use 41's 20% working scale per frequency from
  current readings. Stop at or below 20% root mean squared relative
  error at entry or after any move, even at full frequency. Keep
  settlement separate, with ordinary predicted drops at most 1e-6
  at both resolutions in the final active bands. No noise pass test.
- For measured release retain [42's comparison][atlas] and [44's
  timing][44]. Start at 6 and order 2. Above the working scale test
  holding against raising storage, normal order or both one level,
  subject to the scheduled ceilings. Require two spare real rows,
  at least one working-scale unit outside the current data columns
  and greater predicted penalised drop than holding at equal damping.
  The relative singular value cutoff is 1e-10. Open only on a valid
  decreasing trial. Repeat after a successful opening if stalled above
  scale. No extra purchases, forced openings or release after scoring.
- Keep 41's [positive chord bound][guard] at 48 points for fits, 96 for
  the two auxiliary shapes, plus the 16,384 and two shifted 65,536
  checks. Reject invalid trials. Halt a path on bad input, failure to
  rank, an invalid endpoint, joint collapse (radius below 6.5 mm and
  contrast above 8), or a 48/96 acquired-field gap of 1% or more.
  Preserve refused proposals, failed paths and last safe states.
- Predeclare 41's [six-link continuation][finish] for every path.
  Only after a no-decrease stall with allowance left, retry with
  the chord constraint inside the damped proposal in the same slider
  coordinates, starting at the usual damping. Keep the bands, rows,
  stage limits and independent acceptance checks. Record both stops
  and any local solve warnings. No other post hoc corrections.

## Budget and scoring

One batch. Eight replay paths plus one online path. Eight stages per
path after warm-up, including the early arrival event where applicable.
At most 47 new stage fits after sharing the three-link prefixes. No
extra fit for an identical online prefix. Each stage gets 120 accepted
steps or 300 trials including releases and constrained work. Limit
300 seconds per path including reused work. Three fresh grids at most.

Freeze checks, fits, decisions, timings and 48/96 predictions before
opening withheld fields. Commit and push the freeze. Then score once
from disk on the same 144 keys. Compare only valid complete endpoints
using the 96-node root mean square of the five relative complex errors.
Lower is better. Report 48-node sensitivity, working error, settlement,
full bands, radius, centre, material and missing plus excess area
relative to the published disk without alignment. Separate fitting
and choice clocks and charge shared work on each path.

Within each recorded sequence give late minus early at both releases,
scheduled minus measured at both times, and the difference of timing
effects (scheduled minus measured) in percentage points. Compare
late scheduled with 41's **finished** endpoints separately. Report
the fresh choices as online decisions on archived data. If any path
fails keep the result and omit contrasts requiring that endpoint.

## Commands and records

From the repository root

```bash
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH" LD_LIBRARY_PATH="$HOME/miniconda3/envs/gf5/lib:${LD_LIBRARY_PATH:-}"
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m unittest experiments.choose_next_pair.test_rod_slider_release
python -m experiments.choose_next_pair.rod_slider_release freeze
# Commit and push the frozen records before scoring.
python -m experiments.choose_next_pair.rod_slider_release score
```

[Driver](../../../../experiments/choose_next_pair/rod_slider_release.py) · [Records](../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/) · [Findings](results.md)

[41]: ../41_recover_fresnel_rod/results.md
[44]: ../44_separate_link_timing_from_band_release/results.md
[prior]: ../41_recover_fresnel_rod/plan.md
[fixed]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/observations/preset_6.json
[active]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/observations/active_6.json
[gain]: ../../../../experiments/choose_next_pair/fresnel_pairs.py#L341
[objective]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L116
[guard]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L242
[finish]: ../../../../experiments/choose_next_pair/recover_fresnel_rod.py#L574
[slider]: ../../../../experiments/choose_next_pair/crossed_release.py#L130
[atlas]: ../../../../experiments/choose_next_pair/crossed_release.py#L175
