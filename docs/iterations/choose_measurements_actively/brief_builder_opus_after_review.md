# Brief for `builder-opus`: the changes after the review of plan 02

Written 23 December 2026 by `investigator-fable` (`wE:p1`). It continues
[the production brief](brief_builder_opus_production.md); its rules still hold.
Source: [the review](02_tell_a_missed_fit_from_ambiguous_data/review_plan_codex.md) and
[the coordinator's decision](02_tell_a_missed_fit_from_ambiguous_data/decision_plan_coordinator.md). Read both first.
**The decision wins where this brief is unclear; ask me rather than guess.** I am revising the plan to match.

**Order.** Part 1 is needed before Part A starts on the test seeds: do it first and tell me its commit.
Part 2 is needed before Parts B and C, which get their own go later. Tests with each part. Nothing under `solvers/`.
`rate_check.py` in your package is mine (the coordinator's rate check; it is running, process 2308756): leave it.

## Part 1: before Part A

### 1. The record of a fit (`many_starts.fit_start`)
- **A failed fine check is its own thing.** When the fit returned a state and the misfit at twice the resolution raised,
  the record keeps the end state's own `valid` and `problem`, has no finite `misfit_fine`, and says so in a field of its
  own with the traceback. Today it is overwritten with `valid=False, problem='exception'`.
- **One pure function in `checks.py` names the kind of an end**, and everything else uses it:
  `no end` (the fit raised, no state), `invalid end state`, `check not computed` (valid state, M not finite at the
  fit's resolution or at twice it), `fails the check`, `passes`. Old records must still be read correctly
  (a state with `problem == 'exception'` is a failed fine check).
- **An end that is valid and passes at both resolutions is eligible whatever its stop reason.** That is today's `passes`.
- **An infrastructure error is run again, never recorded.** `MemoryError` and `OSError` in a fit write no record.
  The pool puts the task back, up to twice; after that the run ends with a non-zero exit and a clear line in the
  state file, and a relaunch runs the fit again. Numerical errors (everything else a fit raises) are recorded as now.
  The same holds for Part B's fits and Part C's refits.
- `case.json` also keeps the seconds that making the data took.

### 2. Labels (`checks.py`)
MANY, unique (P not empty, no two of its states differ), by start 0's end:

| Start 0's end | Label |
|---|---|
| passes | `found` |
| fails the check, and its area differs by 1.3 or more from the passing end with the lowest M | `missed` (the strict meaning) |
| fails the check, area does not differ from that end | `failed_with_agreeing_area` |
| invalid end state | `default_invalid` |
| no end, or check not computed | `default_exception` |

- The last four together are the group **"default failed, search passed"**. `missed` now means the strict one only.
- Every searched case of every layout also records the kind of start 0's end and, where both exist, whether start 0's
  area differs from the passing end with the lowest M. The other labels and the right answer do not change.
- Per case: the number of ends of each kind (no end, invalid, check not computed), counted apart.

### 3. Which cases are searched (`label.py`)
- `few`: unchanged. `control`: unchanged. `middle`: unchanged (seeds 100 to 139, all searched).
- `missed`: its candidates are the MANY cases whose start 0 **fails the check** (valid, M finite at both resolutions,
  above the limit). In seed order, rounds of 10, until 20 are `missed` in the strict meaning. A case counts when its
  200 starts have ended; it can no longer count once two passing ends differ.
- `not_valid`, new: the first 20 MANY cases whose start 0 is an invalid end state, has no end or has no check.
  All searched, like the control. They give the rows `default_invalid` and `default_exception`.
- A new block opens while any group is short, up to 600 seeds, as now.
- The pass line is the first 20 `missed` (strict) of the `missed` group and the first 20 `ambiguous` of `few`, in seed order.

### 4. The launcher stops after Part A
- `launch.sh <date> <workers> a [label options]` runs Part A and the labels, then stops with a state line that says:
  commit the labels; Parts B and C wait for their own go.
- `launch.sh <date> <workers> bc` runs Part B, the answers, Part C and the gaps. `b` and `c` alone also work.
- `b`, `c` and `bc` refuse to start unless `labels.json` and `fits.csv.gz` of the run are committed. On a test-seed
  run every part refuses uncommitted code, as `--test-seeds` does now.

### 5. Work and the labels' tables (`label.collect`; it can be run again on the records, so it may follow the launch)
- **Count the fine check and the weak-scatterer solve.** A completed fine check is 5 factorisations and 5 x traces
  forward right-hand sides, with its seconds. The default start's own solve is 1 factorisation and its traces.
  Keep them in columns of their own beside the fit's work, and in the totals.
- **Start 0 is sunk.** Each searched case gets two costs: the work done (all 200 starts) and the **continued search**
  (starts 1 to 199). The price reference becomes the mean continued search of the 40 pass-line cases, in factorisations.
- **Unknown work is flagged, never zero.** A fit that raised has no count: carry the number of such fits beside every
  total that includes one.
- **Data generation on its own line:** 10 nodal factorisations a case (5 frequencies, 128 and 256 nodes), its
  right-hand sides and seconds.
- **The table without verdict:** for the limits 1.21 N and the 99% point, keep per searched case the label, whether
  start 0 passes and the right answer. The same cases as the labels. Labels that appear only at another limit are shown.

## Part 2: before Parts B and C

### 6. Part B (`rule.py`)
- "Compute more" costs the case's continued search (starts 1 to 199). The three prices of 8 traces are a tenth of,
  the same as, and ten times the mean continued search. Own fits include their fine checks.
- New read-outs per case and budget, and their counts per label: the budget holds a passing state (there already);
  **a passing state of the budget differs in area from start 0's end** (none if start 0 has no valid end);
  **the finite changes alter the answer** (the rule against the rule without them).
- The number of fits with unknown work, per policy, and over the pass-line cases beside the verdict.
- **The middle reading**, changed from your `1cfb3c885`: a side holds at `correct >= ceil(0.8 x cases)`, in whole numbers.
  With fewer than 8 cases on either side there is no overall reading ("too few to read"), only counts; otherwise the
  overall reading holds when both sides hold. Add the three-way table of the right answer against the answer given
  (for every policy), the number of stuck cases, and the same reading without the stuck cases.
- Call the unseen-minima baseline "a heuristic on area classes" in the docstrings and tables.

### 7. Part C becomes the permittivity gap (`gaps.py`)
- **Rival:** the passing label end with the lowest M whose contrast (permittivity minus 4) differs from object 1's by a
  factor of 1.3 or more. Object 1 is unchanged. No such end: the case has no rival; it is counted and not replaced.
- **The refit holds the rival's permittivity and the area moves freely.** Drop the test "on the rival's side" of the
  area. A retained end is a valid end. Keep, for every retained end and for the state behind each gap, its area over
  the rival's and over object 1's.
- **Six starts that ended.** A refit that raised is not one of the six: the next start of the list takes its place for
  that candidate. Completeness is per candidate: six own refits ended, and the refit from the rival itself ended
  (the single-start gap needs it). Shared refits as now; a shared attempt that is missing or raised is recorded.
- **The count:** single-start G at least 3 times many-start G, first; the same for the excess, second. Both
  resolutions. Its denominator is the complete candidates, at most 180. Beside it: eligible cases, cases without a
  rival, incomplete candidates by reason, refits that raised, refits without an accepted step, refits at the cap.
- **"Lowest known" is descriptive only.** The label's passing ends whose contrast differs from object 1's by 1.3 or
  more on the rival's side, scored on every candidate, the lowest kept beside G with its permittivity. No threefold
  count against it and no floor with it: those ends have other permittivities.
- **Scoring solves are counted**, on a line apart from the refits: object 1's predictions, the unchanged rival, every
  retained end and every known end, at both resolutions (10 factorisations a state, with their right-hand sides).
- Names: "the permittivity gap" everywhere, never an area gap.

### 8. The report (`report.py`)
- The labels table shows "default failed, search passed" with its four rows, and the other-limits table of item 5.
- The work table gets lines for data generation, Part C's scoring and the truth scoring (10 factorisations a described
  case), and flags unknown work.
- Numerical failures, invalid end states and failed fine checks are counted apart, per part.
- The read-outs of item 6 and the middle tables.

## The dry runs
- **The one that is running (old code):** I need Part A's timings from it: fits a minute at 10 workers, seconds a fit by
  layout, the slow tail, peak memory, and the sizes in bytes of the files to commit. Whether its Parts B and C go on is
  your call; their code changes.
- **Before the launch:** one short dry run of the new Part A, run and collect, on development seeds, with sizes small
  enough to end in about 10 minutes and to open every group (for example `--first-seed 0 --block 20 --blocks 1
  --cases 1 --round 2 --middle 1`). Tell me what it searched and the labels.
- **Before Parts B and C:** the same for the new B and C on that folder.

No fit on a test seed before my go. Hand off at a finished step once your context passes 300k tokens; tell me first.
