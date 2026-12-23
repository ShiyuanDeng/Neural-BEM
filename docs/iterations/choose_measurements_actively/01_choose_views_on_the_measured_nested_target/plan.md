# Plan: choose views on the measured nested target (E1, a replay of FoamDielInt)

**Written on 23 December 2026 by `investigator-fable`, on the coordinator's brief** (`5c9086afe`, time limit as corrected in `9127d5e43`).
It runs E1 of the user's [instructions](../source_experiment_instructions.md) with their names: q, F(q), eta, M(q), rival, R(a), S(a), full refitted gap, information gain.
Data: the eight measured rows of FoamDielInt at 5 GHz, one transmitter per row, as in activity 04 of `assess_shape_tracking_ideas` ([plan](../../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md), [results](../../assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/results.md)).
**Not TG-002**: measured rows of one target, by the user's written instructions (the coordinator's decision). **A screening test on 8 starts of one target, all scored before: not a result to publish.**

## Questions

1. **Does a score computed before a view is added pick a view that helps?** For each rule: the rank of the picked view among all possible ones, and the image error after the refit.
2. **Do the full refitted gap and the information gain pass the user's line?** If both fail, the "active" line stops and E2 is kept.
3. **How often is there a rival at all?** That is, a second state that passes the data check and differs.

## Who chose what

| Choice | Who |
|---|---|
| E1 itself: the data, the seven rules, three added views, the read-outs, the pass line, "no rule may use the true object" | The user, instructions of 22 December 2026 |
| Judge by image error and area error | The user, 2 December 2026 |
| Activity 04's settings and saved warm-ups; the base check; "the exhaustive arm is the reference and may be scored with the truth"; outside TG-002 | The coordinator, brief of 23 December 2026 |
| "do not cut cases, starts, draws or rules to meet a time" | The user through the coordinator, 23 December 2026 |
| Everything under "My choices" below | `investigator-fable`, proposed |

## Settings

Activity 04's, unchanged: `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted, the start's own view first.
The same endpoint rule, tie rule and records, through the same call ([`candidates.run`](../../../experiments/join_measured_views/candidates.py)). Nothing under `solvers/` changes.

**One fit** is named (start kind, first view j, rows S). It is activity 04's fit: the start built from view j's saved single-view scene, the band-1 warm-up on row j, then band 2 on all rows of S.
- Rows are ordered j first, then the others going up in view number from j. So `host_2views` is (hosted, j, {j, j+2}) and `host_4views` is (hosted, j, {j, j+2, j+4, j+6}).
- **Every refit starts from view j's saved warm-up**, as activity 04's arms did. It does not continue from the last end state.

## Base check, done

On 23 December, before this plan: `host_2views` from views 1 and 7 run again with the current code.
Both repeat the saved records exactly: scene, stop reason, work units, stage losses and map hash. They took 12.5 s and 5.0 s under today's load; no fitted module has changed since.
The run repeats it on all 32 saved fits of activity 04's Part A. **If any differs, the run stops.**

## The fits

**The tree, the exhaustive reference.** Every row set S of one to four views, from every view j in it as the start.

| Start | Sets | Fits |
|---|---|---|
| Hosted (the rod in a host disc) | 1 to 4 rows | 8 + 56 + 168 + 280 = 512 |
| Lone (the densest body alone) | 1 to 3 rows | 8 + 56 + 168 = 232 |

- 32 of the 744 are activity 04's saved fits, run again as the base check.
- The hosted fits from view j are the read-outs: every way to add one, two and three views to view j.
- The other hosted fits and the lone fits give the states that the rules may compare (below). Four-row lone fits are not needed: no rule chooses after the third added view.

**The full refitted gap** needs fits of its own: at most 1,152 (below).

## The states a rule may use

At a step, the rows in use are S (one, two or three views). **The pool of S holds only states fitted to rows of S:**
- the end state of the hosted fit and of the lone fit on exactly S, from every view of S as the start;
- for one row: also view j's saved warm-up (the state the instructions name) and activity 37's saved single-view scene of view j.

