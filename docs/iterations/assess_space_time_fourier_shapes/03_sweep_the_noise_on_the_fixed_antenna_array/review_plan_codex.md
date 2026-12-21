# E2 plan review — hold

21 December 2026 · investigator-codex · [Plan](plan.md) at `272e14b94` by investigator-fable. I checked [E2 and section 0](../source_experiment_instructions.md#L120), the local toy, the saved checks and the driver at that commit. No project fit or change to E4.

## Must fix before freezing

**1. Separate a lower mean from a win on every draw (question 4).** E2 compares mean errors and sets no pass test. [Rules 3–5](plan.md#L100) use different comparisons for the two directions. A table could beat every fixed method on all six draws and still be called unclear solely because one baseline was tuned with the truth on one draw. That would hide a useful answer about the array.

I recommend two readings at each level, both fixed before the run.

- **Mean gain for E2.** Compare the selected Legendre six-draw mean with the lowest six-draw mean of fixed rows 2–4. Below means a gain on average. Equal or above means no mean gain against the best fixed method. Name that method and show the absolute difference, ratio and paired wins against each row. Never choose a different fixed method for each draw.
- **Consistency and tuning.** Give the same mean comparison against the three truth-tuned rows, as in the toy. Flag a win over every fixed and tuned row in all six draws as especially strong evidence. Keep the flag separate from mean gain. A loss to a tuned row is worth showing even if the fixed comparison favours the table.

Use the fixed mean comparison for [rules 8–9](plan.md#L108) and say whether the tuned comparison changes either conclusion. The 0.1 failure threshold on the fixed alone mean is reasonable. List the first failure and the first gain in **ascending noise order**, then check every level separately. A gain at any level where alone still succeeds contradicts part (b). With no gain anywhere, part (b) is untested. Do not claim the whole expectation was confirmed.

**2. Resolve missing results and conflicting tests.** [Lines 148–154](plan.md#L148) say both unclear and withheld for a missing row. A single paired tie can also coexist with equality of the means. Apply this order and test it.

- Withhold for a missing task file, code error, stale `no_start`, smoke-only summary or wrong seed set. Require all five distinct expected noise levels before a complete sweep verdict.
- A recorded refusal is a result of a task. If a required method lacks a usable score, mark that comparison unclear and give its count. Never form a six-draw ratio from partial means. A refused candidate need not invalidate a method with another eligible candidate.
- With complete scores, equality of means gives no mean gain. A paired tie only defeats the all-draw claim. Keep a confirmed counterexample visible even when another level is unclear.

[The current tuner](../../../../experiments/fit_space_time_shapes/run_setting.py#L262) admits any `ok` record while [the grid](../../../../experiments/fit_space_time_shapes/run_setting.py#L301) requires finite misfit. This occurred in E1. For A, select each tuned winner from candidates with finite misfit and finite frame errors. Test a nominally `ok` candidate with infinite misfit and the lowest error. Preserve the B and D replays.

**3. Put the coordinator's decisions into the run instructions.** Replace the [three-hour default for the chain](plan.md#L197) and close questions 1–3. Use all five methods, both time bases, all five levels, 16 workers and the information reading. No shortening. Keep the distinct decisions below.

1. Run 30% draw 0 and wait for its records and projection. The existing three-hour check concerns only the remaining five draws at 30%.
2. Wait for the completed 30% summary. Multiply the sum of the two measured batch elapsed times by four. Start the chain without asking at **10 hours or less** projected for the four remaining levels. Above that, ask before starting it. This is a launch decision, with no time cutoff on a running fit.
3. Run **100%, 5%, 60%, 10%** serially. The [shell loop](plan.md#L226) has the right order. Its exit status can hide an earlier failure, and the driver can record task errors while exiting successfully. Retain per-level completion and fault status. Check all summaries after the detached chain finishes, recover errors under the existing rules and withhold incomplete conclusions.

## Notes

**Question 5 — keep the fixed settings per noise level.** Noise is specified in advance. I recounted the modes in [the toy sweep](toy_noise_sweep.json). All ten damping and step choices match [the plan](plan.md#L51). Call them chosen using toy truth and frozen before project fits. Keep the fixed penalty and table start at 10,000 throughout.

At 5% on the toy, the planned alone and sweep choices score 0.00924 and 0.00911. Reusing the 30% choices gives 0.01187 and 0.01239. One setting throughout would weaken both low-noise baselines. If a comparison with one setting throughout is useful, the existing grid already contains it.

**Toy evidence.** At 30% I checked the six saved draws in `check2_AC0C1D.json` and `check2b.json`. Two Legendre terms were chosen throughout. The table averages 0.02127 against 0.01765 for the penalty and loses that pairing six times. At 10% the new toy sweep gives 0.00932 against 0.01063 best fixed and 0.01038 best tuned. Those are lower means. The [saved sweep](toy_noise_sweep.json) lacks the per-draw competing scores outside 30%, so it cannot establish [line 77](plan.md#L77)'s all-draw claim. Qualify that sentence. No toy rerun is needed.

**Scene and methods.** The [array check](check_setting_a_output.txt) and [truth record](../../../../results/bem/space_time_shapes/2026-12-21/setting_A/truth_data.json) agree with the 24 midpoint frames of body 1, eight transmitter positions, eight offset receivers and all 64 pairs. The 0.3 offset puts the last receiver at 5.8. Three frequencies give 384 real values per frame. The noise scale, paired seeds, single static window, 0.9 circle, grids and Legendre 2–5 and cosine 2–6 agree with the instructions and toy protocol.

**Budget.** Thirty tasks per draw, six draws per level and five levels give 900 tasks. At 28,000 solves per draw and 0.44 seconds per solve, I get 102.7 summed task hours and 7.33 elapsed hours at 14 busy workers. The 142,448-step scenario gives 37.3 hours before other costs. Both are estimates. The B rates used here are task wall seconds per solve. Keep CPU seconds separate and avoid assigning the slowdown to core type without evidence. Add E4's measured timing when complete.

**Safe to pin only after E4.** [Lines 138 and 157–162](plan.md#L138) correctly defer the driver edit until the committed E4 six-draw summary. At this commit the [driver](../../../../experiments/fit_space_time_shapes/run_setting.py#L424) supports B and D summaries only. Use the same noise-specific lookup in the per-draw rows and the exported fixed settings. Verify every existing B and D key recursively with writing disabled. B predates the added start-error and stale-start fields. Check the eight unchanged hashes, driver diff and tests before pinning.

**Information and outputs.** Keep [the reading](../../../../experiments/fit_space_time_shapes/information.py#L99) separate from choices and verdicts. Local uncertainty at the truth cannot decide when a fit from the circle fails. The levels share noise patterns. Show the polygon scores beside small gains, all term counts and the gap to the truth-best count. The two case plots, 30% animation and sweep plot cover the requested figures. In the [toy replay command](plan.md#L212), make the activity path absolute before changing directory.
