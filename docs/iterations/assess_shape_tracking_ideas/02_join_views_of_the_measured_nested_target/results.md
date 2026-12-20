# Results: joined from each view's own bodies the fit gains nothing by the fixed rule; a lone body lands on the rod's centre from eight views; with a host offered every start ends at the rod and the foam, and one view's row already places the rod in five of eight

Run on 20 December 2026 by `investigator-claude`, under the [plan](plan.md) at `f02b93d89`, after `reviewer-claude`'s [review](review_reviewer_claude.md) and the coordinator's go.
Fits from 04:16:51 to 04:20:41 UTC, four at a time on the CPU. The reading rules were fixed before the run and are applied as written.
**Development rows: the eight measured rows of FoamDielInt were scored on 2 December. Nothing here is an advantage.** Nothing under `solvers/` changed.
**Changed on 20 December 2026 after `reviewer-claude`'s [review](review_results_reviewer_claude.md)** (`ea9c74bed`, verdict: fix, wording and figure). Every number recounted; no fit was run and no reading changed. Each change is listed at the end; the text before it is at commit `9f7bb428d`.

**Earlier work, added on 20 December 2026.** A nested model of this target was fitted before: [activity 05](../../recover_multiple_interfaces/05_compare_held_out_views/results_measured_circular_models.md) of `recover_multiple_interfaces`, 1 December, fitted exact circles to several views of FoamDielInt at 5 GHz and reached 8 to 10% misfit, 2.4 mm from the published place. So the hosted scene's 9% misfit and its offset repeat that result. What is new here is the free-shape fit from starts built from single-view scenes, and the comparison of start topologies.

## Answer

1. **By the plan's rule: "no gain from joining".** Started from each view's own saved bodies, eight rows fitted at once put the densest body within 3 mm of the published rod centre in 1 of 8 fits. Two rows 90° apart do so in 1 of 8. The rule needed six in both arms.
2. **The reason is in the scene, not in the views.** The saved scenes hold a dense body and one or two foam-like bodies beside it. Fitted to several views, these move towards each other. Six of the eight `eight` fits returned an earlier state because their last states broke the clearance between two bodies; four of those six stopped with every step refused, and two used up their 16 moves.
3. **The one saved scene with a single body lands on the rod's centre in every joint arm.** View 4's: 0.2 mm from two views, 0.8 mm from four, 0.5 mm from eight. Only its centre: the body grows to 26.7 mm, at permittivity 2.58 to 2.62.
4. **A lone dense body lands within 0.5 mm of the published rod centre in 8 of 8, by the plan's rule for the added `densest` arm.** Each view alone was 13.3 to 23.7 mm off. **A range fix is not shown apart from a balance**: only eight views were run, every row's misfit rises (64 of 64), and the body stands in for rod and foam. Its image error is 0.793.
5. **With a host offered, the eight starts end at one scene (the `rod_in_host` diagnostic).** Image error **0.323** [0.312, 0.326]. Rod radius 15.8 mm against 15.5 published; foam radius 39.7 mm against 40; foam permittivity 1.44 against 1.45. The scene explains each of the eight measured rows to 8 to 10%.
6. **Most of that is the host, not the eight views.** Each fit first refits view j's row alone at band 1. With the host, that warm-up already places the rod within 2.3 mm in 5 of 8 starts, at image error 0.33 to 0.39. All eight rows together bring in the other three and end every start at one scene. A one-view host fit at the plan's settings was not run.
7. **The plan's other two bars are not passed.** The `eight` arm's mean image error is 0.933: not below 0.566, its own maps averaged, and not below 0.475, the rod alone.
8. **What the host result is not.** It is not a joining result for five of the eight starts, and not a lead: the nesting was supplied by a rule chosen after seeing the target's class, the rows were scored before, and no comparator was run on the eight rows together.

![The truth, one view alone, eight maps averaged, and the three eight-view fits](figures/joined_views.png)

Dashed: the published rod and foam. Orange and green: fitted walls from all eight starts. Each map is the fit whose image error is the median of its arm.

## Every arm

Mean over the eight fits, with the lowest and highest in brackets. An empty map scores 1 on the image error.