Each state is scored on the rows of S only.
- **Misfit of a state:** the root mean square of its per-row relative misfits over S. It is the fit's own loss up to a factor.
- **eta:** not known for measured rows. It is taken from the best state: row r has eta_r = e ‖y_r‖ / √N, with N = 482 real numbers per row and e the best state's misfit. So M(q) = N Σ_r (relative misfit of row r)² / e², and the best state has M = N |S|.
- **Self-crossing:** each wall is sampled at 512 points. A state with a wall that crosses itself or another wall leaves the pool.
- **Data check:** a state passes when its misfit is at most twice the best state's, at 64 nodes and again at 128 nodes.
- **Object 1** is the best state. **A rival** passes the data check and differs from object 1: the centre of its densest body is more than 6 mm away, or it has a different number of walls. With several rivals, the one with the lowest misfit is used.
- **No rival:** recorded, and the rule uses the farthest view, as the instructions say.

The densest body is activity 02's rule (highest permittivity; in a tie the largest area). Its centre is the quantity of interest.

## The rules

a is a candidate view not in S. F_a is the predicted row at view a, in the units above with ‖F_a(q1)‖ in place of ‖y‖. **No rule reads row a's measured values, the published target or any score.**

| Rule | Score of candidate a | Picks |
|---|---|---|
| Exhaustive | none: every possible view is fitted | reference, scored with the truth |
| Raw gap | R(a) = ‖(F_a(q2) − F_a(q1)) / eta‖² | largest |
| Quick refitted gap | S(a) = dᵀ (I + J_a H⁻¹ J_aᵀ)⁻¹ d, J_a and H at the rival, the held coordinates deleted | largest |
| Full refitted gap | the lowest M found on the rows of S plus object 1's prediction at a, the rival's rod held | largest |
| Information gain | ½ log det (I + J_a H⁻¹ J_aᵀ) at object 1, nothing held | largest |
| Farthest | the smallest angle to a view in use | largest; ties go to the first view after j |
| Random | none | the average over all possible views |

- **Held:** the rival's densest wall keeps its place and outline (its slider coordinates a1, b1, a2, b2). Its size, every other wall and every material are free. The solver does this with band 0 on that wall; a probe on 23 December kept the centre to 10⁻⁹ mm.
- **H** is the Gauss–Newton matrix of the rows of S in the units above, plus a weak prior that keeps it invertible: a step of 150 mm (the box width) in a wall coordinate, or of the whole material range in log-permittivity, costs one unit.
- **Full refitted gap, the search.** For each candidate, six different starts from a fixed list, the first six that the solver's scene check accepts: the rival itself; its free walls replaced by discs of equal area, then of radius 1.25, 0.8, 1.5 and 0.67 times that; its walls with the other materials at 1.2 and at 2.0; its densest material at 1.2, 1.5, 2.0, 2.5 and 3.0.
  Then every end state is scored on every candidate, and each candidate is refitted once more from the two best end states of the others. The gap is the lowest M found. **It is an upper bound, found by search.**
- The full refitted gap is computed where its own path goes: 8 sets at each step, at most 7 + 6 + 5 candidates, 8 fits each. The cheap scores are computed for all 92 sets.

**Extra reading, mine, outside the pass line.** Where no state passes the data check as a rival, the three gap rules are also run with the nearest rival: the differing state with the lowest misfit, whether or not it passes. It is reported in its own rows. It adds at most 1,152 fits.

## Read-outs

