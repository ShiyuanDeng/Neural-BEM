# Nodal fitting and choosing took 0.49 to 4.16 seconds

30 December 2026 · [Plan](plan.md) · [Driver](../../../../experiments/choose_next_pair/compare_nodal_reception.py) · [Measured totals and hashes](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/state.json)

**All eight paths passed the final data check.** With all six fixed
links the star passed on the original schedule in 1.055 s. Holding back
one release reduced that to 0.786 s. Both gave 2.37% area error. The
[original modal failure](../29_compare_adaptive_and_fixed_reception/results.md)
did not recur with the nodal fit. Neither nodal star fit settled.

## What the two pages should count

Seconds include each path's warm-up and any shared stages. Each choice
includes preparation, sampling where applicable, the grid, refinement
and the final score check. Totals use unrounded measurements. Steps are
accepted fit updates. X is the same crossed path on both pages.

| Shape | Path | Fit (s) | Choose (s) | Total (s) | Steps | Area error | Contrast | Settled |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Star | [Active EM R](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/star_2_6_R.json) | 1.074 | 2.733 | 3.807 | 135 | 3.69% | 3.9478 | No |
| Star | [Crossed X](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/star_2_6_X.json) | 0.999 | 0.608 | 1.607 | 118 | 3.76% | 3.9881 | No |
| Star | [Fixed F](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/star_2_6_F.json) | 1.055 | 0 | 1.055 | 174 | 2.37% | 4.0102 | No |
| Star | [Fixed, held](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/later/star/hold/scores.json) | 0.786 | 0 | 0.786 | 101 | 2.37% | 4.0102 | No |
| C shape | [Active EM R](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/c_shape_2_6_R.json) | 1.203 | 2.954 | 4.157 | 194 | 2.99% | 3.9935 | No |
| C shape | [Crossed X](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/c_shape_2_6_X.json) | 0.960 | 1.288 | 2.248 | 177 | 2.36% | 3.9976 | Yes |
| C shape | [Fixed F](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/scores/c_shape_2_6_F.json) | 0.495 | 0 | 0.495 | 75 | 3.14% | 4.0086 | Yes |
| C shape | [Fixed, held](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/later/c_shape/hold/scores.json) | 0.534 | 0 | 0.534 | 100 | 3.14% | 4.0086 | Yes |

**Active EM spent most of its time choosing.** Preparing the three choices,
including direct sample checks, took 2.214 s on star and 2.428 s on C shape.
The grids took 0.169 and 0.157 s. Refinement and remaining checks took
0.350 and 0.369 s. All six choices used 24 eligible samples each, with
295 direct attempts in total. None needed a fallback.

| Shape and rule | Choice 4 (s) | Choice 5 (s) | Choice 6 (s) |
| --- | ---: | ---: | ---: |
| Star R | 0.921 | 0.891 | 0.920 |
| Star X | 0.195 | 0.200 | 0.214 |
| C shape R | 0.918 | 0.991 | 1.046 |
| C shape X | 0.553 | 0.554 | 0.182 |

[Choice maps, samples and refinements](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/picks/) · [Stage clocks and trials](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/fits/) · [Held paths](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/later/)

## Checks and limitations

- The final limit was 79.082 for 60 real values at both 48 and 96 nodes.
  The largest final loss was 43.229 rounded up. Every stage endpoint
  had a simple outline at 512, 1,024 and 16,384 points. On the fixed
  paths no accepted nodal update crossed at 16,384 points.
- Both fixed star paths missed intermediate data limits at 0.6, 0.8
  and 1.0 GHz. Both fixed C shape paths missed at 0.4 GHz, and the
  held one also missed at 0.6 GHz. The shared crossed C shape start
  missed at 0.6 GHz. All full-frequency states passed.
- The five unsettled final fits found no decreasing step. Their predicted
  further drops exceeded 0.000001 at one or both resolutions. In the
  held records `passed` describes the data check and `success` also
  requires a simple outline and settlement. Held star therefore has
  `passed=true` and `success=false`.
- The winning angle refinement reported precision loss for C shape at
  X links 4 and 5 and R link 6. Each still gave the best recorded score.
  Rechecking all 12 maps and picks changed scores by less than 8 × 10⁻¹⁴.
  No path stopped early or failed to run.

## Run and reuse

The run took place from 13:05:25 to 13:05:46 UTC on 30 December, one CPU
thread. It includes copying, acquisition, writing and checks. The table
uses the fit and choice clocks only. There was one draw and no timing
repeat. These times describe these paths on this machine.

TG-002 star and C shape used draw 2, one centred 65 mm circle, starting
contrast 2, recovered contrast, no localisation, and the unchanged band-1
modal Müller and slider warm-up at 0.4 GHz. All subsequent fitting,
sample checks, derivatives and selection used page 26's nodal model.
The five real frequencies and both release schedules followed the plan.

- [Activity 26](../26_start_with_crossed_pairs/results.md) supplied X and
  its clocks. R shared X through three links. Those readings and warm-up
  states matched activity 29 exactly. The new slot labels preserve the
  transmitter and receiver roles. Each R decision was saved before its
  new reading. All ordered noise slots were checked. Rebuilding the
  [readings](../../../../results/active_sensing/2026-12-30_compare_nodal_reception/observations/) differed by at most 2.4 × 10⁻¹⁶.
- F reused activity 29's six readings per frequency and timed warm-up.
  [The held schedule](../33_delay_shape_modes_on_fixed_pairs/plan.md) shared
  F through 0.4 GHz and then kept six free at 0.6 GHz. The original
  released twelve there. Both continued with 16, 22 and 28.
- All 24 new stages retain real elapsed times for 999 trial proposals
  and 622 accepted updates. Checks covered every carry, held entry,
  decreasing accepted cost, both endpoint losses, and the clock totals.
  R records include elapsed sample checks and refinement iterations.
  Reused work retains its original stage and choice clocks only.
- All 146 hashes matched. The records and driver are in `179359c0f`.
  [Activity 36](../36_show_nodal_fits_on_both_pages/plan.md) owns the pages.
