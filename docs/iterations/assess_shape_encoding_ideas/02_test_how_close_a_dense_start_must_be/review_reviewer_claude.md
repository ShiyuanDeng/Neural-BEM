# Review of plan 02: how close a start must be at contrast 13.3

- **Reviewer:** `reviewer-claude`, 19 December 2026, for the coordinator.
- **Reviewed:** [plan.md](plan.md), [check_starts.py](check_starts.py) and [its output](check_starts_output.txt) at `a291ac6e6`. Context: [the assessment](../01_assess_what_to_borrow_from_xshapeenc/assessment.md).
- **How:** I read the code and the saved fits. I ran no fit and no solver. My own checks use the truth curves only: [review_checks_reviewer_claude.py](review_checks_reviewer_claude.py), [output](review_checks_reviewer_claude_output.txt).

## Verdict: fix

The core design holds. The two switches exist and do what the plan says, and every arm's start reaches its first fit uncropped. Nothing under `solvers/` changes. The fixes are to rules and wording, and add at most three fits:

- the policy calls and the wall;
- how an early stop is read;
- the same-curve rule;
- the open and close counts;
- the readings that are missing.

## Must fix

### 1. Name the three policy calls; the 120 s wall is enforced, not "nominal"

- [plan.md:123](plan.md) says "`RealOnlyPolicy` as it stands". Built with no arguments, it has an 1,800 s wall ([policy.py:64](../../../../solvers/bem_inverse/policy.py#L64)).
- The default method and every saved fit the plan compares against use 120 s ([bem.py:49](../../../../experiments/comparison/bem.py#L49); `seconds_limit` 120 in the [saved fits](../../../../results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup/)). The driver writer could pick either value.
- [plan.md:45](plan.md) calls the wall "nominal". It is enforced between solver batches ([work.py:68](../../../../solvers/bem_inverse/work.py#L68), [:92](../../../../solvers/bem_inverse/work.py#L92)). Three of the nine saved 13.3 default fits stopped at it: Aphex Twin at 133 s, C-shape at 177 s, star at 120 s.

**Fix.** Write out the calls:

- `RealOnlyPolicy(fit_seconds=bem.FIT_SECONDS)`;
- the same with `warmup=False`;
- the same with `frequency_schedule='simultaneous'`.

Also name the rest, as in [`compare_clean_warmups.one_fit`](../../../../experiments/comparison/compare_clean_warmups.py#L49): `modal_muller`, `slider`, `bem.EXECUTION`, `MaterialUnknown()` and `Problem(start, real, None, 13.3)`. Drop "nominal".

### 2. Say how a fit that stops early is read

The reading rules ([plan.md:98–103](plan.md)) read the area error at the end, whatever the stop. Early stops are the common ending at 13.3:

- Of the nine saved default fits, six ended in a numerical failure and three at the wall.
- From the disc starts of 19 November, cross stopped at the wall, in stage `full_9_M55`.
- Stages with no accepted step took 88 s (Aphex Twin, `full_1_M11`) and 119 s (C-shape, `full_1_M11`).

This matters most for question 1. Suppose the `truth` arm stops at the wall or fails in its first full-catalog stage. It returns about the truth, and so "holds", without ever running the last stages it is meant to test.

**Fix.** Fix the rule before the run. My suggestion:

- A hold or a recovery needs the fit to have entered `full_6_M37`, the last fixed stage, or to have stopped at the loss tolerance.
- A wall stop before that reads "not finished": the stage it reached, its area error, and counted neither way.
- A numerical failure reads as a miss, with its stage and reason.

### 3. The same-curve rule cannot give 38 fits as written

[plan.md:81](plan.md) says the driver "compares the coefficients" and that 38 distinct fits remain. Comparing the coefficients does not give 38:

- **Star's band-3 cut and cog's band-3 and band-4 cuts are not the disc's coefficients.** Each is the same disc, with its parameter origin turned by 23.5° (star) and 9.7° (cog), and a radius larger by 2e-7. The largest coefficient differences are 0.41 and 0.16 (checks 2 and 3). So the table's "the disc" ([plan.md:73](plan.md), [:78](plan.md)) means the same region, not the same coefficients.
- **The other equal pairs differ by rounding.** Kite, peanut, cross and cog band 3 against band 4 differ by 1e-16 to 1e-14.

So an exact comparison gives 44 fits, a comparison with a tolerance gives 40, and only a region comparison gives 38.

**Fix.** State the rule and its tolerance. Two simple choices:

- Give the disc the phase of the truth's mode +1 coefficient, and compare coefficients after padding to the entry band, to 1e-6 of the equal-area radius. That gives 38.
- Keep the disc as it is and run 40, still under the plan's 45. The two turned discs then also show whether the parameter origin changes the fit.

### 4. The open and close counts lean on arms and cases that test no outline

- **The open rule counts the disc** ([plan.md:101](plan.md)). A disc that recovers shows the outline is not needed: right size, place and contrast are enough. That points to a size-and-material start, which the assessment notes a shape library does not search ([assessment.md:61](../01_assess_what_to_borrow_from_xshapeenc/assessment.md)). It does not point to a shape library (E3) or a learned outline (E4). For kite, peanut and cog the disc is the only unchanged-default arm above 5%, since their band-3 and band-4 cuts are the truth or the disc.
- **The close rule counts kite and peanut with no start in between** ([plan.md:102](plan.md)). Their band-3 and band-4 cuts are the truth: the modes above band 2 (kite) and band 3 (peanut) are below 1e-16. So their only start above 5% is the disc, at 34% and 47%. If the disc fails and the truth holds, each counts as "no arm recovers", though no start between 5% and 34% was tried. With both counted, three misses among the other seven cases close the ideas.

**Fix.**

- Count recoveries from an outline start (`band3`, `band4`) for "open". Give the disc its own reading, such as "a right disc is enough on N cases".
- Leave out of the close count any case with no start tried between 5% and its disc's error, or add one.
  - Peanut's band-1 cut, an ellipse, has 22.0% start error and enters the warm-up whole: one more fit (check 4).
  - Kite has no such cut: band 1 is 37.9% and band 2 is the truth. Leave kite out of the close count unless another kind of start is added.

### 5. Readings are missing for two of the three question-1 starts, and for the order in question 2

- **Question 1 is asked three ways** ([plan.md:83](plan.md)), but only the `truth` arm has a reading ([plan.md:99](plan.md)). Say what follows if a start equal to the truth fails:
  - `band8`, on kite, peanut, star and asymmetric: the stages after the warm-up leave the truth;
  - `band3`, on kite and peanut: the whole unchanged default leaves the truth, so no start can help that case under the default.
- **"Reported apart"** ([plan.md:99](plan.md)) does not say whether the case stays among the nine for the five-case counts. Say which.
- **Question 2's "every closer arm"** ([plan.md:100](plan.md)) mixes schedules. `band8` and `truth` are closer than `band4`, but they run a changed schedule. If `band8` fails on a case where `band4` recovers under the unchanged default, the case reads "not ordered", though the cause may be the schedule. Order the arms within one schedule, or leave `band8` and `truth` out of the unchanged-default order and report them beside it.

## Notes

1. **Check (1) holds.** Every start reaches its first fit whole:
   - `warmup=False` opens with `ladder_1_real`: band 3, stored at 8 ([real_only_policy.py:105–116](../../../../solvers/bem_inverse/real_only_policy.py#L105)). At 0.5 GHz with background permittivity 6, three times the wavenumber is 3.85, so the band is 3. The saved fits store 8, 12, 16 and 20.
   - `'simultaneous'` opens with `full_1_M11`, stored at 192 ([:117–120](../../../../solvers/bem_inverse/real_only_policy.py#L117); [policy.py:82](../../../../solvers/bem_inverse/policy.py#L82), [:100–102](../../../../solvers/bem_inverse/policy.py#L100)).
   - On clean data the one cleanup comes before `full_4_M25` and keeps band 64 ([real_only_policy.py:71](../../../../solvers/bem_inverse/real_only_policy.py#L71), [geometry.py:51–53](../../../../solvers/bem_inverse/continuation/geometry.py#L51)). The truth bands are 32 at most.
   - Each stage entry only pads ([runner.py:174](../../../../solvers/bem_inverse/runner.py#L174), [fit_stage.py:64](../../../../solvers/bem_inverse/fit_stage.py#L64)).
   - The default's warm-up equals the warm-up of the saved fits: 0.25 GHz, band 1, stored at 4, 600 units, 44 steps ([compare_clean_warmups.py:42](../../../../experiments/comparison/compare_clean_warmups.py#L42) against [real_only_policy.py:108](../../../../solvers/bem_inverse/real_only_policy.py#L108)). Only the label differs, `warmup_025_real` against `warmup_real`, so map it when comparing stages.
   - Nothing under `solvers/` is uncommitted.
2. **Read the entry curve from the runner's own record.** `fit()` does not return the curve that enters the first fit ([runner.py:278–286](../../../../solvers/bem_inverse/runner.py#L278)). Pass `output=` to get two records of it, and compare both with the start:
   - `configuration.json`, written after the crop ([runner.py:131](../../../../solvers/bem_inverse/runner.py#L131));
   - `accepted.json`, whose state 0 is the first stage's entry ([fit_stage.py:253](../../../../solvers/bem_inverse/fit_stage.py#L253)).
3. **Name the sign that "the solver refuses" a start** ([plan.md:82](plan.md)): a numerical failure in the first stage with no accepted step, with "initial state is not solver-ready" or "leaves the geometry domain" ([fit_stage.py:239–246](../../../../solvers/bem_inverse/fit_stage.py#L239)). A later failure is a result, not "no valid start". Skip an arm with no valid start in question 2's order.
4. **Budget.** The 23 to 65 s ([plan.md:107](plan.md)) is the four fits cited in [assessment.md:31](../01_assess_what_to_borrow_from_xshapeenc/assessment.md). At 13.3:
   - the nine saved default fits took 15 to 177 s, 78 s on average;
   - the four disc starts took 24 to 125 s, and good starts run the frontier tail to bands 79 to 91.

   So say about one hour, and up to two at 180 s a fit. Either way it stays under the 60-fit line.
5. **The code has moved since the saved fits** (`c604ccff5`, 19 November). Eight solver commits of 1 December touch `runner.py`, `forward.py` and `geometry.py`. For one body they look like refactors that change nothing, but I did not prove it. Making one of the five throwaways a default fit of a saved miss (cross, 16 s) would show the comparison base still holds.
6. **Start error and end error use the same measure.** I recomputed every start error with the end-of-fit scorer `area_score` ([compare_clean_schedules.py:46](../../../../experiments/comparison/compare_clean_schedules.py#L46)). All agree with the table to four decimals (check 1). Use `area_score` for both in the driver. No start lies near 5%, so the split between "recovers" and "holds" is safe.
7. **Report question 2 as a range.** With two to four start errors a case, the answer is "recovers from X%, fails from Y%", not one number. Also say it is a best case: a real start source would also miss the size, place and contrast.
8. **Show the contrast beside the area error.** Area error is the judge, as the user asked. But the disc starts on star and cog ended at contrast 17.9 and 21.7, so a wrong-contrast fit should be visible in the table.
9. **The `truth` arm's last stages get more time than the default's.** They have the whole 120 s, while the default reaches them after the ladder. The per-stage quotas are the same. State this as a limit in the results.
10. **Truth starts are not the benchmark's one centred start.** The plan says so ([plan.md:49](plan.md)), as the disc starts of 19 November did. The coordinator should confirm the diagnostic sits inside the user's rule.
11. **Commands.**
    - Add the loop over all fits, and run each pointer's target first.
    - Name the EMNerf environment.
    - Say where the throwaway circle fits go, outside the run folder.

## What I checked and found right

- **The starts.** I reproduced all 27 cells of the plan's table. Scaling each cut about its own centroid, moving it to the true centroid and giving it the true contrast is right: the arms differ in outline only. Aphex Twin's band-3 cut crosses itself; its band-4 cut is valid.
- **The count.** Under a same-region rule the table gives 38 fits: 20 entering the warm-up, 9 `band8` and 9 `truth`. The 45 at most is nine cases times five arms.
- **The links.** Every link target in the plan exists.
- **Plan contents.** The plan has every part an iteration plan needs, and it says who chose what.
- **The rules are mutually exclusive.** Five or more cases for "open" and five or more for "close" cannot both hold out of nine.