| Arm | Rows | Start | Image error | Rod centre off, mm | Within 3 mm | Rod area error | Whole-target area error | Misfit of a fit on its rows | Returned: last state / earlier / start |
|---|---|---|---|---|---|---|---|---|---|
| Activity 37, each view alone | 1 | a centred box | 1.069 [0.979, 1.176] | 17.6 [13.3, 23.7] | 0 of 8 | 1.400 | 0.911 | – | – |
| `one`, the control | 1 | saved scene | 1.067 [0.979, 1.176] | 17.4 [13.5, 23.7] | 0 of 8 | 1.398 | 0.910 | 0.12 [0.08, 0.25] | 7 / 0 / 1 |
| `two` | 2 | saved scene | 0.880 [0.792, 1.035] | 7.7 [0.2, 11.7] | **1 of 8** | 1.200 | 0.746 | 0.39 [0.29, 0.53] | 2 / 6 / 0 |
| `four` | 4 | saved scene | 0.870 [0.720, 1.047] | 7.9 [0.8, 12.4] | 1 of 8 | 1.101 | 0.711 | 0.47 [0.30, 0.61] | 1 / 7 / 0 |
| `eight` | 8 | saved scene | 0.933 [0.828, 1.012] | 10.9 [0.5, 18.8] | **1 of 8** | 1.258 | 0.776 | 0.51 [0.31, 0.63] | 1 / 6 / 1 |
| `densest` (added) | 8 | the dense body alone | 0.793 [0.732, 0.829] | 0.5 [0.4, 0.5] | 8 of 8 | 1.482 | 0.633 | 0.38 [0.31, 0.51] | 8 / 0 / 0 |
| `rod_in_host` (diagnostic) | 8 | the dense body in a host disc | **0.323** [0.312, 0.326] | 1.9 [1.9, 1.9] | 8 of 8 | 0.136 | 0.080 | 0.09 [0.09, 0.09] | 8 / 0 / 0 |

- **"Misfit" is truth-free**: the norm of predicted minus measured over the norm of measured, as a root mean square over the rows a fit used.
- **"Returned"** follows the endpoint rule of the plan: the last accepted state that passes the geometry check, if it explains the fitted rows better than the start.
- **Registered image error**, the best shift of the published circles within 5 mm: `one` 0.933, `eight` 0.791, `densest` 0.780, `rod_in_host` **0.192** [0.180, 0.206].
- Every fit is listed in the run's [summary](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/summary.md).

## The reading rules, as written

| Rule | Needed | Found | Reading |
|---|---|---|---|
| Base check | All eight replays end at the saved refit's scene, stop reason and work units | 8 of 8 exact | Passed |
| "Joining fixes the range" | Within 3 mm in at least six of eight fits, in `eight` and in `two` | 1 of 8 and 1 of 8 | **"No gain from joining"** |
| "The joint fit beats joining on paper" | `eight` mean image error below 0.566 | 0.933 | No |
| "It draws foam-material bodies" | `eight` mean image error below 0.475 | 0.933 | No |
| `densest`: "joining fixes the range of a lone body" | Within 3 mm in at least six of eight | 8 of 8 | Passed as written, on eight views only. Every row's misfit rises, so a balance is not ruled out. One of the eight was seen as a throwaway |
| `rod_in_host` | A diagnostic, no rule | The rod is inside the host at the end in 8 of 8. That is the topology label, which the fit cannot change; the walls stay about 19 mm apart, and every end state passed the geometry check | Reported only |

## Why the plan's arms gain nothing: the bodies collide

- **What a saved scene holds.** In seven of the eight, a rod-sized body of permittivity 2.85 to 3.2 and one or two more: weak bodies of 1.36 to 1.71 at the foam's lit face, and in two views a small dense one. View 4's holds the rod-sized body only.
- **What the joint data ask for.** The dense body should move back onto the rod, and the weak material should surround it. Separate bodies cannot do that: they may not touch, and `fit_regions` keeps the start's topology.
- **What the fits did.** In `eight`, six fits returned an earlier accepted state because their last states broke the clearance between two bodies; one kept its start. Four of the six stopped with every step refused; views 5 and 7 used up their 16 moves. The densest body ended 9.9 to 18.8 mm off in those seven.
- **The control.** `one`, the same rule on one view, leaves the saved fits where they were: 17.4 mm off against 17.6. So another 160 work units change little. Seven of the eight hit the work limit again, and a larger budget was not tried.

## What the misfit says without the truth

Mean of the per-row misfits on the rows named, pooled over the eight fits of an arm, by the scene a fit returned. As root mean squares the three joint arms from saved scenes read 0.400, 0.480 and 0.520.

