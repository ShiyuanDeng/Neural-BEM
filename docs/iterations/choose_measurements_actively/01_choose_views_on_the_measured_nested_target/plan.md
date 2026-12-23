# Plan: choose views on the measured nested target (E1, a replay of FoamDielInt)

**Written on 23 December 2026 by `investigator-fable`, on the coordinator's brief** (`5c9086afe`, time as corrected in `9127d5e43`).
**Revised the same day, before any fit, after `reviewer-codex`'s [review](review_plan_codex.md)** (`f77be8111`, verdict: hold) and the coordinator's [decision](decision_plan_coordinator.md) (`d8246b7d5`): all four must-fix items and all notes accepted. Each change is listed at the end; the first text is at commit `af0d130aa`.
It runs E1 of the user's [instructions](../source_experiment_instructions.md) with their names: q, F(q), eta, M(q), rival, R(a), S(a), full refitted gap, information gain.
Data: the eight measured rows of FoamDielInt at 5 GHz, one transmitter per row, as in activity 04 of `assess_shape_tracking_ideas` ([plan](../../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md), [results](../../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/results.md)).
**Not TG-002**: measured rows of one target, by the user's written instructions (the coordinator's decision). **A screening test on 8 starts of one target, all scored before: not a result to publish.**
E1 replays measured data. The prediction at a candidate view is the instructions' noise-free look-ahead; no simulated target is made for recovery.

## Questions

1. **Does a score computed before a view is added pick a view that helps?** For each rule: the rank of the picked view among all possible ones, and the image error after the refit.
2. **Do the full refitted gap and the information gain pass the user's line on the first added view?**
3. **How often is there a rival at all?** That is, a second state that passes the data check and differs.

## Who chose what

| Choice | Who |
|---|---|
| E1 itself: the data, the seven rules, three added views, the read-outs, the pass line, "no rule may use the true object" | The user, instructions of 22 December 2026 |
| Judge by image error and area error | The user, 2 December 2026 |
| Activity 04's settings and saved warm-ups; the base check; "the exhaustive arm is the reference and may be scored with the truth"; outside TG-002 | The coordinator, brief of 23 December 2026 |
| "do not cut cases, starts, draws or rules to meet a time" | The user through the coordinator, 23 December 2026 |
| The data check at 1.05; the band-0 hold as a declared approximation, centre first, then wall count; the stop table; six distinct starts or "incomplete"; no nearest-rival fits; the fit-free table of rival counts; the masking test | The coordinator, [decision](decision_plan_coordinator.md) of 23 December 2026, on `reviewer-codex`'s review |
| What is left under "My choices" | `investigator-fable`, proposed; accepted or changed by the review |

## Settings

Activity 04's, unchanged: `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted, the start's own view first.
The same endpoint rule, tie rule and records, through the same call ([`candidates.run`](../../../../experiments/join_measured_views/candidates.py)). Nothing under `solvers/` changes.
This is the region path (`fit_regions`), not the default TG-002 fit. In the terms of the [inverse information chain](../../../reference/inverse_information_chain.md): the scores read B6 (slider coordinates) and B7 (reciprocal sensitivities) and build B8's matrix themselves; C10 applies each move of a fit.

**One fit** is named (start kind, first view j, rows S). It is activity 04's fit: the start built from view j's saved single-view scene, the band-1 warm-up on row j, then band 2 on all rows of S.
- Rows are ordered j first, then the others going up in view number from j. So `host_2views` is (hosted, j, {j, j+2}) and `host_4views` is (hosted, j, {j, j+2, j+4, j+6}).
- **Every refit starts from view j's saved warm-up**, as activity 04's arms did. It does not continue from the last end state.

## Base check

Done on 23 December, before this plan: `host_2views` from views 1 and 7 run again with the current code.
Both repeat the saved records exactly: scene, stop reason, work units, stage losses and map hash. They took 12.5 s and 5.0 s under today's load; no fitted module has changed since.
**The run starts with all 32 saved fits of activity 04's Part A. If any differs, nothing else runs.**
Compared per fit: the scene, the fitted scene, the stop reason, the work units, the accepted states, the kept state, the misfit of each view, every stage (without wall time), the rows, the start scene, and the map.
**The map is compared as an array** (same shape, type and every value), not by file hash: see "Changes after the first launch".

