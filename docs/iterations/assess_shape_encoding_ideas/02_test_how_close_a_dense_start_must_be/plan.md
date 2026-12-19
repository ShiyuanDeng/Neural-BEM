# Plan: test how close a start must be at contrast 13.3

**Proposed on 19 December 2026 by `investigator-claude`. Not approved. No driver is written and nothing runs before the coordinator's go.**
It follows the [assessment](../01_assess_what_to_borrow_from_xshapeenc/assessment.md) of the user's XShapeEnc doc, which names this as the one test worth opening.
It is on the single-object TG-002 line, not the several-body line. Opening it is the coordinator's choice.

**Revised on 19 December 2026 after the coordinator's review of the first version (commit `5dbdda186`).** The first version had five arms: the truth cut to bands 1, 3, 5 and 9, and the uncut truth, all under the whole default. That design was wrong:

- **The default crops any start to band 4.** The runner cuts the start to the first stage's storage band ([`runner.py:80`](../../../../solvers/bem_inverse/runner.py#L80)), the cut is exact ([`geometry.py:44`](../../../../solvers/bem_inverse/continuation/geometry.py#L44)), and the warm-up stores band 4 ([`real_only_policy.py:108`](../../../../solvers/bem_inverse/real_only_policy.py#L108)).
- **So bands 5 and 9 and the uncut truth were one arm**, and "does the default stay at the truth?" was not asked.
- **The cuts are also uneven across shapes.** For kite and peanut the band-3 cut is the truth; for cog the band-4 cut is a disc (table below). A band number does not say how close a start is.

This version gives every start an entry stage that stores it whole, and reads closeness as the start's own area error.

## Why

The doc proposes better starts for failed cases: a shape library (E3) and a learned start (E4).
Today's failed cases are nine of the ten at contrast 13.3, and the records leave one question open about them:

- **A right-sized disc is not enough.** From a disc within 1.3 mm, 10% in radius and 15% in material, 1 of 4 cases recovered; cog went from 17% to 43% through the outline stages ([record](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/results.md)).
- **Nobody has tested a start that also holds part of the outline.** If even that fails, no library and no network can help, and both ideas close for this line.

This is the doc's "oracle test", with three corrections: today's nine misses, the true contrast in the start, and the truth's own low-order outline in place of a library shape.

**What a pass would lead to.** It changes no benchmark result and licenses no start source: the benchmark keeps its one centred start, and E3's library scan stays a retired grid search. It would lead to one proposal for the user, a single start that the method computes from the data itself (a changed first stage, or a learned start as in E4).

## Questions

1. **Does the fit stay at the truth?** Started at the true outline and the true contrast, does each case end within 5% area error?
2. **How close must a start be?** For each case, what is the largest start error from which the fit recovers?

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by area error | The user, 2 December 2026: "its always image error/area error" |
| TG-002 only, the default method, real data only, one centred start for benchmark results | The user, in `AGENTS.md` and the [benchmark](../../../../experiments/benchmark/README.md) |
| Each arm's start must reach the first fit uncropped, or the plan must say what the arm really tests; nothing under `solvers/` changes; one line on what a pass leads to | The coordinator, 19 December 2026, on the first version |
| Whether this runs, and its budget | The coordinator; not yet given |
| The arms, the entry stages, the reading rules | Mine, in this plan |

## Settings

- **Cases.** The nine clean misses at 13.3: `kite`, `peanut`, `star`, `asymmetric`, `c_shape`, `hook`, `cross`, `cog`, `aphex_twin`. The sealed real data, unchanged.
- **Method.** `modal_muller`, `slider`, real data only, fitted contrast, localization `none`, 13,412 work units, 120 s nominal wall. One fit at a time on the GPU.
- **Every start has the true area, the true centroid and the true contrast 13.3.** A cut outline is scaled about its own centroid to the true area and moved to the true centroid. So the arms differ in outline detail only.
- **Nothing under `solvers/` changes.** The two later entry stages use switches the default policy class already has.

**This is a diagnostic, not a benchmark result.** Every start is read from the truth. The benchmark keeps its one centred start, as the disc-start diagnostic of 19 November did.

## Arms: what each one really tests

The default's stages store the outline at bands 4 (warm-up), 8, 12, 16 and 20 (ladder), then 192 (full catalog). The storage band only grows, and the one cleanup keeps band 64, so a start that enters whole is never cropped later.

| Arm | Start | Enters at | Stored band there | What it tests |
|---|---|---|---|---|
| `disc` | The equal-area disc | The warm-up: the whole default, unchanged | 4 | Size, place and material right, no outline. It extends the four disc starts of 19 November to all nine cases, with exact values |
| `band3` | The truth cut to band 3 | The warm-up: the whole default, unchanged | 4 | A coarse outline start under the unchanged default |
| `band4` | The truth cut to band 4 | The warm-up: the whole default, unchanged | 4 | **The closest start the unchanged default can take in.** Anything finer is cropped to this |
| `band8` | The truth cut to band 8 | The first ladder stage; the warm-up is skipped (`warmup=False`) | 8 | A finer start, which only a schedule without the warm-up can hold. For four cases it is the truth |
| `truth` | The uncut truth | The full-catalog stages; warm-up and ladder are skipped (`frequency_schedule='simultaneous'`) | 192 | Whether the default's last stages stay at the truth |

