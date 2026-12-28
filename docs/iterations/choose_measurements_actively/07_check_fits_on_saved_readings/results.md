# Better convergence did not resolve the failed data checks

**Keep the ten-number fit for the placement test.** Continue a stalled
fit along the speed limit. Use a fixed pair if the result still fails.
Extra shape detail helped the peanut but missed the [planned test](plan.md)
on the star.

## What changed on the same readings

On 28 December 2026 the [replay](../../../../experiments/choose_next_pair/replay_fits.py)
used 80 saved fits from the [independent-angle study](../06_choose_tx_and_rx_continuously/results.md).
Of the 20 fits that had yet to settle, 19 were at the speed floor.
The [constrained continuation](../../../../experiments/choose_next_pair/checked_fit.py)
raised the number that met the stationarity check from 60 to 78.
The number passing the data check stayed at 40. Two star fits still
failed the stationarity check.

Of particular interest were seven stalled, failing fits before a free
choice. All seven settled. The measured misfit fell by 0.002 to 6.43.
**All seven still failed the data check.** The original predicted
improvement included movements that would cross the speed limit.

| Method on unchanged paths | Settled and passing out of 80 | Next reading error | Area error at 4–6 | At six |
|---|---:|---:|---:|---:|
| Saved fit | 39 | 90.77 | 13.31% | 12.53% |
| Continue at bounds | 40 | 88.53 | 13.31% | 12.51% |
| Add detail after failure, keep only settled improvements | 60 | 85.36 | 11.39% | 10.89% |
| Add detail everywhere, including stalled outcomes | 39 | 27.27 | 10.17% | 12.28% |

Next reading error is the mean square of each real or imaginary
prediction error in the original noise units. A perfect prediction
of the clean signal would average one against fresh noisy readings.
The 72 forecasts use the recorded positions of pairs four to six.
Each uses only the earlier measurements. The earlier rule chose the
positions. The readings were already open to this study.

## Why the extra detail did not qualify

| Shape | Next reading, continued | With conditional detail | Area at six, continued | With conditional detail |
|---|---:|---:|---:|---:|
| Circle | 6.03 | 6.03 | 1.02% | 1.02% |
| Kite | 2.67 | 2.67 | 2.51% | 2.51% |
| Peanut | 15.71 | **3.02** | 11.84% | **5.35%** |
| Star | 329.71 | 329.71 | 34.68% | 34.68% |

The conditional rule accepted the wider result on all 20 peanut
prefixes. It accepted none for the star. All 20 wider star fits
stopped without a decreasing step and failed both checks. Their
forecasts improved to 95.58 but their six-pair area error rose to
35.76%. The rule required both measures to improve on each shape.

Fitting detail everywhere also raised six-pair error on the circle
to 2.39% and on the kite to 5.62%. Of 80 wider fits, 41 failed the
stationarity check. They include 20 stars, 18 kites and 3 circles.
Two of the latter reached the step limit. Fourteen local step solves
failed on the star and were retried with more damping.

Both families settled before 41 of the 72 forecasts. On this subset
the continued and conditional errors were 9.87 and 4.30. There were
no star forecasts in the subset. Omitting the star would hide the
main limitation.

## Evidence

- [Settings, hashes and times](../../../../results/active_sensing/2026-12-28_replay_ring_fits/run.json)
  and [summary](../../../../results/active_sensing/2026-12-28_replay_ring_fits/summary.json).
  The serial run took 42.25 seconds from 16:13:25 UTC. Continuation
  took 4.55 seconds and the 80 wider fits took 36.16 seconds.
- [Fits](../../../../results/active_sensing/2026-12-28_replay_ring_fits/fits.jsonl)
  and [forecasts](../../../../results/active_sensing/2026-12-28_replay_ring_fits/forecasts.jsonl).
  The three paths and two draws per shape have equal weight. Area
  error is missing plus excess area over true area. No fit was lost.
- Settings followed the plan. The extra coefficients were shared by
  all five frequencies and all pairs. Trial fits used 48 nodes, the
  second check and forecasts used 96. Noise stayed at 0.0004445.
  All fits came from the original one centred start. No new readings.
- Thirteen tests passed. A separate read of the evidence verified
  input hashes, coverage, all prediction errors, accepted states and
  reported mean area errors. No changes to the default inverse.
