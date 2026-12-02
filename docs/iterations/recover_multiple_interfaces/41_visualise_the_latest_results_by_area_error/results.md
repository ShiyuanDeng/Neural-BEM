# One-page brief of the latest results, by area error

Made on 2 December 2026 by `visualiser-claude`, under the [plan](plan.md) (edited once, before this report). Activity 44 was added the same day, after the plan.
**No new fit, network run or forward solve.** Everything on the page is drawn or scored from saved results.
**The coordinator checked the page against the reports** before it went to the user; its fixes and each review's relabelling are listed under "How the page changed".

## Where it is

- **In the repository:** [page/index.html](page/index.html), with `page/panels/` and `page/videos/`. Open it in a browser from a checkout; the "report" links work there.
- **As a link:** https://claude.ai/artifact/K7MeiRUHgc9jY46TBwoeDL, version `1796237074-7f49`. A private Artifact: only its owner, and people the owner shares it with, can open it. Its "report" links are switched off, since the reports are not in the Artifact.

## What is on it

| Part | Content | Status shown |
|---|---|---|
| Opening | Title: "Area error: the selector leads inside the training range; from +1.0 up nothing recovers by the 0.5 line". The paragraph: the selector has the lowest area error in all four blind sets of cylinder scenes, clear of April in three (12, 40, 44) and level in one (38); at +0.5 it leads in 40 and 44 (in 44 0.028 under the line) and narrowly misses the line in 38 (0.508); from +1.0 up nothing recovers by the line, though with the repaired birth ours is far ahead on area there (0.497 and 0.639 against 0.94 to 1.18), with April's clamp beside it; the training-free fit alone now leads in one place, the disc control on image error, level with April there on area; that lead is the repaired change, its new birth and its look-ahead tested together, with the circle match beside it and, on the ellipse control, no advantage for the fit alone (0.488 against 0.519, +0.030 [−0.033, +0.091]). Five figures: 12, 40, 37, 44 and 39 | Each figure carries its stamp |
| How area error is read | The definition, `rescore.py` unchanged, a three-picture example (true area, the map's area, missing and excess) and the status stamps | The example's upper disc is below half the peak contrast, so the reading does not count it; the caption says so |
| Activity 12, rescored in 33 | Bar chart, six arms, clean and 5% noise; the pair against April and against its own fit | Blind; area post hoc. Numbers only: its truths are outside the checkout |
| Activity 37 | Bar chart by target; maps of FoamDielInt, transmitter 1, for every method; one line from Codex's review: the call rests on the frozen FoamDielInt comparison; with the paper's position correction, BIM's FoamDielExt verdict becomes unresolved (post score) | **Blind; reviewed** (`c91db4731`), measured. Area did not enter the call |
| Activity 38 | Bar chart by group, with the "truth cut at 1.6" line; the +0.5 reading (ahead of all three, image error 0.508, "Ours does not recover these scenes"); maps of `g024` in the control and at +1.0 | Blind; area a preregistered secondary, entering no rule; the clamp beside the +1.0 lead |
| Activity 39 | Bar chart by group: floor, look-ahead, joint held-out gain, committed fit, April, selector; maps of the two clip rows | Development; **computed for this page** |
| Activity 40 | Bar chart by group, seven arms and the clamp line; maps of `g024` (control) and `g018` (+2.0) | **Blind; reviewed** (`3578ab81a`): primary "Look-ahead fails the one-disc guard"; secondary "not shown under the selector"; wrong pairs already there in development; the +0.5 reading with its area intervals |
| Activity 44 | Primary "The repaired birth's gain holds on fresh discs" and the ellipse sentence, area gains first with intervals and image gains beside them; bar charts for discs (five groups) and ellipses (two), seven arms each; the report's readings per group for the repaired fit and its selector; the two disc results; the four lines near 0.5 with their distances; the shared solver of the ellipse fields, the selector's replay and BIM; the limits; two strips | **Blind; reviewed** (`2b20ba8b9`); area a secondary, entering no rule |
| Clips | Six, body by body; the page says why | See below |
| Methods | The boundary fit with the steps of the chain it uses, look-ahead, the repaired birth, the selector, the exact series, the shift groups, the comparators | Each marked ours or standard or external; "priority is not established" |

## Activity 44 on the page, from its reviewed report

- **Primary, "The repaired birth's gain holds on fresh discs."** Over the committed fit: area error +0.120 [+0.053, +0.181] on all 360 rows and +0.272 [+0.191, +0.357] at +1.0 and +2.0; image error, the rule, +0.133 [+0.085, +0.181] and +0.219 [+0.132, +0.306].
- **Ellipses, "The gain carries over to separated ellipses", so it is not only the circle match.** Area +0.166 [+0.092, +0.239] on all 144 rows and +0.300 [+0.194, +0.409] at +1.0. It speaks for ellipses of the discs' areas with a long axis 1.5 to 2 times the short one, in two groups; the control part alone is not shown, +0.025 [−0.035, +0.088].
- **Disc control:** the repaired fit alone leads on image error, the rule (0.314 against 0.386, 0.509 and 0.752; against April +0.072 [+0.010, +0.133]). **On area it is level with April:** 0.238 against 0.240, +0.002 [−0.084, +0.080].
- **At +1.0 and +2.0** ours are far ahead on area (0.497 and 0.639 against 0.94 to 1.18), but the image errors, 0.626 and 0.703, are above the 0.5 line: "Ours does not recover these scenes". April's area there is set largely by its clamp: the truth cut at 1.6 scores 0.81 and 1.00.
- **Four lines near the 0.5 line:** the repaired fit at +0.5, 0.536, 0.036 above; its selector at +0.5, 0.472, and at 30% noise, 0.467, 0.028 and 0.033 under, so two of the five advantages turn on the line; the repaired fit on the ellipse control, 0.488, 0.012 under, "No advantage shown".
- **The ellipse fields come from the same solver as the selector's replay and BIM's forward solve**, and the selector chooses its ellipse maps through that replay; its line is the only advantage on ellipses. The report claims no lean, since both maps go through the same replay; the page states the link.
- **Limits shown:** the circle match on the disc rows; three dense bodies unsolved; 35 of 360 repaired disc maps worse than an empty map, the worst not caught by the selector.

## Numbers computed for this page

**Area error of activity 39's maps, at the truth level.** `score_area.py` uses `area()` and `supports()` of `rescore.py` unchanged, on 2,160 saved maps (360 floors, 4 × 360 switch maps, and activity 38's 360 committed-fit maps). No map was missing. Development rows; a description outside activity 39's rules, which were on image error.

