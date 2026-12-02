# Results: an exact-disc birth over three sizes finds dense discs on development rows; on the check rows it breaks the one-disc guard

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md) and its addendum.
**Development only.** Every row has been seen with its truth, and the birth rule found here searches over exact circles on scenes that are exact circles. **Nothing here is evidence of an advantage.**
Nothing under `solvers/` changed. No run failed.

## Answer

**On the check rows one point fails, and it comes first.** The chosen change was run once on the 360 rows of activity 40. Its two gains hold there and the control guard holds. **The one-disc guard does not**: in the control and at 30% noise the one-disc mean is above the committed fit's by 0.038 and 0.041, against a limit of 0.02.

- **The cause is a fault of the rule, found on those rows.** Its scan tries 24 materials, the lowest 1.069. One check geometry, `g015`, is a single disc at 1.006. No scanned disc is weak enough for it, so the rule births nothing and the row scores 1.000, where the committed fit had 0.089 and 0.291.
- A third row adds to the noise group: `g007`, 0.339 to 0.620.

**What was found, in the plan's order:**

1. **Where the first body lands, and why.** At +1.0 and +2.0 the committed score puts it inside a true disc on 5 of 72 rows. **The cause is the first-Born model.** Given first-Born data of the same scenes the same score is inside on all 72; the noise changes nothing. The peak is pushed 0.2 to 0.3 m away from the transmitter, along the direction in which one view at one frequency is least sharp.
2. **A right site is not enough.** A body of the birth size at the true centre, even with the true material, does not grow into the disc: 0.79 to 0.98 at +1.0 and +2.0, against 0.17 to 0.20 from the true discs. **The size must be near too.**
3. **The birth change that passes: the exact field of a disc, scanned over three sizes.** Mean image error 0.611 against the committed fit's 0.715 on the development rows; at +1.0 and +2.0, 0.649 and 0.709 against 0.861 and 0.952.
4. **The acceptance change that passes: look-ahead, with no pair kept at the top of the bound.** It needs no fit: it is replayed from saved maps. 0.659, with the one-disc rows untouched.
5. **Together they go on**: 0.565 on the development rows, ahead of the birth change alone by +0.045 [+0.021, +0.072].

| The chosen change against the committed fit | Development rows | Check rows |
|---|---|---|
| Mean image error, 360 rows | 0.565 against 0.715 | 0.540 against 0.664 |
| 1. Gain on the 144 rows of +1.0 and +2.0 | **+0.251** [+0.152, +0.350] | **+0.243** [+0.133, +0.348] |
| 2. Gain on all 360 rows | **+0.150** [+0.101, +0.198] | **+0.124** [+0.056, +0.189] |
| 3. One-disc rows: all 120; worst group | −0.243; −0.002 | −0.198; **+0.041, broken** |
| 4. Control rows | −0.084 | −0.049 |
| All four points | **pass** | **point 3 fails** |

**The limit that stands beside every gain here.** The birth rule searches over exact single circles, and every scene of activities 38 to 42 is exact circles of the same physics. The rule's code is its own, but its model is the scenes' model.

- **On a one-disc row the birth alone nearly solves the scene.** Before any fit, its first body explains 81 to 96% of the row's energy on one-disc rows, over both sets (93 to 96% at +0.5 and above), and 57 to 82% on rows of two and three discs.
- **The gain sits where that match is closest.** By number of discs the chosen change scores 0.206, 0.582 and 0.907 against the committed fit's 0.449, 0.774 and 0.923.
- **On three discs at +1.0 and +2.0 it is worse than the committed fit and worse than an empty map**: 1.086 against 1.021 on the development rows, 1.108 against 1.009 on the check rows.

![Image error of every geometry, by group and method, on both sets](figures/image_error_by_group.png)

## Step 1: where the first body would be born. No fit

Rows of 72 whose first birth site lies inside a true disc, development rows:

