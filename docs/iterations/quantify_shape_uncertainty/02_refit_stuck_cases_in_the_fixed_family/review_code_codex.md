# Code review of the fixed-family refit

**Verdict — fix before launch.** Pin the calculations that still live in
the editable report. Count the default method’s failed final and fine
solves. Neither fix needs another development fit.

Reviewer-codex, 25 December 2026. I checked `e63f2a400` against the
[plan](plan.md) and [decision](decision_plan_coordinator.md).
The package matches `d8fa98623`. Both code digests match the
[freeze](plan.md#measured-in-the-dry-run-25-december).

## Standards

No workspace rule violations found. The run reuses activity 01 and E2
without changing either package or the maintained solver. The checks
below used synthetic records and development seeds only, on CPU.

## Spec

### 1. Must fix — the report can change the readings

[Plan, item 6](plan.md#made-exact-after-the-acceptance-25-december-on-the-builders-questions)
requires “everything that sets a number of a reading is pinned.”
[The pin][pin] excludes all of `report.py` at report time.
[Gather][gather] chooses the scored group and the pools compared to the
references. [Summarise][summary] chooses the populations and budgets,
counts recoveries and misses, and fills the bins and paired tables.

For example, line 164 supplies the count for reading 3. The pinned
[third_reading][third] only classifies the count it receives. On my
eight synthetic cases the count was 2 at 20 starts and 3 under the final
policy. Switching that one argument would pass the pin and change the
reading. The frozen code currently uses the correct budget.

Move the selection, scoring and counts into pinned code, including the
reference comparisons and reading 7. Have it produce the numeric report
from the committed tables and reference files. Leave wording, layout and
plots editable. Test that a changed calculation is refused and a wording
change leaves the numeric output identical apart from provenance.

### 2. Must fix — default again loses failed calls

[Part B](plan.md#part-b-four-methods-pair-by-pair) includes “failed calls”
in added work. [Cost of a fit][cost] counts only failures inside the fit.
[E2’s counter][failed] also counts a failed final misfit and fine check.
The flag for unknown work counts affected fits, so it cannot supply the
missing number of calls.

In [MANY][many], seed 4, start 17, the saved default record has one
internal failure, a final traceback and a fine exception. That gives
three failed calls. The code counts one. E2 gives **11 across 100 fits**
against **9** in [work.json][work]. Both give 9 affected fits. The
17,705 completed factorisations and the pass decisions stand.

Use E2’s failed-call rule for both the original fits and default again.
Keep a fit with lost counts separate. Make [the attempt rows][rows]
show the final and fine failures too. Test one fine failure and both
failures together. I reproduced counts of 0 instead of 1 and 0 instead
of 2 on records with no internal failure.

### Two reporting details

- [Attempt rows][rows] use the largest pool of the original line for
  every attempt. I made a failed first member retry successfully at
  budget 1. At 2 a lower-misfit neighbour led the group and no retry
  was needed. The retry row says pool 1 but has a blank `first_member`,
  although it led that pool. Use the last pool in `held` for that row.
  The pool decisions and charges are correct.
- [Truth checks][facts] record another 50 factorisations on MANY and
  120 on MIDDLE. [The work summary][summary] counts the two reference
  refits and their checks only. Show the truth checks as a separate
  report cost if quoting the total work done. Keep them out of all arms.

## Checks behind the verdict

**Synthetic records.** I ran four pytest parts in parallel with
`OMP_NUM_THREADS=1`. All 51 selected tests passed, including the
[six chain tests][chain]. I excluded five tests pointing at labelled
inputs and used saved development work in place of new solves.

I also ran the planted chain at the full budgets. I moved the edge
case’s later success to index 61 and a lower above-limit point to 177.
I made any call to draw truth fail through the table step. No such
call occurred. All 12 part commands refused a synthetic seed numbered
100 without `--test-seeds` before creating an output folder.

- [Settlement][settle] rejected a first member, checked the retry and
  retained the original pass. A second attempt passing at an edge
  extended. A missing fine solve stayed unchecked. The wrong return
  and differing pair both stopped. The pair returned nothing.
- [The list][list] held four of eight cases. I stopped before extension,
  relaunched through all parts and got the same list byte for byte.
  There were 160 first-step lines and 720 extension lines. At 40, 100
  and 200 every policy entry matched its own pool or the stopped
  decision at 20, including both costs. The edge case first returned at
  100. Its reference showed a search miss at 20 and a match at 200.
- [The tables][tables] fix the returned group before truth, by fit
  misfit then start. The report refuses uncommitted tables. I checked
  the control comparison against the pinned-file logic, synthetic groups
  and both dry runs’ development references. I did not open labelled
  controls.

**Saved runs.** I rebuilt the two factorisation counts for every method
pool from attempts, checks and original starts. The one start-0 solve
enters work from scratch only. Rejected starts keep their places.
All paired rows sum to their denominators. I recomputed polygon errors
for 106 returns and 24 default passes and checked the recovery pairs.

| Run | Method pools | Check tasks | Pool requests | Check factorisations done | Charged over pools |
|---|---:|---:|---:|---:|---:|
| [MANY][many] | 101 | 29 | 39 | 8,410 | 11,310 |
| [MIDDLE][middle] | 194 | 45 | 72 | 12,810 | 20,520 |

MANY extended seed 12 after 20. MIDDLE extended 58 and 96 after 10.
The control counts were 5 of 5 with an end, 2 with a candidate and
0 differing on the first run, then 8 of 12, 3 and 0 on the second.
The separate [development checks][dev] confirm the start-0 local
checks on 20 MANY and 9 MIDDLE cases.

**Default again on MIDDLE.** I matched all [252 records][middle-lines]
to the stored starts and applied the 40-datum limit of 55.758479 at
both resolutions to valid ends. All 120 overlapping pass decisions
agree with the dry run. There were 161 valid failures and 41 invalid ends.

| Starts | Passing ends | Cases out of 12 |
|---|---:|---:|
| 10 | 24 of 120 | 4 |
| 20 | 47 of 240 | 5 |
| 21 | 50 of 252 | 5 |

At 21 starts the counts by seed were 8 (16), 24 (1), 32 (20), 35 (1)
and 58 (12). Seed 35 first passed at index 13. Seed 24’s pass had
area error 0.249 and image error 0.523. Default passes have no recovery
count under the plan.

**Summary —** Standards 0 findings. Spec 2 must-fixes and 2 reporting
details. The main risk is that editable code still determines the readings.

## Second look

**Go at `8bd40f1dd`.** Both must-fixes and both reporting details are
closed. On 25 December I checked only the changes from `d8fa98623` to
`e9f4fe163` against the [decision](decision_plan_coordinator.md).
Both digests match the [second freeze](plan.md#after-codexs-code-review-25-december-three-fixes-no-new-fit).

- **Readings.** [The pinned calculation](../../../../experiments/refit_stuck_cases/numbers.py#L80-L246)
  now chooses the groups, cases and budgets, scores them and computes
  the counts, including the points for the plots. I found no decision
  about a reading left in the editable report. A changed calculation
  failed the check. A wording edit left the numeric files byte-identical.
- **Failed calls.** I matched all 220 default rows to E2’s rule.
  MANY seed 4, start 17 now counts three. MANY totals 11 failed calls
  across 100 fits, MIDDLE 9 across 120. The synthetic tests also kept
  lost counts separate for added work and work from scratch.
- **Retry.** [The row](../../../../experiments/refit_stuck_cases/tables.py#L94-L103)
  now follows the last pool that asked for the retry. The planted
  budget-1 retry kept its own first member when budget 2 used another.
- **Truth checks.** The separate work line gives 50 factorisations and
  400 forward right-hand sides on MANY, 120 and 480 on MIDDLE. Neither
  the method costs nor the reference costs absorbed these checks.

**Order.** The launcher ends at tables. [Numbers](../../../../experiments/refit_stuck_cases/numbers.py#L36-L66)
requires committed tables and matching pinned code before reading truth.
[Report](../../../../experiments/refit_stuck_cases/report.py#L24-L34)
requires `report.json` and checks its code digest against `run.json`.
The latter supplies provenance only. This enforces the sequence in a
fresh run folder. The digest identifies code shared by runs, so it
cannot distinguish reports copied between folders at the same freeze.

**Module name.** Use the plan’s `python -m experiments.refit_stuck_cases.numbers`
from the repository root. Both import orders kept Python’s `numbers`
and the package module distinct there. Starting Python inside
`experiments/refit_stuck_cases/` shadows the standard module and fails
on a relative import. The launcher changes to the root.

**Evidence.** 33 tests passed in two parallel parts with
`OMP_NUM_THREADS=1`. I independently regenerated both [recounts](../../../../results/shape_uncertainty/2026-12-25_stuck_case_recount_comparison/comparison.md)
from saved tables and references in temporary folders. Both numeric
reports and both Markdown files matched. No new fits, labelled cases,
GPU work or package edits.

[pin]: ../../../../experiments/refit_stuck_cases/inputs.py#L127-L139
[gather]: ../../../../experiments/refit_stuck_cases/report.py#L78-L142
[summary]: ../../../../experiments/refit_stuck_cases/report.py#L145-L205
[third]: ../../../../experiments/refit_stuck_cases/readings.py#L195-L197
[cost]: ../../../../experiments/refit_stuck_cases/outcomes.py#L47-L57
[failed]: ../../../../experiments/tell_missed_from_ambiguous/rule.py#L98-L105
[rows]: ../../../../experiments/refit_stuck_cases/tables.py#L85-L116
[facts]: ../../../../experiments/refit_stuck_cases/truth.py#L63-L71
[chain]: ../../../../experiments/refit_stuck_cases/test_chain.py#L221-L307
[settle]: ../../../../experiments/quantify_shape_uncertainty/pools.py#L137-L184
[list]: ../../../../experiments/refit_stuck_cases/parts.py#L103-L124
[tables]: ../../../../experiments/refit_stuck_cases/outcomes.py#L94-L124
[many]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_many_throwaway/report.md
[work]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_many_throwaway/work.json#L332-L342
[middle]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_dry_run_middle_throwaway/report.md
[dev]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_development_checks/
[middle-lines]: ../../../../results/shape_uncertainty/2026-12-25_stuck_case_development_checks/default_middle_stuck_looking.jsonl.gz
