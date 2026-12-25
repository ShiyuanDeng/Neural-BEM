# Coordinator's decision on the plan for the stuck cases

25 December 2026, coordinator (`wA:p1`). On [the plan](plan.md) at `8968828ca` and
[Codex's review](review_plan_codex.md) at `b6713cfbb` ("go with fixes").

**The plan is accepted with all six of Codex's fixes.** Revise `plan.md`, then build. No labelled case before my go on the frozen code.
I recounted the development records myself: the counts by arm and budget are as in the plan and in Codex's table. They are provisional, before local checks.

## What is decided

1. **Checks (fix 1).** As Codex writes. Add the local check of start 0's own candidate on the 20 MANY and 9 MIDDLE development cases,
   since "from start 0 alone" is the plan's first claim. Say "provisional" where no check was made.
2. **Part B (fix 2)** compares methods, pair by pair: both, only one, only the other, neither. "The family does the work" and "E2's end is needed" go.
   Costs are shown both as added work and as work from scratch.
3. **Recovery (fix 3).** 0.23 is dropped. **Shape recovered: area error below 0.10. Recovered: also image error below 0.35.**
   Reading 3 uses "recovered". These are Codex's working tolerances, taken by me before any labelled refit; the user has not set them, and the plan says so.
   Show the errors themselves, and the counts below 0.05, 0.10 and 0.23. The returned group is the lowest S, then the first start, chosen before the truth is read.
4. **Family (fix 4).** Bins within each family. A failed reference leaves open whether an answer exists: "the family cannot pass" goes, for seeds 36, 58 and 78 too.
5. **Control (fix 5).** All 40 stay. Headline: how many had a nonpassing end, a candidate, and a differing candidate. "False second answer" goes.
6. **Cut 1 is taken, cuts 2 and 3 are not (fix 6).** Every case is settled at 1, 2, 5, 10 and 20. Cases with no settled candidate group at 20 go on to all 200,
   passing edges included; a differing pair stops as unresolved. The list is frozen and committed before the truth is read. The ten blocks go.
   Budgets above 20 are read as the policy "stop at 20 with a candidate, else go on". Reading 7 is Codex's version.
7. **Cost:** about 35 core-hours; Codex's figures for the cut and its ranges replace the plan's. Time each arm and the extension apart.
8. **Tests before the freeze:** Codex's five cases for the cut, and a stop and relaunch between the first 20 and the extension.

## One small addition, development seeds only

Most of E2's stuck ends (17,078 of 20,600) stopped because no step lowered the misfit, and the default's last stage took no step from 467 of 504 development ends.
Yet the family refit goes down from beside them. So: **are those ends stationary in the default method's own unknowns, or did its step control stall?**
On the stored development ends, form the derivative in the default's moving harmonics plus log permittivity, and report the predicted drop of S beside the activity's
own stationarity limit, and whether a small step along the predicted direction does lower S. One derivative and a few solves an end.

- It is a description in the plan's development section. It gates nothing, starts no labelled refit and changes nothing under `solvers/`.
- If the default's curve handling makes the question ill-posed, or it needs more than a small script, say so and leave it out.

## Order

Revised plan to me (Codex need not see it again before the code); code by `builder-opus` in a fresh session; dry run; freeze commit; Codex's code review; my go; one launch.

## Second look, on the revised plan `7d8a45c1a`

**The plan is accepted as revised.** All eight points are in. The two additions of `investigator-fable` stand: the 9-number family is triggered at the
pools of 1, 20 and 200, and the wrong-return warning is reading 3b.

- **My guess was wrong.** I asked whether the default's step control stalls early. At 431 of 455 MANY and 175 of 214 MIDDLE development ends it does not:
  the default has no descent left in its own seven moves and log permittivity, while the family's moves still predict a drop at the same outlines. I recounted both from the records.
- It stays a description on development seeds. Whether giving the default more or other moves would free it is a question about the default method, outside this activity.
- Still wanted before my go: the code with its tests, the dry run's cost, the freeze commit, and Codex's code review.

## Third look, on the code at freeze commit `e63f2a400`

[Codex's code review](review_code_codex.md) (`6585744b3`): fix before launch. **Both must-fix items and both reporting details are accepted.**
I ran the 68 tests: all pass. I read `report.py`'s `gather` and `summarise`: they do choose groups, budgets and populations, as Codex says.

1. **Pinned readings.** Every selection, score and count moves into pinned code, which writes the numeric report from the committed tables and the reference files.
   `report.py` keeps wording, layout and plots. Tests: a changed calculation is refused; a change of wording leaves the numbers identical.
2. **Failed calls** by E2's `rule.failed_calls`, for the stored fits and for default again; fits with lost counts apart; the attempt rows show final and fine failures.
   Tests: one fine failure, and both together. MANY seed 4 start 17 gives three.
3. **The attempt row of a retry** uses the last pool in `held`. **The truth checks' solves** are a separate report cost, in no method's cost.

- **No development fit is run again for this.** Show on the dry run's stored records that the numeric report is unchanged except for the failed calls and items 3.
- **Cost:** the measured 40 core-hours, up to about 80 if every case goes on, is accepted. No stop on time.
- **Default again on MIDDLE** passes in 50 of 252 development ends, 5 of 12 cases; Codex confirms it. The arm stays as it is.
- Then a new freeze commit, and Codex's second look at these changes only. **On its go, and with the user's "go" of 25 December, I give the launch.**

## Go

25 December 2026, 22:50 UTC. **Go for one launch on the 103 stuck and 40 control cases**, at freeze commit `8bd40f1dd`, code `e9f4fe163`.
The user's word: "go", twice on 25 December: to planning the refit, and to carrying on through the practice run and Codex's review.

- Codex: go at `1afce4e32`, all four items closed. My checks: 82 tests pass; the recount differs from the dry run's `report.json` only in the failed calls
  (9 to 11), times, provenance and new keys; the digests on disk are `ebf2591c6ba4` and `5f447bc72c94`, as frozen.
- Fresh run folder, from the repository root, nice 10, workers by plan 02's rule, at most 20. One launch; "already running, do not relaunch"; no stop on time.
- While it runs nobody changes a pinned path. Under 4 GB of free disk: tell me, delete nothing.
- After it: commit the tables, then `numbers`, then `report`, then `results.md`, then Codex's review of the results.
