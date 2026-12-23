# Part A code review · 23 December 2026

**Fix before launch.** Reviewed the seven requested files through `a6ed6f532`
against [plan 02](plan.md) at `2c84e2c3b` and the [decision](decision_plan_coordinator.md).
The ten-block change is in `710a50c61`. The strict Missed test and the
first 20 Missed and Ambiguous selections agree with the plan.

## Must fix

1. **Keep infrastructure failures out of labels.**
   [The fit and fine check](../../../../experiments/tell_missed_from_ambiguous/many_starts.py#L70-L89)
   save every exception except MemoryError and OSError as a numerical result.
   A stub raising `RuntimeError("DefaultCPUAllocator: can't allocate memory ...")`
   wrote a permanent “no end”. Start 0 would enter the invalid or unchecked
   group. The same failure in the fine check becomes “check not computed”.

   [The runner check](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L177-L185)
   also misses wrapped errors. It returned normally on a supplied EXCEPTION
   detail of `MemoryError: foo\ninfo` because it took “info” as the type.
   Retry recognised resource failures, including wrapped ones. Only save
   known numerical failures. Stop on unknown exceptions before writing a
   record. Exercise the fit, fine check and returned traceback separately.

2. **Give each MIDDLE case one writer.**
   [Search.react](../../../../experiments/tell_missed_from_ambiguous/label.py#L222-L235)
   queues every MIDDLE start immediately. Two workers can both see no
   [case.json](../../../../experiments/tell_missed_from_ambiguous/label.py#L180-L191)
   and both generate the data. They then share the same
   [temporary file](../../../../experiments/tell_missed_from_ambiguous/pool.py#L27-L30).

   I synchronised two calls with fake data. Both generated it, one rename
   failed with FileNotFoundError, and the accounting allows only one
   generation. A retry can hide the extra work. Queue only start 0 until
   its record arrives, including on restart. Release the other starts
   even if start 0 failed numerically. Update the early return at line 226
   so that this release actually happens.

3. **Stop the two fixed samples at 20 across blocks.**
   [The scheduler](../../../../experiments/tell_missed_from_ambiguous/label.py#L133-L162)
   resets the round within each block. With 11 control candidates in
   block one it took 10, 1 and another 10. With 8 invalid or unchecked
   defaults per block it took 8, 8 and 8. All 21 and 24 entered the
   respective groups. This changes the denominator for stuck MANY cases.

   Limit each new slice for control and not_valid to the places left.
   Keep complete rounds for Missed and FEW, where membership depends on
   search results. The plan allows extra searches in the last round,
   but specifies the first 20 for each fixed sample. If extra searches
   are retained, mark them separately from the first 20.

   [Collection](../../../../experiments/tell_missed_from_ambiguous/label.py#L335-L343)
   also wrote `complete=true` with `not_valid=short` in a one-block example
   with 20 Missed, 20 Ambiguous and 20 controls. Include all required
   groups in the completion flag to enforce the decision on a short group.

4. **Flag incomplete work on the final coarse check.**
   [The prediction loop](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L142-L154)
   can stop on the first frequency. [The catch](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L214-L229)
   sets the misfit to NaN but charges all five factorisations and their
   right-hand sides. [Work collection](../../../../experiments/tell_missed_from_ambiguous/label.py#L264-L272)
   flags a raised fine check only. This can put invented work into the
   price of the other 199 starts with no warning. Record completed calls
   and flag unknown work on the failed call.

   Also retain the weak solve once start 0 is made. A stub that failed
   after start creation gave zero start solves and zero start right-hand
   sides. The fit itself was correctly flagged unknown. The fit timer
   starts after the weak solve, so record its time separately if summing
   per-start times. Launch elapsed time already includes it.

## Scheduling, restart and counts

- **Stable given the same records.** [Candidates](../../../../experiments/tell_missed_from_ambiguous/label.py#L110-L130)
  stop at the first missing default. A later round opens only when earlier
  rounds cannot reach 20. An unfinished Missed candidate can be ruled out
  by a differing passing pair, but can only count when complete.
  [The label](../../../../experiments/tell_missed_from_ambiguous/checks.py#L97-L117)
  uses the lowest coarse misfit among passing ends and breaks ties by
  start index, as does the tally. All five default kinds checked out on
  reversed lists of 200 made-up records, including the 1.3 boundary.

- **Reproduction.** Three blocks of 30 artificial IDs, 5 starts, rounds
  of 10 and 40 MIDDLE cases. Each block had 11 controls, 8 invalid or
  unchecked defaults and 11 failed checks. Four late best ends changed
  apparent misses to agreeing areas. Every fifth FEW case was unique.
  Picking the next completion from windows of 1, 2, 14, 20 or the whole
  queue gave the same 808 tasks. Rebuilding from disk after tasks 63,
  312 and 537 repeated none. Both selected lists matched the expected
  first 20 in order, from 28 Missed and 24 Ambiguous.

- **One launcher, orderly stop.** [Final records](../../../../experiments/tell_missed_from_ambiguous/many_starts.py#L90-L94)
  are renamed into place. [Restart](../../../../experiments/tell_missed_from_ambiguous/label.py#L208-L220)
  reads them even if the parent missed the result. Move the stop file
  aside before relaunch. [Part A exits after collection](../../../../experiments/tell_missed_from_ambiguous/launch.sh#L80-L85).
  The [PID check](../../../../experiments/tell_missed_from_ambiguous/launch.sh#L30-L50)
  has a gap before writing the PID. Simultaneous launches or a dead shell
  with live children can duplicate and overwrite work. Use an exclusive
  lock held through the workers, or ensure the prior process tree has
  exited and only one operator launches.

- **Retries.** A fake OSError got three attempts. A worker exiting abruptly
  broke the [pool](../../../../experiments/tell_missed_from_ambiguous/pool.py#L91-L105)
  on attempt one with no label. This is safe for labels but needs a
  relaunch immediately. The plan promises two retries here too.
  Rebuild from saved records on a broken pool or state this exception
  in the run instructions.

- **Completed work.** A synthetic two-trace case with five starts at ten
  factorisations each gave 50 fit solves, 25 fine and one weak, 152 forward
  right-hand sides and 60 continued solves. The same split excludes
  start 0 from the 199-start price. [Data generation](../../../../experiments/tell_missed_from_ambiguous/line_data.py#L22-L30)
  costs ten solves per generation. I checked the arithmetic using supplied
  fit counters. Solver internals were outside scope.

Small CPU checks only. No fits, GPU, test seeds or review of Parts B and C.

## Second look

23 December 2026 · **Fix before launch.** Checked the changes at
`a01453d8a` against the [updated decision](decision_plan_coordinator.md#decision-on-the-check-of-part-as-code).
Items 2 and 3 pass. Two gaps remain in items 1 and 4.

### Must fix

1. **A wrapped resource error can still make a Missed label.**
   [The guard](../../../../experiments/tell_missed_from_ambiguous/failures.py#L61-L64)
   checks only an EXCEPTION result. On the default modal path,
   [A1–A4 dispatch](../../../../solvers/bem_inverse/forward_batch.py#L23-L46)
   catches a ValueError and saves its traceback in `physics_failures`.
   [C11](../../../../solvers/bem_inverse/fit_stage.py#L395-L401) then ends
   the stage with NUMERICAL_FAILURE. The guard skips this result.

   I passed a ValueError wrapping MemoryError through that dispatch with a
   fake forward call and stubbed the runner's return. The classifier read
   “resource” in the stage traceback. The wrapper still wrote start 0 as
   “fails the check”. Adding 199 agreeing passing records at half its area
   gave “missed”. A wrapped KeyError also bypassed the guard.

   Check each stage failure's traceback before accepting the returned
   state. Raise on resource or unknown errors so the pool retries and
   parks them. Keep the ordinary series refusal eligible. Add both cases
   to the test with a returned stage failure.

2. **Separate attempted and completed work inside the fit.**
   [Stage factorisations](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L256-L266)
   use [ledger charges](../../../../solvers/bem_inverse/work.py#L41-L50)
   made before the call. A budget refusal at A1 showed one stage
   factorisation with zero A4 solves. The overall completed total was
   correct. Rename the stage field to charged attempts or count successful
   calls there.

   For an ordinary failed forward call, [work_of](../../../../experiments/tell_missed_from_ambiguous/label.py#L299-L311)
   reported `unknown_work=0` despite a failed evaluation. A failure after
   factorisation can leave work uncounted. Carry the failed evaluation
   and derivative counts into the record and flag uncertain work. A known
   A1 budget refusal costs zero factorisations and needs no such flag.

### What passed

- **Errors and recovery.** Direct and returned EXCEPTION examples were
  classified correctly. After three attempts an unknown error was parked,
  other work continued and missing required records blocked collection.
  The [launcher](../../../../experiments/tell_missed_from_ambiguous/launch.sh#L50-L98)
  refused a second launch while a child held the lock. Exit 7 allowed
  two continuations and stopped on the third failure. Tests shortened
  the 60-second wait. Exit 8 stopped before collection.
- **Scheduling.** The earlier synthetic example now gives 20 controls
  and 20 invalid or unchecked defaults. Five completion orders and three
  restarts gave the same 788 tasks and first 20 in each pass group.
  MIDDLE waits for start 0, including on restart. Short fixed groups
  leave the pass line complete when both required groups are full.
  MIDDLE and the other group sizes are reported separately.
- **Checks and start 0.** Failure at frequency three of either check
  counted two calls and 16 forward right-hand sides on eight traces,
  and flagged unknown work. A later failure preserved the weak solve,
  eight right-hand sides and its time.
- **Series budget.** [SeriesBudget](../../../../experiments/tell_missed_from_ambiguous/line_fit.py#L147-L174)
  is specific to this experiment. On its single CPU thread it counts
  the reported degree once per successful new A1 geometry build.
  Two fake builds of 1.5 and 2.5 million terms plus cache hits used
  exactly four million. The next refusal set the flag. Original settings
  returned after success, refusal and an unrelated exception.
  [C12](../../../../solvers/bem_inverse/fit_stage.py#L477-L495) retains
  the accepted curve and contrast. The wrapper checks that state at both
  resolutions outside the budget. No new hang found.

23 selected tests passed, plus the synthetic checks above. No fits,
test seeds or GPU. The new decision supersedes the first review's
recommendation on short control and invalid groups.
