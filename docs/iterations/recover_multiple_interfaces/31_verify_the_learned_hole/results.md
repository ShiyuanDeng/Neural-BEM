# The learned model proposes, the measured row checks

Run on 1 December 2026, 21:37 to 21:44 UTC, by `opus-diagnostic`, a subagent of `investigator-claude`. investigator-claude wrote the [plan](plan.md) and the code, pushed at `433ad6ffd`. The held-out inputs, network runs, calls and maps were pushed at `8acd00a69` before scoring, and the scores at `1376ec295`.

This is development on open rows. Nothing here is a blind result.

## Answer

**The plan's "leads clearly" rule does not hold.** In the held-out arm at the primary reading, the checked network has 33 scenes succeeding on the activity 29 rows, more than every frozen method (30, 24 and 21). On the activity 19 rows it has 16, which ties the air-core fit's 16 instead of beating it. Its copy holes are within the limit on both sets: 5 against the network alone's 9 on activity 29, and 3 against 9 on activity 19.

The rule, as fixed in the plan: in the held-out arm, on both sets of rows, more scenes succeeding than every method in the frozen table at the primary reading, and no more copy holes than the network alone. The scene count holds on activity 29 and fails by a tie on activity 19.

**The replay arm is not held out.** The network saw all 32 receivers, and the check uses the same 32. It is reported because the coordinator asked for it, but it cannot carry a proposal.

| Rows | Frozen: learned, two-fit, air-core | Held-out arm, checked: primary, strict | Replay arm, checked: primary, strict | Network alone, held-out inputs: primary, strict | Network alone, measured inputs: primary, strict |
|---|---|---|---|---|---|
| Activity 29, of 40 | 30, 24, 21 | **33**, 27 | 33, 27 | 29, 10 | 30, 11 |
| Activity 19, of 20 | 11, 11, 16 | **16**, 15 | 15, 11 | 10, 2 | 11, 3 |

"Primary" counts only a ring-sized hole in a copy, the learned model's locked reading. "Strict" counts any enclosed hole, the rule our curve fits are held to. A scene succeeds when its ring is found and its copy has no hole. The network alone on its measured inputs reads 30 and 11, as frozen, which the scorer requires.

![Activity 29 clean copies where the network alone shows a ring-sized hole, and the ring the check refused](figures/learned_hole_check.png)

*Each row: the truth, then for each arm the network's map with the holes the check tested (green line) and the map after the check, with its call, gain and margins. Activity 29 rows; the last row is a noisy ring.*

## What ran