| Over the 360 rows | Area error | Control | +0.5 | +1.0 | +2.0 | Noise 30% |
|---|---|---|---|---|---|---|
| Floor: the fit's last stage from the true discs | **0.074** | 0.053 | 0.047 | 0.042 | 0.034 | 0.194 |
| Look-ahead | 0.555 | 0.236 | 0.451 | 0.740 | 0.936 | 0.410 |
| Joint held-out gain | 0.587 | 0.279 | 0.481 | 0.804 | 0.950 | 0.421 |
| Second site | 0.628 | 0.358 | 0.547 | 0.811 | 0.955 | 0.471 |
| More work | 0.630 | 0.390 | 0.558 | 0.771 | 0.929 | 0.502 |
| Committed fit | 0.633 | 0.380 | 0.555 | 0.802 | 0.945 | 0.481 |

Committed fit minus each switch, with activity 39's resampling (10,000 resamples of the 72 geometries, seed 20261202):

| Switch | Gain in area error | Rows better / worse / same | One-disc rows, change |
|---|---|---|---|
| Look-ahead | +0.078 [+0.043, +0.118] | 49 / 15 / 296 | +0.001 |
| Joint held-out gain | +0.046 [+0.014, +0.081] | 53 / 30 / 277 | +0.017 |
| Second site | +0.004 [−0.004, +0.013] | 16 / 16 / 328 | +0.002 |
| More work | +0.002 [−0.012, +0.016] | 39 / 35 / 286 | −0.031 |

