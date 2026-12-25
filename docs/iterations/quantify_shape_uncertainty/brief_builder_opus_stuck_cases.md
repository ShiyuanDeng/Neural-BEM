# Brief for `builder-opus`: the run of the stuck-case refit (activity 02, first part of U4)

Written 25 December 2026 by `investigator-fable` (`wE:p1`). You are `builder-opus`, Claude Opus, in pane `wE:p2`, a fresh session.
You report to me, not to the coordinator: `herdr agent prompt investigator-fable "builder-opus: ..."`.

## What this is

E2 left 103 cases in which none of 200 starts of the default fit passed the data check. The run refits their stored ends in family A and says which cases it reaches, whether the object is recovered, and at what cost.
**The plan is accepted. You write the code of the run, with tests, and run the dry run on development cases. You start nothing on a labelled case.**

Read first, in this order:
1. `AGENTS.md`, `handoffs/README.md`, your last note `handoffs/builder-opus/2026-12-25T1440Z_5df7d781-6fb8-43b7-b8c9-6e8f4075c112.md`.
2. [The plan](02_refit_stuck_cases_in_the_fixed_family/plan.md), whole. "Definitions", Parts A to D, "Tests before the freeze" and "Code, commands and outputs" are your specification.
3. [Codex's review](02_refit_stuck_cases_in_the_fixed_family/review_plan_codex.md) and [the coordinator's decision](02_refit_stuck_cases_in_the_fixed_family/decision_plan_coordinator.md): the plan already holds them; read them for the reasons.
4. Your own package of activity 01, `experiments/quantify_shape_uncertainty/`: `parts.py`, `inputs.py`, `launch.sh` and `report.py` are the models for the new ones.
5. My check scripts in `experiments/refit_stuck_cases/development_checks/`: `refit_ends.py` has each method as one small task; `beside_truth.py` has the two errors.

## Hard limits

- **Development seeds only: seeds below 100.** Your code refuses a seed of 100 or more without `--test-seeds`, and always in a throwaway folder. No test, dry run or timing sets that flag.
  **Do not fit or refit anything under `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`.** Reading its committed tables (`labels.json`, `fits.csv.gz`) to build and test the lists is allowed.
- **Activity 01's package does not change, not one line.** Import it. If something cannot be done without a change there, stop and tell me.
- Nothing under `solvers/` changes. Nothing in `experiments/tell_missed_from_ambiguous/` changes.
- `experiments/refit_stuck_cases/development_checks/` is mine: read it, do not edit it. The rest of `experiments/refit_stuck_cases/` is yours.
- No Git branch or worktree. Stage by path only, your own files. Commit and push as you go.
- One thread a worker, `nice -n 10`, at most 8 workers for the dry run, the memory guard. Another user's jobs run on this machine.
- Free disk is 19 GB. Write small files. Under 4 GB, tell me at once and delete nothing.
- Keep a note in `handoffs/builder-opus/`, "Continues from" your last one.
- **If something in the plan or this brief cannot be done as written, or leaves a choice of definition open, ask me.** Do not choose.

## The task

A package under `experiments/refit_stuck_cases/` with the parts of the plan, tests, a launcher and a report. I read it whole.

### 1. Lists and inputs

- **The 103 stuck cases** from E2's `labels.json` (outcome "stuck"; 87 MANY, 16 MIDDLE), and **the 40 control cases**: the group "Found", and the first 20 "Middle and unique" cases in seed order whose start 0 passes. Test the counts against the plan's: 20,600 ends; 684 and 791 control ends that do not pass.
- **Sizes are parameters with the plan's defaults:** first step 20 starts, last start 200, budgets 1, 2, 5, 10, 20 and 40, 100, 200. A dry run uses smaller ones.
- **In a throwaway folder only**, the lists of cases may come from a JSON file instead of `labels.json`, and the reference pools of the control from another file than activity 01's committed `pools.json.gz`.
- **Before any task, on every part and relaunch** (plan, "Code, commands and outputs"): E2's digests, the 200 label starts of every case, the kinds of the ends against `fits.csv.gz`, the two lists against `labels.json`, the digest of the reference pools, the code pinned in `run.json`. Reuse `inputs.folder_digest` and what else fits.

### 2. The four methods, one small task each

One local JSON file a task, so that a relaunch goes on. Each line is shaped like `refit_end`'s, so that `pools.settle` reads it.

- **Main:** `refit.refit_end(case, record, F.A)`.
- **Cold:** the family's loop from the start circle in E2's record (`refit_ends.start_task` shows it). A circle that is not allowed is a line "no allowed start" with no work. It has one start, so a failed local check has no retry.
- **Default again:** E2's `many_starts.fit_start` with `begin` set to the stored end and E2's `label.SETTINGS`, written into our folder, never into E2's. A stored record without a state has no fit and counts as a start without a pass.
- **Smaller family:** `refit_end` in `(0, 1, -1)`. Check that `local_check` and `settle` hold there, on development seeds 35 and 55 (MANY), which have candidates.
- **The 9-number family:** `refit_ends.wider_task` shows it. Triggered and named by a pool, as Part C says. The point it starts from gets its local check in A; its end gets one in C.

