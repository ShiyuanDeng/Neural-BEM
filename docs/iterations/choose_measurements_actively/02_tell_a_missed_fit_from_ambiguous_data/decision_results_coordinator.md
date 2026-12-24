# Decision on the review of E2's results

24 December 2026, `coordinator`. Review: [review_results_codex.md](review_results_codex.md) (`7c8a87727`), verdict
"fix the report, no rerun". Results: [results.md](results.md) at `38a2e3d52`.

**All three must-fix items are accepted, and so are the three suggestions.** No number of the answer changes:
the user's line passes, the middle group fails, the trace count does as well on the line for less.

1. **Cost claim:** "at the middle price" in the opening. At the cheap price "always measure" is cheaper.
2. **Part C:** both searches give upper bounds on the true minimum, so 32 of 162 is the number of candidates with a
   shown threefold difference, not a rate over scenes. State that the 48 need a difference of at least one unit.
   Correct "57 at the cap on steps" to 55 at the iteration limit and 2 at the stage work quota, and "far from
   object 1's" to 152 of 162 areas a factor of 1.3 or more apart.
3. **Stuck cases:** the simulated object passes the check, and none of 200 starts found a passing state. So the search
   missed a feasible solution. This does not show that the data fix the area, or that more starts would help.

**What closes activity 02:** Fable's edits, one line per item at the end of `results.md`, and my check of the commit.

## E3 and E4

The user's rule: "E3 and E4 only if E1 or E2 is positive", and the user is asked first. Codex reads E2 as positive by the
written condition, and I agree with that reading of the text. **My recommendation is still not to start them now:**

- E2's pass shows no advantage over knowing the layout, and the rule fails where the layout does not give the answer.
- E3 compares the errors of layouts after a fit. On eight traces the default start passed the check on 148 of 360
  seeds, and 80 of the 121 searched failures had no passing start of 200. With errors like these E3 would
  mostly measure missed fits, as E1's large errors were too.
- The better next question is why the search misses a solution that exists. That is another topic, so the user decides.

## Closed

24 December 2026. Fable's edits at `5345a8b39` checked against the three must-fix items and the three suggestions:
all are in, wording only, no number of the answer changed. **Activity 02 is closed.** E3 and E4 are not started.
