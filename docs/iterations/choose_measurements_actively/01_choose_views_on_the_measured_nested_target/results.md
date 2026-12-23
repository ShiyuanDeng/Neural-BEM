# Results: choose views on the measured nested target (E1, a replay of FoamDielInt)

**Run on 23 December 2026 by `investigator-fable`**, as the [plan](plan.md) says (revised after the review; the coordinator's go the same day).
**A screening test on 8 starts of one measured target, all scored before: not a result to publish.**

## The answer

**No rule passes the user's line on the first added view.**

| Rule, first added view | Picked by its score | Above the middle (needs 6 of 8) | Mean image error | Mean over all possible views | Reading |
|---|---|---|---|---|---|
| Information gain | 8 of 8 | **2 of 8** | 0.401 | 0.428 | fail |
| Raw gap, quick refitted gap, full refitted gap | **0 of 8** | 5 of 8 | 0.463 | 0.428 | fail, by fallback |
| Farthest view | (no score) | 5 of 8 | 0.463 | 0.428 | fail |

- **Information gain fails on rank.** Its picks have mean rank 4.12 of 7, the middle. Its mean image error is lower than the mean over the views, but two starts carry that.
- **The three gap rules were never tested.** In none of the 92 row sets does a second state pass the data check and differ. Each of their 24 picks is the farthest view.
- **The farthest view fails on the mean**: it picks the worst or near-worst view from starts 3 and 4.

**Decision, by the plan's table (third row):** information gain fails, and the full refitted gap used a rival in 0 of 8 picks. So the eight-start reading is reported by fallback and **the full refitted gap is not tested on this target**.
Neither "both failed" nor a pass is declared. **E2 is kept. Whether the "active" line stops goes to the coordinator and the user.**

![First added view](figures/first_added_view.png)

## The run

| | |
|---|---|
| First launch | 13:10:41 UTC, process 2248928, commit `161e3def5`. The base check stopped it at 13:11:38: 0 of 32 exact (see "Failures") |
| Relaunch | 13:16:59 UTC, process 2254175, commit `3c316d7ea`, 8 workers. Picks locked at 13:38:11 |
| Base check | 32 of 32 saved fits of activity 04 repeat, field by field and map value by map value |
| Tree | 744 fits, all ended "ok". 693 kept the endpoint, 48 an earlier state, 3 the start; 39 ended at the trial-solve cap |
| Scores | 92 row sets, none unresolved; 0 with a rival |
| Full refitted gap | 0 searches: no rival, so no held refit |
| Masking test | passed: 92 row sets compared, 0 differences |
| Picks | hash `c9387960…82d36`, committed in `eecfd0333` **before** the report read the truth |

Settings are the plan's, unchanged: activity 04's `fit_regions` fit, band 2, 64 nodes, the data check at 1.05 at 64 and 128 nodes, "differs" at a tenth of the wavelength (5.996 mm) or another wall count.

## First added view, start by start

Rank is among the seven possible views, 1 the lowest image error. "Views" gives the lowest and highest image error among the seven.

| Start | Views, low to high | Information gain: view, rank, error | Farthest: view, rank, error | Best view |
|---|---|---|---|---|
| 1 | 0.307 to 0.349 | 3, 4, 0.333 | 5, 3, 0.319 | 6 |
| 2 | 0.319 to 0.358 | 5, 4, 0.340 | 6, 1, 0.319 | 6 |
| 3 | 0.336 to 0.930 | 2, 4, 0.610 | 7, 5, 0.690 | 4 |
| 4 | 0.311 to 1.043 | 1, 3, 0.527 | 8, 6.5, 1.043 | 5 |
| 5 | 0.306 to 0.390 | 8, 5, 0.337 | 1, 7, 0.390 | 4 |
| 6 | 0.305 to 0.372 | 8, 7, 0.372 | 2, 1, 0.305 | 2 |
| 7 | 0.326 to 0.889 | 8, 4, 0.376 | 3, 2, 0.326 | 6 |
| 8 | 0.315 to 0.372 | 3, 2, 0.316 | 4, 1, 0.315 | 4 |

- **From five starts (1, 2, 5, 6, 8) the view hardly matters**: every view ends between 0.305 and 0.390. A rule can only matter from starts 3, 4 and 7.
- On those three, information gain ranks 4, 3 and 4. It avoids the worst views there (0.610, 0.527 and 0.376 against view means of 0.580, 0.663 and 0.499), which is where its lower mean comes from. From starts 3 and 4 it still ends far from the best view (0.336 and 0.311).
- The distance of the densest body from the published rod, mean over the 8 starts: 2.7 mm for information gain (largest 7.5), 5.4 mm for the farthest view (largest 26.8, from start 4).
- Area error of the densest body, then of the whole target, mean over the 8 starts: 0.276 and 0.092 for information gain; 0.456 and 0.205 for the farthest view.

## Second and third added views

They are read by the same two tests and cannot replace the first. Each rule follows its own earlier picks, so the rows in use differ between rules.

| Rule | Added view | Above the middle | Mean image error | Mean over possible views | Mean rank | Rod off, mm | Reading |
|---|---|---|---|---|---|---|---|
| Information gain | 2 | 6 of 8 | 0.333 | 0.369 | 2.75 of 6 | 1.8 | pass |
| Information gain | 3 | 3 of 8 | 0.399 | 0.401 | 3.62 of 5 | 2.5 | fail |
| Farthest, and the gap rules by fallback | 2 | 2 of 8 | 0.576 | 0.438 | 4.81 of 6 | 9.0 | fail |
| Farthest, and the gap rules by fallback | 3 | 2 of 8 | 0.581 | 0.409 | 4.12 of 5 | 9.1 | fail |

- Information gain passes on the second view. By chance alone a rule passes the rank part there with probability about 0.14 (the plan's figure), and it fails again on the third.
- **The farthest-view path is poor.** From starts 3, 4 and 7 the fit on the start's view, the opposite view and one at a right angle keeps its start or an earlier state (misfit 0.37 to 0.98 a view), with the rod 18 to 24 mm off. With the fourth view it returns the same scene, so the third added view repairs nothing.

Reference lines, mean image error after one, two and three added views: a random path 0.428, 0.395, 0.393; the best path by the truth 0.315, 0.313, 0.317.

## How often is there a rival? (the coordinator's table: no fits, no picks, no verdict)

How many row sets hold a state that differs from object 1 and has a misfit within the given factor of the best misfit, at both node counts.

| Rows in use | Sets | Within 1.05 (the check) | 1.25 | 1.5 | 2 | Best misfit, lowest to highest |
|---|---|---|---|---|---|---|
| One view | 8 | 0 | 1 | 3 | 6 | 0.052 to 0.247 |
| Two views | 28 | 0 | 0 | 0 | 0 | 0.069 to 0.092 |
| Three views | 56 | 0 | 0 | 0 | 0 | 0.076 to 0.091 |

- Along the farthest-view path of the 8 starts the counts are the same: 0, 1, 3, 6 of 8 with one view; none at any factor with two or three.
- **The nearest differing state, over all 92 sets:** with one view, 1.16 to 3.09 times the best misfit (a centre dispute in 6 sets, a wall count in 2). With two views 3.56 to 6.48 times, with three 3.47 to 5.61: the lone start's fit with another number of walls in 81 of those 84 sets.
- So a looser check would have given the gap rules a rival on the first added view only, and from 6 of 8 starts only at twice the best misfit.

## Cost

| Part | Fits or sets | Factorisations | Right-hand sides | Seconds of work | Wall time, 8 workers |
|---|---|---|---|---|---|
| Tree | 744 fits | 176,788 | 11,100,836 | 9,501 | 1,147 s |
| Scores | 92 sets | 4,744 | 182,120 | 536 | 71 s, and 54 s again masked |
| Held refits | none | 0 | 0 | 0 | 0 |

A reciprocal batch counts as 241 right-hand sides on kept factors. The machine carried other work throughout (load 15 to 28 on 24 threads); a fit peaked at 0.54 GiB.

## Failures and departures from the plan

- **The first launch stopped at the base check**, as the plan requires when a saved fit does not repeat: 0 of 32 "exact". Every compared field matched; only the map's file hash differed.
  The map file also stores the fit's name, and this tree names fits its own way. The images were identical in all 32. On the coordinator's decision the check now compares the map as arrays; two tests were added. The 32 fits were kept. Details: the plan's "Changes after the first launch".
- **No fit failed**, no reference fit crossed, no row set was unresolved, no comparison was incomplete.
- **No held refit ran**, so there is no single-start against many-start gap to report here.
- **One look that the plan did not list:** the rank correlation between the information gain and the image error over the seven first views, per start: −0.21, 0.14, 0.29, −0.43, 0.04, 0.93, 0.50, 0.36 (mean 0.20). A useful score would be clearly negative. It is not part of any reading.

## What this shows, and what it does not

1. **On this target the full refitted gap cannot be judged.** Its states never disagree while both passing the check. That is what I wrote in the plan before the run. No rival in this pool shows neither that the answer is unique nor that a fit was missed.
2. **Information gain did not pick helpful views** for the first added view: its ranks are those of a random pick. The instructions' expected outcome allowed for this ("the quick formula may not").
3. **The view matters from three starts of eight**, and there it matters a great deal (0.31 against 1.04). The best view by the truth would give 0.315 against 0.428 for a random one. So there is something to gain; neither tested rule gains it.
4. **Opposite views are a poor default here**: the farthest-view rule is worse than a random view at every step.

**Limits, as the plan lists them:** eight starts on one target at one frequency, all scored before; views 45° apart; a relative data check with no noise meaning; the read-out follows one start's own fits.

## Evidence

- Records: [`results/active_sensing/2026-12-23_choose_measured_views/`](../../../../results/active_sensing/2026-12-23_choose_measured_views/): `tree_fits.json` (one compact record per fit), `scores.json`, `full_gap_summary.json`, `masking_test.json`, `picks.json`, `summary.json`, `summary.md`, `launch.log`.
- Local only (675 MB): the receipts and maps of the 744 fits under `tree/`, and `scores_masked.json`; their checksums are in `local_files.sha256` in the run folder.
- Code: [`experiments/choose_measured_views/`](../../../../experiments/choose_measured_views/), 31 tests. The report ran once, on the committed picks.
