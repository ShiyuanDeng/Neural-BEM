# Third brief for builder-opus: the fixes after Codex's code review

25 December 2026, `investigator-fable`. Read first:
[the code review](01_weigh_answers_and_measure_local_spread/review_code_codex.md) (`8ab8ed81d`, "fix") and the coordinator's
"Third decision" at the end of [its decisions](01_weigh_answers_and_measure_local_spread/decision_plan_coordinator.md) (`62e07c9fc`).
**All five items are accepted, with one addition by the coordinator.** The plan stays the specification; nothing in it changes but what this brief names.

**Rules as before:** development seeds only; no labelled case; E2's package and `solvers/` unchanged; commit and push by path; a test for each fix; tell me the commit when all is done.
**One rule for the whole brief: every class, row and flag is decided in memory at full precision and saved. The report counts what was saved and never decides again from packed numbers.**

## 1. The report with a pair

- `heavier_is_nearer` is a Python boolean. Test the real write of `summary.json` and `summary.md` with a pair in the tables.
- **Equal weights are counted apart:** "heavier is nearer in a of b, c pairs with equal weights apart".
- The truth comparison uses **saved pair names and full-precision weights**: `read_pool` saves, for each density and resolution, the pair behind w2 (the two first members, the heavier first, and whether the weights are equal).
  `report.py` never recomputes "differ" from packed areas.

## 2. "No pair" only from a complete pool

- **Step 4's classes, saved by `read_pool` for each density and resolution:**
  a pair found with w2 above 0.05; above 0.01 up to 0.05; equal to 0.01; below 0.01 (a side with weight 0 belongs here);
  no pair, pool complete; **no pair found, pool partial** (also when it has no candidate); no supported answer; empty.
- **The table gives both cumulative counts:** above 0.05, and above 0.01 (which includes the first). Then equal to 0.01, below 0.01, no pair in a complete pool, no pair found in a partial pool, no supported answer, empty.
  Beside the pair classes: how many of them are in partial pools, marked conditional.
- A partial pool without a pair is never counted as "no pair".
- **Infinite odds:** where a second group exists and has weight 0, save that the odds are infinite; `log_odds` is empty only where there is no second group. The table prints "infinite".
- The same rule for the other limits: the width at 0.262 or more, trusted, the support flag. Decide before packing, save the answer.

## 3. Inputs and the freeze, checked before any task

One function, called by every part before it schedules anything, and again on every relaunch. It stops the part with a clear message.

- **E2's records are complete and unchanged.**
  - Every case folder that is read (`cases/` and `rule/`) has the digest of E2's committed `local_records.sha256`. With test seeds that file is required; in a development run it is checked where it exists.
  - Every searched case has its full set of label starts, indices 0 to the count in `labels.json`, none absent. `Run.label_names` must not go through a reader that skips absent files without this check.
  - The passing names of each case equal those of E2's committed tables: `fits.csv.gz` for the label starts, `rule_fits.csv.gz` for the rule's other ends.
- **A read-only loader.** `refit.open_case` loads `case.json` itself, with the same three checks as `label.prepare` (seed, traces, settings), and never calls a function that can make a case or write.
- **Check D's list, before the first refit:** the list in the run folder is the one the rule gives (today's check, moved to the front). With test seeds its SHA-256 must also be the frozen one,
  `e6cb67e7032e0bfb303fed0a17feec02ba17afa87fac493195546983a905f5dd` (`results/shape_uncertainty/2026-12-25_freeze/d_list.json`), kept as a constant in the code.
- **The code is pinned in the manifest.** `run.json` stores a digest of the code that the parts import and the digest of the list. Each part and each relaunch compares both and refuses a difference.
  The code: `experiments/quantify_shape_uncertainty/`, `experiments/tell_missed_from_ambiguous/`, `experiments/fit_space_time_shapes/parallel.py`, `solvers/bem_inverse/`.
  The check for uncommitted code covers the same paths. A commit that touches none of them passes.

## 4. A retry after a failed local check, and what a local check must hold

**Settling a pool is done in rounds, by one pure function of records.** It returns what it still needs, so the part can run those tasks and call it again.

