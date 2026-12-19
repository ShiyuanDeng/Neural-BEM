# Plan: test how close a start must be at contrast 13.3

**Proposed on 19 December 2026 by `investigator-claude`. Not approved. No driver is written and nothing runs before the coordinator's go.**
It follows the [assessment](../01_assess_what_to_borrow_from_xshapeenc/assessment.md) of the user's XShapeEnc doc, which names this as the one test worth opening.
It is on the single-object TG-002 line, not the several-body line. Opening it is the coordinator's choice.

## Why

The doc proposes better starts for failed cases: a shape library (E3) and a learned start (E4).
Today's failed cases are nine of the ten at contrast 13.3, and the records leave one question open about them:

- **A right-sized disc is not enough.** From a disc within 1.3 mm, 10% in radius and 15% in material, 1 of 4 cases recovered; cog went from 17% to 43% through the outline stages ([record](../../investigate_bem_stage_scheduling/02_compare_clean_failures_and_passes/results.md)).
- **Nobody has tested a start that also holds part of the outline.** If even that fails, no library and no network can help, and both ideas close for this line.

This is the doc's "oracle test", with three corrections: today's nine misses, the true contrast in the start, and the truth's own low-order outline in place of a library shape.

## Questions

1. **Does the default stay at the truth?** Started from the true outline and the true contrast, does each of the nine cases end within 5% area error?
2. **How much outline must the start hold?** For each case, what is the lowest band of the true outline from which the default recovers?

## Who chose what

| Choice | Who |
|---|---|
| Judge recovery by area error | The user, 2 December 2026: "its always image error/area error" |
| TG-002 only, the default method, real data only, one centred start for benchmark results | The user, in `AGENTS.md` and the [benchmark](../../../../experiments/benchmark/README.md) |
| Whether this runs, and its budget | The coordinator; not yet given |
| The arms, the bands, the reading rules | Mine, in this plan |

## Settings

- **Cases.** The nine clean misses at 13.3: `kite`, `peanut`, `star`, `asymmetric`, `c_shape`, `hook`, `cross`, `cog`, `aphex_twin`. The sealed real data, unchanged.
- **Method.** The default as it stands: `modal_muller`, `slider`, real data only, fitted contrast, band-1 warm-up at 0.25 GHz, localization `none`, 13,412 work units, 120 s nominal wall. One fit at a time on the GPU.
- **The only change is the start.** The start curve is the true outline with its Fourier series cut to band K, at its true place. The start contrast is 13.3.
- **Arms.** K = 1, 3, 5, 9, and the uncut truth. Where K is at or above the truth's own band, the arm is the truth and runs once.
- **A cut outline that crosses itself, or that the solver refuses, is recorded as "no valid start at this band".** It is not replaced.
- **Nothing under `solvers/` changes.**

**This is a diagnostic, not a benchmark result.** The start is read from the truth. The benchmark keeps its one centred start, as the disc-start diagnostic of 19 November did.

## Comparisons

- Each arm against the saved default fit of the same case ([warm-up fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)).
- For kite, star, cross and cog, against the saved disc-start fits ([disc starts](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/localized_real_warmup/)).

## Measures

- Area error against the true outline at the end, and after each stage. A recovery is 5% or less.
- The fitted contrast, the stage at which the fit ended, and why.

## Reading rules, fixed before the run

- **Truth start.** If a case ends above 5% from the uncut truth, "the default leaves the truth" there. No start can help that case.
- **Lowest band.** K* is the lowest band from which a case recovers, where every higher band tested recovers too. If the recoveries are not in order, the case reads "not ordered".
- **Ideas 3 and 4 stay open for this line** if K* is 3 or lower on at least five of the nine cases. A coarse start then suffices, and it says what a start source must supply.
- **Ideas 3 and 4 close for this line** if on five or more cases the truth start fails, or K* is 9 or higher, or no band recovers.
- **Otherwise mixed:** reported case by case, with no claim.

## Run budget

- **45 fits at most** (nine cases, five arms), about one GPU hour at the 23 to 65 s a default fit took on 19 November.
- Up to five throwaway fits on `circle__c13.3`, which is not among the nine, to test the driver.
- Ask the coordinator before 60 fits.

## Commands

One new driver, modelled on [`check_localized_real_warmup.py`](../../../../experiments/comparison/check_localized_real_warmup.py). It is written and committed after the go and before the first fit.

```bash
export PYTHONPATH=solvers:.
python -m experiments.comparison.check_truth_band_starts <case> --band <1|3|5|9|truth>
```

## Output locations

- Raw fits: `results/bem/truth_band_starts/<run date>/<case>__band_<K>.json`.
- `results.md` and any figure in this folder.
