# Coordinator's decision on the plan review of activity 02 (E2)

23 December 2026. Review: [review_plan_codex.md](review_plan_codex.md) at `f1f8cd615`, verdict hold, on
[plan](plan.md) `dafe33985`. **All four must-fix items are accepted**, as below. No test-seed fit yet.

## 1. Missed: the strict meaning first, after a rate check

- **Strict Missed:** MANY; no two of the 200 starts' passing ends differ; start 0's end is returned and
  valid, fails the check, and its area differs by 1.3 or more from the passing end with the lowest M.
- **"Default failed, search passed"** is the broader group of the present plan. It gets that name and
  its own rows: strict, valid with an agreeing area, invalid end state, exception.
- **What the development records show** (my count, seeds 1, 2, 3, 11, 16 on MANY): 19 to 53 of about 200
  starts end valid, failing, at another area. So such misses exist. But start 0 is none of them: it
  passes in three seeds and leaves the material range in two.
- **Rate check now, on development seeds only (20 to 99):** start 0 on MANY; where it ends valid and
  fails, the first 20 drawn starts too. Report how many cases look strictly missed, stuck, or agreeing
  in area. Add the six valid, failing defaults of seeds 0 to 19 the same way.
- **Then:** if the rate gives 20 strict cases within 600 seeds, the pass line reads the strict group,
  and the scheduling and the selection both use it. If not, send me the rate before changing the plan:
  which group the line reads is then a change to the user's test, and I take it to them.

## 2. Births: the user's word is pending

- Do not build them yet. The plan says plainly that the rule has no births and that E2 answers the
  question for one body.
- **Part A does not depend on the answer.** If the user wants a scored one-against-two decision,
  independent two-body attempts are added to the label searches of the same cases, and the labels are
  made again, before Part B. State this in the plan now.
- So **the launcher must stop after Part A**; Parts B and C start by their own command. My go for Part A
  can come before the user's answer; my go for Parts B and C cannot.

## 3. Part C becomes the permittivity question

- Hold the rival's permittivity and let the area move freely. This is the question of the user's report
  ("Hold the rival's permittivity at its wrong value and let everything else adapt") and of the toy.
- **Rival for Part C:** the passing end with the lowest M whose contrast (permittivity minus 4) differs
  from object 1's by a factor of 1.3 or more. Drop the filter on the area side; report the area change.
- Call it the permittivity gap, never the area gap. Delete "can only give a smaller gap". Parts A and B
  stay about area.
- Single and shared searches use the same hold, the unchanged rival included. "Lowest known" stays as a
  separate, descriptive number: those ends have other permittivities.
- The threefold count reads G; the excess is second. Report the eligible cases, no rival, incomplete
  searches, exceptions, zero-step refits and the denominator. A refit that raised does not count as one
  of the six starts.

## 4. Costs

- Count the check at twice the resolution (factorisations, right-hand sides, time) and the solve for the
  weak-scatterer start. Set the three prices after that.
- Start 0 is sunk for every policy, so "the full search" costs its other 199 starts. Keep start 0 in the
  work actually done.
- Report data generation, Part C's scoring solves and the truth scoring on their own lines. Work that is
  unknown after an exception is flagged, not counted as zero.
- Count numerical failures, invalid end states and failed fine checks apart. An end that is valid and
  passes at both resolutions is eligible, whatever its stop reason. An infrastructure error is run
  again, never labelled.

## The other points

- **Middle group: accepted for good**, seeds 100 to 139, without selection. Split by the right answer:
  "measure more" on one side; on the other the exact three-way answer. Pass a side at the ceiling of 80%.
  Fewer than 8 cases on a side: counts only, no overall middle pass. Show the three-way table, the stuck
  count and the reading without stuck cases. Add the calculation to `report.py`, with a test.
- **Data check: keep** the 95% point of N as a declared tolerance; no parameter count. Say that eta comes
  from the clean simulated signal. In the table without verdict, use identical cases and also show how
  start 0's pass and the right answer change.
- **If the user's line passes**, use the review's wording: layout and the default check alone answered
  every selected case at lower cost. Say that a wrong "stop" adds no penalty in this price rule. Also
  report how often the budget holds a passing fit, how often it finds a differing one, and how often the
  finite changes alter the answer.
- Delete "No restart can". Call the unseen-minima estimate a heuristic on area classes.
- **Your 12 choices:** 1, 2, 4 to 7 and 10 to 12 accepted. Choice 3 is replaced by item 1, choice 8 is
  accepted with item 4's counts, choice 9 is replaced by item 3.
- Correct the run budget with the review's timings and the dry run. Add the exact commands.

## Order

1. Rate check (development seeds) and the code changes, at the same time.
2. The revised plan, pushed. I check it against this list, then give the go for Part A.

