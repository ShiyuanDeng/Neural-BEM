# Start bodies inside dense discs

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists.
It follows [activity 39](../39_find_why_the_fit_drops_separated_discs/results.md) and [activity 40](../40_retest_the_look_ahead_fit_blind/results.md). At permittivity +1.0 and +2.0 the fit's first body is born outside every true disc on 67 of 72 rows, and look-ahead keeps wrong pairs there. Yet started from the true discs the fit stays at 0.17 to 0.20.

**Development only.** The 360 rows of activity 38 are the development rows; the 360 rows of activity 40 are open too and are used once, to check and not to choose. Nothing found here is evidence of an advantage. A blind retest on a fresh seed is activity 43, with its own plan and the coordinator's go.

## Questions

1. **Where does the first body land at high permittivity, and why?** Against the true discs, with forward calculations only.
2. **Which general change to the birth** (where, and with what material) **puts a body inside a dense disc?**
3. **Which general change to the acceptance of a second body** stops wrong pairs without refusing true ones?
4. Does one change, or one birth change with one acceptance change, find dense discs **without hurting the low-permittivity rows and the one-disc rows**?

Image error is the measure. Area error is reported beside it, with intervals.

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by image error or area error of the material map | The user, 2 December 2026 |
| The question: "Find general changes to (a) where and with what material a body is born, and (b) when a second body is accepted, that find dense discs without hurting the low-contrast and one-disc rows" | The coordinator, 2 December 2026 |
| The steps: "(1) diagnose the birth site at high contrast with forward solves only: where the score map peaks against the true discs, and why; (2) candidate changes, each alone, at experiment level, with the selection rule written first: image error primary, area error reported beside it with intervals, a guard on one-disc rows and on the control group; (3) develop on the 360 rows of 38, then check the chosen change once on the 360 rows of 40 (open, but not used to choose)" | The coordinator |
| "No dataset tuning. Budget 2,500 fits; ask before more." Plan first and pushed, "then run without my go (development only), unless it needs solvers/ or more fits". A blind retest follows as activity 43 | The coordinator |
| The diagnosis, the two floors, the pool of changes, the selection rule and its margins, the split of the budget | Mine, in this plan |
| **One thing the coordinator did not name:** a combination of one birth change with one acceptance change may be run, under the rule written below | Mine |

## How a body is born and kept now

In the committed fit ([`single_view.py`](../../../../solvers/bem_inverse/single_view.py), arm `bounded_raw`; it is the fit of activities 38 to 40):

- **Where.** A score is computed at 49 × 49 sites over the box. At each site it is the match between the row left to explain and the field a small weak scatterer there would send to the 24 fitting receivers ([`inclusion_score.py`](../../../../solvers/bem_inverse/inclusion_score.py)). That field is the first-Born one: one bounce, in an empty background. The best site wins.
- **With what.** A disc of radius a fifth of a wavelength, 0.15 m. Its material comes from the size of that match, capped at 1.5 times the host above the host: at most 2.5 in air.
- **Kept or not.** The body is fitted on the 24 receivers. It is kept if the error on each of two groups of four held-out receivers falls by more than a tenth and by more than 0.02.

The solver also holds two other birth rules, not used in activities 38 to 40: `feasible_point` and `feasible_disk`. They pick the site where a body with a material inside the bound lowers the first-Born loss most, and start it with that material.

## Rows and saved evidence

- **Development rows:** the 360 rows of activity 38 (seed 20261202): 72 geometries of one, two and three separated discs in five groups. Truth, inputs and the committed fit's maps and records are saved.
- **Check rows:** the 360 rows of activity 40 (seed 20261240), the same generator. Open since its results. **No choice is made on them.**
- **Saved and not rerun:** the committed fit on both sets; look-ahead and the joint held-out gain on the development rows (activity 39); look-ahead on the check rows (activity 40); the truth-start floor on the development rows (0.228 over the 360 rows).

## Step 1: where the score peaks, and why. No fit

All of it is the committed score formula and closed-form fields; nothing is fitted.

**Where.** For every development row, the committed score on the 24 fitting receivers, as the fit computes it for its first body:

- the best site: inside a true disc or not, and its distance from the nearest true disc;
- the offset from that disc's centre, split along the line from the transmitter and across it;
- the score at the true centres against the best score, and the rank of the best true centre among the 2,401 sites.

**Why.** The same peak on changed data, one cause at a time:

| Cause | Test | It is the cause if |
|---|---|---|
| Noise | The clean row in place of the noisy one | The peak moves back into a disc |
| The first-Born model | The first-Born field of the true scene in place of the exact field, same geometry | With first-Born data the peak is inside; with exact data it is not |
| Permittivity itself | The same geometry in the control, +0.5, +1.0 and +2.0 rows | The offset grows with the shift, in one direction |
| One view at one frequency | The score map of first-Born data: how long its ridge is along the line from the transmitter | The peak slides along the ridge under a small phase change |

