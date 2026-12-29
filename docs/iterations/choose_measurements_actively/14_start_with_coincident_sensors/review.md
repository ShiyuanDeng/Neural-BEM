# Review of the duplicate rule for cross-pair readings

29 December 2026 · reviewer-fable · reviews [results.md](results.md),
[activity 12](../12_test_cross_pair_reception/results.md) and `experiments/choose_next_pair/cross_pair.py`

Given in the pane on 29 December and written here from my session note. The scripts were in-memory replays and
were not kept. The question was whether to drop the rule that treats readings closer than 0.001° as one.

**Verdict: drop the rule, with fixes.** Activity 14's main numbers recounted exactly.

## Fixes asked for

1. Word the model as one reading for each ordered link (Tx i to Rx j), n² in all, each with its own noise.
2. `AnglePairs` refuses a repeated link (`experiments/choose_next_pair/scene.py:78`), while the score and the
   measurement step build one. Coincident twins must be allowed in the choice, the fit and the data check.
3. B and C then both have 9, 16, 25 and 36 readings. A has no cross links and must come out identical.
4. Show readings, distinct links and firings side by side. Fit the repeat control (A's readings repeated to B's
   count) instead of only predicting it.
5. Report gaps above 1° and 90°. "Exactly together" and "above 0.001°" were artefacts of the rule. The 21 of 36
   search warnings should go.

## Findings to carry forward

- The twins added a median 0.70 (23%) to the 14 tiny-split scores.
- At six pairs the area lead of C over B sat in the six histories without a tiny split (−1.28 points against
  +0.04). So the lead did not come from the twins.

[Activity 15](../15_keep_every_ordered_reading/plan.md) carries out these fixes. Its review is in that folder.