| Scene | On its own fitted rows | On rows it was not fitted to |
|---|---|---|
| One view's scene (`one`) | 0.12 [0.08, 0.25] on its own row | **0.69** [0.49, 0.86] on the other seven |
| Two views (`two`) | 0.38 | 0.47 on the other six |
| Four views (`four`) | 0.46 | 0.45 on the other four |
| Eight views, own bodies (`eight`) | 0.50 | – |
| Eight views, a lone body (`densest`) | 0.38 | – |
| Eight views, a host offered (`rod_in_host`) | **0.09** [0.08, 0.10] | – |

- **A single view's answer does not carry over.** It explains its own row to 12% and the other seven to 69%.
- **Only the host scene explains all eight rows**, and better than the single-view scene of that row on seven of the eight rows. On row 1 it is 0.095 against 0.089.
- **So the data tell the three eight-view answers apart without the truth**: 0.50, 0.38 and 0.09. A rule that offers both topologies and keeps the lower misfit was not fixed beforehand and is not claimed.

## Misfit row by row

The plan's per-row report: the misfit of each fitted row, as a mean over the fits of an arm that used it with the lowest and highest in brackets, beside the `one` fit's misfit on its own row.

| Row | `one` on its own row | `two` | `four` | `eight` | `densest` | `rod_in_host` |
|---|---|---|---|---|---|---|
| 1 | 0.089 | 0.338 [0.294, 0.382] | 0.406 [0.318, 0.502] | 0.477 [0.320, 0.629] | 0.388 [0.314, 0.510] | 0.095 [0.095, 0.097] |
| 2 | 0.125 | 0.424 [0.355, 0.493] | 0.448 [0.317, 0.555] | 0.508 [0.307, 0.651] | 0.400 [0.320, 0.531] | 0.094 [0.094, 0.094] |
| 3 | 0.099 | 0.419 [0.315, 0.523] | 0.516 [0.323, 0.792] | 0.532 [0.329, 0.750] | 0.399 [0.324, 0.520] | 0.092 [0.092, 0.093] |
| 4 | 0.247 | 0.471 [0.288, 0.654] | 0.504 [0.294, 0.628] | 0.518 [0.291, 0.707] | 0.365 [0.291, 0.485] | 0.089 [0.088, 0.089] |
| 5 | 0.089 | 0.322 [0.317, 0.327] | 0.398 [0.300, 0.553] | 0.499 [0.282, 0.609] | 0.367 [0.293, 0.486] | 0.081 [0.081, 0.081] |
| 6 | 0.077 | 0.280 [0.274, 0.286] | 0.421 [0.289, 0.525] | 0.425 [0.077, 0.619] | 0.362 [0.287, 0.483] | 0.076 [0.076, 0.077] |
| 7 | 0.089 | 0.358 [0.285, 0.432] | 0.488 [0.274, 0.698] | 0.549 [0.326, 0.741] | 0.394 [0.321, 0.514] | 0.080 [0.080, 0.080] |
| 8 | 0.116 | 0.465 [0.406, 0.524] | 0.495 [0.311, 0.641] | 0.508 [0.271, 0.733] | 0.393 [0.313, 0.521] | 0.086 [0.085, 0.086] |
| **Fitted rows above their `one` misfit** | | **16 of 16** | **32 of 32** | **63 of 64** | **64 of 64** | **8 of 64** |

- **The plan reads a rise on every row as a compromise.** That is what the four arms without a host show, the lone body included.
- **The host scene is not a compromise.** It is above the `one` misfit on row 1 only, 0.095 against 0.089, and below it on the other seven rows in every fit. This is the strongest truth-free point of the run.
- The one `eight` row not above is view 6's fit, which kept its start.

## After the warm-up on one row

Every fit first refits view j's row alone at band 1. Where each fit stood then, before any other row was used, read from the solver's saved states.

| Arm | Rod centre off, mm, by first view 1 to 8 | Within 3 mm | Image error then |
|---|---|---|---|
| `one`, `two`, `four`, `eight` (the same start and row) | 14.9, 17.0, 19.0, 23.7, 13.4, 19.3, 17.1, 16.4 | 0 of 8 | 1.064 [0.954, 1.176] |
| `densest` | 21.6, 23.1, 24.5, 23.7, 22.6, 23.1, 23.3, 22.2 | 0 of 8 | 1.185 [1.162, 1.213] |
| `rod_in_host` | 1.9, 2.1, **21.0**, **27.7**, 0.7, 1.4, **19.1**, 2.3 | **5 of 8** | 0.586 [0.329, 1.048] |

