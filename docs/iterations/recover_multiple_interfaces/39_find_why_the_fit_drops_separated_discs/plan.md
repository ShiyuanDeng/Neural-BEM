# Find why the fit drops separated discs

Written 2 December 2026 by `investigator-claude`, before any code of this activity exists.
It follows [activity 38](../38_test_the_fit_off_the_training_distribution/results.md): on separated discs the committed fit kept no body on 15 of 72 control rows and on 51 of 72 at permittivity +2.0, and is behind the April network on two and three discs, while one disc goes well.

**The 360 rows of activity 38 are open now and serve as development rows.** Nothing found here is evidence of an advantage. A blind retest on a fresh seed is activity 40, with its own plan and the coordinator's go.

## Questions

1. **Cause.** On each row where the fit kept too few bodies or none, which rule or limit ended it?
2. **Objective or search.** Started from the true discs, shape and value, does the fit stay there? Does the measured row prefer the true scene to the scene the fit returned?
3. **A general change.** Does one change to the driver bring the lost bodies back, on all 360 rows, without hurting the one-disc rows?

Image error is the measure throughout.

## Who chose what

| Choice | Who |
|---|---|
| The question and the three steps: per-row causes "as activity 34 did"; "floors without search: the fit started from the true discs, shape and value, in each group, so we know whether the objective or the search fails, at +1.0 and +2.0 too"; then "general changes at experiment level only (driver switches; no solvers/ edit), each alone, with the selection rule written before they run, judged on mean image error over the 360 rows of 38 with the one-disc rows as a guard" | The coordinator, 2 December 2026 |
| "No dataset tuning: any change must make sense for any scene." Budget 2,000 fits; ask before more. Plan first and pushed; then run without waiting, unless a `solvers/` change or more fits are needed | The coordinator |
| The blind retest is activity 40, "with the frozen 38 pipeline, only the fit changed" | The coordinator |
| The cause rules, the floors, the candidate changes, the selection rule, the split of the budget | Mine, in this plan |

## Rows and saved evidence

- **Rows:** the 360 rows of activity 38: 72 geometries of one, two and three separated discs, in five groups (control, permittivity +0.5, +1.0, +2.0, noise 30%). Inputs, truth and the fit's saved records are in `results/multiple_interfaces/2026-12-02_test_off_distribution_cylinders/`.
- **The committed fit is not rerun.** Its 360 saved records and maps are the baseline. Its settings: `bounded_raw`, `last_accepted`, bound 1.0 to 5.0.
- **How the fit works, in the terms used below.** It adds up to three bodies, one at a time. Each is born as a disc of radius 0.15 m at the best site of a score map, with a material start of at most 1.5 times its host above the host. It is fitted on 24 receivers within a work allowance of 160 units. It is kept only if the error on each of two groups of four held-out receivers falls by more than a tenth, and by more than 0.02. A last fit on all 32 receivers follows.

## Step 1: the cause of each loss, from saved records. No fit

A row is a **loss** if the fit's image error is above the April network's on that row, as in activity 34. Each loss gets the first cause that applies, in this order:

| Order | Cause | Rule |
|---|---|---|
| 1 | **Nothing returned** | No body was kept |
| 2 | **Too few bodies** | Fewer bodies kept than true discs, and the run ended on a refused body |
| 3 | Start | A kept body's centre lies outside every true disc |
| 4 | Material at a bound | A kept body's material is within 0.005 of 1.0 or of 5.0 |
| 5 | Local minimum or shape | None of the above |

For causes 1 and 2, **how the run ended**, read from the record of the refused body:

| How | Rule |
|---|---|
| Held-out refusal after a finished fit | The fit completed; a held-out gain was too small |
| Held-out refusal at the work limit | The fit stopped at 160 units with an improved endpoint; a held-out gain was too small |
| Work limit, no usable endpoint | The fit stopped at 160 units and its endpoint was not offered |
| Collision | The endpoint came too close to another body or to the box |
| No proposal | The score map offered no site |

**Facts kept beside the cause, for every row**, since several can hold at once:

- whether the refused body was born inside a true disc;
- the born material against the truth's, and whether the truth lies above the start limit (2.5 in air);
- the material the refused body reached, and the work it used;
- the two held-out gains against what the rule required.

Reported per group and per number of discs, with the size of each cause: the group's mean image error if those rows scored as the April network.

## Step 2: floors without search

**(a) Truth-start refit. 360 fits.** The true discs, shape and value, are given to the fit's own last stage: one fit on all 32 receivers with the committed settings (shape order 2, 64 nodes, 160 work units, bound 1.0 to 5.0). Its map is scored. This is the image error the fit would have **if the search had found the discs**.

