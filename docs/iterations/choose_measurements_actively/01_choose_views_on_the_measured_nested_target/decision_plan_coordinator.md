# Coordinator's decision on the review of plan 01 (E1)

23 December 2026. Review: [review_plan_codex.md](review_plan_codex.md) at `f77be8111`, verdict hold.
**All four must-fix items and all notes are accepted.** What to do where the review left a choice:

1. **Data check: 1.05 times the best valid misfit, at 64 and at 128 nodes**, from activity 04's rule.
   It is a relative tie, not a noise test. Distance: the wavelength divided by ten.
   **Add one table, no fits, no picks, no verdict:** at each added view, how many of the 8 starts
   have a differing state within 1.05, 1.25, 1.5 and 2 times the best misfit, with the absolute
   misfits. If the gap rules come out "not tested", the user needs this to decide what follows.
2. **Held quantity.** Centre dispute first, then wall count.
   - Centre: use the band-0 hold in both the quick and the full gap, declared as an approximation
     that can overstate the gap. Check the centre's drift against a fixed tolerance, and check that
     the densest wall is still the same wall. No change under `solvers/` for a centre-only hold.
   - Wall count alone: hold the count, and let every centre and shape move.
3. **Stop decision:** the review's table, as written. "Not tested on this target" comes to me, and I
   take it to the user. Remove the inference that no rival means a missed fit.
4. **Six distinct starts**, by actual scene, from a fixed reserve list, before any sharing. If fewer
   than six valid ones exist, record the candidate as incomplete; do not lower the number.
5. **Choice 9 is dropped:** no fits for the nearest rival. Save its misfit ratio and reason only.
6. **Masking test:** the picks stay the same when unopened rows and truth scores are masked. This
   test must pass before the picks are scored.

**Next.** `investigator-fable` revises the plan with one resolution line per item and pushes it with
the code and tests, then tells the coordinator. The coordinator checks both and gives the go.
No second review by Codex unless the revision departs from this page.
