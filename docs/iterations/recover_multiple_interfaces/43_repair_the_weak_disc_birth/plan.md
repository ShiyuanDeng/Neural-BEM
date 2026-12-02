# Repair the weak-disc birth

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists.
It follows [activity 42](../42_start_bodies_inside_dense_discs/results.md). The change chosen there births nothing for a very weak disc: its scan of exact discs starts at a permittivity of 1.069, and on activity 40's rows a single disc at 1.006 got no body.

**Development only, on the 360 rows of activity 38.** Nothing found here is evidence of an advantage. The blind test is activity 44, with its own plan, Codex's review and the coordinator's go.

## Questions

1. **Does the repaired birth close the hole?** A weak disc must get a body again.
2. **Does it keep what activity 42 found?** The four points of activity 42 against the committed fit, on the development rows.
3. **Does it lose nothing at +1.0 and +2.0** against the change activity 42 chose?

Image error is the measure. Area error is reported beside it, with intervals.

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by image error or area error of the material map | The user, 2 December 2026 |
| "repair the weak-disc hole, as activity 43 (42 has its results.md): in air take whichever birth explains more, the exact three-size scan or the solver's bounded first-Born disc. It is general (first-Born is accurate at low contrast)" | The coordinator, 2 December 2026 |
| "development on the 360 rows of 38 only, 42's four points against the committed fit, plus the repaired change against 42's chosen change (must not lose at +1.0 and +2.0). 40's rows are no longer a check; report g015 and g007 there as a description only. Budget 800 fits; ask before more." Plan first and pushed, then run without its go | The coordinator |
| What "must not lose" means in numbers; one run and not two; the no-fit tests | Mine, in this plan |

## The repaired change

**Birth.** At every site in air two births are priced by the share of the row they would explain:

- the exact field of a disc of one, two or three birth radii, over 24 materials across the bound (activity 42's three-size scan);
- the solver's own bounded first-Born disc of the birth radius, whose material is continuous inside the bound (`feasible_disk`).

**The body is born where the larger share is, by the rule that gave it.** Inside a kept body the first-Born rule is the only one, as in activity 42. So the rule equals "run both of activity 42's proposals and take the one that explains more".

- **Why it is general.** The first-Born field is accurate for a weak body, and there its material can be as small as the data ask. The exact scan is accurate for any contrast but only on its ladder of materials. Each covers the other's blind side, and no constant is added.
- **Acceptance** stays as activity 42 chose: look-ahead, with no pair kept at the top of the bound.

**Where:** `experiments/repair_the_weak_disc_birth/`, on activity 42's driver and birth rules, which are not edited. **Nothing under `solvers/` changes.**

## What a look without a fit already shows

From activity 42's saved birth diagnosis, for the first body of each row:

| Rows of 72 on which the first-Born disc would explain more than the exact scan | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Development rows | 3 | 0 | 0 | 0 | 4 |
| Activity 40's rows | 6 | 1 | 0 | 0 | 7 |

- On every one of those rows the first-Born site lies inside a true disc.
- **At +1.0 and +2.0 the exact scan wins the first body on every row**, so the repair should leave those first births as they were. Later bodies are born on what is left of the row, and only the run can tell there.

## Steps

1. **Tests without a fit.**
   - The hole, reproduced: on activity 40's control row `g015` the three-size scan proposes nothing, and the repaired rule proposes a body inside the true disc.
   - On a row where the exact scan explains more, the repaired rule returns the three-size scan's proposal exactly; on a row where the first-Born disc explains more, the bounded disc rule's.
2. **One run on the 360 development rows:** the repaired birth with look-ahead, no pair at the top. 360 fits.
3. **The rule below.**
4. **A description on activity 40's rows:** the repaired change on geometries `g015` and `g007` in all five groups, 10 fits, beside the committed fit and activity 42's change. **It chooses nothing**: those rows showed the fault, so they cannot check its repair.

## The rule, fixed now

On the 360 development rows, image error. Intervals are 95%, from 10,000 resamples of the 72 geometries with all their rows, seed 20261202.

**Activity 42's four points, against the committed fit's saved maps:**

1. **Dense discs.** The committed fit's error minus the change's over the 144 rows of +1.0 and +2.0: lower end above zero.
2. **All rows.** The same over the 360 rows: lower end above zero.
3. **One-disc guard.** On the 120 one-disc rows the change's mean is not above the committed fit's by more than 0.01, and not by more than 0.02 in any group.
4. **Control guard.** On the 72 control rows the change's mean is not above the committed fit's by more than 0.01.

**And against activity 42's chosen change:**

5. **No loss at +1.0 and +2.0.** Over the 144 dense rows the repaired change's mean is not above the chosen change's by more than 0.01. The paired interval of the difference is reported beside it.

- **The repaired change goes on to activity 44 if all five hold.**
- **If point 5 fails or any of the four does,** it does not go on, the results say which, and the coordinator decides what activity 44 tests.
- The difference from activity 42's change over all 360 rows, by group and by number of discs, is reported and decides nothing. So are area error with its intervals, rows with no body, maps worse than an empty map, first bodies inside a true disc, and work units.
- **Rows that differ at all** from activity 42's change are counted and listed by group. If none differs, the results say that the development rows cannot show the repair, only its harmlessness.

## Budget

| Fits | Count |
|---|---|
| Tests | 0 |
| The repaired change on the 360 development rows | 360 |
| The description on activity 40's rows: 2 geometries × 5 groups | 10 |
| **Total** | **370** |

**I ask before fit 801.** The investigation stands at 9,901 fits. Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1` and the EMNerf python.

```bash
E=experiments/repair_the_weak_disc_birth
$PY -m pytest $E/test_repair.py -q            # no fit: the hole and the two cases of the rule
$PY $E/run.py --workers 6                     # the 360 development rows
$PY $E/judge.py                               # the five points
$PY $E/run.py --describe --workers 6          # g015 and g007 on activity 40's rows; a description
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_repair_the_weak_disc_birth/`: `judge.json`, `per_row.csv`, `description.json`, maps and records as tarballs, `state.jsonl` and the logs.
- Code: `experiments/repair_the_weak_disc_birth/`
- Report: `results.md` here.

## What this cannot show

- **Development rows only.** The repair is designed with activity 40's rows in view, and chosen on activity 38's. Neither set can test it.
- **The development rows may not contain the hole.** Their weakest single disc is 1.030, which the exact scan still covers. Then this run shows that the repair does no harm, and the hole's closing rests on the no-fit test and the description.
- **The circle match of activity 42 stands**: the exact scan searches circles on scenes of circles.
- **Separated true circles, simulated, one transmitter, one frequency.**
- **Three dense discs** stay as activity 42 left them.
