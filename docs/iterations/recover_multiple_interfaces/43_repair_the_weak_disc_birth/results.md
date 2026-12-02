# Results: the repaired birth closes the weak-disc hole and keeps activity 42's gains, at a cost of 0.004 on the dense rows

Run on 2 December 2026 by `investigator-claude`, under the [plan](plan.md).
**Development only**, on the 360 rows of activity 38. Every row has been seen with its truth, and the birth still scans exact circles on scenes of exact circles. **Nothing here is evidence of an advantage.**
Nothing under `solvers/` changed. No run failed.

## Answer

**All five points hold, so by the plan's rule the repaired change goes on to activity 44.** One of them holds inside its margin and not by the interval, and that is said first.

| Point, on the 360 development rows | Value | Limit | Holds |
|---|---|---|---|
| 1. Gain over the committed fit at +1.0 and +2.0 | +0.247 [+0.149, +0.345] | lower end above zero | yes |
| 2. Gain over the committed fit on all rows | +0.148 [+0.099, +0.195] | lower end above zero | yes |
| 3. One-disc rows against the committed fit: all 120; worst group | −0.239; −0.001 | +0.010; +0.020 | yes |
| 4. Control rows against the committed fit | −0.082 | +0.010 | yes |
| 5. Mean at +1.0 and +2.0 against activity 42's change | **+0.0040** | +0.010 | yes, inside the margin |

- **Point 5, in full.** At +1.0 and +2.0 the repaired change is worse than activity 42's by 0.004 on the mean. The paired interval of that difference is 0.0001 to 0.011 in activity 42's favour: it does not include zero. The margin of 0.01 was fixed before the run, so the point holds. **It is a small loss, not no loss.**
- **Mean image error:** 0.568, against the committed fit's 0.715 and activity 42's 0.565.
- **The hole is closed where it was found.** On activity 40's rows the single disc at 1.006, `g015`, now gets a body: 0.089 in the control and 0.287 at 30% noise, where activity 42's change scored 1.000 and the committed fit 0.089 and 0.291. This is a description: those rows showed the fault and cannot check its repair.
- **`g007` at 30% noise is not repaired**: 0.620, as with activity 42's change, against the committed fit's 0.339. Its loss is not the weak-disc hole.

## The repaired change

In air the birth takes whichever explains more of the row: activity 42's exact scan over three sizes, or the solver's own bounded first-Born disc, whose material is continuous. Acceptance is activity 42's: look-ahead, with no pair kept at the top of the bound. The rule adds no constant.

## Against activity 42's change, on the development rows

| | Repaired | Activity 42's | Difference, positive for the repaired |
|---|---|---|---|
| All 360 rows | 0.568 | 0.565 | −0.003 [−0.006, −0.000] |
| Control | 0.401 | 0.399 | −0.002 [−0.010, +0.003] |
| +0.5 | 0.531 | 0.531 | −0.000 [−0.000, +0.000] |
| +1.0 | 0.613 | 0.612 | −0.002 [−0.005, +0.000] |
| +2.0 | 0.707 | 0.701 | −0.006 [−0.018, +0.000] |
| Noise 30% | 0.587 | 0.584 | −0.003 [−0.010, +0.000] |
| One, two, three discs | 0.209, 0.584, 0.911 | 0.206, 0.582, 0.907 | −0.003, −0.001, −0.003 |

- **28 of the 360 rows differ**: 12 in the control, 2 at +0.5, 4 at +1.0, 3 at +2.0, 7 at 30% noise. 15 got better and 13 worse.
- **The first body is born by the first-Born disc on 7 rows**, 3 in the control and 4 at 30% noise, and by the exact scan on all 144 dense rows, as the look without a fit said. Of the 28 rows that differ, 3 have a first-Born first body; on the other 25 a later body changed.
- **Over all births the first-Born disc wins 358 times and the exact scan 656.** Later bodies are born on what is left of the row, where the first-Born disc often explains more.
- **The largest single loss is a one-disc row at +2.0**, `g015`: 0.205 with activity 42's change, 0.608 with the repaired one. Its first body is the same; a later one differs. The largest in the control is `g037`, 0.265 to 0.503. The largest gain is `g045` in the control, 0.274 to 0.211.
- **The development rows hold no weak disc that the exact scan missed.** So on these rows the run shows what the repair costs, not what it mends. What it mends is in the no-fit test and in the description below.