## The fits

**The tree, the exhaustive reference.** Every row set S of one to four views, from every view j in it as the start.

| Start | Sets | Fits |
|---|---|---|
| Hosted (the rod in a host disc) | 1 to 4 rows | 8 + 56 + 168 + 280 = 512 |
| Lone (the densest body alone) | 1 to 3 rows | 8 + 56 + 168 = 232 |

- 32 of the 744 are activity 04's saved fits: the base check.
- **The hosted fits from view j are the read-outs**: every way to add one, two and three views to view j.
- The other hosted fits and the lone fits give the states that the rules may compare. Four-row lone fits are not needed: no rule chooses after the third added view.
- **A failed fit stays in the record.** It is never a state, and a read-out that needs it is incomplete (below).

**The full refitted gap** needs held refits of its own: at most 1,152, and the same again for the masking test.

## The states a rule may use

At a step, the rows in use are S (one, two or three views). **The pool of S holds only states fitted to exactly the rows of S, from starts built from views of S:**
- the end state of the hosted fit and of the lone fit on S, from every view of S as the start;
- for one row: also view j's saved warm-up (the state the instructions name) and activity 37's saved single-view scene of view j.

A scene that appears twice is kept once. **The pool's best state is what a rule chooses with; it is not a read-out.** The read-out is always the hosted fit from view j.

Each state is scored on the rows of S only.
- **Crossing check first.** Each wall is sampled at 512 points. A state with a wall that crosses itself or another wall leaves the pool. The same check is applied to every retained scene of the run: shared solutions, full-gap minima and read-outs.
- **Misfit of a state:** the root mean square of its per-row relative misfits over S, at 64 nodes and again at 128 nodes. It is the fit's own loss up to a factor.
- **Data check, a relative tie:** a state passes when its misfit is within **1.05 times the best valid misfit, at 64 nodes and at 128 nodes**, each against the best at that node count. The 1.05 is activity 04's multiplier, set on 20 December for another purpose. It is not a noise test and claims no coverage.
- **Object 1** is the passing state with the lowest 64-node misfit; equal misfits go to the first state name. If the two node counts disagree so that no state passes, the set is **unresolved**: no score rule picks there, and the comparison is incomplete.
- **A rival** passes the data check and differs from object 1. With several, the lowest 64-node misfit is used.
- **"Differs":** the centre of the densest body is more than **a tenth of the acquisition wavelength** away, computed from the row wavenumber alone (5.996 mm); or the number of walls differs. **The centre is looked at first, then the wall count.**
- **No rival:** recorded, and a gap rule uses the farthest view, as the instructions say. The nearest state that differs and fails the check is saved with its misfit ratio and the reason; no fit and no score is made for it.
- **eta** is a residual scale, not a noise level: row r has eta_r = e ‖y_r‖ / √N, with N = 482 real numbers per row and e object 1's misfit. So M(q) = N Σ_r (relative misfit of row r)² / e². For a new row a, ‖F_a(q1)‖ stands for ‖y‖: known geometry and object 1's prediction, the same in every score and refit. The prior of H is in neither M nor the data check.

The densest body is activity 02's rule (highest permittivity; in a tie the largest area).

## The rules

a is a candidate view not in S. **No rule reads row a's measured values, the published target or any score.**

| Rule | Score of candidate a | Picks |
|---|---|---|
| Exhaustive | none: every possible view is fitted | reference, scored with the truth |
| Raw gap | R(a) = ‖(F_a(q2) − F_a(q1)) / eta‖² | largest |
| Quick refitted gap | S(a) = dᵀ (I + J_a H⁻¹ J_aᵀ)⁻¹ d, J_a and H at the rival, the held coordinates deleted | largest |
| Full refitted gap | the lowest M found on the rows of S plus object 1's prediction at a, the disputed quantity held at the rival's value | largest |
| Information gain | ½ log det (I + J_a H⁻¹ J_aᵀ) at object 1, nothing held | largest |
| Farthest | the smallest angle to a view in use | largest; ties go to the first view after j in cyclic order |
| Random | none | the average over all possible views |