**The `band8` and `truth` arms change the schedule as well as the start.** They cannot do otherwise: the stages they skip would crop the start. Their readings are about the stages that remain.

## The starts, from the truth curves alone

Computed on 19 December 2026 with no solver: [check_starts.py](check_starts.py), [output](check_starts_output.txt). "Start error" is the start's own area error against the truth.

| Case | Truth's band | `disc` | `band3` | `band4` | `band8` |
|---|---|---|---|---|---|
| `kite` | 8 | 34.3% | 0.0%, the truth | 0.0%, the truth | the truth |
| `peanut` | 8 | 47.4% | 0.0%, the truth | 0.0%, the truth | the truth |
| `star` | 6 | 30.9% | 30.9%, the disc | 16.6% | the truth |
| `asymmetric` | 8 | 25.3% | 13.8% | 9.7% | the truth |
| `c_shape` | 10 | 63.4% | 16.0% | 13.4% | 1.5% |
| `hook` | 10 | 80.4% | 28.5% | 20.5% | 2.2% |
| `cross` | 20 | 32.1% | 18.4% | 18.4%, as `band3` | 1.5% |
| `cog` | 32 | 17.1% | 17.1%, the disc | 17.1%, the disc | 9.2% |
| `aphex_twin` | 32 | 73.6% | crosses itself | 19.1% | 7.8% |

- **Two arms that give the same curve at the same entry stage run once.** The driver compares the coefficients and writes a pointer. By this table that leaves **38 distinct fits**.
- **A cut that crosses itself, or that the solver refuses, is "no valid start".** It is not replaced. One is known now: `aphex_twin` at band 3.
- **Question 1 is asked three ways.** By the `truth` arm on all nine cases, for the last stages. By `band8` on four cases, for everything after the warm-up. By `band3` on kite and peanut, for the whole unchanged default.

## Comparisons

- Each arm against the saved default fit of the same case ([warm-up fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)).
- For kite, star, cross and cog, the `disc` arm against the saved disc-start fits ([disc starts](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/localized_real_warmup/)).

## Measures

- Area error against the true outline at the end and after each stage. "Ends well" is 5% or less.
- The fitted contrast, the stage at which the fit ended, and why.
- For each fit: the entry stage, its stored band, the start's band and the start error, so the record shows that nothing was cropped.

## Reading rules, fixed before the run

- **Recovers and holds.** An arm *recovers* if its start error is above 5% and it ends well. An arm *holds* if its start error is 5% or less and it ends well. Holding is not a recovery.
- **Question 1.** If the `truth` arm does not hold on a case, "the default's last stages leave or refuse the truth" there. No start can help that case, and it is reported apart.
- **Question 2.** For each case, the arm with the largest start error that recovers, where every closer arm also ends well. If the closer arms do not all end well, the case reads "not ordered".
- **Ideas 3 and 4 stay open for this line** if on at least five of the nine cases an arm that enters the unchanged default (`disc`, `band3` or `band4`) recovers.
- **They close for this line** if on five or more cases no arm recovers.
- **Otherwise mixed.** If a start recovers only when it enters after the warm-up, a start source would need a changed schedule too. Reported case by case, with no claim.

## Run budget

- **38 distinct fits by the table, 45 at most**, about one GPU hour at the 23 to 65 s a default fit took on 19 November.
- Up to five throwaway fits on `circle__c13.3`, which is not among the nine, to test the driver.
- Ask the coordinator before 60 fits.

## Commands

One new driver, modelled on [`check_localized_real_warmup.py`](../../../../experiments/comparison/check_localized_real_warmup.py). It is written and committed after the go and before the first fit.

```bash
export PYTHONPATH=solvers:.
python -m experiments.comparison.check_truth_band_starts <case> --arm <disc|band3|band4|band8|truth>
```

The driver must, before any fit:

- build each start exactly as [check_starts.py](check_starts.py) does, and reproduce the table above;
- use `RealOnlyPolicy` as it stands for `disc`, `band3` and `band4`, with `warmup=False` for `band8`, and with `frequency_schedule='simultaneous'` for `truth`;
- check that the first fit stage stores band 4, 8 and 192 for the three entries;
- check that the start's band is at most that stored band, and that the curve entering the first fit equals the start;
- pass a test of each of these checks and of the same-curve rule.

## Output locations

- Raw fits: `results/bem/truth_band_starts/<run date>/<case>__<arm>.json`.
- `results.md` and any figure in this folder.