**Area error**, reported beside the points: gain over the committed fit +0.297 [+0.188, +0.405] at +1.0 and +2.0 and +0.171 [+0.112, +0.227] on all rows; against activity 42's change −0.003 [−0.006, +0.000].

**What it drew:** first body inside a true disc on 294 rows (activity 42's: 294); no body on 44 rows (45); maps worse than an empty map 46 (44); work 154,754 units (144,199).

## The description on activity 40's rows

Geometries `g015` and `g007`, all five groups. Image error. **It chooses nothing.**

| Row | Committed fit | Activity 42's change | Repaired |
|---|---|---|---|
| `g015`, control (the disc is at 1.006) | 0.089 | **1.000** | **0.089** |
| `g015`, noise 30% | 0.291 | **1.000** | **0.287** |
| `g015`, +0.5; +1.0; +2.0 | 0.114; 0.114; 1.000 | 0.114; 0.114; 0.125 | 0.114; 0.114; 0.125 |
| `g007`, noise 30% | 0.339 | 0.620 | 0.620 |
| `g007`, control; +0.5; +1.0; +2.0 | 0.128; 0.081; 0.114; 1.394 | 0.128; 0.081; 0.114; 0.081 | 0.128; 0.081; 0.114; 0.081 |

On the two `g015` rows the first body is born by the first-Born disc; on the other eight by the exact scan.

## Checks and failures

- **Fits: 370 of the 800 allowed.** 360 on the development rows and 10 for the description. The investigation stands at 10,271.
- **Tests without a fit: 3 pass.** The hole is reproduced on activity 40's `g015` (the three-size scan proposes nothing) and closed (the repaired rule births a body inside the true disc, at a material below 1.069). On a dense row the repaired rule returns the exact scan's proposal unchanged; where the first-Born disc explains more, the bounded disc rule's.
- **No file of activity 42 was edited.** The rule is built from its two proposals in `experiments/repair_the_weak_disc_birth/`.

## Limits

- **Development rows only.** The repair was designed with activity 40's rows in view and judged on activity 38's. Neither can test it. Activity 44 is the test.
- **The circle match of activity 42 stands.** The exact scan searches circles on scenes of circles, and the gain over the committed fit sits on one-disc rows.
- **Point 5 holds by a margin I fixed, not by an interval.** Another margin would read differently; the numbers are above.
- **Three dense discs** stay as activity 42 left them: 0.911 over all groups.
- **Separated true circles, simulated, one transmitter, one frequency.**

## What this adds up to

1. **The weak-disc hole is closed** by letting the solver's own first-Born disc compete with the exact scan in air.
2. **The price is small and real**: 0.003 on the mean over all rows and 0.004 at +1.0 and +2.0, from later bodies that the first-Born disc now wins.
3. **The change that goes to the blind test** is: the birth that takes the better of the exact three-size scan and the bounded first-Born disc, with look-ahead that keeps no pair at the top of the bound.

Not started, for the coordinator to decide:

- **Activity 44**, the blind test, plan only: Codex's review and the coordinator's go come before any run.
- Whether the loss of 0.004 at +1.0 and +2.0 is acceptable, or the first-Born disc should compete for the first body only. That would be another change and another development run.

## Evidence

- Plan: [plan.md](plan.md)
- Run folder: `results/multiple_interfaces/2026-12-02_repair_the_weak_disc_birth/`: `judge.json`, `per_row.csv`, `description.json`, `changes_maps.tar.gz`, `changes_records.tar.gz`, `state.jsonl`, `run.log`, `describe.log`
- Code: `experiments/repair_the_weak_disc_birth/`: `repair.py`, `run.py`, `judge.py`, `test_repair.py`
- Activity 42: [results](../42_start_bodies_inside_dense_discs/results.md)
