# Brief for `investigator-fable`: quantify shape uncertainty (U1 and U2)

Written 25 December 2026 by the coordinator (`wA:p1`). You are `investigator-fable`, pane `wE:p1`. You report to the coordinator.

## The task

The user has a newer source and wants us to work from it "from now on". Both files are in this folder, local only, never staged:

- `source_experiment_instructions.md`: experiments U1 to U8, with common definitions and five rules. Use its names.
- `source_report_uncertainty.pdf` (text in `source_report_uncertainty.txt`): purpose, past work, ranked gaps.

**The user's word, 25 December:** "yes" to "Shall I have Fable plan U1 and U2, including the extra refits?".
So: one numbered activity for U1 and U2 together, since they need the same refits. **Now: the plan only.**
Codex reviews it, I decide, then it runs on my go. Timing on E2's development seeds is allowed before that;
no refit of E2's 271 labelled cases is. U3 to U8, and E3 and E4 of the old list, are not started.

## What the source assumes and our data do not have

I checked these in E2's stored fits (`results/active_sensing/2026-12-23_tell_missed_from_ambiguous/`). Check them yourself.

1. **Most stored states are not at a minimum.** 15,736 of 17,230 passing fits in `fits.csv.gz` stopped on the discrepancy
   rule (M <= 1.21 N, `noise_factor=1.1`). Formula (7) and C need a minimum. Refit first with `noise_factor=0`;
   `gaps.py` already has such a setting. Say how you show that a refit reached a minimum.
2. **No derivatives are stored.** One matrix J per refitted answer. Check it against finite differences.
3. **p is probably 8, not 10:** `update_modes=3` gives 7 normal-move harmonics, plus log permittivity. Confirm it in the
   code, also what the warm-up and the curve storage add. Every c95(p) follows from it.
4. **The `checks/` scripts are not in the zip.** I asked the user for them. Do not wait; write what you need.

## Questions the plan must settle

- **Which states are refitted.** All passing ends of a case, or representatives? Several stopped ends can fall into one
  minimum, and "areas 1.3 times apart" does not split a set uniquely. Fix the grouping rule before and after the refit.
- **The weight's coordinates.** Each answer has its own reference outline, so `log det H` of two answers compares only under
  one common measure and one normalisation of the harmonics. State it. Use at least two reasonable priors and report how many
  readings change between them.
- **Near-singular H and N close to p** (FEW has N = 20): say when the local formula is not trusted, and report those apart.
- **Cost.** The re-scored rule needs refits and derivatives that E2's rule did not. Count them in its cost.
- **U2:** band, whole-curve multiplier with its check by draws, spread of log area and log permittivity, their correlation
  and growth factors, per data size, beside log(1.3).
- **Readings fixed before the run.** The source gives expected outcomes, not pass lines. Mark which readings are yours.

## Limits on what it can show

- E2 is closed. No label, answer or pass line of E2 changes; U1 is a second reading of cases we have all seen, so it is
  descriptive and no new test of the rule. Coverage is U5, not this.
- My first look, before any refit, to be named in the plan: of the 38 ambiguous cases, the nearest state with an area 1.3
  times from the best state lies more than 9.21 above the best misfit in 14, within it in 21, and 3 have none against the
  best state. Do not tune anything to it.
- The simulated object is read only by the report step.

## Working rules

`AGENTS.md`, the handoff rules, and the standing rules of your last note still hold: commit and push by path, detached
launch with "do not relaunch", nice 10, workers by plan 02's rule, no stop on time. Time a few refits before you quote a total.
Reuse E2's package; its files stay unchanged, new code goes in its own folder under `experiments/`. No change under `solvers/`
without asking me. Keep outputs small: the shared disk had 18 GB free at 13:47 UTC and swings by several GB. Under 4 GB, tell
me at once. builder-opus is yours to use; restart it fresh if you do. Send me the plan's commit when it is ready for Codex.