- **One thing the area error shows that the image error did not:** the joint held-out gain's interval is clear of zero on area error, not on image error (+0.020 [−0.004, +0.047] in activity 39). Post hoc, development rows; it decides nothing.

Every other number is recomputed by `build_page.py` from the score files of activities 33, 37, 38, 40 and 44; intervals are read from their `summary.json`, `reading.json` and `primary.json`. The coordinator recounted 40 and 44 independently; all agree. Its first April control mean for 40, 0.237, had mixed in the twin rows; 0.238 stands.

## Checks

All run before any number was used; each script stops if one fails.

| Check | Result |
|---|---|
| Activity 38's committed-fit maps give its saved area and image errors | 360 rows; largest difference 0 |
| Activity 39's saved mean image errors (look-ahead, floor, committed) | Equal to `judge.json` to the last digit |
| Activity 37's "area error, rod" is the truth-level reading of `rescore.py` on its clipped maps | 204 rows, every method; largest difference 0 |
| Activity 40's area gain of look-ahead, from its per-row scores | Equal to `primary.json` |
| Activity 44's area and image gains of the repaired fit over the committed fit, all rows and dense rows, discs and ellipses, from both `per_row.csv` files | Equal to both `primary.json` |
| Activity 44's group means of image error, repaired fit and its selector | Equal to `reading.json` |
| The clip rows of activity 44 | The first born by the exact scan; the second the stated rule's row |

## The clips

Each frame comes from a fit's own record: for every body, its birth site, its fitted end and the held-out call; then the last stage. **The records keep no inner moves, so the clips step body by body**; the page says so. Rasterising a saved scene is drawing, not solving.

| Clip | Row and rule | What it shows |
|---|---|---|
| The committed fit drops a disc; look-ahead keeps the pair | Activity 39, control, two discs: the row where look-ahead lowers the area error most. `g037`, 1.00 → 0.03 | The first body fails one held-out group; the committed fit returns nothing, look-ahead adds a partner and the pair passes |
| Above the training range the first body is born outside the discs and refused | Activity 39, +1.0: the lowest-numbered two-disc row whose first body is born outside every true disc and that returns nothing. `g024` | Beside it, the truth-start floor of the same row: start and end only, which is all that run saved |
| A measured row | Activity 37, FoamDielInt, transmitter 1 | Three bodies kept, two at the 3.2 bound; the rod is found too far from the transmitter; no body inside another |
| Look-ahead keeps a wrong pair on a one-disc row | Activity 40: of the four rows that break the guard, the one with the largest look-ahead area error. `g018` at +2.0 | A pair at the 5.0 bound passes the held-out check. On area it scores 0.90, under the empty map; on image error 1.26, above it |
| The repaired birth finds a dense disc | Activity 44, +2.0, the 24 one-disc rows: the median by the repaired fit's area error (12th from the lowest), first body born by the exact scan. `g019` | The repaired birth starts inside the disc. **Here the committed fit finds the disc too, which is not typical**: over those 24 rows it ends above 0.5 area error on 18 (14 with nothing kept), the repaired fit on 2. Caption and strip heading say so |
| Where the committed fit ends empty, the repaired birth finds the disc | **Chosen after the look, illustration only**, with the coordinator's agreement: of the 14 one-disc rows at +2.0 where the committed fit ends empty, the median by the repaired fit's area error (7th from the lowest). `g009` | The committed fit's first body is born outside the disc and refused (area 1.00); the repaired fit ends at 0.01 |

**When each rule was written.** Clips 1 to 3 by the plan. Clip 4's rule was written after activity 40 was reported, once I had listed the four rows' area errors (plan, edited once). Clip 5's rule and the two activity 44 strips' rules were pushed at `51da73d35` before I looked at any activity 44 row. Clip 6 was chosen after the look, and is labelled so. The ellipse strip shows `g046` at +1.0, the median of 72 rows by the repaired fit's area error.

## How the page changed