For each rule, each of the three added views and each of the 8 starting views, on the hosted refit from view j:
- image error (activity 37's scorer against the published circles) and the distance of the densest body from the published rod;
- **rank** of the picked view among the possible ones at that step (7, 6, then 5), by image error, 1 the lowest; ties share the mean rank;
- whether the pick used a rival or the fallback;
- cost: wall time, the solver's solves (one factorisation and one right-hand side each) and reciprocal batches (right-hand sides on kept factors, counted from the solver).

Also: the oracle path (the best view at each step by the truth), and the area errors of each end state.

## Pass or fail, fixed before any fit

**The line, per rule and per added view** (the user's):
- the picked view ranks above the middle in at least 6 of the 8 starts: rank 1 to 3 of 7, 1 to 3 of 6, 1 or 2 of 5;
- and the mean image error over the 8 starts is lower than the mean over all possible views from the same rows.

**Verdict of a rule: the line on the first added view.** There every rule stands on the same rows and the same seven candidates. The second and third views are read by the same line and reported beside it.
- **If fewer than 4 of a gap rule's 8 first picks used a rival, its verdict is marked "by fallback"**: it then says nothing about the score.
- **If both the full refitted gap and the information gain fail, the "active" line stops and E2 is kept** (the user's rule).
- If a rule's second or third reading differs from its verdict, the results say so and the coordinator decides.

By chance alone a rule passes the rank part with probability about 0.07 on the first view, 0.14 on the second and 0.05 on the third.

## My choices, each open to the review

1. **The pool holds only states fitted to the rows in use.** A state fitted to other rows would carry what unmeasured views say. "From other starts" is read as: the other views of S as the start.
2. **The data check is "at most twice the best misfit".** A noise test is not possible: the best states sit at 8 to 9% misfit, which is model error.
3. **"Differs" is 6 mm (a tenth of the wavelength) or another number of walls.**
4. **Held: the rod's place and outline, not its place alone.** The solver frees a wall by band; it cannot hold two coordinates of five.
5. **The prior in H.**
6. **The verdict is read on the first added view.**
7. **Every refit starts from view j's warm-up.** The other reading, to continue from the last end state, would not repeat activity 04.
8. **The full refitted gap runs on its own path only**, not on all 92 sets.
9. **The extra reading with the nearest rival.**

## Chosen after seeing FoamDielInt

- **The hosted and lone starts and the host rule** (factor two, permittivity 1.5) come from activity 02, tried and scored on this target.
- **32 of the 744 tree fits are known**, scores included: `host_1view`, `host_2views`, `host_4views` and `lone_2views`. So for the first added view, the outcome of view j+2 is known: it places the rod from 7 of 8 starts.
- **The factor of two and the 6 mm were set knowing activity 04's numbers**: hosted fits that place the rod sit at 0.05 to 0.10 misfit on their fitted rows, the others at 0.29 to 0.66; rods end within 3.1 mm or beyond 18 mm, and lone rod-sized bodies 4.9 to 5.8 mm off.
- **My expectation, written before the run:** a rival that passes the check will be rare after the first step, so the gap rules will mostly fall back to the farthest view. That would itself say: on this target the trouble is a missed fit, not ambiguous rows.

## Run budget

- **Tree:** 744 fits. Activity 04's times give about 10,000 s of fitting: about 25 minutes on 8 workers.
- **Scores:** forward solves and Jacobians of at most 8 states on 8 rows for 92 sets: minutes.
- **Full refitted gap:** at most 1,152 fits for the rule and 1,152 for the extra reading, about 8 s each at most (two timed at 7.7 s and 1.3 s): at most 40 minutes on 8 workers. Three waves, since each step's rows depend on the pick before.
- 8 workers, one thread each, under the memory guard (a fit peaks at 0.34 GB). No stop on time.

## Commands and outputs

- Code, pushed before any fit: `experiments/choose_measured_views/`: `tree.py` (the fits), `scores.py` (pool, rivals, cheap scores), `full_gap.py` (the held refits), `report.py` (the only file that reads the truth), with tests.
- Run folder: `results/active_sensing/2026-12-23_choose_measured_views/`, with a launcher, a state file and a stop file.
- Committed: one compact record per fit, the scores, the picks and the summary, about 5 MB at most. Receipts and maps stay local in archives, with checksums.
- Report: `results.md` here, with one figure: per start and step, the image error of every possible view, with each rule's pick marked.

## Limits known beforehand

- **Eight starts on one target, one frequency, all scored before.** A screening test.
- **The read-out follows one start's own fits.** The pool may hold a better state from another start on the same rows; the results give that reading beside.
- **Views are 45° apart: seven candidates at most.**
- **eta is an estimate from the best fit**, so "passes the data check" is relative.
- **The full refitted gap is an upper bound**, and its refits run the solver's band-1 warm-up on the first row before the full stage.
- **The quick gap and the information gain ignore the material limits**: a material at 3.2 counts as free.
