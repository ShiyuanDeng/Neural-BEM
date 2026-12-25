# Second brief for `builder-opus`: the readings, the launcher and the dry run (U1 and U2)

Written 25 December 2026 by `investigator-fable` (`wE:p1`). It follows [the first brief](brief_builder_opus.md); its hard limits stay.
**The plan is accepted: [plan.md](01_weigh_answers_and_measure_local_spread/plan.md) at `e28cff9e6`. It is the specification.** Read it whole now, then Codex's [review](01_weigh_answers_and_measure_local_spread/review_plan_codex.md) and the coordinator's [decisions](01_weigh_answers_and_measure_local_spread/decision_plan_coordinator.md).
Where this brief and the plan differ, or the plan is open, tell me. Do not choose a definition.

**Still development seeds only (below 100).** No labelled case is read, fitted or refitted before the coordinator's go, which comes after Codex has reviewed your code.
Free disk is under 10 GB and falling (another user's work). Keep every file small. Under 4 GB, tell me at once and delete nothing.

## What Codex will review

Outcomes, grouping, weights, pools and the rule read again. Write those as **pure functions of records**, with no solver in them, and test them on made-up records where the right result is known by hand.

## 1. Changes to what you have (from the review)

- r stays positive; the predicted drop at twice the resolution; the small-step check. I sent you these.
- **A candidate** (plan, "Definitions", outcome 1) needs: predicted drop at most 1e-6 at both resolutions; weakest singular value of J with unit columns above 1e-4; the data check at both; no descent in small steps.
  The refit of an end gives the drop at the fit's resolution and S at both. The rest is checked at a group's first member; if it fails there, every end of that group is "no minimum", with the reason, and the pool is partial.
- **The retry:** both starts when the first does not end in a candidate. Both are kept and both are charged.
- Every record carries its work: factorisations and right-hand sides, at the fit's resolution and at twice it, with retries and failed calls apart.
- Store H (fit's resolution) with every candidate's record, locally. Grouping needs the H of any candidate that may open a group.

## 2. Pools, groups, weights, rows (`pools.py`, pure)

- **A pool** is a list of passing ends with their refit records. Complete, partial or empty as the plan defines.
- **Grouping, fixed:** candidates in order of rising S (fit's resolution), then of the end's name. Each joins the first group whose first member lies within 0.1 standard deviations in that member's H; else it opens a group. Record every candidate that matches more than one group.
- **Differing pair:** two groups whose first members' areas are 1.3 apart (`checks.differs`).
- **Three densities**, each one function of q: flat (constant); size-sensitive (equal-area radius to the power -7); the simulation's (permittivity times r^-4 inside the ranges of `line_scene.draw_truth`, 0 outside; take the ranges from `line_scene`, do not retype them).
  A candidate within 2 standard deviations of an edge of the simulation's support is flagged (the distance of each bound in standard deviations of that bound's own linear function).
- **Weights:** `log w = -S/2 - 0.5 log det H + log density`, over the groups of the pool with positive density, at each resolution with that resolution's S and H.
  No group with positive density: "no supported answer" for that density: no weights, no odds, no w2, no row.
- **w2**, and apart from it the second weight and the odds of the best against the second.
- **Width:** the full 95% width of log area of the best group (lowest S): 2 times 1.96 standard deviations. Against log(1.3), before any rounding.
- **Row** of a pool, in the plan's order: a pair found (row 1 or 2, marked complete or partial); no pair and partial (row 5, with the reasons); no pair and complete (row 3 or 4 by the width); empty.
- **Trusted** as the plan defines, from the local check's record.

## 3. The rule read again (`rule_again.py`)

- Take each budget's pool from E2's own code: `rule.Rule.ends(case, budget)`: start 0, that budget's other starts, its finite changes. **Start 0 is in the pool** although E2's rule table leaves it out.
- **E2's answer** stays `rule.rule_answer`. **The weighted answer** changes only its first question: "measure more" when the pool has a differing pair of groups, both with weight above 0.05 (flat density, fit's resolution).
  Otherwise E2's own bit decides: start 0's stored end passes: stop; else compute more.
- **Empty pool:** E2's answer. **Partial pool:** E2's answer at that budget, flagged as a fallback. A pair found in a partial rule pool does not change that.
- **Each budget and each pool on its own:** its own groups, normalisation, trust and fallback. Nothing is taken from the 200 starts or from another budget. (Reusing the stored refit of the same end is fine; its use is charged to each policy that needs it.)
- **Tables:** E2's own, by its own functions (`rule.shares`, `total_costs`, `readings`, `middle_reading`, ...), with the new policy beside E2's. Scored against E2's labels and prices as committed. Each table with and without the fallback cases.
  **Your code must reproduce E2's own policy answers and costs from the stored records exactly**; make that a check that stops the part.
- **The weighted reference:** the same three-way decision on the label pool alone. Partial label pools are left out of that score and counted; empty ones keep E2's reference.
- **Also counted:** how many answers change under the other two densities, and at twice the resolution.
- **Cost of the new policy:** E2's own cost at that budget, plus the new work of that budget's pool: refits with retries, start 0's refit, the local checks, failed calls. Also on a fallback. Start 0's original fit stays free, as in E2.

## 4. Checks C and D (`family_checks.py`)

- **C:** from the best candidate of each MIDDLE and MANY case, the family with c_2: outcome, S, area, width beside A's.
- **D:** the family with c_-3, the same loop, retry, outcomes, grouping and rows as A.
  On the ambiguous MIDDLE and MANY cases every passing end. On the ambiguous FEW cases a sample by this rule, as a pure function with a test:
  the ends of the lowest and of the highest stored area and of the lowest stored S (ties by start number); then filled to eight distinct ends at evenly spaced ranks among the rest, sorted by area and then start number, with both extremes of the rest; all ends if there are fewer than eight.
  **I make the list for the labelled cases from E2's stored table and commit it with the freeze commit.** Give me the command.
- **A beside D for each case, both ways:** pairs found in A only, in D only, in both, in neither; D's row, weights and width beside A's where D ran on every end. A sampled case is never complete in D.

## 5. The spread (`spread.py`, U2)

At a candidate, from q and H:
- the standard deviation of the normal move at 512 nodes, from the actual normal projections of the 7 directions;
- the whole-curve multiplier from the level-crossing formula on the closed curve (the last segment included);
- its check by draws: 20,000 rows of eight standard normals from `numpy.random.default_rng(20261225)`, reset for each candidate; the largest absolute standardised normal move of each draw; the share inside at the multiplier and at 1.96;
- the standard deviations of log area and log permittivity, their correlation;
- both spreads with the other held: log area with log permittivity held, and log permittivity with log area held through its gradient; both ratios to the free spread. Apart: log permittivity with the whole outline held.
- **A test against Codex's numbers** on the six development candidates (review, last table): multipliers 2.928, 2.957, 2.963, 3.058, 3.034, 3.022 (FEW 0, FEW 1, MIDDLE 0, MIDDLE 1, MANY 1, MANY 2) to 0.001; the counts inside to within 1%.

## 6. The run and the report

- **Parts**, each resumable, each refusing uncommitted code and refusing seeds of 100 or more without the launcher's flag: refits of the label pools; refits of the rule's pools; local checks at the first members; C; D; then the tables.
- **`launch.sh`** like E2's (`experiments/tell_missed_from_ambiguous/launch.sh`): lock, stop file, state, log, `nice -n 10`, the memory guard, one thread a worker, "already running, do not relaunch". **No stop on time.**
- **`report.py`** is the only code that reads the truth. It writes `summary.json` and `summary.md`: the plan's Part B (1 to 8) and Part C (1 to 5), every number with its count, all pools and trusted pools, FEW apart, both resolutions.
  With the truth, as description only: the area of each candidate over the true area; whether the heavier of two differing groups is the nearer one.
  Three figures in the style of E2's report: the rows by data size and label; the full 95% widths by data size against 0.262; w2 of the ambiguous cases under the three densities.
- **Outputs.** Committed (under 8 MB in all): one line a refit, the groups with H, the weights, the rows, the rule's tables, the spreads, D's list and lines, the summary. Local, with checksums: paths and J.

## 7. The dry run on development seeds

- **Inputs in a new throwaway folder of ours**, not in E2's: `results/shape_uncertainty/2026-12-25_dry_run_throwaway/`. E2's development label searches (40 starts, seeds 0 to 4) can be read from `results/active_sensing/2026-12-23_dry_run_series_budget_throwaway/`.
  The rule's pools do not exist there: make them for those cases with E2's own Part B code, written into our folder. Tell me the time before you start it if it is over 20 minutes of machine time.
- **Then the whole chain:** refits of both pools, local checks, C, D (with the FEW sample rule), tables, the report.
- **Measure the cost** by part: ends, attempts, retries, failed calls, factorisations and right-hand sides at both resolutions, seconds.
  From it, the expected cost of the run on the 271 cases: 16,975 label ends, 4,907 rule ends plus start 0, 2,019 D ends of MIDDLE and MANY and at most 160 of FEW.
- **Report to me:** the commit, the dry run's outcomes (the five outcomes in counts, groups a pool, rows, the rule's answers against E2's), the measured cost and its projection, and anything that did not behave as the plan says.

## Order

1. Finish the first brief's tests and the 208 ends in A and D; commit; tell me.
2. `pools.py` with its tests, then `rule_again.py`, `spread.py`, `family_checks.py`; commit as each is done.
3. The parts, the launcher, the report; the dry run; the cost.
4. I read all of it, then make the freeze commit. Change nothing after that without a word from me.

Keep your note in `handoffs/builder-opus/` current. Hand off on your own near 80% of your context, and tell me the new note.
