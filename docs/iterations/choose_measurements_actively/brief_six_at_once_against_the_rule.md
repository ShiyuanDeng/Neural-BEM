# Brief: six fixed pairs in one optimisation, against three pairs and then our rule

For `investigator-pairs`, from the coordinator, 26 December 2026. It replaces the way activity 04 built both arms.

The user's words: "why are you still adding sensor measurements one by one? for fixed you literally just dont add more sensors during
optimisation, and for our rule first three is optimised together", and "do simple shape first".

Scene: seed 1282, saved noise. Activity `05_fit_six_fixed_pairs_at_once_against_the_rule`.

1. **Fixed.** The six even pairs are all measured before anything starts. ONE optimisation from a circle on all six together. No counts, no
   adding, no fits with 1 to 5 pairs anywhere, in the video either.
2. **Our rule.** The first three pairs are all measured before anything starts. One optimisation from a circle on the three together. Then
   the rule picks pair 4, and the optimisation goes on from the shape it has, on all four together; the same for pairs 5 and 6. No fits with 1 or
   2 pairs.

Both start from the same circles; the shown path is that of the circle with the lowest end misfit, chosen on each side by its
own data only. As a check for the rule, also fit from circles at 4, 5 and 6 pairs and say if that ends lower; do not show it.

**Video, side by side:** time is the optimisation. Show the shape changing step by step from the circle, on both sides at once. The fixed side
shows its six pairs solid from the first frame to the last. The rule's side shows three from the first frame, and a new pair appears only when
the shape has settled on the pairs it has. Under it: error of the guess against optimisation step, with a mark where the rule adds a pair.
The unsure area (200 refits with fresh noise) at each side's settled shapes only: fixed at the end, the rule at 3, 4, 5, 6; reuse the saved
refits where pairs and data are the same. Title says "with noise"; the foot says one shape is an example.

The path of a fit: do not change the frozen fitter. Running it again with `most_steps` = 1, 2, 3, ... gives the same path.

Same limits as the last brief (frozen files, seeds from 1512 on closed, no subagents). A few lines of `plan.md` first, then run. Send me the end
numbers as soon as they exist, then the video. A C shape comes after this one; do not start it.