**(b) What the measured row prefers. Forward solves only.** The relative residual on all 32 receivers of three scenes: the true discs, the truth-start endpoint, and the scene the committed fit returned.

| Outcome on a loss row | Reading |
|---|---|
| The returned scene's residual is above the truth-start endpoint's by more than the noise allows | **The search fails**: a better scene existed for the same objective |
| It is at or below it | **The objective fails**: one view at one frequency does not tell the two apart |

"More than the noise allows": the difference exceeds the row's noise share, 5% or 30% of the clean row's size.

**(c) The held-out rule on the true discs. Forward solves only.** The true discs are offered one at a time, the strongest scatterer first, at their true shape and value, with no fit. The committed gain rule is applied with its own thresholds. A row where it refuses a true disc is a row where **the rule itself** stops the fit.

- The four geometries with a pair closer than the solver can draw are left out of (a) and (c) and counted.
- At +1.0 and +2.0 these floors say whether the fit as built can hold such bodies at all.

## Step 3: general changes, each alone

**Where:** a driver in `experiments/` on the solver's own pieces, as in [activity 35](../35_revise_the_cylinder_search/results.md). With every switch off it must return the saved activity 38 maps exactly, checked on 24 rows. **Nothing under `solvers/` changes.**

**Candidates, named now.** Each answers one cause of step 1 and uses only the method's own scales. None reads a truth or a group.

| Switch | What it does | The cause it answers |
|---|---|---|
| **More work** | A body whose fit stops at the work limit gets one more allowance of 160 units from its endpoint, before the held-out rule | Work limit |
| **Start ladder** | A refused first body is born once more at the same site with twice the material start (3.0 times the host above the host, inside the bound) | The start limit |
| **Two birth sizes** | Each body is born at 0.15 m and at 0.30 m (one and two fifths of a wavelength); the one with the lower held-out error goes on | A body much smaller than the object |
| **Second site** | After a refusal, the best site at least one birth diameter away is tried once | A wrong start |
| **Look-ahead** | Activity 35's switch: after a held-out refusal, one more body is born; both are kept if the pair passes the same rule | The rule refuses a body whose partner is missing |
| **Joint held-out gain** | A body is kept if the error over all eight held-out receivers falls by the required share, instead of each group of four alone | The rule refuses true discs |

**At most four are run**, chosen by the size of their cause in steps 1 and 2. The list is fixed in an addendum to this plan, pushed before any step 3 fit. A switch whose cause is absent is not run.

**The selection rule, fixed now.**

- **Guard, on the 120 one-disc rows.** The change's mean image error is not above the committed fit's by more than 0.01 over all 120, and not by more than 0.02 in any group. These are the margins activity 35 used.
- **Gain, on all 360 rows.** The committed fit's image error minus the change's, averaged over the rows. Its 95% interval comes from 10,000 resamples of the 72 geometries, each with its five rows, seed 20261202. **A change passes if the guard holds and the lower end is above zero.**
- **Which one goes to activity 40.** Among those that pass, the lowest mean image error over the 360 rows. Within 0.005, the one listed first above.
- **If none passes,** none goes on, and the results say which cause stays open. A cause that only a `solvers/` change can reach is named for the coordinator.
- A combination of two passing changes is not run here unless the budget allows it; otherwise I ask.

**Reported, deciding nothing:** each change per group and per number of discs; the bodies kept; the work units; the April network's and the selector's means on the same rows, for scale. The selector is not rerun.

**No dataset tuning.** Every constant above is a multiple of the method's own (the allowance, the start limit, the birth radius) or a regrouping of its own receivers. None was set from the 38 ranges. The choice is still made on 360 development rows, which is why activity 40 follows.

## Addendum, 2 December 2026: what steps 1 and 2 showed, and the four switches

Written after steps 1 and 2 and before the step 3 runs on the 360 rows. The selection rule above is unchanged.

**Step 1, from the saved records** ([`causes/summary.json`](../../../../results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/causes/summary.json)). 226 of the 360 rows are losses.

| Cause | Losses |
|---|---|
| Nothing returned | 137 |
| Too few bodies | 59 |
| Local minimum or shape | 19 |
| Start | 10 |
| Material at a bound | 1 |