### 3. Pools, outcomes and the list of cases that go on

- **A pool** is the lines of the first k starts of one case and one method. Settle each on its own with `pools.settle`, in rounds, as `parts.rounds` does. No weights, no `read_pool`.
- **Look through every attempt of a pool**: every entry of each line's `ends`, and the retries that this pool used. A passing state is an end whose `check` is E2's "passes".
  A stationary point above the limit is `refit.outcome` "minimum that fails the check" with the reason "S above the limit"; with the reason "fine check not available" it is "not checked".
- **The outcome of a case at a budget, its four flags and its returned candidate**: exactly the plan's table and bullets. Write them into the tables. No truth.
- **The list of cases that go on** is written once, by the part that settles step 1. If the file exists, that part compares and refuses a difference. Step 2 runs the listed cases only and refuses any other list.
- **The policy columns at 40, 100 and 200:** a stopped case carries its outcome, its returned candidate and its cost forward. Keep the two readings apart, as Part A says.
- **Work, two ways** (Part B): added, and from scratch. E2's work of a start is in its record: the fit, its fine check and the one solve of start 0. A local check counts once a task in the work done, and once for each pool that asks for it in the comparisons.
- **Time each part apart**: step 1, step 2, each arm, the control, the checks.

### 4. The control

One pool a case from its ends that do not pass, in A. Compare each candidate group with the one group of the reference pools: the ratio of areas, and the distance in that group's standard deviations. A differing candidate is 1.3 or more away in area.

### 5. The tables and the report

- **Committed tables, small and compressed:** one line an attempt of each method; the pools with groups, outcomes, flags, returned candidates and both costs; the list of cases that go on; the control's comparison; the 9-number family; the work and times of each part; a summary; the checksums of the local records.
- **The report is the only step that reads the truth.** It refuses to run unless the tables are committed. It holds:
  - the two errors and the ratios (`beside_truth.beside`; copy it into your package) for every item that "Definitions" lists;
  - shape recovered, recovered, wrong return, return at a differing area; the counts below 0.05, 0.10 and 0.23;
  - the references from the truth in A and in the smaller family, with their local checks, charged apart;
  - the paired counts of Part B for a valid pass, a checked candidate and recovery, at each budget, with both costs;
  - the gaps and the bins within each family; the control's headline; readings 1 to 7 as the plan words them;
  - by layout, with the ten cases whose truth fails the check and the 12 seeds stuck on both layouts marked.
  It writes one Markdown file with every table, and a few figures in the house style of activity 01's report.

### 6. The launcher

Like activity 01's `launch.sh`: detached, one launcher a folder, "already running, do not relaunch", the stop file, no stop on time, the code pinned. Parts in the plan's order.

### 7. Tests (pytest, fast)

- **The six tests of the plan's "Tests before the freeze".** They are the coordinator's condition for the freeze.
- The lists and counts of section 1; the guard on seeds; the input checks, each refusing what it should.
- Each case outcome and each flag on made-up records; the returned candidate with equal S; "not checked" is not "above the limit".
- The four methods on development ends, against my committed lines in `results/shape_uncertainty/2026-12-25_stuck_case_development_checks/` (S of the ends to 1e-6).
- The work adds up, both ways. The report refuses uncommitted tables and a labelled seed in a throwaway folder.

### 8. The dry run, on development cases

- **MANY:** the five cases without a pass in `results/active_sensing/2026-12-23_dry_run_series_budget_throwaway/` (seeds 0, 4, 8, 9, 12; 40 starts each). First step 20, last start 40. Its cases with passing ends serve the control, with the pools of your dry run of activity 01 as the reference.
- **MIDDLE:** my 24 cases in `results/shape_uncertainty/2026-12-25_stuck_case_development_checks/middle/` (21 starts each; 12 look stuck, 12 have a passing start). Choose sizes that fit 21 starts and tell me which.
- The whole chain, launcher and report included, in throwaway folders. **Then tell me the measured seconds and factorisations of each part**, and what they give for the 103 cases by the plan's counts.

## Not yours

- Any choice of definition, tolerance or reading. `results.md`. The freeze commit and the launch on the labelled cases: I do those after Codex's look at your code and the coordinator's go.

## When you report

Tell me **as soon as the four method tasks and one settled pool run** on a development case: what runs and what did not behave as the plan says.
Then, when all is done: commit and push by path, and one message with the commit, the tests, the dry run's numbers and every open point.