| Commit | What changed | Why |
|---|---|---|
| `81ebe42b7` | Plan | |
| `76e28282a` | Page, activities 12 and 37 to 40, four clips; Artifact published | |
| `a6b8a0e01` | Title and opening give +0.5 apart: the selector leads there in 40 and narrowly misses the line in 38; the 38 and 40 sections carry their +0.5 readings. Activity 37 "blind; review pending" | The coordinator's check: "nothing recovers above the training permittivity" was wrong at +0.5 |
| `baaaf7444` | Activity 37 "blind; reviewed", with one line from the review | Codex's review of 37 resolved at `c91db4731` |
| `51da73d35`, `88d9fb426` | Activity 44 added as "blind; review pending": its section, the repaired birth's card, clip 5, a fifth figure; title ends "by the 0.5 line"; opening updated as far as the reports say | The coordinator's request after 44 was reported |
| `9cc9206eb` | Clip 6, chosen after the look | Clip 5's row was atypical; the coordinator agreed a stated rule |
| `5757d5702` | Activity 44 "blind; reviewed", with the reviewed wording: the ellipse sentence, the four lines near 0.5, the shared solver | The review of 44 resolved at `2b20ba8b9` |
| This commit | The opening's line on the fit alone gains, in the final summary's words, the circle match, the ellipse control's "no advantage" (0.488 against 0.519, +0.030 [−0.033, +0.091]) and "the repaired change, its new birth and its look-ahead, tested together"; "plain look-ahead" for activity 40's | The final summary's review, `feee3962e`, asked for consistency |

The coordinator checked `76e28282a` (two fixes) and `a6b8a0e01` (right) against the reports.

## Sizes

| | Files | Size |
|---|---:|---:|
| Page | 1 | 94 kB |
| Panels, PNG, 220 × 220 | 56 | 0.29 MB |
| Videos, H.264, 880 × 500, 6 to 10 s | 6 | 0.26 MB |
| **All** | **63** | **0.65 MB** |

Every image and video the page links exists beside it and is tracked under `docs/`, where PNG and MP4 files are not ignored.

## Checks of the page

- I looked at the page in a headless browser at 1,280 and 400 pixels wide, and at frames from every clip, after the first build and after activity 44 was added.
- Fixed after those looks: charts too narrow beside their notes; bar values in the series colour; the receiver diagram's labels; one clip caption that said "between the discs" where the birth centre lies outside both discs at the edge of one; one label in the repaired birth's picture that nearly touched another.
- At 400 pixels the bar charts scroll sideways and the readings table stacks.

## Limits

- Simulated data except activity 37; one transmitter and one frequency throughout.
- **Area error mixes shape and value**, and at the truth level a disc weaker than half the peak contrast is not counted.
- Activity 39's numbers are development rows; activity 12's area error and every split by discs or rows are post hoc. Area error was a secondary in 38, 40 and 44, entering no rule.
- On activity 44's disc rows the birth scans the scenes' own model; its ellipse rows come from the solver the selector's replay and BIM use.
- The clips show chosen rows, not rates; clip 6 was chosen after the look.

## Evidence and code

- Computed area errors: [`area_activity39_per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_visualise_the_latest_results/area_activity39_per_row.csv), [`area_activity39_summary.json`](../../../../results/multiple_interfaces/2026-12-02_visualise_the_latest_results/area_activity39_summary.json)
- Code: [`score_area.py`](../../../../experiments/visualise_latest_results/score_area.py), [`build_page.py`](../../../../experiments/visualise_latest_results/build_page.py), [`page_template.html`](../../../../experiments/visualise_latest_results/page_template.html)
- Sources: the results of activities [12](../12_run_final_single_view_comparison/results.md), [33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md), [37](../37_test_the_fit_on_measured_fresnel_targets/results.md), [38](../38_test_the_fit_off_the_training_distribution/results.md), [39](../39_find_why_the_fit_drops_separated_discs/results.md), [40](../40_retest_the_look_ahead_fit_blind/results.md), [42](../42_start_bodies_inside_dense_discs/results.md), [43](../43_repair_the_weak_disc_birth/results.md) and [44](../44_test_the_repaired_birth_blind/results.md)

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.score_area
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.build_page
```

They need the extracted map and record folders of activities 37 to 40 and 44, which are on this machine and not in Git; both scripts stop if a check fails.
