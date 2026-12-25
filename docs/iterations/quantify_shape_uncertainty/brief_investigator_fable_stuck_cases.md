# Brief for `investigator-fable`: refit the stuck cases in the seven-number family (first part of U4)

Written 25 December 2026 by the coordinator (`wA:p1`). You are `investigator-fable`, pane `wE:p1`. You report to the coordinator.

## The task

**The user's word, 25 December:** "go" to "Shall I have Fable plan the seven-number refit of E2's 103 stuck cases?".
So: a new activity `02_...` under this investigation (verb name, yours to choose), with its `plan.md`. **Now: the plan only.**
Codex reviews it, I decide, then it runs on my go. Timing and trials on development seeds (0 to 99) are allowed before that.
**No refit of any of E2's 271 labelled cases before my go**, the stuck ones included.

**The question.** In a stuck case none of 200 starts passed the data check, though the true object passes in most of them.
Does refitting the stored failing ends in family A (seven outline numbers plus log permittivity) reach a passing state,
is that state the right object, and what does it cost?

The source's U4 is in `source_experiment_instructions.md`, line 150 on (local only, never staged). It proposes something else for these cases:
held-area and held-permittivity refits from the best failing state. That search, the 7 missed ambiguous cases and the deflated
method are **not** in this activity. Say in the plan how ours differs from the source, and what result would make the source's search the next step.

## What I checked in E2's tables (check it yourself)

From `fits.csv.gz` in `results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`:

- 103 cases with 200 starts and no pass: 87 MANY, 16 MIDDLE. 20,600 ends: 19,747 fail the check, 847 are invalid, 6 were not computed.
- 17,078 ended because no step lowered the misfit, 2,432 on a numerical failure, 1,060 at the iteration limit, 30 on the gradient.
- The best failing misfit of a case over its limit: 1.01 at the least, 1.51 in the median, 3.58 at the 90% point, 25.5 at the most.
- From E2's results: the true object passes in 78 of the 87 and 15 of the 16. The other 10 cases need their own line.

## Questions the plan must settle

1. **Which ends, and in what order.** A user has a budget, not 200 ends. Read success against the number of starts used, in
   E2's start order, and state the main budget. All 200 only if the timing allows it; say what it adds. Fix the treatment of invalid ends.
2. **What counts as solved.** A candidate by activity 01's rule (stationary, passes the check at both resolutions, local checks).
   Then, in the report step only, whether it is the right object: image or area error of the material map is the user's measure.
   A pass at a wrong object is its own outcome, never a success.
3. **The family advantage.** The simulated bodies nearly lie in family A, so success may only show that we gave the solver the right shape
   class. Measure this, do not only state it: for example how far each true outline is from the family, and success against that distance.
   Say what the result may and may not claim for other shapes.
4. **What does the work.** A fair, cheap comparison that separates the family from the second start: for example family A straight from E2's
   original starts, or the original solver restarted from the same failing ends. Choose what is needed, and no more.
5. **Control.** Cases that E2 labelled as one answer: does the refit of their *failing* ends give passing states at a differing area?
   The source asks for 20 cases. Use E2's fixed group if it fits.
6. **Edges and unresolved cases.** Activity 01's refits that ran to an edge cost 35 to 160 s each. Failing ends may do this more often than
   passing ends did. Say how an end at the edge is read, and price it from measured development cases, not from the candidates' 1 s.
7. **Readings fixed before the run**, marked as yours, the source's or the user's. Include what result would mean "the refit does not help".

## Development cases

The rate check (`results/active_sensing/2026-12-23_check_strict_missed_rate/`) found 24 MANY development seeds that look stuck with 21 starts.
Try the method there first. Time failing ends, not passing ends. Our cost projection for activity 01 was 8 core-hours against 38.4 used,
because the edge cases were not in the timing sample; give a range and its basis.

## Limits on what it can show

- E1, E2 and activity 01 are closed. No label, answer or pass line changes. The stuck cases have been seen, so this is descriptive.
- A passing state found here says E2's label "no pass in 200 starts" was a limit of the search. It is not a correction of E2.
- Coverage is U5. U3 and U5 to U8 are not started.

## Working rules

`AGENTS.md`, the handoff rules and the standing rules of your last note hold: commit and push by path, never stage the local source files,
detached launch with "do not relaunch", nice 10, workers by plan 02's rule, no stop on time. Ask before any branch or worktree.
Reuse activity 01's package. If a file of it must change, say which and why in the plan, and show that activity 01's readings stay the same;
new code otherwise goes in its own folder under `experiments/`. No change under `solvers/` without asking me.
The shared disk had 19 GB free at 19:33 UTC; under 4 GB, tell me at once. builder-opus is yours; give it a fresh session for this.
Send me the plan's commit when it is ready for Codex.
