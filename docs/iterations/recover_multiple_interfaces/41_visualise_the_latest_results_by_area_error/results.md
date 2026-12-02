# One-page brief of the latest results, by area error

Made on 2 December 2026 by `visualiser-claude`. [Plan](plan.md), edited once before this report.
**No new fit, network run or forward solve.** Everything on the page is drawn or scored from saved results.
Revised the same day after the coordinator's check of `76e28282a`: the title and opening now say the selector leads at +0.5 in activity 40 and narrowly misses the recovery line in 38, and that from +1.0 up nothing recovers; activity 37 is labelled "blind; review pending". Republished to the same Artifact.
Revised again once Codex's review of activity 37 was in (`c91db4731`, verdict stands): activity 37 is labelled "blind; reviewed", and its section carries one line from the review. Republished to the same Artifact.

## Where it is

- **In the repository:** [page/index.html](page/index.html), with `page/panels/` and `page/videos/`. Open it in a browser from a checkout; the "report" links work there.
- **As a link:** https://claude.ai/artifact/K7MeiRUHgc9jY46TBwoeDL. A private Artifact: only its owner, and people the owner shares it with, can open it. Its "report" links are switched off, since the reports are not in the Artifact.

## What is on it

| Part | Content | Status shown |
|---|---|---|
| Opening | The finding as the title, "the selector leads inside the training range; from +1.0 up nothing recovers". The opening paragraph gives +0.5 apart: the selector leads there in activity 40 ("Ours leads there, but its own error rises", image error 0.405) and narrowly misses the 0.5 line in 38 (0.508); the training-free fit alone does not lead. Four figures: selector 0.111 against April 0.181 (activity 12), selector 0.135 against April 0.238 (activity 40, control), the fit's 1.40 on the measured nested target against 1.00 for an empty map (37), the truth-start floor 0.074 against the committed fit's 0.633 (39) | Each figure carries its stamp |
| How area error is read | The definition, `rescore.py` unchanged, a three-picture example (true area, the map's area, missing and excess) and the status stamps | The example's upper disc is below half the peak contrast, so the reading does not count it; the caption says so |
| Activity 12, rescored in 33 | Bar matrix, six arms, clean and 5% noise; the pair against April and against its own fit | Blind; area post hoc. Numbers only: its truths are outside the checkout |
| Activity 37 | Bar matrix by target; maps of FoamDielInt, transmitter 1, for every method | **Blind; reviewed** (`c91db4731`: verdict stands), measured. Area did not enter the call. From the review: the call rests on the frozen FoamDielInt comparison; with the paper's position correction, BIM's FoamDielExt verdict becomes unresolved (a post-score check) |
| Activity 38 | Bar matrix by group, with the "truth cut at 1.6" line; the +0.5 reading (ahead of all three, image error 0.508, "Ours does not recover these scenes"); maps of g024 in the control and at +1.0 | Blind; area a preregistered secondary with intervals, entering no rule; the clamp beside the +1.0 lead |
| Activity 39 | Bar matrix by group: floor, look-ahead, joint held-out gain, committed fit, April, selector; maps of the two clip rows | Development; **computed for this page** |
| Activity 40 | Bar matrix by group, seven arms and the clamp line; maps of g024 (control) and g018 (+2.0) | **Blind; reviewed**, wording from its results.md at `3578ab81a`: primary "Look-ahead fails the one-disc guard"; secondary "not shown under the selector"; wrong pairs already there in development; the +0.5 reading "Ours leads there, but its own error rises" with its area intervals |
| Clips | Four, body by body; the page says why | See below |
| Methods | The boundary fit with the A–C12 steps it uses, look-ahead, the selector, the exact series, the shift groups, the comparators | Each marked ours or standard or external; "priority is not established" |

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

**Checks, all passed before any number was used** (`area_activity39_summary.json`):

| Check | Result |
|---|---|
| Activity 38's committed-fit maps give its saved area and image errors | 360 rows; largest difference 0 |
| Activity 39's saved mean image errors (look-ahead, floor, committed) | Equal to `judge.json` to the last digit |
| Activity 37's "area error, rod" is the truth-level reading of `rescore.py` on its clipped maps | 204 rows, every method; largest difference 0 |
| Activity 40's area gain of look-ahead from its per-row scores equals `primary.json` | Equal |

Every other number on the page is recomputed from the score files of activities 33, 37, 38 and 40 by `build_page.py`; intervals are read from their `summary.json`, `reading.json` and `primary.json`. Activity 40's group means agree with the coordinator's recount; its April control mean of 0.237 had mixed in the twin rows, and 0.238 (0.23807) stands.

## The clips

Each frame comes from a fit's own record: for every body, its birth site, its fitted end and the held-out call; then the last stage. **The records keep no inner moves, so the clips step body by body**; the page says so. Rasterising a saved scene is drawing, not solving.

| Clip | Row and rule | What it shows |
|---|---|---|
| The committed fit drops a disc; look-ahead keeps the pair | Activity 39, control, two discs: the row where look-ahead lowers the area error most. `g037`, 1.00 → 0.03 | The first body fails one held-out group; the committed fit returns nothing, look-ahead adds a partner and the pair passes |
| Above the training range the first body is born outside the discs and refused | Activity 39, +1.0: the lowest-numbered two-disc row whose first body is born outside every true disc and that returns nothing. `g024` | Beside it, the truth-start floor of the same row: start and end only, which is all that run saved |
| A measured row | Activity 37, FoamDielInt, transmitter 1 | Three bodies kept, two at the 3.2 bound; the rod is found too far from the transmitter; no body inside another |
| Look-ahead keeps a wrong pair on a one-disc row | Activity 40: of the four rows that break the guard, the one with the largest look-ahead area error. `g018` at +2.0 | A pair at the 5.0 bound passes the held-out check. On area it scores 0.90, under the empty map; on image error 1.26, above it |

The rule for the fourth clip was written after activity 40 was reported; I listed the four rows' area errors before writing it (plan, edited once).

## Sizes

| | Files | Size |
|---|---:|---:|
| Page | 1 | 68 kB |
| Panels, PNG, 220 × 220 | 44 | 0.32 MB |
| Videos, H.264, 880 × 500, 6 to 10 s | 4 | 0.19 MB |
| **All** | **49** | **0.48 MB** |

Every image and video the page links exists beside it and is tracked under `docs/`, where PNG and MP4 files are not ignored.

## Checks of the page

- I looked at the page in a headless browser at 1,280 and 400 pixels wide, and at frames from all four clips. Fixed after that look: charts too narrow beside their notes, bar values in the series colour, the receiver diagram's labels, one clip caption that said "between the discs" where the birth centre lies outside both discs at the edge of one.
- The coordinator checked `76e28282a` against the reports: numbers, stamps, methods and clips good; two fixes, made in the revision above. It checked `a6b8a0e01` and found the page right.

## Limits

- Simulated data except activity 37; one transmitter and one frequency throughout.
- **Area error mixes shape and value**, and at the truth level a disc weaker than half the peak contrast is not counted.
- Activity 39's numbers are development rows; activity 12's area error and every split by discs or rows are post hoc.
- The clips show chosen rows, not rates.

## Evidence and code

- Computed area errors: [`area_activity39_per_row.csv`](../../../../results/multiple_interfaces/2026-12-02_visualise_the_latest_results/area_activity39_per_row.csv), [`area_activity39_summary.json`](../../../../results/multiple_interfaces/2026-12-02_visualise_the_latest_results/area_activity39_summary.json)
- Code: [`score_area.py`](../../../../experiments/visualise_latest_results/score_area.py), [`build_page.py`](../../../../experiments/visualise_latest_results/build_page.py), [`page_template.html`](../../../../experiments/visualise_latest_results/page_template.html)

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.score_area
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.build_page
```

They need the extracted map and record folders of activities 37 to 40, which are on this machine and not in Git; both scripts stop if a check fails.

## Addendum: activity 44 added to the page

Asked by the coordinator on 2 December 2026, after activity 44 was reported at `553f2c578`: add it as "blind; review pending", area error first, every number recomputed from its score files; a method card for the repaired birth; one clip of a dense disc found by the new birth if the records allow; the headline changed only as far as the reports say.

**Rules for its pictures, written here before I looked at any of its rows:**

- **Clip, a dense disc found by the new birth.** Discs, +2.0, the 24 one-disc geometries: the row at the median of the repaired fit's area error, taken as the 12th from the lowest (ties to the lower geometry number), if its first body was born by the exact scan; if not, the next row up. The clip steps the committed fit and the repaired fit body by body, as clip 1 does.
- **Disc strip:** the same row: truth, committed fit, repaired fit, its selector, April network, October network.
- **Ellipse strip:** ellipses, +1.0, all 72 rows: the 36th from the lowest by the repaired fit's area error (ties to the lower geometry number); the same six pictures.

**What the rules picked.**

- **Clip and disc strip: +2.0, one disc, `g019`** (repaired fit area 0.015; its first body born by the exact scan). **It is not a typical row for the committed fit**: here the committed fit's first body is born outside the disc and still reaches it (area 0.00). Over the 24 one-disc rows at +2.0 the committed fit ends above 0.5 area error on 18 (14 with nothing kept), the repaired fit on 2. The clip's caption and the strip's heading say so. I kept the row the rule gave rather than pick another after looking.
- **Ellipse strip: +1.0, two ellipses, `g046`** (repaired fit area 0.340).

**What was added** (added on 2 December 2026, Artifact version `1796235374-8cce`):

| Part | Content | Status shown |
|---|---|---|
| Opening | Title now ends "from +1.0 up nothing recovers by the 0.5 line". The opening paragraph adds activity 44: the selector clear of April in the control (now three of four blind sets) and leading at +0.5; at +1.0 and +2.0 ours far ahead on area (0.497 and 0.639 against 0.94 to 1.18) but above the 0.5 line, with April's clamp beside it; the fit alone now leads in one place, the disc control on image error, and is level with April there on area. A fifth figure: the repaired fit alone 0.238 against April's 0.240, disc control | Blind; review pending |
| Activity 44 | Primary "The repaired birth's gain holds on fresh discs" and the shape reading "The gain carries over to separated ellipses", area gains first with their intervals and image gains beside them; bar matrices for discs (five groups) and ellipses (two), seven arms each; the report's readings per group for the repaired fit and its selector; the two disc results; every-disc area in the control; the limits (circle match, ellipse fields from the pixel solver that BIM and the selector's replay use, three dense bodies unsolved, wrong maps that remain); two strips | **Blind; review pending**; area a secondary, entering no rule |
| Clip 5 | The committed and repaired fits on `g019`, body by body | As above |
| Methods | A card for the repaired birth: the exact-disc scan over three sizes and 24 materials, the first-Born fallback, look-ahead without a pair at the top of the bound; chosen in 42, repaired in 43, blind in 44; the circle match | Ours; development 42, 43; blind 44, review pending |
| Elsewhere | 44 in the comparators' "used in" column, the series and shift-group cards, the footer's sources and limits; the stamp key has "blind; review pending" again | |

**Checks, all in `build_page.py`, all passed:** the area and image gains of the repaired fit over the committed fit, on all rows and on the dense rows, recomputed from both `per_row.csv` files, equal `primary.json` for discs and for ellipses; the repaired fit's and its selector's group means of image error equal `reading.json`. Intervals are read from `primary.json` and `reading.json`. The control area against April, +0.002 [−0.084, +0.080], and the dense area means agree with the coordinator's recount.

**Sizes now:** 62 files, 0.61 MB; 56 panels; 5 videos (the new one 38 kB, 8 s); the page 92 kB.

**Looked at** in a headless browser at 1,280 and 400 pixels wide, and the clip's frames. Fixed after the look: one label in the method card's picture nearly touched another.

**A second clip, chosen after the look** (the coordinator agreed to it after I reported that the rule's row was atypical): of the 14 one-disc rows at +2.0 where the committed fit ends empty, the median by the repaired fit's area error, taken as the 7th from the lowest (ties to the lower geometry number). It gave `g009`: the committed fit's first body is born outside the disc and refused (area 1.00); the repaired fit's ends at 0.01. **Labelled on the page "chosen after the look, illustration only."** The first clip stays. The builder checks that the row is the stated rule's row. The clip's verdict line now also says when look-ahead's pair was refused too; no earlier clip changed. Artifact version `1796235471-2932`; 63 files, 0.65 MB; 6 videos.