- **With the host, one row places the rod in five starts**, at image error 0.33 to 0.39. Views 3, 4 and 7 are left 19.1 to 27.7 mm off, at 0.90 to 1.05.
- **The eight rows then bring those three in** and end all eight starts at one scene, from 0.586 on average to 0.323.
- **Without the host, one row places nothing**, and the lone body moves further off.
- **A band-1 warm-up of 16 moves is a lower bound** on what one view can do with a host. The fit at the plan's settings, band 2 and 160 units, is activity 04's first arm.

## The host scene against the published target

All eight `rod_in_host` fits end within 0.1 mm and 0.002 in permittivity of each other.

| Quantity | Fitted | Published |
|---|---|---|
| Rod radius | 15.8 mm | 15.5 mm |
| Rod permittivity | 3.20, **the upper limit of the allowed range** | 3 |
| Rod centre | (−6.9, −0.3) mm | (−5, 0) mm |
| Foam radius | 39.7 mm | 40 mm |
| Foam permittivity | 1.44 | 1.45 |
| Foam centre | (−2.6, −0.7) mm | (0, 0) mm |
| Rod centre from the foam centre | 4.3 mm | 5 mm |

- **The whole scene sits 2 to 3 mm from the published frame**, which is why the registered image error, 0.192, is lower than the plain one, 0.323.
- **Fifteen of the sixteen stages ended on the limit of 16 moves**, so the fits are not converged by their own tests. View 4's warm-up stopped with no decreasing step.
- **The lone body shows what the host is for.** Without it the body grows to 19.1 mm at permittivity 3.2 in three fits (misfit 0.51), or to 26.7 mm at 2.58 in five (0.31): one body standing in for rod and foam. Its centre lies between the host fit's rod and foam centres, so its 0.4 to 0.5 mm from the published rod centre is no sign of precision.

## Beside the comparators

Image error on FoamDielInt. **The comparators' "joined" numbers are pixel averages of their eight saved single-view maps. MR-CSI, BIM and GauGal can take all views at once and were not run so.**

| Method | Each view alone | Eight views |
|---|---|---|
| Our boundary fit, own bodies (`eight`) | 1.067 | 0.933, fitted at once |
| Our boundary fit, a lone body (`densest`) | | 0.793, fitted at once |
| Our boundary fit, a host offered (`rod_in_host`, diagnostic) | | **0.323**, fitted at once; registered 0.192 |
| Our boundary fit, maps averaged on paper | 1.069 | 0.566 |
| GauGal, maps averaged | 0.850 | 0.692 |
| MR-CSI, maps averaged | 0.856 | 0.706 |
| BIM, maps averaged | 0.953 | 0.863 |
| The trained April network, maps averaged | 0.379 | 0.300; registered 0.287 |

No lead is read from this table: the rows are development rows, and the host is a diagnostic. That holds for the registered 0.192 beside the network's 0.287 as well.

## Settings as run

| Item | Value |
|---|---|
| Rows | The eight saved rows of FoamDielInt: TM, 5 GHz, 241 receivers, one transmitter each |
| Fit | `fit_regions`, shape band 2, 64 nodes, materials 1.0 to 3.2, box ±75 mm, 16 moves per stage, 160 work units for each row fitted |
| Starts | The exact scene activity 37 scored for view j; or its densest body alone; or that body in a host disc of twice its area radius at permittivity 1.5 |
| Driver | [`run.py`](../../../../experiments/join_measured_views/run.py) at `f02b93d89`, 12 tests; report by [`report.py`](../../../../experiments/join_measured_views/report.py) |
| Launcher | [`launch.sh`](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/launch.sh), with its [state](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/launch.state) and [log](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/launch.log) |

- **The base check passed exactly.** Each of the eight replays ends at the saved refit's scene, with the same losses, stop reason and work units.
- **No fit failed.** 48 fits with status `ok`. Every eight-row fit completed; some `one` and `two` fits ended on their work limit.
- **Time.** 812 s for the 48 fits and 69 s for the replays, in under four minutes on the wall. An eight-row fit took 6 to 72 s.
- **Budget.** 8 replays and 48 fits: 56 of the 64 the coordinator set. Three throwaways before the run.

## Deviations from the plan

- **None in the arms, the rules or the settings.**
- **The per-row misfit table the plan asked for was missing from the first text.** It is under "Misfit row by row" now.
- **Records.** Each fit's `record.json` is committed as it is. The solver's receipts and the maps are in one archive per arm, without the restart file `checkpoint.json`.

## Limits

