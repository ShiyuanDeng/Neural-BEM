# Brief for activity 11 (from the coordinator, 21 December 2026)

For `investigator-claude`. Write `plan.md` in this folder first; build and test; production waits for a plan review and the coordinator's go.

## The user's words

- "tracking using all stages with the same stop policy is overkill. Use the statistics of ran cases to determine how many iterations at each stages were acc used, then let me know and I'll settle a new policy"
- "about my point of using full schedule on anything other than cold start is overkilling and not accurately represent time"
- "when the change in shape is less than 10% of prev change and iteration>3? but stage <4 ?"
- "okay anything similiar to my 10% rule, in spirirt" → "is this loose or tight" → "so lets do 10% loss cut ig?"

## The policy to test (the user's choice)

For tracking fits only (any fit that starts from a previous or forecast outline); cold fits keep the default.
1. **Stages 1 to 3 only:** `full_1_M11`, `full_2_M15`, `full_3_M19`. No band-25+ stages and no frontier stages.
2. **The 10% loss cut, inside each of those stages:** from accepted step 4 on, end the stage when the step just accepted cut the loss by less than 10% of what the previous accepted step cut. Keep that step's state. Then the next stage starts as usual.
3. Every other stop is unchanged: no decreasing step, tiny step, gradient, the noise level (which still ends the whole fit), 22 steps, unit quotas, the 120 s wall, the cap.

This is the rule the coordinator replayed on the saved traces (52 tracked contrast-4 frames: it cut 30 stage-1 runs short by a median of 2.5 steps, with the area error at the cut equal to the stage end). Repeat that replay in `plan.md` from activity 10's data as the expected value, with your own script.

## Code

- The 10% loss cut goes into `solvers/bem_inverse/` as an **opt-in** setting, off by default, beside `plain_progress_exit` in `fit_stage` (stop step C12). Name it plainly, give it the ratio (0.1) and the first step it may act on (4). The default path must not change: a test shows a default fit is unchanged. The coordinator approves this general opt-in change; nothing dataset-specific in the solver.
- Stages 1 to 3 only: by policy settings if `RealOnlyPolicy` can express it (for example no fixed bands and no frontier release); otherwise a small opt-in policy field. Say which.
- A new driver in `experiments/comparison/` that reuses 07's and 09's drivers, frames, noise and entry rule unchanged (hash-checked), and only swaps the policy for the new-policy arms.
- **Keep every accepted step's outline** (do not prune `accepted.json` or its equivalent) for these fits, so the shape-change form of the user's rule can be replayed afterwards with no fit.

## Checks before production

- Tests for the new setting: off = identical trace; on = stops at the first step that meets the rule, never before step 4, keeps the state.
- **Identity check on the GPU:** one carried frame with the rule off and stages 1-3 only must repeat the saved full-schedule trace exactly up to the end of stage 3. With the rule on, its first cut must land where the replay says.

## Arms and data

At contrast 4, the same frames as 07 (turning) and 09 (deforming), clean and the 1% noise draw 0, frames 1 to 5:
- **new-policy carry** on 07 and 09 (asymmetric, hook, c_shape; noisy: as in 07 and 09);
- **new-policy forecast** on 09 (frames 2 to 5), and on 07 if you judge it cheap and fair (say why or why not);
- comparators from saved records, no new fit: full-schedule carry, forecast, capped and forecast + cap, and cold.
Each arm feeds its own answers forward, so drift is measured.

Budget: about 75 fits; stop and ask before 120. One GPU fit at a time, `--wait-for-free-gpu`, never stop another user's job. Detached launcher. Commit and push code, records and results by path.

## Readings

As in 07 and 09 (held, corrected, missed, no usable state; unrounded). Per frame: hand-over work units and fit-clock seconds (GPU alone), setup stated apart, area error at hand-over against the full-schedule carry and against cold, and where each stage ended (which stop). Frame 5 apart. State before any fit what would count as "the new policy tracks as well" (for example: every frame the full-schedule carry tracked is still within 5%) and as "drift".

## Reviews

`reviewer-claude` reviews `plan.md` before the freeze; the coordinator gives the go.