## After the rate check (23 December, 14:30 UTC)

Rate check: `results/active_sensing/2026-12-23_check_strict_missed_rate/rate.json` (`e631c0bce`). On MANY,
development seeds 0 to 99, 4 look strictly missed; 24 look stuck, 3 agree in area, 18 defaults end
invalid, 51 pass. It used 20 drawn starts a case, not 200, so it is an estimate.

- **The pass line reads the strict group**, as item 1 says.
- **The seed limit is 1,200**, up from 600, for every group, fixed before any test seed. I recounted the
  chance of 20 strict cases: at a 4% rate 0.83 with 600 seeds and above 0.99 with 1,200; at 2%, 0.02 and
  0.82. The other rules stay: seed order, blocks open only while a group is short, 200 starts a case.
- A group still short at 1,200 is reported as short, and the line is not read as passed.
- The stuck share is a main read-out: how often no start of 200 passes, on all MANY cases searched, with
  the number of cases and how they were chosen.
- **Machine:** another user is running jobs again. Launch at `nice -n 10`, with a worker count that leaves
  them their cores, under the memory guard. No stop on time.

## The revised plan, checked

The revised plan `2c84e2c3b` was read against this decision: every item is in it. I also read
`checks.py`, `label.py` and `launch.sh`: the strict label, the scheduling and the stop after Part A are
as the plan says. **The plan is accepted**, choice 13 included (20 cases whose default is invalid or has
no check), and so are the rules for infrastructure errors, for refits that raised, and for workers.

**The go for Part A follows when three things are done:**
1. The default of 10 blocks (1,200 seeds) is pushed; `label.py` still says 5 blocks and "600 seeds".
2. The short dry run of the new Part A on development seeds has ended, labels collected.
3. `reviewer-codex` has checked Part A's code only (labels, scheduling, pool, launcher) with no must-fix.

## Decision on the check of Part A's code

Check: [review_part_a_code_codex.md](review_part_a_code_codex.md) at `61e30c183`, verdict fix. The strict
label and the first 20 Missed and Ambiguous agree with the plan. **All four must-fix items are accepted**,
item 3 with one change.

1. **Errors.** Save only known numerical failures, by a named list. Recognise resource failures in every
   form the review shows (raised, wrapped, in the returned traceback) and try them again. **An unknown
   exception is never a label and does not stop the night:** after the retries, park that fit in its own
   error file, go on with all others, and end with a failure code that names the parked fits. Collection
   refuses while a searched case has one.
2. **MIDDLE:** start 0 first, the other starts when its record exists, also after a relaunch.
3. **Fixed samples:** control and "not valid" stop at exactly 20, across blocks. **Completion: two things,
   kept apart.** The pass line needs Missed and Ambiguous complete, nothing else. Every group's own state,
   MIDDLE included, is reported beside it. A short control or "not valid" group is reported as short and
   does not void the user's line.
4. **Work counts:** count the calls that completed, flag the failed call as unknown, keep the weak solve
   once start 0 is made, and record its time.

Also: an exclusive lock held through the workers, in place of the process check alone. After a killed
worker the launcher waits a minute and goes on by itself, at most twice; then it ends with an error.

**Before the go:** a test for each item; the Part A dry run repeated on the fixed code, with one stop and
relaunch in it; then a short second look by `reviewer-codex` at the fixes only.

## A bound on one fit

The dry runs found a fit that does not end (seed 1, MANY, start 1: over 20 minutes; its outline nearly
touches itself). **Part A needs a bound on one fit**, chosen on development seeds before the go:

- **It must be deterministic**: a cap on the log series or on counted work, not a time limit, so that no
  end depends on the machine's load. The 1,800 s limit stays off.
- **It must not change good fits**: high enough that no passing end of the development searches is lost
  or altered. Show the count, on all layouts. A cap at 1,024 fails this, and 7 of 355 passing FEW ends
  need more than 4,096 terms.
- **A fit that meets it keeps its last accepted state**, which is checked like any other end: it may pass,
  fail or be invalid. It is flagged, and its numbers are reported per group.
- The same bound holds for the label starts, the rule's starts, the finite changes and Part C.
- Nothing under `solvers/` changes without my approval.

`investigator-fable` proposes the number with its evidence; I confirm it. Choice 2 of the plan changes then.

## The bound: a budget on the series terms of one fit

Evidence so far: `results/active_sensing/2026-12-23_measure_the_longest_series/` and
`experiments/tell_missed_from_ambiguous/series_cap.py` (`b666745f9`), as `investigator-fable` reported it.
A cap on one series ends two good fits, because a single trial outline of 176,120 or 242,045 terms is
stepped back from. A runaway fit is many long outlines in a row. **So option B is approved:** a budget on
the terms of all series of one fit, added up.