How the 196 "nothing" and "too few" losses ended: 100 on the held-out rule at the work limit, 73 on the held-out rule after a finished fit, 23 on a collision. **In 122 of the 173 held-out refusals one of the two groups of four receivers had passed.** The first body was born outside every true disc on 211 of 360 rows: 12 in the control, 56, 67 and 67 in the three permittivity groups, 9 at 30% noise.

**Step 2, floors** ([`floors/per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/floors/per_row.csv)). 360 truth-start refits, none failed.

| Group | Floor from the true discs | Committed fit | April network |
|---|---|---|---|
| Control | 0.183 | 0.483 | 0.358 |
| +0.5 | 0.201 | 0.644 | 0.620 |
| +1.0 | 0.195 | 0.861 | 0.877 |
| +2.0 | 0.173 | 0.952 | 0.988 |
| Noise 30% | 0.387 | 0.637 | 0.534 |

- **The fit's last stage holds the true discs in every group, at +2.0 too.** The objective is not what fails.
- **The search fails on 190 of the 226 losses**: the returned scene misses the row by more than the noise allows, against a truth-start endpoint at the noise level. The other 36 are mostly at 30% noise (26).
- **The held-out rule itself refuses true discs.** Offered one at a time, strongest first, with no fit, every true disc is kept on only 224 of 360 rows, and the first one on 257. With one disc the rule never refuses (120 of 120). With two it keeps all on 69 of 120 rows; with three on 35 of 120. A joint rule over all eight receivers keeps all on 296 rows.

**The four switches that are run**, by the size of their cause:

| Switch | Cause, and its size |
|---|---|
| **Joint held-out gain** | The rule refuses true discs: 136 rows under the committed rule against 64 under a joint one |
| **Look-ahead** | The first true disc alone is refused on 103 rows, 43 even under a joint rule: a body whose partner is missing |
| **More work** | 100 losses ended at the work limit |
| **Second site** | The first body is born outside every true disc on 211 rows |

**Not run:** the start ladder (the truth lies above the start limit only at +2.0, and the fit fails as often at +1.0, where it does not) and the two birth sizes (their cause was not measured apart).

**A fault of order, told plainly.** The plan says the list is pushed "before any step 3 fit". I ran each of the four switches on the 24 check rows as a code test before pushing this addendum: 96 fits. I saw their body counts and how many maps differed from the committed ones, not a score. The four were already chosen from steps 1 and 2; the driver holds no other switch. Those 96 rows are part of each switch's 360 and are not run again.

**Budget so far:** 360 floors; 48 fits with every switch off (the first 24 lost their records to a fault in my record line; their maps were identical, and they are kept as `changes/none_first_try_record_fault/`); 4 × 360 for the switches. **1,848 of 2,000.**

## Budget

A fit is one run of the fit on one row. Work units are reported beside it, since a switch can cost more work per fit.

| Fits | Count |
|---|---|
| Step 1 | 0 |
| Step 2: truth-start refits | 360 |
| Step 3: the driver with every switch off, 24 rows | 24 |
| Step 3: up to four changes × 360 rows | 1,440 |
| Reserve, for a batch that died | 176 |
| **Total** | **2,000** |

**I ask before fit 2,001.** The investigation stands at 5,603 fits. Fits run detached, in parallel under the memory guard, with a state file and no time stop.

## Commands

From the repository root, with `PYTHONPATH=solvers:.:experiments/reconstruct_single_view OMP_NUM_THREADS=1` and the EMNerf python. The script names are fixed here.

```bash
E=experiments/find_why_the_fit_drops_discs
$PY $E/causes.py                      # step 1, from saved records
$PY $E/floors.py --workers 6          # step 2: (a) fits, (b) and (c) forward solves
$PY -m pytest $E/test_driver.py -q    # the driver with every switch off returns the saved maps
$PY $E/driver.py --switch NAME --workers 6     # step 3, once per chosen switch
$PY $E/judge.py                       # the selection rule
```

## Outputs

- Run folder: `results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs/`: `causes/per_row.csv` and `summary.json`; `floors/per_row.csv`, records and maps as tarballs; `changes/<switch>/`; `judge.json`.
- Code: `experiments/find_why_the_fit_drops_discs/`
- Report: `results.md` here, figures in `figures/`

## What this cannot show

- **Development rows.** Every row has been seen with its truth. A change chosen here has earned a blind test, not a claim.
- **Separated true circles only**, simulated, one transmitter, one frequency.
- **The floors use the truth.** They bound what a search could reach; they are not a method.
- **Six candidates are a short list.** A cause they do not reach stays open.
- **Driver changes only.** The start limit, the work allowance inside a fit and the gain thresholds live in `solvers/`; the switches work around them from outside.