| Step | Result | Record |
|---|---|---|
| The three tests | 3 of 3 passed | `experiments/verify_learned_holes/test_verify.py` |
| `inputs`: 120 held-out inputs, no truth | interpolation error: median 0.036, largest 0.143 over all rows | [held_out_inputs.json](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/held_out_inputs.json) |
| `maps --workers 2`: the network on them | 120 runs, all returned 0; 61 s elapsed | [launch_held_out.json](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/launch_held_out.json) |
| `check`: both arms, no truth | 480 pixel forward solves, 7.3 s. Replay: 101 rows with a proposed hole, 67 called cavity. Held-out: 102 and 64 | [calls.json](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/calls.json) |
| Pushed before scoring | `8acd00a69`, with `maps.tar.gz` holding the selected maps, the held-out network maps and the held-out inputs | |
| `score` | the tables here | [summary.json](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/scores/summary.json), [per_observation.csv](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/scores/per_observation.csv) |
| Checks | all pass | [run_checks.json](../../../../results/multiple_interfaces/2026-12-01_verify_the_learned_hole/run_checks.json) |

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
M=experiments.verify_learned_holes
python -B -m pytest experiments/verify_learned_holes/test_verify.py -q
python -B -m $M.verify inputs; python -B -m $M.verify maps --workers 2; python -B -m $M.verify check; python -B -m $M.verify score
python -B -m $M.check_runs checks; python -B -m $M.check_runs repeat --scratch "$SCRATCH"
python -B -m $M.plot_check --figure docs/iterations/recover_multiple_interfaces/31_verify_the_learned_hole/figures/learned_hole_check.png
```

## Rings found and copy holes

Rings found are clean / noisy, of 10 each on activity 19 and 20 each on activity 29. Copy holes are clean + noisy.

| Rows | Arm | Method | Primary: scenes, rings, copy holes | Strict: scenes, rings, copy holes |
|---|---|---|---|---|
| Activity 29 | held-out | checked | 33; 20 / 18; 2 + 3 | 27; 20 / 18; 6 + 5 |
| Activity 29 | held-out | network alone | 29; 20 / 18; 5 + 4 | 10; 20 / 18; 14 + 14 |
| Activity 29 | replay | checked | 33; 20 / 18; 1 + 4 | 27; 20 / 18; 5 + 6 |
| Activity 29 | replay | network alone | 30; 20 / 19; 5 + 4 | 11; 20 / 19; 14 + 14 |
| Activity 19 | held-out | checked | 16; 10 / 9; 2 + 1 | 15; 10 / 9; 2 + 2 |
| Activity 19 | held-out | network alone | 10; 10 / 9; 4 + 5 | 2; 10 / 9; 8 + 10 |
| Activity 19 | replay | checked | 15; 10 / 10; 3 + 2 | 11; 10 / 10; 4 + 5 |
| Activity 19 | replay | network alone | 11; 10 / 10; 4 + 5 | 3; 10 / 10; 8 + 9 |

The check removes most false holes and loses at most one ring. The gain over the network alone comes almost entirely from the copies.

## Which false holes survive, and which true holes were refused

Primary reading. Margins are the gain over 0.02 (absolute) and over a tenth of the filled map's misfit (relative); both must be positive for "cavity".

**Activity 29, held-out arm.** 5 copy holes.
- Survive the check: scene 567 clean (gain 0.062; margins +0.042, +0.033) and noisy (0.053; +0.033, +0.019); 545 noisy (0.024; +0.004, +0.001).
- Added by the check: 592 clean (0.031; +0.011, +0.012) and 407 noisy (0.026; +0.006, +0.00006). The network alone had only a small hole in these copies, which the primary reading does not count; the "cavity" call makes them count.
- No true hole refused.

**Activity 29, replay arm.** 5 copy holes.
- Survive: 567 clean (0.050; +0.030, +0.026) and noisy (0.025; +0.005, +0.004); 581 noisy (0.062; +0.042, +0.016).
- Added: 372 noisy (0.030; +0.010, +0.004) and 407 noisy (0.031; +0.011, +0.010).
- Refused: the ring of scene 459, noisy. The check never tested it: at the network map's own half-peak its wall does not close, so the proposal found no enclosed hole. At the truth's wall level the network alone shows the hole.

**Activity 19, held-out arm.** 3 copy holes.
- Survive: 294 clean (0.078; +0.058, +0.048) and noisy (0.106; +0.086, +0.068). Also 188 clean, which the check never tested: at the map's own half-peak it shows no enclosed hole, but at the truth level it shows a ring-sized one.
- No true hole refused.

**Activity 19, replay arm.** 5 copy holes.
- Survive: 294 clean (0.059; +0.040, +0.031) and noisy (0.073; +0.053, +0.043), and 188 clean, untested as above.
- Added: 215 clean (0.025; +0.005, +0.008) and noisy (0.022; +0.002, +0.0005).
- No true hole refused.

**False holes the check removed**, held-out arm, primary reading. Activity 29: 312, 372, 545 and 581 clean; 581 and 597 noisy. Activity 19: 183 and 296 clean; 183, 188, 246 and 296 noisy. In these the filled map fits the measured receivers as well as, or better than, the map with the hole. The gains run from -0.29 to +0.047, and every one fails at least one margin.

## Checks

- **Maps.** All 120 held-out network maps, and both maps in each of the 240 selected files, are 64 × 64, finite and within 1 to 2.5.
- **Network runs.** No failure: 120 of 120 returned 0.
- **Interpolation error** of the 8 interpolated samples against the 8 measured ones:

| Rows | Clean: median, largest | 5% noise: median, largest |
|---|---|---|
| Activity 19 | 0.0004, 0.0050 | 0.106, 0.139 |
| Activity 29 | 0.0002, 0.0009 | 0.104, 0.143 |

  On clean rows the interpolation is almost exact, well inside the plan's 2%. On noisy rows the error is about what independent 5% noise gives: the 8 measured values carry their own noise, which no interpolation can recover.
- **The network's own counts with interpolated inputs.** Primary reading, held-out against measured inputs:
  - Activity 29: rings 20 / 18 against 20 / 19, losing scene 459 noisy. Copy holes 5 + 4 either way, but 312 noisy goes out and 597 noisy comes in. Scenes 29 against 30.
  - Activity 19: rings 10 / 9 against 10 / 10, losing 194 noisy. Copy holes 4 + 5 either way. Scenes 10 against 11.
  - At the strict reading two more copies change: 424 and 194 noisy gain a hole, 608 noisy loses one.
  - Every change is on a noisy row.
- **A second `check`**, run into a scratch folder that sees the same held-out network maps: `calls.json` is byte-identical, and all 240 selected files match array for array.

## Odd points

1. **The check can add copy holes at the primary reading.** A "cavity" call on a small network hole makes the copy count as holed, though the network alone was not charged for it. This happened in 4 activity 29 rows and 2 activity 19 rows, all with relative margins of 0.012 or less.
2. **The proposal and the scorer use different wall levels.** The proposal finds holes at half the map's own peak; the scorer reads at half the truth's peak. So the copy of 188 keeps a ring-sized false hole the check never tested, in both arms, and the noisy ring of 459 is lost in the replay arm. The copy of 525 clean keeps a small untested hole the same way. At the strict reading, filled maps called "no cavity" still show an enclosed hole at the truth level in several copies (activity 29, in one arm or both: 365, 545 and 581 clean; 365, 498 and 545 noisy). The fill value, the mean of the wall within 3 pixels, can sit below the truth's wall level.
3. **Thin margins decide some calls.** Activity 29 held-out: 407 noisy passes the relative test by 0.00006 and 545 noisy by 0.0010. Activity 19 replay: 215 noisy passes it by 0.0005.

## Costs

| Step | Runs | Time |
|---|---:|---:|
| Held-out inputs | 120 | seconds |
| Network on the held-out inputs, two at a time | 120 | 61 s elapsed |
| `check`, both arms | 480 pixel forward solves | 7.3 s |
| `score` | | seconds |

No fit. One CPU thread per run.

## Failures and departures

- No run failed. No departure from the plan.
- The checks and the figure use code I added: [check_runs.py](../../../../experiments/verify_learned_holes/check_runs.py) and [plot_check.py](../../../../experiments/verify_learned_holes/plot_check.py). The second `check` ran the unchanged `check` function with the module's run folder pointed at a scratch folder.

## Limits

- Open rows, seen before; the idea was formed after seeing them. The margins are the frozen ones and nothing was tuned, but this is development, not a test.
- The pair is not training-free: it relies on the released network, which saw MNIST zeros in training.
- In the held-out arm the check uses 8 receivers. The interpolation that feeds the network is exact only for a field of angular order 11 or less, and on noisy rows the interpolated samples are about 10% off the measured ones.

## Evidence

- Code (investigator-claude): [verify.py](../../../../experiments/verify_learned_holes/verify.py). Checks and figure (mine): [check_runs.py](../../../../experiments/verify_learned_holes/check_runs.py), [plot_check.py](../../../../experiments/verify_learned_holes/plot_check.py).
- Run folder `results/multiple_interfaces/2026-12-01_verify_the_learned_hole/`: `held_out_inputs.json`, `launch_held_out.json`, `calls.json`, `maps.tar.gz`, `scores/`, `run_checks.json`.
- The network's maps on the measured inputs come from activities 28 and 29.

## Correction, added after the review of activity 32

The plan and this report describe the interpolation as assuming "no angular order above 11". That is wrong for one order. The 8 held-back values are chosen to leave the discrete orders 12 to 16 and −15 to −13 empty; orders −12 to 11 pass. The code and every number here are unchanged.