1. Start: each passing end counts with its first refit, as now (`counts`).
2. A round: group the current candidates (order and rule unchanged). **Every first member needs its local check.** If one is missing, the function names the missing checks and stops there.
3. For each group whose first member is no minimum: every member is affected.
   - A member whose first refit left an allowed start untried gets **a retry from that start**. If the retry is missing, the function names it and stops.
   - If the retry ends in a candidate, the member goes on with the retry's end. Else the member is "no minimum", with the check's reason and the retry's outcome beside it.
   - A member without an untried allowed start is "no minimum" with the check's reason.
4. If a group failed, go to 2 with the new set of candidates. Else the pool is settled.

- **A retry is stored apart from the first refit,** one record an end, since it is the same whoever asks. The first refit's line is never rewritten.
- **A pool reads a retry, and pays for it, only when its own rounds asked for it.** The same end can count with its first refit in one pool and with its retry in another.
  A check is known by the end's name and the start it was refitted from; a pool pays for every check and retry its rounds used, once.
- The label pools, the rule's pools at each budget and D's pools all settle this way. The part runs rounds until no pool needs anything. `read_pool` refuses a pool that is not settled.
- **Kept for every end:** both attempts, which one counts in which pool, and why the other was rejected. `refits.csv.gz` shows a retry as its own line with the pools that asked for it. `work.json` has the retries as their own part.

**A local check says "minimum" only if all of this holds, at both resolutions:**
S and J are finite; no column of J is zero; the weakest singular value of J with unit columns is above 1e-4; the predicted drop is at most 1e-6. And the small steps do not descend.
Each failure has its own reason. **A known numerical failure at the centre, at the fit's resolution too, is a failed check with its reason, not a raised error.** Memory, file and unknown errors still propagate.

**Weights never hide a numerical failure.** `weigh` splits the likelihood part from the density part. A likelihood part that is not finite, or a determinant that is not positive, raises: settling must have removed that candidate.
Only the density may give weight 0.

## 5. The same pools in every comparison

- **U2's "trusted" is the pool's trust,** the one U1 uses (every candidate of the pool trusted), carried in the spread record. Not the best member's flags alone.
- **The rule's tables at each budget:** both scores (against E2's labels; against the weighted reference), each with and without the fallback rows, each for all pools and for trusted pools.
  Trusted means: the pool has candidates and all are trusted. Empty pools are left out of the trusted tables and counted beside them.
- **Changes between densities and resolutions** are counted on one common set: rows that rest on weights and have a supported answer under all three densities. Beside it: the counts of fallback, empty and unsupported rows.
- **Failed calls and unknown work, as E2 prices them.** Use E2's `failed_at_one` and `unknown_work` for the policy with weights as for the others, also on fallback rows:
  the new work's failed calls go into `own_failed` once, the records with failed calls into `own_unknown`, and the continued search is paid where E2's `pays_for_the_search` says so. Test that no failed call is added twice.

## 6. Codex's notes on the readings

- **14:** the summary shows how many candidates had no small step available at all, apart from those where the centre itself failed.
- **19:** the two gaps are labelled: a candidate against the lowest S among the candidates at that resolution; a stored end against the best candidate's first member.
  `refits.csv.gz` gets the three gaps of each end at both resolutions, in the label pool or else the first pool that holds the end.

## 7. The coordinator's addition: a chain test on planted records

**One test that goes from planted records through `tables` and `report` to the written `summary.json` and `summary.md`, and checks the counts that come out.** No solve.
- A small run of E2 in a temporary folder, written with E2's own functions so that its answers reproduce, and our records planted beside it.
- **The label pools hold every row:** row 1 complete and partial; row 2 complete and partial; rows 3, 4 and 5; an empty pool; a pool without support under the simulation's density.
- Also in it: one pool whose first member fails its local check and is settled by a planted retry; a pair with equal weights; a pair with one side outside the simulation's support (infinite odds); a rule pool that falls back.
- It asserts the counts of rows, of step 4's classes (both cumulative counts), of the bases of the rule's answers, the "heavier is nearer" line, and that both files are written and load.

## Then

1. All tests of the package pass (tell me the count).
2. **The dry run again, from the start,** in a new folder `results/shape_uncertainty/2026-12-25_dry_run_2_throwaway/` on the same E2 inputs (the pin refuses the old folder, as it should).
   Commit its summary, tables and `cost.json` as before. Say what changed against the first dry run, number by number.
3. Send me the commit, the test count, and a list of what you changed, by item of this brief. Then change nothing without my word.

**Where this brief is open, choose the simplest reading and tell me which.** Names of files, fields and functions are yours.