- **No solver function is replaced at run time.** `fit_line` already gives the solver its own
  `forward_solve`, and each prediction reports `diagnostics['log_degree']`. Count there, once per new
  outline. Before a solve on a new outline, set `context.settings` to a copy whose `max_log_degree` is what
  is left of the budget; put the old settings back after the solve, also when it raises.
- I tried this on five development fits (seeds 0, 1 and 3, all three layouts): the sum equals that of a
  hook on the series routine in all five, over 5 to 188 outlines, and a small budget ended its fit by the
  solver's own cap error. Test it against the hook in the suite too.
- **The number:** the smallest whole million that is at least four times the largest sum of any passing
  development fit, on all layouts. That is 4 million if the largest stays at or below 1 million. By this
  rule it needs no second yes; send me the largest sum and the number.
- A fit that meets the budget is a known end, not an unknown exception: last accepted state, checked like
  any other, flagged. Keep every fit's sum in its record. Misfits, predictions and checks never count.
- The same budget holds in Parts A, B and C. Choice 2 of the plan changes accordingly.

**The number is 4,000,000, confirmed.** My rule above contradicted itself: four times the largest sum
gives 3 million, while its example said 4 million. I keep 4 million, chosen before any test seed. I
recounted the evidence (`results/active_sensing/2026-12-23_add_up_the_series_terms/`): all 2,629 passing
development fits end in the same state and misfit; largest sums FEW 744,554, MIDDLE 581,972, MANY 346,874;
none above 1 million. I read the budget in `line_fit.py` at `a01453d8a`: it is as decided above.

## Decision on the second look at Part A's code

Second look: [review_part_a_code_codex.md](review_part_a_code_codex.md) at `897c25d7d`, on `a01453d8a`. The
scheduling, the lock, the continuations and the budget passed. **Both must-fix items are accepted:**

1. **Errors kept inside a stage:** check the traceback of every entry in the stages' `physics_failures`,
   not only the outcome EXCEPTION. A resource or unknown error there is raised, so that the pool retries
   and parks it. The ordinary series refusal stays a known end. Test a wrapped MemoryError, a wrapped
   KeyError and a series refusal, each as a returned stage failure.
2. **Work inside a fit:** the per-stage field counts charged attempts, so name it that. Carry the failed
   evaluations and derivatives into the record and flag their work as unknown, except a refusal by the
   series budget, which costs no factorisation.

**What closes it:** the tests above, and a repeat of some saved development fits that end in the same state
and misfit. The dry run on `a01453d8a` counts for the scheduling, the stop and the relaunch; repeat only a
small one (one or two cases) on the new freeze. I check this change myself; no third review.

**Checked at `789c5e96c`:** both items are done as decided. I read the whole change (three code files and
their test) and ran the tests of the checks, the labels and the fit: 101 pass. The go for Part A now waits
for the repeated development fits, the two small dry runs on this commit, and the plan's commit.

## Go for Part A

23 December 2026. **Go for Part A, and for Part A only**, on the freeze `789c5e96c` with the plan `1041a1f50`:
one launch, up to 1,200 test seeds, `nice -n 10`, workers by the plan's rule. Every condition is met: 29
saved fits repeat exactly, seed 93 is labelled Missed end to end, the replay of 4,015 fits supports the
budget, and Part A's files have not changed since the freeze.

- **Our own load counts too:** the dry run of Parts B and C ends, or is stopped, before the launch.
- **Disk:** 11 GB free on a disk that is 99% full. Part A needs about 0.4 GB at 99,000 fits. Look at the
  free space with each progress check; tell me below 4 GB. Nobody deletes files to make room.
- **Unknown work, for the cost test in Part B:** a failed solve costs at most one factorisation. So give
  the total with every flagged call at zero and at one factorisation, and say if the cost test changes.
- Parts B and C wait for my second go, which needs the labels and the user's word on births.

## Part A's labels checked, and a larger middle group

24 December 2026. Part A ended at 04:42 UTC with exit 0 (46,729 fits, none parked), committed at `3e4a07fcd`.
**Labels accepted.** My own script relabelled all 231 searched cases from `fits.csv.gz`: every label agrees,
and so do the first 20 Missed and the first 20 Ambiguous of the pass line.

**The middle group goes from 40 to 80 seeds (100 to 179), 200 starts each, no selection.** It has 6 ambiguous
cases, and its reading needs 8 on each side, so as it stands the only group that tests the rule beyond the
trace count gives no reading. This change is made **after seeing the labels**, and the results say so. It is
made before any fit of the rule on a test seed (no `rule/` folder exists), so it cannot favour the rule.