**What each birth rule would do, still without a fit.** For each rule in the pool below: the share of rows, by group, whose first birth site lies inside a true disc, and the material it would start with against the truth's.

**The pairs.** From activity 39's saved look-ahead records on the development rows: the 65 kept pairs, split into the 47 that made the map better and the 18 that made it worse. For each: the two held-out gains, the gain over all eight held-out receivers, the error left on all 32 receivers, whether a material ended at the bound, and whether the first body was born inside a true disc. The same table is made for activity 40's 54 kept pairs and reported beside it; it chooses nothing.

## Step 2: two floors. 288 fits

They use the truth, so they are not methods. They say which part of a birth must be right. On the 144 rows of +1.0 and +2.0:

| Floor | The first body | Everything after |
|---|---|---|
| **Right site** | Born at the centre of the true disc that scatters most alone, with the committed size and material start | The committed loop |
| **Right site and material** | The same, started with that disc's true material | The committed loop |

Read against the committed fit (0.861 and 0.952) and the truth-start floor of activity 39 (0.195 and 0.173):

- right site near the truth-start floor: **the site is the whole fault**;
- right site poor, right site and material good: **the material start matters too**;
- both poor: **the size matters**: a 0.15 m body does not grow into a dense disc of 0.16 to 0.39 m.

## Step 3: the changes, each alone

**Where:** a driver in `experiments/` on the solver's own pieces, as in activity 39. With every switch off it must return the saved activity 38 maps exactly, checked on 24 rows. **Nothing under `solvers/` changes.** If the diagnosis points at a change only `solvers/` can make, I stop and ask.

**The pool, named now.** Each answers one cause and uses only the method's own scales: the wavelength, the birth radius, the material bound of the input, the receivers it already holds. None reads a truth or a group.

*Birth:*

| Switch | What it does | The cause it answers |
|---|---|---|
| **Bounded disc birth** | The solver's own `feasible_disk` rule: the site where a disc of the birth size, with a material inside the bound, lowers the first-Born loss most; the body starts with that material | The committed score ranks by the shape of the match alone, and caps the material start at 2.5 |
| **Exact disc birth** | The same rule, with the first-Born field replaced by the exact field of the disc that would be born, scanned over 24 materials spread evenly in the logarithm across the bound. In air; inside a kept body the bounded disc rule stays | The first-Born field is wrong for a dense body |
| **Exact disc birth, three sizes** | The same, scanned over one, two and three birth radii | A 0.15 m body does not grow into a dense disc |
| **Three starts** | The committed score's three best sites, at least one birth diameter apart, are each fitted; the one with the lowest held-out error goes to the rule | A wrong peak beside a right one |

*Acceptance of a second body:*

| Switch | What it does | The cause it answers |
|---|---|---|
| **Look-ahead** | Activity 39's switch. Saved on both sets; not rerun alone | A true disc refused for want of its partner |
| **Joint held-out gain** | Activity 39's switch. Saved on the development rows; not rerun alone | The same, from the rule's side |
| **Look-ahead, no pair at the bound** | A pair is refused if a material of it ends at the top of the bound | A wrong pair runs to the bound |
| **Look-ahead, second split** | A pair that passes is fitted once more with another quarter of the receivers held out, and must pass there too | A wrong pair passes one split by chance |

**At most five runs of 360 rows**, chosen by the size of their cause in steps 1 and 2. One of the five may be a combination: the birth change with the lowest mean, together with one acceptance change. **The list is fixed in an addendum to this plan, pushed before any of those runs.** A switch whose cause is absent is not run. Running a switch on the 24 check rows as a code test comes after that addendum, not before.

## The selection rule, fixed now

On the 360 development rows, image error, against the committed fit's saved maps. Intervals are 95%, from 10,000 resamples of the 72 geometries, each with all its rows, seed 20261202.

**A change passes if all four hold:**

1. **Dense discs.** The committed fit's error minus the change's, over the 144 rows of +1.0 and +2.0: the lower end is above zero.
2. **All rows.** The same over the 360 rows: the lower end is above zero.
3. **One-disc guard.** On the 120 one-disc rows the change's mean is not above the committed fit's by more than 0.01, and not by more than 0.02 in any group. These are activity 39's margins, the ones look-ahead broke on fresh rows.
4. **Control guard.** On the 72 control rows the change's mean is not above the committed fit's by more than 0.01.