| Rule or data | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Committed score | 60 | 16 | 5 | 5 | 63 |
| The same on the clean row | 60 | 20 | 5 | 6 | 60 |
| The same on first-Born data of the true scene | 72 | 72 | 72 | 72 | 72 |
| Bounded disc birth (the solver's `feasible_disk`) | 59 | 18 | 5 | 4 | 59 |
| Exact disc birth, the birth size | 71 | 62 | 50 | 32 | 70 |
| **Exact disc birth, three sizes** | 62 | 59 | **58** | **50** | 65 |
| Three starts: any of the three inside | 71 | 49 | 20 | 14 | 71 |

- **Not the noise, not the view, not the grid: the first-Born model.** The committed score is right on first-Born data and wrong on the exact data of the same scenes.
- **The offset is along the line from the transmitter**: +0.23 m in the control, +0.31 to +0.32 m at +0.5 and +1.0, with 0.02 to 0.05 m across it. In the control the discs are large enough to still hold the peak.
- **That is the weak direction of one view.** The peak of a first-Born map is 0.4 m long along that line and 0.17 m across.
- **With one size the scan finds the site and misses the material**: 3.8 against a truth of 2.3 at +1.0. **With three sizes both are near**: 2.24 against 2.32 at +1.0, 3.34 against 3.28 at +2.0, radius 0.30 m against 0.28 m.
- On the check rows the same table reads 64, 18, 8, 4, 65 for the committed score and 65, 67, 60, 52, 69 for the three-size scan.

**The kept pairs of look-ahead**, development rows, from activity 39's records:

| | 47 pairs that made the map better | 18 that made it worse |
|---|---|---|
| A material at the top of the bound | 1 | 8 |
| Both bodies born inside a true disc | 18 | 0 |
| Error left on all 32 receivers, median | 0.09 | 0.48 |

## Step 2: the floors

They use the truth. Mean image error on the 72 rows of each dense group:

| | +1.0 | +2.0 |
|---|---|---|
| Committed fit | 0.861 | 0.952 |
| Right site, committed size and material start | 0.788 | 0.976 |
| Right site and material, committed size | 0.836 | 0.909 |
| Truth start of activity 39: right site, size and material | 0.195 | 0.173 |

- **Both floors are poor.** With the true site and material, the held-out rule still refuses the 0.15 m body on 66 and 63 of the 72 rows.
- **At the true centre the committed start often cannot begin**: on 25 and 51 rows the first-Born match there is negative, which asks for a material below air.

## Step 3: the changes on the development rows

Image error against the committed fit's saved maps (0.715). A change passes if all four points hold.

| Change | Mean | 1. Gain at +1.0 and +2.0 | 2. Gain on all rows | 3. One-disc rows: all; worst group | 4. Control | Passes |
|---|---|---|---|---|---|---|
| Exact disc birth | 0.711 | +0.056 [+0.009, +0.107] | +0.004 [−0.032, +0.038] | −0.016; **+0.159** | +0.007 | no |
| **Exact disc birth, three sizes** | 0.611 | +0.228 [+0.137, +0.321] | +0.105 [+0.061, +0.150] | −0.239; −0.002 | +0.005 | **yes** |
| Look-ahead (replayed) | 0.665 | +0.014 [−0.019, +0.050] | +0.050 [+0.023, +0.080] | +0.001; +0.004 | −0.127 | no |
| Joint held-out gain (replayed) | 0.695 | −0.022 [−0.057, +0.013] | +0.020 [−0.004, +0.047] | −0.002; +0.006 | −0.076 | no |
| **Look-ahead, no pair at the top** (replayed) | 0.659 | +0.030 [+0.009, +0.055] | +0.057 [+0.031, +0.085] | 0.000; 0.000 | −0.127 | **yes** |
| **The combination** of the two that pass | **0.565** | +0.251 [+0.152, +0.350] | +0.150 [+0.101, +0.198] | −0.243; −0.002 | −0.084 | **yes** |

- **The combination goes on.** It has the lowest mean of those that pass, and it beats its birth change alone: +0.045 [+0.021, +0.072].
- **The single-size birth fails as the floors said it would.** It finds the site and still loses one-disc rows at 30% noise (+0.159).
- **Area error, reported beside points 1 and 2, the combination:** +0.301 [+0.190, +0.409] at +1.0 and +2.0, and +0.173 [+0.113, +0.231] on all rows.

**By group**, mean image error, development rows. The last three lines are for scale and are saved numbers:

| | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Committed fit | 0.483 | 0.644 | 0.861 | 0.952 | 0.637 |
| Exact disc birth, three sizes | 0.487 | 0.584 | 0.649 | 0.709 | 0.624 |
| **The combination** | 0.399 | 0.531 | **0.612** | **0.701** | 0.584 |
| *Selector on the committed fit* | 0.325 | 0.508 | 0.820 | 0.949 | 0.532 |
| *April network* | 0.358 | 0.620 | 0.877 | 0.988 | 0.534 |
| *Truth start: the fit from the true discs* | 0.183 | 0.201 | 0.195 | 0.173 | 0.387 |

**By number of discs**, the combination against the committed fit:

| | One disc | Two discs | Three discs |
|---|---|---|---|
| All groups, development rows | 0.206 against 0.449 | 0.582 against 0.774 | 0.907 against 0.923 |
| +1.0 and +2.0, development rows | **0.168** against 0.721 | 0.715 against 0.978 | **1.086** against 1.021 |
| All groups, check rows | 0.208 against 0.406 | 0.485 against 0.706 | 0.926 against 0.880 |
| +1.0 and +2.0, check rows | **0.155** against 0.671 | 0.592 against 0.903 | **1.108** against 1.009 |

**What the combination drew**, from its records:

| | Committed fit | The combination, development | The combination, check (committed there) |
|---|---|---|---|
| First body born inside a true disc | 149 of 360 | 294 | 313 (159) |
| Rows with no body | 142 | 45 | 34 (118) |
| Maps worse than an empty map | 34 | 44 | 40 (41) |
| Rows better; worse | – | 171; 102 | 184; 103 |
| Work units | 105,616 | 144,199 | 146,926 (113,104) |

## Step 4: the check on activity 40's rows

Run once. It chose nothing and changed nothing.

| Point | Value | Holds |
|---|---|---|
| 1. Gain at +1.0 and +2.0 | +0.243 [+0.133, +0.348] | yes |
| 2. Gain on all rows | +0.124 [+0.056, +0.189] | yes |
| 3. One-disc rows | −0.198 over all 120; by group +0.038, −0.038, −0.425, −0.608, **+0.041** | **no**: control and noise 30% are above +0.02 |
| 4. Control rows | −0.049 | yes |

- **Three rows carry the failure.** `g015` in the control (0.089 to 1.000) and at 30% noise (0.291 to 1.000), and `g007` at 30% noise (0.339 to 0.620).
- **`g015` is a hole in the rule, not bad luck.** Its disc has permittivity 1.006. The scan's materials start at 1.069, so every scanned disc scatters too much, none lowers the loss, and no body is born. The development set's weakest single disc is 1.030, which a smaller scanned disc can still stand in for.
- **Rows where the change keeps no body and the committed fit kept one:** 1 on the development rows, 4 on the check rows.
- Look-ahead with no pair at the top, replayed on the check rows, passes all four points there: 0.627 against 0.664; gain at +1.0 and +2.0 +0.024 [+0.000, +0.056].

## Checks and failures

- **Fits: 1,676 of the 2,472 planned.** 24 for the driver check, 212 for the floors, 1,080 for three runs on the development rows, 360 for the check. The investigation stands at 9,901.
- **The driver with nothing switched** returns the saved activity 38 maps on 24 of 24 rows. `test_driver.py`: 11 pass. The exact disc field equals the scene generator's series to 1e-15, with its own code.
- **The rule on the replayed look-ahead** returns activity 39's numbers exactly.
- **A fault of mine in the right-site floor**, told in the addendum: 76 rows ended as "failed" before any fit, for want of a reason in the record. Fixed and run again; no fit was lost.
- **I saw the three replayed scores before the addendum** that fixed the runs. It is said there.
- **The birth-only table and the search for the cause of `g015` were made after the check.** They are descriptions.

## Limits

- **The circle match.** The birth rule scans exact circles and the scenes are exact circles. The gain on one-disc rows may be mostly that match. Scenes that are not circles are needed to see how much carries over.
- **Development rows, and a check set that is no longer blind.** The chosen change was picked on 360 open rows. The check rows are a second open set from the same generator.
- **The check has now shown a fault.** Any repair of it is designed with those rows in view, so they cannot check the repair.
- **Three discs.** No change here helps them at high permittivity; the chosen one hurts.
- **Separated true circles, simulated, one transmitter, one frequency.**
- **The floors use the truth.**
- **Driver changes only.** The fit of one body, its work allowance and the gain thresholds live in `solvers/`.
- **The scale lines** (selector, April network) are saved numbers on rows whose truth is open. They are not a comparison.

## What this adds up to

1. **The cause of the misplaced births is known**: the first-Born model, pushed along the weak direction of a single view. It is not noise, and a second or third peak does not cure it.
2. **A birth must get site, size and material near at high permittivity.** The floors show that a right site alone, and a right site with the right material, both fail.
3. **An exact-disc scan over three sizes does that for one disc, and often for two.** With look-ahead that refuses pairs at the top of the bound, the development mean falls from 0.715 to 0.565, and at +1.0 and +2.0 from 0.861 and 0.952 to 0.612 and 0.701.
4. **It is not ready for a blind test as it stands.** It births nothing for a very weak disc, which broke the one-disc guard on the check rows. And its gain leans on circles.
5. **Three dense discs stay unsolved**, and get worse.

Not started, for the coordinator to decide:

- **A repair of the weak-disc hole before activity 43.** One general form: in air the birth takes whichever explains more of the row, the exact scan or the solver's own bounded first-Born disc, whose material is continuous. It would be a new change: one run of 360 development rows, 720 fits with its combination, inside the 2,500. The check rows could not check it any more.
- **Activity 43**, the blind retest on a fresh seed, with the check the coordinator asked for: a group of separated bodies that are not circles, made by an independent forward model on a finer grid than any method uses. Codex reviews that plan.
- Whether the birth rule should move towards `solvers/` at all before a test on shapes that are not circles.

## Evidence

- Plan and addendum: [plan.md](plan.md)
- Run folder: `results/multiple_interfaces/2026-12-02_start_bodies_inside_dense_discs/`
  - `birth/development/` and `birth/check/`: `per_row.csv`, `summary.json`, `birth_only.json`
  - `pairs/per_pair.csv`, `pairs/summary.json`; `floors.json`
  - `judge.json`, `changes_per_row.csv`; `check/judge.json`, `check/changes_per_row.csv`
  - `changes_maps.tar.gz`, `changes_records.tar.gz`, `floors_maps.tar.gz`, `floors_records.tar.gz`; `state.jsonl` and the logs
- Code: `experiments/start_bodies_inside_dense_discs/`: `births.py`, `driver.py`, `judge.py`, `diagnose_birth.py`, `diagnose_pairs.py`, `birth_only.py`, `rows.py`, `test_driver.py`, `plot_results.py`
- Figure: [image error by group, both sets](figures/image_error_by_group.png)