- **One measured target, eight rows, already scored.** A development reading.
- **The host is supplied.** Its rule is fixed and takes no published value, but it was chosen after seeing that the target is a rod in a foam cylinder. Its start permittivity, 1.5, is near the published 1.45.
- **`densest` and `rod_in_host` were proposed after three throwaways**, one of which was a `densest` fit. The endpoint rule's walk-back was written after another.
- **The rod's permittivity ends on the allowed limit**, so its true best value is not known from this run.
- **The fits stopped on the move limit**, not on convergence.
- **Eight starts, one data set.** The six-of-eight counts of the eight-row arms measure how much the start decides.
- **Two views were tested from the saved bodies only.** A lone body on two views is not tested. For the hosted rod, one row's warm-up already places it in 5 of 8 starts; a full one-view host fit is not run here. It is the first arm of activity 04.
- **The host's three warm-up misses (views 3, 4 and 7) may come from the start or from band 1.** These runs cannot tell which.
- **No comparator was run on several rows at once.**
- **The published position is nominal.** The fitted scene is offset from it by 2 to 3 mm as a whole.

## What could follow

None of this is started; each needs the coordinator's word, and the first two together pass the budget of 64 fits.

1. **How few views does the host fit need?** `rod_in_host` on one, two and four views: 24 fits. One view comes first.
2. **The lone body on two views**: 8 fits. It is the review's symmetry test without the collision.
3. **A truth-free choice of topology**: offer the lone body and the hosted rod, keep the lower misfit, with the rule fixed beforehand.
4. **The comparators on the eight rows together**, and the two touching targets.

## Evidence

- Raw fits: [`results/multiple_interfaces/2026-12-20_join_measured_views/`](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/), commit `5b6fa3c8f`. One record per fit; receipts and maps in one archive per arm.
- Scores and readings: [summary.json](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/summary.json), [summary.md](../../../../results/multiple_interfaces/2026-12-20_join_measured_views/summary.md).
- Throwaways: [`2026-12-20_join_measured_views_throwaway/`](../../../../results/multiple_interfaces/2026-12-20_join_measured_views_throwaway/), commit `4cf7ebc71`.
- Code: driver and tests at `f02b93d89`; report script and figure at `b8370544d`.
- The plan's [review](review_reviewer_claude.md).

## Changes after the review

`reviewer-claude` reviewed this file at `9f7bb428d` ([review](review_results_reviewer_claude.md), `ea9c74bed`, verdict: fix, wording and figure). It recounted every number with its own script and found every rule applied as written. The coordinator accepted all items.

| Finding | Resolution |
|---|---|
| **1.** The text gave the eight views the rod's placement, but the host did most of it | The title, answers 5, 6 and 8, the limits and "What could follow" now say it: with a host, one row's warm-up places the rod within 2.3 mm in 5 of 8 starts, and the eight rows bring in the other three. "Against 1.067 for one view" is gone from answer 5. A new section, "After the warm-up on one row", gives each start. The eight one-view host fits run in activity 04, as its first arm |
| **2.** In the figure the host bar read as a lead and as a joining gain | The bar is labelled "8 views, host (diagnostic)", outlined and hatched, and the footnote names it. The side text adds the one-view line |
| **3.** "A lone dense body fixes the range from every start" claimed too much | Title, answer 4 and the readings table: it lands within 0.5 mm in 8 of 8 by the plan's rule for that arm; eight views only, every row's misfit rises, the body stands in for rod and foam, so a range fix is not shown apart from a balance |
| **4.** The per-row misfit report was missing, and one claim about it was wrong | "Misfit row by row" gives the table and the counts: 16 of 16, 32 of 32, 63 of 64, 64 of 64 and 8 of 64. The claim now reads "on seven of the eight rows; on row 1, 0.095 against 0.089". The pooled table says what it averages. The omission is listed under "Deviations" |
| Note 1, "inside the host" is the topology label | Said in the readings table, with the wall gap and the geometry check |
| Note 2, 15 of the 16 stages ended on the move limit | Corrected |
| Note 3, four of the six stopped with every step refused; two used up their moves | Answer 2 and "What the fits did" |
| Note 4, "more work alone changes nothing" claimed too much | Now: another 160 units change little; seven of eight hit the limit again. The fit table of the run's summary shows the fit's own stop reason beside the last stage's |
| Note 5, view 4's body lands at its centre only | Answer 3 |
| Note 6, time | 812 s for the fits, 69 s for the replays |
| Note 7, two end states of the lone body | Under "The host scene against the published target" |
| Note 8, the registered 0.192 beside the network's 0.287 | The sentence under the comparator table covers it |
| Note 9, the three warm-up misses | Under "Limits" |

Row 3 of `slides_for_monday.md` is not my file; its "0.32, against 1.07 for one view" needs the same change.