Equal scores go to the farthest view, then to the first after j. This is fixed here, before any outcome.

**What is held, the same in the quick and the full gap.**
- **Centre dispute** (the rival's densest centre is beyond the tenth of a wavelength): the rival's densest wall is put at **band 0**: its place is kept and its size is free. Every other wall and every material are free.
  **This is an approximation to holding the centre alone.** It also stops that wall from changing shape, so it leaves the rival fewer ways to fit and **can overstate a gap**. A centre-only hold would need a change under `solvers/`; none is made.
  It is not a free-outline refit, and band 0 does not fix the outline exactly: a size move is a normal move.
- **Checks on every retained solution of a centre dispute:** the held wall is named before any material is changed; its centre has moved by at most **0.001 mm** from the rival's; and it is still the densest wall by the same rule. A solution that fails is left out and counted.
- **Wall count alone** (the centres agree, the number of walls differs): nothing is held. The fixed topology keeps the count, and every centre and shape may move. A retained solution in which a wall has lost its contrast (the two permittivities within 1%) no longer has that many walls: it is left out and flagged.

**H** is the Gauss–Newton matrix of the rows of S in the units above, plus a weak prior that keeps it invertible: a step of 150 mm (the box width) in a wall coordinate, or of the whole material range in log-permittivity, costs one unit.

**Full refitted gap, the search**, per candidate a:
- **Six distinct starts** from a fixed list, by actual scene, each of which holds the disputed quantity: the rival itself; its free walls as discs of equal area, then of radius 1.25, 0.8, 1.5 and 0.67 times that; its walls with the other materials at 1.2 and at 2.0; its densest material at 1.2, 1.5, 2.0, 2.5 and 3.0.
  Then a reserve: the held wall at 1.25, 0.8, 1.5 and 0.67 times its size about its own centre; the densest material at 1.1, 1.35, 1.75, 2.25, 2.75 and 3.2.
  The first six that the solver's scene check and the crossing check accept are launched. **With fewer than six, the candidate is incomplete; the number is never lowered.**
- **The unchanged rival counts as a feasible point**, so a search cannot return worse than no refit.
- Then every retained end state is scored on every candidate, and each candidate is refitted once more from the two best end states of the *other* candidates. Their sources are recorded.
- **Sharing stays inside one (S, object 1, rival, constraint).** Nothing is shared from a larger row set.
- The gap is the lowest M found, also recomputed at 128 nodes. **It is an upper bound, found by search.** The single-start gap (the refit from the rival itself) is kept beside it.
- It is computed where the rule's own path goes: at most 8 sets at each step, 7 + 6 + 5 candidates, 8 fits each. The cheap scores are computed for all 92 sets.

**An incomplete comparison is never turned into something else.** A missing candidate score, a failed or incomplete search, an unresolved set, or a reference fit that failed or crosses: no pick is made or no rank is read there, the start is shown as incomplete, and it is not a fallback, a large gap or a dropped start.

## What can reach a pick: the masking test

The picker is given the rows in use, the states fitted to them and the antenna positions of the other views. It is not given all-row residuals, maps, scores or the measured values or norms of an unopened row.
- All rows are read through one reader. A view not in use is reduced to its antennas.
- **The masking test, after the fits are cached:** every score and every held refit is run again with the scattered values of all unopened rows replaced by random numbers at that reader, and with the truth module blocked. The passing states, object 1, the rival, the scales, every score and every pick must be the same (numbers to 10⁻⁹ relative).
- **The picks are written and hashed only if the test passes, and committed before the report runs.** The report refuses to score anything else.

## Read-outs

For each rule, each of the three added views and each of the 8 starting views, on the hosted refit from view j:
- image error (activity 37's scorer against the published circles), the distance of the densest body from the published rod, and the area errors;
- **rank** of the picked view among the possible ones at that step (7, 6, then 5), by image error, 1 the lowest; ties share the mean rank;
- how the pick was made: by score, by the fallback, or incomplete;
- for the gap rules: **how often a rival was used, how often that changed the farthest pick, and the paired image errors there**;
- cost of the tree, the scoring and the held refits: wall time, factorisations (one per solve) and right-hand sides (one per solve, and 241 per reciprocal batch on kept factors: one per receiver).

Also: the random path average and the best path by the truth, each given apart from the same-rows mean that judges a pick; and the single-start gap against the many-start gap wherever a search ran.

**One table without fits, picks or verdict** (the coordinator's): for row sets of one, two and three views, and along the farthest-view path of the 8 starts, how many hold a differing state within 1.05, 1.25, 1.5 and 2 times the best misfit, with the absolute misfits. It tells the user what a looser check would have had to work with.

## Pass or fail, fixed before any fit

**The line, per rule and per added view** (the user's), over **all eight** starts, fallback picks included:
- the picked view ranks above the middle in at least 6 of the 8 starts. "Above" is strict: rank below (n+1)/2, so 1 to 3 of 7, below 3.5 of 6, 1 or 2 of 5;
- and the mean image error over the 8 starts is strictly lower than the mean over all possible views from the same rows.

**The decision is read on the first added view**, where every rule faces the same seven views from each start. The second and third views are read by the same two tests and shown beside it; they cannot replace the first.

| First added view | Decision |
|---|---|
| Information gain passes | Its pass is reported, whatever the rival coverage. The full gap's counts are shown too. |
| Information gain fails; the full gap used a rival in at least 4 of its 8 picks | The full rule's eight-start reading applies. If it fails too: **stop the "active" line and keep E2.** |
| Information gain fails; the full gap used a rival in fewer than 4 picks | The eight-start reading is reported **by fallback**, and the full gap as **not tested on this target**. E2 is kept and the active decision goes to the coordinator and the user. Neither "both failed" nor a pass on fallback is declared. |

Four is a reporting convention; even four real picks can leave the fallback decisive, so the counts are always shown.
By chance alone a rule passes the rank part with probability about 0.07 on the first view, 0.14 on the second and 0.05 on the third (independent uniform picks, no ties).

## My choices, as the review left them

| # | Choice | Review |
|---|---|---|
| 1 | The pool holds only states fitted to the rows in use | Accepted, with the repeats removed and the read-out kept apart |
| 2 | The data check | **Changed** to activity 04's 1.05 at both node counts |
| 3 | "Differs" | **Changed** to the wavelength over ten, with the wall count as its own dispute |
| 4 | What is held | **Changed**: by dispute; the band-0 hold declared as an approximation and checked |
| 5 | The prior in H | Accepted |
| 6 | The decision on the first added view | Accepted, with the stop table above |
| 7 | Every refit starts from view j's warm-up | Accepted |
| 8 | The full refitted gap on its own path only | Accepted |
| 9 | An extra reading with the nearest rival | **Dropped**: no such fits; its misfit ratio and reason are saved |

## Chosen after seeing FoamDielInt

- **The hosted and lone starts and the host rule** (factor two, permittivity 1.5) come from activity 02, tried and scored on this target.
- **32 of the 744 tree fits are known**, scores included: `host_1view`, `host_2views`, `host_4views` and `lone_2views`. So for the first added view, the outcome of view j+2 is known: it places the rod from 7 of 8 starts.
- **I have seen activity 04's misfits and rod distances**, and my first text set its two cutoffs knowing them. Both are now replaced by values that do not come from them: the 1.05 of 20 December and the wavelength.
- **My expectation, written before the run:** a rival that passes the check will be rare, so the gap rules will mostly fall back to the farthest view. If so, the full gap is "not tested on this target". **No rival in this pool shows neither that the answer is unique nor that a fit was missed.**

## Run budget

- **Tree:** 744 fits. The saved Part A fits average 6.2, 11.8 and 14.9 s for hosted one, two and four rows and 4.3 s for lone two rows: about 10,000 s of fitting, about 25 minutes on 8 workers.
- **Scores:** at most 8 states on the rows in use, at two node counts, and sensitivities on 8 rows, for 92 sets: minutes. Twice, for the masking test.
- **Full refitted gap:** at most 1,152 held refits, and at most 1,152 more for the masking test. Two were timed, at 7.7 s and 1.3 s; that is an estimate, not a ceiling. If rivals are as rare as I expect, few run.
- 8 workers, one thread each, under the memory guard (a fit peaks at 0.34 GB). **No stop on time.**

## Commands and outputs

Code and tests, pushed before any fit: [`experiments/choose_measured_views/`](../../../../experiments/choose_measured_views/): `tree.py` (the fits), `scores.py` (pool, data check, cheap scores), `rules.py` (the picks), `full_gap.py` (the held refits), `picks.py` (the masking test and the lock), `report.py` (the only file that reads the truth), `launch.sh` and 29 tests (31 since the first launch).
The tests ran no fit of the plan. On throwaway folders: the scores, the masking test and the lock ran on activity 04's 32 saved fits, and the held-refit search ran once under a loosened check, to test the code only. The report's scoring repeats the image errors of activity 04's 24 saved hosted maps exactly.

Run folder: `results/active_sensing/2026-12-23_choose_measured_views/`. Launched once, detached:

```text
setsid nohup experiments/choose_measured_views/launch.sh 2026-12-23 8 >/dev/null 2>&1 &
```

It writes `launch.state` and `launch.log` there, refuses a second launch while one runs, and starts no new fit, search or step once a `stop` file exists. A relaunch continues from the records kept.
It runs, with `PYTHONPATH=solvers:.` and the `EMNerf` Python, one thread per process:

```text
python -m experiments.choose_measured_views.tree     --run-date 2026-12-23 --base-check --workers 8
python -m experiments.choose_measured_views.tree     --run-date 2026-12-23 --all --workers 8
python -m experiments.choose_measured_views.tree     --run-date 2026-12-23 --collect
python -m experiments.choose_measured_views.scores   --run-date 2026-12-23 --workers 8
python -m experiments.choose_measured_views.full_gap --run-date 2026-12-23 --workers 8
python -m experiments.choose_measured_views.scores   --run-date 2026-12-23 --workers 8 --masked
python -m experiments.choose_measured_views.full_gap --run-date 2026-12-23 --workers 8 --masked
python -m experiments.choose_measured_views.picks    --run-date 2026-12-23
```

It stops there. I commit `picks.json`, then run by hand:

```text
python -m experiments.choose_measured_views.report   --run-date 2026-12-23
```

- Committed: one compact record per fit (`tree_fits.json`), `scores.json`, the searches, `masking_test.json`, `picks.json`, the summary and the launcher's files: about 5 MB at most. Receipts, maps and the masked copies stay local in archives, with checksums.
- Report: `results.md` here, with one figure: for the first added view, per start, the image error of every possible view with each rule's pick marked.

## Limits known beforehand

- **Eight starts on one target, one frequency, all scored before.** A screening test.
- **The read-out follows one start's own fits.** The pool may hold a better state from another start on the same rows; it is used to choose, not read out.
- **Views are 45° apart: seven candidates at most.**
- **The data check is a relative tie**, with eta taken from the best fit. It supports no noise probability.
- **The band-0 hold is stricter than a centre hold** and can overstate both refitted gaps.
- **The full refitted gap is an upper bound**, and its refits run the solver's band-1 warm-up on the first row before the full stage.
- **The quick gap and the information gain ignore the material limits**: a material at 3.2 counts as free.
- **Four real picks of eight are few.** With fewer the gap rules are not tested here.

## Changes after the review

`reviewer-codex` reviewed the plan at `af0d130aa` ([review](review_plan_codex.md), `f77be8111`, verdict: hold). No fit ran for it. The coordinator accepted all four must-fix items and all notes ([decision](decision_plan_coordinator.md), `d8246b7d5`).

| Finding | Resolution |
|---|---|
| **1.** The data check was set knowing the rod errors, and twice the best misfit admits a clearly worse fit | The check is activity 04's 1.05, at 64 and at 128 nodes against the best valid misfit at each; invalid scenes go first; object 1 and the rival must both pass; ties go to the first state name; a node disagreement is "unresolved". The distance is the wavelength over ten, from the row wavenumber. The cutoffs are no longer justified by the published rod. Absolute misfits and ratios are saved for every state |
| **2.** The held quantity did not match the dispute | Centre first, then wall count. Centre: band 0 on the wall named before any material change, declared as an approximation that can overstate a gap, with a 0.001 mm drift check and a densest-wall check on every retained solution. Wall count alone: nothing held, lost contrast flagged and left out. The same in the quick and the full gap |
| **3.** The stop decision and the failure cases were not fixed | The review's table, on the first added view, over all eight starts with fallback picks; rival use, changed picks and paired outcomes shown apart. Failed slots stay in the record; the crossing check covers every retained scene; an incomplete comparison stays incomplete; score ties are fixed above. The inference "no rival, so a missed fit" is removed |
| **4.** Six different starts were not guaranteed | Distinct by actual scene, from the fixed list and a fixed reserve, each holding the disputed quantity; fewer than six is "incomplete"; the unchanged rival is a feasible point; sharing stays inside one (S, object pair, constraint), with sources recorded |
| Choices 1, 5, 6, 7, 8 | Accepted as the table under "My choices" says; the pool removes repeats and the read-out is kept apart from the choosing state |
| Choice 9, the nearest-rival fits | Dropped. The nearest excluded state's misfit ratio and reason are saved |
| What can reach a pick | One reader for all rows; the picker gets only S, its states and the antennas; the masking test must pass before the picks are locked, and the lock before the report |
| The coordinator's table | One fit-free table of differing states within 1.05, 1.25, 1.5 and 2 times the best misfit |
| Note, timings | Activity 04's averages are used; the two held-refit timings are an estimate, not a ceiling |
| Note, costs | Factorisations and individual right-hand sides for the tree, the scoring and the held refits; a reciprocal batch is 241 right-hand sides on kept factors |
| Note, measured data | Said in the header: a replay, and the prediction at a is the noise-free look-ahead |
| Note, ranks | Strict comparison with the middle, mean ranks for ties; 3.5 of 6 is the middle. The random path average is given apart from the same-rows mean |
| Note, commands and the link | The exact commands are above; the link to `candidates.py` is fixed |

## Changes after the first launch

**First launch, 23 December, 13:10:41 UTC** (process 2248928, 8 workers, commit `161e3def5`): the base check ended at 13:11:38 with exit 1, "0 of 32 repeat the saved records exactly". Nothing else ran. Its lines stay in `launch.log`.
- **What differed:** in all 32 fits every compared field was the same except the map's file hash.
- **Why:** `map.npz` also stores `case_id`, the fit's name. This tree names a fit `hosted` where activity 04 wrote `host_1view`, so the files differ and the images do not.
  The coordinator found it and I confirmed it: in all 32 pairs `case_id` is the only entry that differs, and the permittivity image is identical (64 by 64, same type, every value).
- **My base check before the plan** ran activity 04's own arms under their own names, so it could not meet this.
- **The change (the coordinator's decision, 23 December):** the base check compares the map's permittivity array in place of the file hash. Every other field and the stop rule are as strict as before.
  As coded, every entry of the map file but the name must be the same: the image, the schema and the method.
- **Two tests added** (31 in all): a saved map under another fit name passes; one map value changed by the smallest step fails, as do another type, another shape, another method and a missing file.
- **The 32 fits of the first launch are valid and kept.** With the new comparison they pass, 32 of 32, without a new fit. No fit setting, row, state or rule changed.
- **Relaunched once** with the same command, on the coordinator's go. The relaunch reads the 32 records, checks them and goes on to the tree.