- **Which one goes on.** Among those that pass, the lowest mean image error over the 360 rows. Within 0.005, the one listed first above.
- **A combination** is judged by the same four points against the committed fit. It replaces its birth change only if, in addition, the birth change's error minus the combination's has a lower end above zero over the 360 rows.
- **If none passes,** none goes on, and the results say which cause stays open and whether only `solvers/` can reach it.
- **Area error** at the truth level is reported beside points 1 and 2 with the same intervals. It enters no rule.

**Reported for every change, deciding nothing:** the means by group and by number of discs; rows with no body; maps worse than an empty map; first bodies born inside a true disc; work units; the April network's and the selector's means on the same rows, for scale.

**No dataset tuning.** No constant is set from the scenes' ranges. The choice is still made on rows whose truth is open, which is why the check and then activity 43 follow.

## Step 4: the check on activity 40's rows. 360 fits

The change that goes on is run once on the 360 rows of activity 40, against the committed fit's saved maps there. The four points are computed and reported.

- **They choose nothing and change nothing.**
- If a point that held on the development rows fails there, the answer of the results says so first.
- If no change passes in step 3, this step is not run.

## Budget

A fit is one run of the fit on one row. Work units are reported beside it.

| Fits | Count |
|---|---|
| Step 1 | 0 |
| The driver with every switch off, 24 rows | 24 |
| Step 2: two floors × 144 rows | 288 |
| Step 3: at most five runs × 360 rows | 1,800 |
| Step 4: the chosen change on activity 40's rows | 360 |
| **Total** | **2,472** |

**I ask before fit 2,501.** A code test of a switch on the 24 check rows is part of that switch's 360. The investigation stands at 8,225 fits. Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1` and the EMNerf python. The script names are fixed here.

```bash
E=experiments/start_bodies_inside_dense_discs
$PY $E/diagnose_birth.py                       # step 1: score maps, causes, each rule's site; no fit
$PY $E/diagnose_pairs.py                       # step 1: the kept pairs of activities 39 and 40, from saved records
$PY -m pytest $E/test_driver.py -q             # the exact disc field against the series; every switch off returns the saved maps
$PY $E/driver.py --floor site --workers 6      # step 2, and --floor site_material
$PY $E/driver.py --switch NAME --workers 6     # step 3, once per chosen switch
$PY $E/judge.py                                # the selection rule
$PY $E/driver.py --switch NAME --rows check --workers 6 && $PY $E/judge.py --rows check     # step 4
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_start_bodies_inside_dense_discs/`: `birth/per_row.csv` and `summary.json`; `pairs/`; `floors/`; `changes/<switch>/`; `judge.json`; `check/`. Maps and records as tarballs.
- Code: `experiments/start_bodies_inside_dense_discs/`
- Report: `results.md` here, figures in `figures/`

## What this cannot show

- **Development rows.** Every row has been seen with its truth. A change chosen here has earned a blind test, not a claim.
- **Activity 40's rows are not blind any more.** The check on them is a second open set from the same generator, no more.
- **Separated true circles only**, simulated, one transmitter, one frequency.
- **The exact disc birth is exact for a circle, and every scene here is circles.** A gain from it may not carry to other shapes. Scenes that are not circles would be needed to see that.
- **The floors use the truth.** They say what a birth could reach, not what a method does.
- **A short pool.** A cause it does not reach stays open.
- **Driver changes only.** The fit of one body, its work allowance and the gain thresholds live in `solvers/`.

## Addendum, 2 December 2026: what steps 1 and 2 showed, and the three runs

Written after steps 1 and 2 and before any step 3 run. The selection rule above is unchanged.

**Step 1, where the first body would be born** ([`birth/development/summary.json`](../../../../results/multiple_interfaces/2026-12-02_start_bodies_inside_dense_discs/birth/development/summary.json)). Rows of 72 whose first birth site lies inside a true disc:

| Rule or data | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|
| Committed score | 60 | 16 | 5 | 5 | 63 |
| The same on the clean row | 60 | 20 | 5 | 6 | 60 |
| The same on first-Born data of the true scene | 72 | 72 | 72 | 72 | 72 |
| Bounded disc birth | 59 | 18 | 5 | 4 | 59 |
| Exact disc birth | 71 | 62 | 50 | 32 | 70 |
| Exact disc birth, three sizes | 62 | 59 | 58 | 50 | 65 |
| Three starts: any of the three inside | 71 | 49 | 20 | 14 | 71 |