- All 80 are read, whatever the added 40 give. No further extension: under 8 again means counts only.
- The reading of the first 40 alone is shown beside it. The limits of the reading do not change.
- The user's pass line does not change: its cases, prices and limits stay as they are.
- Same run folder and frozen code. The run refuses other sizes, so keep `part_a.json` as
  `part_a_middle_40.json` and change only `middle` to 80. Check first that no other group opens a new case.
  If this needs a change in a frozen file, stop and tell me.
- After it: the 231 old labels and the pass line must be unchanged in the new `labels.json`.

**To report in the results:**
- Stuck share of the searched MANY defaults that end valid and fail: 80 of 121. Not a share of all seeds.
- Eight of the 20 Missed cases have 8 or fewer passing starts of 200 (one has a single one). "Unique" is weak
  there, and the rule can be right without finding a passing end. Say how often it found one.
- The largest series sum of a passing fit is 2.8 million, not 0.74 million as in development. So a fit cut
  at 4 million could have passed: list the cases with a cut fit, and which labels one more pass could change.
- Unknown work: 11% of fits, against 6% in development. The bounds at zero and one factorisation cover it.

Parts B and C still wait for my second go, which needs the user's word on births.

### The fits cut by the series budget: go for a repeat beside the labels

24 December 2026. Fable's proposal, **accepted**: repeat only the fits that met the budget (19 of 46,729, none
passing) with 16 million terms, in a separate folder.

- Every cut fit is repeated, those of the 40 added middle cases included. None is chosen by its case.
- Same code and settings but for the budget; the budget is set from a script outside Part A's files.
- Each repeat must pass through the state where the first run was cut, or the difference is explained.
- It **changes no label, no pass-line case and no price**. The results give, under "label doubts", how many
  pass and which labels would differ. A fit cut again at 16 million stays unknown and is named.
- At most 20 workers in all with the middle group's extension, at nice 10. No stop on time.
- Parts B and C keep the 4 million budget, as planned.

### The larger middle group checked

24 December 2026. The extension ended at 07:01 UTC with exit 0, committed at `7c83ebfbc`. **Accepted.** All 760
old cases, the pass line and the price are the same in the new `labels.json`; my script relabelled all 271
searched cases from the raw fits and every label agrees. The 80 middle cases: 49 unique, 15 ambiguous, 16 stuck.
Right answers: 15 measure more, 37 compute more, 28 stop. Both sides have 8 or more, so the group can be read.

### The repeat of the cut fits checked

24 December 2026. Ended 07:42 UTC (`573f7a1e2`). **Accepted.** I read the 22 records: they are the 22 cut fits,
none passes, and the nearest misses the limit by a factor of 8.6. No label differs, so the 4 million budget
raises no label doubt. **The second go for Parts B and C now waits only for the user's word on births.**

## Go for Parts B and C

24 December 2026. **The user's word on births.** Asked: "Shall I start the final part of E2 with one body only,
without look-ahead births?" The user: **"ok"**. So E2 covers one body and reads "ambiguous" from area alone; the
results say that look-ahead births and "one body against two" were left out, and that two bodies were not tested.

**Go for Parts B and C**, on the package at `9bd5f4357` and the labels at `7c83ebfbc`: one launch in the same run
folder (`launch.sh 2026-12-23 <workers> bc`), nice 10, workers by the plan's rule, no stop on time.

- `9bd5f4357` checked: only the report and the summary change, Part A's files are as frozen, 22 rule tests pass.
- The pass line, prices, budgets and readings are as in the plan. Nothing is tuned after the first answer is seen.
- Below 4 GB of free disk: tell me; delete nothing.
- After it: commit the results, the report, `results.md`. Then Codex reviews the results.

### The answers of Parts B and C checked

24 December 2026. Ended 20:14 UTC, every step exit 0, `dabd009e2`. I recomputed Part B from `rule_fits.csv.gz` with
my own script: **all 813 answers and all 813 costs agree.** (In 159 rows the table's seven digits tie two starts at the
same misfit; with the state the run chose, the costs agree exactly. The answers agree either way.) Part C not recomputed.

- **The user's line at 20 starts passes:** 20 of 20 Missed, 18 of 20 Ambiguous; 3.854 million factorisations against
  4.404 (always compute) and 4.805 (always measure).
- **The trace count does as well or better there:** 20 and 20, at 3.337 million, with no search.
- **The middle group's reading fails:** 8 of the 15 ambiguous cases, 12 needed. All 65 others are right.

**For `results.md`, both stand side by side in the first lines:** the line passes, and the group that the trace count
cannot settle fails. The rule never called a unique or stuck middle case ambiguous; it misses ambiguity. No cause is
claimed. A look at the seven missed cases is allowed, marked as made after the run.
