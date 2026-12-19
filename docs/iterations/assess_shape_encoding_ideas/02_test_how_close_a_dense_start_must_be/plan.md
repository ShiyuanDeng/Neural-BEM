# Plan: test how close a start must be at contrast 13.3

**Proposed on 19 December 2026 by `investigator-claude`. Not approved. No driver is written and nothing runs before the coordinator's go.**
It follows the [assessment](../01_assess_what_to_borrow_from_xshapeenc/assessment.md) of the user's XShapeEnc doc, which names this as the one test worth opening.
It is on the single-object TG-002 line, not the several-body line. Opening it is the coordinator's choice.

**Two revisions, both on 19 December 2026.**

1. **After the coordinator's review of the first version (commit `5dbdda186`).** That version ran the truth cut to bands 1, 3, 5 and 9, and the uncut truth, all under the whole default. But the default crops any start to band 4: the runner cuts the start to the first stage's storage band ([`runner.py:80`](../../../../solvers/bem_inverse/runner.py#L80)), the cut is exact ([`geometry.py:44`](../../../../solvers/bem_inverse/continuation/geometry.py#L44)), and the warm-up stores band 4 ([`real_only_policy.py:108`](../../../../solvers/bem_inverse/real_only_policy.py#L108)). So three of the five arms were one. The second version (`a291ac6e6`) gave every start an entry stage that stores it whole.
2. **After `reviewer-claude`'s [review](review_reviewer_claude.md) of the second version (`40e887d92`, verdict: fix).** The coordinator accepted all five must-fix findings and all eleven notes, and chose among the options. Each change is listed under "Changes after the review" at the end.

## Why

The doc proposes better starts for failed cases: a shape library (E3) and a learned start (E4).
Today's failed cases are nine of the ten at contrast 13.3, and the records leave one question open about them:

- **A right-sized disc is not enough.** From a disc within 1.3 mm, 10% in radius and 15% in material, 1 of 4 cases recovered; cog went from 17% to 43% through the outline stages ([record](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/results.md)).
- **Nobody has tested a start that also holds part of the outline.** If even that fails, no library and no network can help, and both ideas close for this line.

This is the doc's "oracle test", with three corrections: today's nine misses, the true contrast in the start, and the truth's own low-order outline in place of a library shape.

**What a pass would lead to.** It changes no benchmark result and licenses no start source: the benchmark keeps its one centred start, and E3's library scan stays a retired grid search. It would lead to one proposal for the user, a single start that the method computes from the data itself (a changed first stage, or a learned start as in E4).

## Questions

1. **Does the fit stay at the truth?** Started at the true outline and the true contrast, does each case end within 5% area error?
2. **How close must a start be?** For each case, from which start errors does the unchanged default recover, and from which does it miss?

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by area error | The user, 2 December 2026: "its always image error/area error" |
| TG-002 only, the default method, real data only, one centred start for benchmark results | The user, in `AGENTS.md` and the [benchmark](../../../../experiments/benchmark/README.md) |
| Each arm's start must reach the first fit uncropped, or the plan must say what the arm really tests; nothing under `solvers/` changes; one line on what a pass leads to | The coordinator, 19 December 2026, on the first version |
| Accept all five must-fix findings and all notes of the review | The coordinator, 19 December 2026 |
| Same-curve rule: "keep the disc as it is and compare coefficients with a stated tolerance, so 40 fits; the two turned discs also show whether the parameter origin matters" | The coordinator |
| Counts: "count only outline starts (band3, band4) for 'open', give the disc its own reading, add peanut's band-1 cut (one more fit), and leave kite out of the close count" | The coordinator |
| "Order question 2 within the unchanged default (disc, band3, band4); report band8 and truth beside it" | The coordinator |
| "Make one of the throwaways a default fit of the saved cross miss, to check the comparison base still holds" | The coordinator |
| "I confirm the diagnostic sits inside the user's rule; it is not a benchmark result and the benchmark keeps its one centred start" | The coordinator |
| Whether this runs | The coordinator; not yet given |
| The arms, the entry stages, the tolerance value, how an early stop is read, the reading rules' wording | Mine, in this plan |

## Settings

- **Cases.** The nine clean misses at 13.3: `kite`, `peanut`, `star`, `asymmetric`, `c_shape`, `hook`, `cross`, `cog`, `aphex_twin`. The sealed real data, unchanged.
- **Every start has the true area, the true centroid and the true contrast 13.3.** A cut outline is scaled about its own centroid to the true area and moved to the true centroid. So the arms differ in outline detail only.
- **The fit call**, as in [`compare_clean_warmups.one_fit`](../../../../experiments/comparison/compare_clean_warmups.py#L49): `fit(Problem(start, real, None, 13.3), ...)` with solver `modal_muller`, `execution=bem.EXECUTION`, `geometry_update=bem.GEOMETRY_UPDATE` (`slider`), `material=MaterialUnknown()`, and `output=` set to the fit's folder. No localization. One fit at a time on the GPU.
- **Three policies, one per entry stage:**
  - `RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS)`: the whole default;
  - `RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, warmup=False)`: entry at the first ladder stage;
  - `RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS, frequency_schedule='simultaneous')`: entry at the full-catalog stages.
- **The wall is 120 s (`bem.FIT_SECONDS`) and is enforced** between solver batches, as in every saved fit this plan compares with. The work limit is 13,412 units.
- **Nothing under `solvers/` changes.** The two later entry stages use switches the default policy class already has.

**This is a diagnostic, not a benchmark result.** Every start is read from the truth. The benchmark keeps its one centred start, as the disc-start diagnostic of 19 November did; the coordinator confirmed this.

## Arms: what each one really tests

The default's stages store the outline at bands 4 (warm-up), 8, 12, 16 and 20 (ladder), then 192 (full catalog). The storage band only grows, and the one cleanup keeps band 64, so a start that enters whole is never cropped later.

| Arm | Start | Enters at | Stored band there | What it tests |
|---|---|---|---|---|
| `disc` | The equal-area disc | The warm-up: the whole default, unchanged | 4 | Size, place and material right, no outline. It extends the four disc starts of 19 November to all nine cases, with exact values |
| `band1` | The truth cut to band 1, an ellipse. **Peanut only** | The warm-up: the whole default, unchanged | 4 | A start between peanut's disc and its truth, which its other arms do not give |
| `band3` | The truth cut to band 3 | The warm-up: the whole default, unchanged | 4 | A coarse outline start under the unchanged default |
| `band4` | The truth cut to band 4 | The warm-up: the whole default, unchanged | 4 | **The closest start the unchanged default can take in.** Anything finer is cropped to this |
| `band8` | The truth cut to band 8 | The first ladder stage; the warm-up is skipped | 8 | A finer start, which only a schedule without the warm-up can hold. For four cases it is the truth |
| `truth` | The uncut truth | The full-catalog stages; warm-up and ladder are skipped | 192 | Whether the default's last stages stay at the truth |

**The `band8` and `truth` arms change the schedule as well as the start.** They cannot do otherwise: the stages they skip would crop the start. Their readings are about the stages that remain.

## The starts, from the truth curves alone

Computed on 19 December 2026 with no solver: [check_starts.py](check_starts.py), [output](check_starts_output.txt). "Start error" is the start's own area error against the truth. The reviewer recomputed every cell with the end-of-fit scorer `area_score`; all agree to four decimals.

| Case | Truth's band | `disc` | `band3` | `band4` | `band8` |
|---|---|---|---|---|---|
| `kite` | 8 | 34.3% | 0.0%, the truth | as `band3` | the truth |
| `peanut` | 8 | 47.4% | 0.0%, the truth | as `band3` | the truth |
| `star` | 6 | 30.9% | 30.9%, a disc turned by 23.5° | 16.6% | the truth |
| `asymmetric` | 8 | 25.3% | 13.8% | 9.7% | the truth |
| `c_shape` | 10 | 63.4% | 16.0% | 13.4% | 1.5% |
| `hook` | 10 | 80.4% | 28.5% | 20.5% | 2.2% |
| `cross` | 20 | 32.1% | 18.4% | as `band3` | 1.5% |
| `cog` | 32 | 17.1% | 17.1%, a disc turned by 9.7° | as `band3` | 9.2% |
| `aphex_twin` | 32 | 73.6% | crosses itself | 19.1% | 7.8% |

Peanut's `band1` start has a start error of 22.0%.

- **The same-start rule.** Two arms of a case are the same start when they enter at the same stage and their coefficients, padded to that stage's stored band, differ by at most 10⁻⁶ of the equal-area radius in the largest coefficient. The later arm writes a pointer and does not run.
  - Four pointers: `band4` to `band3` for kite, peanut, cross and cog. Those pairs differ by 10⁻¹⁶ to 10⁻¹⁴.
  - **Star's `band3` and cog's `band3` are discs, but not the `disc` arm's coefficients**: the same region with the parameter origin turned. They run. Each pair shows whether the parameter origin changes the fit.
- **41 fits**: 40 by the rule, and peanut's `band1`.
- **"No valid start"** is a cut that crosses itself, or a start the solver refuses: a numerical failure in the first stage with no accepted step and the message "initial state is not solver-ready" or "initial state leaves the geometry domain". It is not replaced. One is known now: `aphex_twin` at band 3. A later failure is a result.
- **Outline starts.** A `band3` or `band4` start that is neither the truth nor a disc. Six cases have one: star (`band4`), asymmetric, C-shape and hook (both), cross (`band3`), Aphex Twin (`band4`).
- **Question 1 is asked three ways.** By the `truth` arm on all nine cases, for the last stages. By `band8` on kite, peanut, star and asymmetric, for everything after the warm-up. By `band3` on kite and peanut, for the whole unchanged default.

## Comparisons

- Each arm against the saved default fit of the same case ([warm-up fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)). The saved fits name the warm-up `warmup_025_real` and the default names it `warmup_real`; the settings are the same, so the labels are mapped.
- For kite, star, cross and cog, the `disc` arm against the saved disc-start fits ([disc starts](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/localized_real_warmup/)).

## Measures

- **Area error** against the true outline, by `area_score`, for the start, after each stage and at the end.
- **The fitted contrast beside every area error**, so that a fit with a wrong contrast is visible.
- The stage at which the fit ended, the outcome and its reason.
- **The entry record.** For each fit: the entry stage, its stored band, the start's band, and the largest coefficient difference between the start and the curve the runner recorded on entry. Both of the runner's own records are compared: `configuration.json`, written after the crop, and state 0 of `accepted.json`.

## Reading rules, fixed before the run

**How a fit ended.**

- **Finished:** the fit entered `full_6_M37`, the last fixed stage, or ended on `COMPLETED_SCHEDULE` or `NOISE_DISCREPANCY_REACHED`. It is read by its end error, with its stop named.
- **Not finished:** it stopped at the wall (`TRIAL_WALL_LIMIT`) or at the work limit before entering `full_6_M37`. It is reported with its stage and area error and counted neither way.
- **Failed:** a numerical failure before `full_6_M37`. It reads as a miss, with its stage and reason, whatever its area error.
- **A start that is the truth and that the solver refuses** is failed, not "no valid start": the default cannot take the truth in.

**What an arm shows.**

- **Recovers:** start error above 5%, finished, end error 5% or less.
- **Holds:** start error 5% or less, finished, end error 5% or less. Holding is not a recovery.
- **Misses:** finished with an end error above 5%, or failed.

**Question 1.** Each failure has its own reading, and the case stays among the nine and counts by its own arms.

- `truth` does not hold: "the default's last stages leave or refuse the truth" on that case.
- `band8`, where it is the truth, does not hold: "the stages after the warm-up leave the truth".
- `band3`, where it is the truth, does not hold: "the whole unchanged default leaves the truth". No start can help that case under the default.

**Question 2, within the unchanged default only.**

- The starts are `disc`, `band1` (peanut), `band3` and `band4` with a start error above 5%, in order of start error.
- **The answer is a range:** "recovers from X%, misses from Y%". X is the largest start error that recovers while every closer start of this list ends well. Y is the smallest start error that misses.
- If a closer start misses while a farther one recovers, the case reads "not ordered".
- A start with no valid curve, or a fit that did not finish, is named and skipped.
- **`band8` and `truth` are reported beside the range, not in it.** They run a changed schedule.
- **Star's and cog's turned discs are read with the disc.** If the two end differently, "the parameter origin matters" there, and the disc level reads "depends on the parameter origin".
- **It is a best case.** A real start source would also miss the size, the place and the contrast.

**The disc.** "A right disc is enough on N of the nine cases", where N counts the cases whose `disc` arm recovers. This points to a size-and-material start, not to a shape library or a learned outline.

**Ideas 3 and 4.**

- **They stay open for this line** if an outline start recovers on at least five cases. Six cases have an outline start, so this needs five of those six.
- **They close for this line** if five or more of the eight cases other than kite count towards closing. A case counts when none of its starts above 5% recovers, in any arm, and none of those fits is "not finished". Kite is left out: it has no start between 5% and its disc's 34%.
- **Otherwise mixed:** reported case by case, with no claim. If a start recovers only when it enters after the warm-up, a start source would need a changed schedule too.

## Limits to state in the results

- **The `truth` arm's last stages get the whole 120 s.** The default reaches them after the ladder. The stage quotas are the same.
- **Truth starts are a best case** for any start source.
- **The code has moved since the saved fits** (`c604ccff5`, 19 November): eight solver commits of 1 December. The base check below shows whether the comparison still holds.

## Run budget

- **41 fits**, about one GPU hour and up to two at 180 s a fit. The nine saved default fits at 13.3 took 15 to 177 s, 78 s on average; the four disc starts took 24 to 125 s.
- **Up to five throwaway fits.** One is the base check; the others test the driver on `circle__c13.3`, which is not among the nine.
- Ask the coordinator before 60 fits.

**The base check, before any arm.** One default fit of `cross__c13.3` from the centred start with its saved start contrast. The saved fit ended in a numerical failure in `full_1_M11`, its sixth stage, at 154.24% area error after 16 s. The check passes if the new fit has the same six stages, the same outcome and an area error within 0.01 points of that. If it does not pass, stop and report to the coordinator before any arm runs.

## Commands

One new driver, modelled on [`check_localized_real_warmup.py`](../../../../experiments/comparison/check_localized_real_warmup.py). It is written and committed after the go and before the first fit. EMNerf environment, repository root.

```bash
conda activate EMNerf
export PYTHONPATH=solvers:.
D=experiments.comparison.check_truth_band_starts

python -m $D --list                                   # the 46 arm slots in run order; no fit
python -m $D cross__c13.3 --arm centred --throwaway   # the base check
python -m $D circle__c13.3 --arm truth --throwaway    # driver tests, up to four

python -m $D --list | while read case arm; do
  python -m $D "$case" --arm "$arm"                   # one fit at a time
done
```

`--list` prints the nine cases with their arms in the order `disc`, `band1`, `band3`, `band4`, `band8`, `truth`, so a pointer's target always runs first. Of the 46 slots, 41 fit, four write a pointer and one writes "no valid start".

The driver must, before any fit:

- build each start exactly as [check_starts.py](check_starts.py) does, and reproduce its table, its four pointers and its count of 41;
- score the start and the end with `area_score`;
- check that the first fit stage stores band 4, 8 and 192 for the three policies;
- check that the start's band is at most that stored band;
- pass a test of each of these checks and of the same-start rule.

And after each fit: compare the start with the entry curve in `configuration.json` and in state 0 of `accepted.json`, and record the difference.

## Output locations

- Raw fits: `results/bem/truth_band_starts/<run date>/<case>__<arm>.json`, with each fit's runner records in a folder of the same name.
- Throwaway fits: `results/bem/truth_band_starts/<run date>_throwaway/`, outside the run folder. They are kept and committed.
- `results.md` and any figure in this folder.

## Changes after the review

Each line is the reviewer's finding and what this plan now does.

| Finding | Resolution |
|---|---|
| **1.** Name the policy calls; the wall is enforced | The three calls and the rest of the fit call are written out under "Settings". "Nominal" is gone |
| **2.** How an early stop is read | "How a fit ended": finished, not finished, failed. I added one precedence the review leaves open: a failure or a wall stop **after** the fit entered `full_6_M37` is read by its end error |
| **3.** The same-curve rule | The coordinator's choice: the disc stays as it is; coefficients are compared after padding, to 10⁻⁶ of the radius. 40 fits, and the two turned discs run |
| **4.** The open and close counts | The coordinator's choice: only outline starts count for "open"; the disc has its own reading; peanut gets `band1`; kite is left out of the close count. I define an outline start as one that is neither the truth nor a disc, which leaves six cases. `band1` counts for peanut's own readings and for "close", not for "open" |
| **5.** Missing readings | Each of the three question-1 starts has its reading; the case stays among the nine. Question 2 is ordered within the unchanged default, with `band8` and `truth` beside it |
| Note 1 | The label map for the warm-up is under "Comparisons" |
| Note 2 | The entry curve is read from `configuration.json` and `accepted.json` |
| Note 3 | The sign of a refused start is named; a no-valid-start arm is skipped in question 2 |
| Note 4 | The budget reads one hour, up to two, with the saved times at 13.3 |
| Note 5 | The base check on the saved cross miss, the coordinator's choice |
| Note 6 | `area_score` for the start and the end |
| Note 7 | Question 2 is a range, and a best case |
| Note 8 | The contrast stands beside every area error |
| Note 9 | The `truth` arm's time is a stated limit |
| Note 10 | The coordinator confirmed it; recorded under "Who chose what" |
| Note 11 | The loop, the environment and the throwaway folder are under "Commands" and "Output locations" |
