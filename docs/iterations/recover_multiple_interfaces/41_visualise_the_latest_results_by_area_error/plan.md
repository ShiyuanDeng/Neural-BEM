# Visualise the latest results by area error

Written 2 December 2026 by `visualiser-claude`, before anything was drawn or scored.
The second one-page brief of this investigation. The first is [activity 23](../23_visualise_the_topology_results/plan.md).

**No new fit, network run or forward solve.** Everything is drawn or scored from saved results, and the page says so.

## Who chose what

This plan was edited once, before `results.md`, after the coordinator reported activity 40: its slot, clip 4, the strips, and activity 12 as numbers only.

| Choice | Who |
|---|---|
| "prepare another one page, visual website to brief me latest results, this time using area error as metric, with some videos. and brief visual explanation of the methods used/invented" | The user, 2 December 2026, to the coordinator |
| Activity 41 here; code in `experiments/visualise_latest_results/`. Content: activities 37 to 40, with activity 12's selector as rescored in 33 for context; a slot for 40 until its report is checked. Area error at the truth level is the headline, image error small beside it. Where a report has no area numbers, compute them from saved maps with `rescore.py` unchanged, and label them. Keep each report's status words and limits. Videos from saved records only. Methods: the boundary fit, look-ahead, the selector, the exact cylinder series, the shift groups, the comparators, marked ours or standard. Look and rules of activity 23. Also a private Artifact | The coordinator |
| Activity 40: "label it 'blind; review pending'", later "Label 40 'blind; reviewed' and take its wording from results.md as it stands now"; area "a preregistered secondary in 38 and 40: reported with intervals, entering no rule; say so"; "at +1.0 and +2.0 every method is poor, and April's area there is set largely by its 1.6 clamp; say that beside any lead"; "recompute any number you show from the score files" | The coordinator, after activity 40's report |
| Which rows get a picture or a video, the layout and the wording | Me, below |

## Questions the page answers

1. On area error, where does each latest test leave the boundary fit and the selector, against the networks and the training-free methods?
2. How do the fitted shapes evolve in the cases each report singles out?
3. What does each method do, and which parts are ours?

## The metric

Area error at the truth level, as `area()` and `supports()` in [`rescore.py`](../../../../experiments/rescore_blind_tests/rescore.py): the true support is every pixel at or above half the truth's peak contrast; the map's support uses the same level; the error is missing plus excess pixels over the true support. An empty map scores 1. It mixes shape and value: a right shape with a low material counts as missing.

## Content and sources

| Part | Source | Area numbers |
|---|---|---|
| Standing result: activity 12's selector on 24 CYLINDER scenes | [Activity 33](../33_rescore_the_blind_tests_by_image_and_area_error/results.md), `summary.json` | Saved. Image error locked; area error post hoc. **Numbers only: its truth maps are in the release archive outside the checkout** |
| Activity 37, measured Fresnel targets | Its `scores/per_row.csv` | Saved as "area error, rod" (`strongest`). Its definition equals the truth-level reading; I check that on its saved maps with `rescore.py` and say so |
| Activity 38, off the training distribution | Its `scores/per_row.csv` | Saved: its scorer imports `rescore.py`'s functions. Blind; area secondary |
| Activity 39, why the fit drops discs | Its `changes_maps.tar.gz`, `floors_maps.tar.gz`; truths by activity 38's `truth_map` | **Not in the report. Computed here** with `rescore.py` unchanged and labelled "computed for this page". Development rows |
| Activity 40, blind retest of look-ahead | Its `scores/per_row.csv`, `reading.json`, `primary.json` | Saved, with intervals; a preregistered secondary. **Labelled "blind; reviewed"**: the review was resolved at `3578ab81a` before the page was finished; wording from its results.md as it stands there |

Check before any number is used: the same computation on activity 38's committed fit maps must return its saved area errors exactly.

## Pictures and videos, chosen before drawing

Maps are drawn with one colour scale per row, the blue ramp, with the true circles outlined in amber. An area-error panel colours missing and excess pixels.

| Clip | Row, by a rule fixed now | From |
|---|---|---|
| 1. The committed fit drops a disc; look-ahead keeps the pair | Activity 39, control, two discs: the row where look-ahead lowers the area error most against the committed fit; ties go to the lower geometry number | Both fits' `record.json` / `inference.json`: per body, the birth site, the fitted shape, the held-out gains and the kept or refused call; then the last stage |
| 2. Above the training permittivity the first body is born outside the discs; the truth start holds them | Activity 39, +1.0 group: the lowest-numbered two-disc row whose first body is born outside every true disc and that returns nothing | The committed record, body by body; beside it the truth-start floor of the same row. The floor saves its start (the true discs) and its endpoint map only, so it shows two states |
| 3. A measured Fresnel row | Activity 37, FoamDielInt, transmitter 1 (the row of its figure) | The fit's `inference.json`, body by body, over the published circles |
| 4. Look-ahead keeps a wrong pair | Activity 40, the four one-disc rows that break the guard: the one with the largest look-ahead area error | Both fits' records, body by body. **Added after activity 40 was reported (coordinator's message); I listed the four rows' area errors before writing this rule** |

The records save each body's endpoint, not each inner move. So a clip steps body by body, unlike activity 23's move-by-move clips; the coordinator agreed, "say so on the page". If a chosen row cannot make its clip, I stop and ask the coordinator before any run.

Map strips: activity 37's FoamDielInt transmitter 1; activity 38's first two-disc row (g024) in the control and at +1.0; the clip rows of activity 39; activity 40's first two-disc control row (g024) and the clip 4 row. No strip for activity 12 (see above).

## Methods drawn

Small diagrams, each marked **ours** or **standard / external**, with "priority not established" on ours:

- The boundary fit (ours): Fourier curves, the boundary-element forward solve, the misfit and the LM step in the terms of the A1 to C12 chain, the 24 fitting and 2 × 4 held-out receivers, one body at a time, a last stage on all 32. Not the TG-002 default path.
- Look-ahead (ours, development until activity 40): a refused body stays once and a partner is born.
- The selector (ours): replay both maps, keep the lower residual.
- The exact cylinder series (standard), used as an independent generator.
- The shift groups (our test design).
- Comparators: the April and October networks (the SingleTX authors' releases), BIM (`eispy2d`), MR-CSI (the CC-CSI package), GauGal (its authors' code).

## Format, look and rules

As activity 23: one self-contained HTML page in `page/`, light surface, blue ramp, amber accent, small H.264 videos, every linked file tracked, opens from a checkout; also published as a private Artifact. Charts are drawn in the page as plain bars.

## Run budget and commands

No fits, no solves. Scoring of about 2,200 saved activity 39 maps and drawing only.

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.score_area
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.visualise_latest_results.build_page
```

## Outputs

- Computed area errors: `results/multiple_interfaces/2026-12-02_visualise_the_latest_results/`.
- The page: `page/index.html`, `page/panels/`, `page/videos/` here. The report: `results.md` here, with the link and the sizes.

## Limits carried onto the page

Simulated except activity 37; one transmitter, one frequency; area error mixes shape and value; activity 39 is development; post hoc readings stay post hoc.
