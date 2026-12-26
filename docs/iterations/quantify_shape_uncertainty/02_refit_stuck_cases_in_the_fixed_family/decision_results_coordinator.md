# Decision on the results of the stuck-case refit

Coordinator, 26 December 2026, 03:46 UTC. On [results.md](results.md) at `4ac016289` and [Codex's review](review_results_codex.md) (`de89783bd`).

**The results are accepted; the wording is fixed as Codex says; no fit is run again.** All seven readings stand.
My own recount from the committed report tables agrees: 74 of 103 at 20 starts, 62 from start 0, no wrong return, cold 73, 27 of 29 in the 9-number family.

1. **Control.** Remove "none in the control". 23 of 40 allow a comparison, all 23 match the reference, and 22 of the 23 meet the recovery limits. Name 112 MIDDLE (area error 0.155, image error 0.398): agreement can repeat the same error. Accuracy claims are for the stuck cases only.
2. **"Not in another basin"** goes. Say: repeated agreement at the best point found, no material improvement from 20 to 200 starts. It excludes no pass elsewhere. 18 of the 22 reached that point from start 0.
3. Drop "so no pass is expected"; five of the seven whose truth failed still pass in the wider family.
4. **The family:** the bodies favour A. The counts by gap give no cutoff and say nothing of other shapes. "Freeing `c_2` helped on this path."
5. **Reading 7, met with 22 of 93: discussed and deferred.** All 22 already have a checked point close in shape and material, and the wider family recovers all 22. A directed search in area or permittivity is a low priority for these cases. It was not tested, and the seven missed ambiguous cases of E2 stay open. The user hears this and may decide otherwise.

After the wording commit the activity is **closed**. For the user, not started: whether shapes far from the family (corners, deep concavities) or measured data allow the same rescue, and whether the refit becomes a step after the default method.
