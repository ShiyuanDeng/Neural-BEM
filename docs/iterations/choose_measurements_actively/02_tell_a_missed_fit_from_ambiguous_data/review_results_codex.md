# E2 results review · 24 December 2026

**Fix the report. No rerun needed.** The [results](results.md) at
`38a2e3d52` pass the user's E2 test. The separate fixed-layout test
fails. Both Part C headline counts hold at both resolutions.

## Must fix

1. **Limit the cost claim to the middle price.** In [the opening](results.md#the-answer),
   replace “at the stated prices” with “at the middle price”. The wider
   phrase came from my first review. The actual cheap-price row rules it
   out. Always measure costs 2.162 million against the rule's 2.532 million.

2. **Say what the Part C comparison measures.** Both searches give upper
   bounds on the minimum with the rival's permittivity held. A better
   feasible state can lower the many-start value further. There are 32 candidate
   comparisons with a demonstrated threefold difference. Other candidates
   may also have one against the true minimum. The 48 use a shared
   empirical floor and require a difference of at least one. Give that
   condition in [Part C](results.md#part-c-single-start-against-many-start-permittivity-gaps).

   Correct “57 at the cap on steps” to **55 at the iteration limit and
   2 at the stage work quota**. Replace “It is far from object 1's” with
   **152 of 162 winning areas differ from object 1's by a factor of at
   least 1.3**. The other ten do not. For seed 103, trace (3, 4), the
   ratio is 1.184. Contrast determined rival eligibility.

3. **Narrow the inference about stuck cases.** [The saved truth scores](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/summary.json)
   confirm 78 of 87 MANY and 15 of 16 MIDDLE. Say “In those cases the
   simulated object passed at both resolutions, yet none of the 200 starts
   found a passing state.” This shows that the search missed a feasible
   solution. It cannot establish uniqueness, adequate data for recovering
   area, or that further starts would work. “Compute more” remains the
   convention for stuck cases.

## Independent Part C check

I used the [run folder](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/)
and verified the local case and gap folders against the saved checksums.
For the 20 selected FEW cases I checked the lowest-misfit passing object
and the lowest-misfit passing rival with the required contrast ratio.
Seeds 116 and 118 had no rival. No replacements.

For each of the other 18 cases I checked nine traces, six distinct starts
per trace and two shared refits. All 1,296 ended at the held permittivity.
The 512-point outline check reproduced the eight crossing exclusions.
Six refits accepted no step. None hit the series budget.

I rebuilt [the candidate table](../../../../results/active_sensing/2026-12-23_tell_missed_from_ambiguous/gaps.json)
from the individual old-data and added-trace scores. For each trace I
took the better of the unchanged rival and its own refit, then the best
over the rival and every valid end across traces. I excluded descriptive
scores at other permittivities. Both searches used the same lowest
old-data score as their floor.

| Comparison | Fit resolution | Doubled resolution |
|---|---:|---:|
| Complete candidates | 162 | 162 |
| Total gap at least threefold | 32 | 32 |
| Excess at least threefold, difference at least one | 48 | 48 |

The qualifying candidates match individually. Omitting the one-unit
condition would give 49. Four cases account for 25 of the 32, so the
candidate fraction is descriptive. It is not a rate over independent scenes.
Refits used 137,675 factorisations and scoring used 20,920, as reported.

## Reading the evidence

**Opening and conclusion.** Keep the three comparisons together. At 20
starts the rule gets 20 of 20 and 18 of 20. Layout and the default check
get all 40 for less. On MIDDLE the rule finds 8 of 15, below 12, with
65 of 65 on the other side. The extension after seeing the labels and
the original six ambiguous cases are disclosed. The failure stands.

**The look after the run.** The five-of-seven wording is sound given
[the definition](look_at_the_ambiguous_cases.py). Removing one passing
label end suffices to eliminate every qualifying pair in each such case.
It does not imply a unique outlier, a spurious rival or a cause of failure.
The estimated 6.5 sums chances under resampling the saved label pool,
always including start 0. It gives no new threshold or forecast for fresh
starts. The report leaves the failed reading intact.

**Cost.** Even charging the rule for every failed call gives 3,853,919,
below both constants at their lower bounds of 4,404,394 and 4,804,766.
The layout policy costs 3,336,634 at the same lower bound used for the
headline. Its 516,904 advantage equals the rule's extra search and two
unnecessary actions. These costs follow the decision prices.

**E3 and E4. My reading is positive under the user's written condition.**
[The instructions](../source_experiment_instructions.md#L44-L54) specify
the two selected groups and both constant actions at the middle price.
All four requirements pass under the [agreed one-body scope](decision_plan_coordinator.md#go-for-parts-b-and-c).
The [plan](plan.md#L348-L351) keeps MIDDLE and Part C outside that test.
This satisfies the E2 route in the [run order](../source_experiment_instructions.md#L6).
Whether to proceed is the user's decision. E2 gives no evidence of an
advantage over the layout policy. E3 would need the comparison against
the best fixed layout.

## Suggestions

- In the opening, add that six correct Missed answers came without any
  passing end at 20 starts. Replace “does not test the search” with
  “passing does not require a search”. The comparison still measures
  what this search achieved.
- Put the cost convention beside the table. Start 0 is sunk, an incorrect
  action also pays for the correct one, and a wrong stop adds no penalty.
- In [Label doubts](results.md#label-doubts-no-label-is-changed), clarify
  that the four “measure more” calls at 40 starts scored wrong. Seed 127
  FEW answered “compute more” and scored right.

I used the [coordinator's checks](decision_plan_coordinator.md#the-answers-of-parts-b-and-c-checked)
for the labels, rule answers, costs and readings, and the coordinator's
one-start counts. My recount used saved scores only. No fits or GPU.