- **The cause is the first-Born model, not the noise and not the single view.** Given first-Born data the committed score puts the body inside a disc on every row. Given the exact data it does not.
- **The peak is pushed away from the transmitter.** Its median offset from the disc's centre along the line from the transmitter is +0.23 m in the control and +0.31 to +0.32 m at +0.5 and +1.0. Across that line it is 0.02 to 0.05 m. In the control the discs are large enough to still hold it.
- **That direction is the weak one.** The peak of a first-Born map is 0.4 m long along the line from the transmitter and 0.17 m across it.
- **At the true centres the score is low**: 0.05 at +2.0 against the peak's 0.35. A median of 552 sites score above every true centre there.
- **The exact disc at the birth size finds the site but not the material**: its start is 3.8 against a truth of 2.3 at +1.0, since a 0.15 m disc must be denser to stand in for a larger one. **With three sizes the start is near the truth**: 2.24 against 2.32 at +1.0 and 3.34 against 3.28 at +2.0, radius 0.30 m against 0.28 m. On one-disc rows it is inside on 24 of 24 in every group.
- **A caution for the guards.** On control rows with three discs the three-size scan is inside on 17 of 24, the committed score on 20: one large disc can stand between several small ones.

**Step 1, the kept pairs** ([`pairs/summary.json`](../../../../results/multiple_interfaces/2026-12-02_start_bodies_inside_dense_discs/pairs/summary.json)). Development rows, activity 39's look-ahead run:

| | 47 pairs that made the map better | 18 that made it worse |
|---|---|---|
| A material at the top of the bound | 1 | 8 |
| Both bodies born inside a true disc | 18 | 0 |
| Neither born inside one | 14 | 9 |
| Error left on all 32 receivers, median | 0.09 | 0.48 |

The check rows show the same pattern (11 of 24 worse pairs at the top, 1 of 30 better ones). They chose nothing.

**Step 2, the floors** ([`floors.json`](../../../../results/multiple_interfaces/2026-12-02_start_bodies_inside_dense_discs/floors.json)). Mean image error on the 72 rows of each dense group:

| | +1.0 | +2.0 |
|---|---|---|
| Committed fit | 0.861 | 0.952 |
| **Right site**, committed size and material start | 0.788 | 0.976 |
| **Right site and material**, committed size | 0.836 | 0.909 |
| Truth start of activity 39: right site, size and material | 0.195 | 0.173 |

- **Both floors are poor, so the size matters.** A 0.15 m body at the true centre, even with the true material, does not grow into the disc: the held-out rule refuses it on 66 and 63 of the 72 rows.
- **At the true centre the committed start often cannot begin at all.** On 25 rows at +1.0 and 51 at +2.0 the first-Born match there is negative, which asks for a material below air.
- One disc alone: the right-site floor reaches 0.408 at +1.0 (committed 0.591), and 0.911 at +2.0 (0.852).

**The three runs of 360 rows**, by the size of their cause:

| Run | Why |
|---|---|
| **Exact disc birth** | The first-Born model is the cause of the wrong site. The floors say the birth size will hold it back; this run measures that |
| **Exact disc birth, three sizes** | Site, size and material must all be near: the floors and the truth start |
| **One combination**: the birth change with the lower mean of those two, with the acceptance change that has the lowest mean on the committed birth | A true disc still needs its partner (activity 39), and wrong pairs sit at the top of the bound |

- **The acceptance part is chosen from three changes that need no fit**, replayed from saved maps: look-ahead, the joint held-out gain, and look-ahead with no pair at the top of the bound. Where look-ahead keeps no pair its map equals the committed fit's, so the third is the look-ahead map unless the kept pair's fitted scene has a material within 0.005 of the top of the bound, and then the committed fit's map.
- **I had seen those three replayed scores before writing this.** On the development rows: look-ahead 0.665, joint gain 0.695, no pair at the top 0.659. So the combination's acceptance part will be "look-ahead, no pair at the top". Its ground is the table of kept pairs above.
- **Not run:** bounded disc birth and three starts (their cause is absent: the site does not move, or rarely), and the second split (the records give no ground for it). So three runs of the five are used.

**Faults and wording, told plainly.**

- **A fault of mine in the right-site floor.** Where the committed start asks for a material below air, my driver wrote no reason into the record, and 76 rows ended as "failed" before any fit. They are kept as `floors/floor_site_record_fault/`, the driver is fixed, and the 76 rows were run again: each ends with no body and the reason "no feasible material". No fit was lost.
- **"The true disc that scatters most alone"** is activity 39's order: contrast times area.
- **Scripts as written.** `driver.py --birth NAME`, `--accept NAME`, `--floor NAME`, `--rows development|check`; `judge.py --floors` scores the floors. `rows.py` reads both sets from the committed tarballs.
- **The driver with nothing switched** returns the saved activity 38 maps on 24 of 24 rows.

**Budget so far: 236 fits.** 24 for the driver check, 68 for the right-site floor, 144 for the other. Planned from here: 1,080 for the three runs and 360 for the check on activity 40's rows: **1,676 in all**, of 2,472.
