# Review of the results: bands from the fit alone

reviewer-fable, 29 December 2026. Reviewed: [results](results.md) (`a92bd39e4`), the [plan](plan.md) and
[code](../../../../experiments/test_bands_from_the_fit/) (`b69e83583`) and the
[saved records](../../../../results/shape_uncertainty/2026-12-29_test_bands_from_the_fit/).
The band was proposed in [the kite review](../16_test_kite_coverage/review.md#4-one-next-step) by the reviewer
session before mine. I read it as someone else's idea.

**No new draw and no fit.** [My check](review_check.py) ([output](review_check.txt)) reads the saved records,
rebuilds every band from its frozen fit and spread, and runs one sensitivity solve per saved fit. 90 seconds.

## Verdict

1. **Every number recounts.** Kite 100 of 100 at 5.145 mm, circle 98 of 100 at 7.148 mm, fixed band 98 and 84.
2. **The order holds.** Plan and code were pushed before the check draw. Bands were frozen before scoring.
3. **The bands are real.** All 200 rebuild exactly from the frozen records. A second inside test of my own gives
   the same 100 and 98.
4. **Yes, it may replace the range as the picture of doubt, for the kite.** For circles only with a mark on fits
   at the speed floor.
5. **It is not too wide for what it promises.** The kite used about three quarters of it. The circle used nearly
   all. Do not trim it on these draws.
6. **The 100 mm points come from the fit, not the band.** On a circle two of the ten numbers are spare.
7. **The flat width is right.** Nothing the fit can see says which fits are worst.

## 1. Recount

| Statement | From the records | Holds |
|---|---|---|
| Kite, fit only: 100 of 100, 96.3–100%, 5.145 mm, median 5.129, 5.010–5.361 | Same | Yes |
| Kite, fixed: 98 of 100, misses 27 and 63, worst 0.725 mm | Same | Yes |
| Circle, fit only: 98 of 100, 93.0–99.4%, 7.148 mm, median 6.799, 4.785–11.340 | Same | Yes |
| Circle, fixed: 84 of 100, 16 misses, worst 1.376 mm | Same 16 draws | Yes |
| Circle misses 12 and 54: 4.884 and 4.785 mm, worst 0.436 and 0.969 mm | Same. They are the two narrowest circle bands | Yes |
| The fixed band never wins a draw the fit-only band misses | 2 and 14 wins for fit only, none the other way | Yes |
| Noise quarters: hits, widths, needed half-widths | All eight rows | Yes |
| Rank correlations −0.10, −0.08, +0.19, −0.20 | Same | Yes |
| Needed half-width: kite 1.695 mean, 2.595 at the 95th; circle 2.125 and 3.268 | Same | Yes |
| Every circle and no kite near-blind; ratios 0.000586–0.00903 and 0.0312–0.0410 | 100 and 0, same ranges | Yes |
| Speed floor: 22 circles, 22 of 22 held at 9.016 mm, widest median 80.646 mm; 76 of 78 at 6.621 mm | Same | Yes |
| Circle 91: widest local width 97.039 mm | Same | Yes |
| All fits valid, stationary, passing; continuation on 23 circles; step limit on 36, 56, 60 | Same | Yes |
| Check draw: fit only held at 5.567 mm, fixed missed by 0.309 mm | Same | Yes |

The summary file and the draw table agree with the scores on every hit count.

## 2. Order of plan, draws, freeze and scoring

| Step | Time, UTC | Evidence |
|---|---|---|
| Plan, code and tests committed, then pushed | 21:26:36, 21:26:38 | `b69e83583`; push time from the remote log |
| Check draw (circle 0) started | 21:26:43 | Its state file names revision `b69e83583` |
| Check results committed, then pushed | 21:26:50, 21:26:53 | `b8cd37f43` adds the five check files and nothing else |
| Main run started | 21:26:58 | Its state file names revision `b8cd37f43` |
| Bands frozen for all 200 | 21:27:12.6 | [`run.py`](../../../../experiments/test_bands_from_the_fit/run.py#L135) saves them before any scoring job |
| Scores written | 21:27:16.8 | 4.2 seconds later |

- **Frozen before scoring: yes.** No frozen record holds a hit, a distance or the noise size. All 200 frozen
  widths and flags are unchanged in the scores. The worker that fits and builds a band receives the readings only.
- **Plan before the draws: yes.** The seed in the plan is the seed in the code and in both state files. No code
  changed between the check and the main run.
- **What the records cannot show:** whether the code was tried on these seeds before the commit. There are five
  seconds between the push and the check draw. No other output folder exists, and the two tests use no fit.

**Rebuilt.** From each frozen fit and spread alone I rebuilt the band, its width and its score: 200 of 200 agree
to the last digit, for both bands. The spread recomputed from each saved fit agrees too, by two routes. The
sensitivity agrees with a finite difference to 4 parts in 100 million. My own inside test (a truth point is held if
it lies within the local half-width of its nearest fitted point) gives the same hits on all 200.

## 3. The judgments

### May it replace the search as the picture of doubt on the user's page?

**Yes for the kite.** The [range from the search](../16_test_kite_coverage/results.md) answers "which shapes fit
the readings". This band answers "where is the truth, given the fit", which is the page's question.

| | Range from the search (16) | Band from the fit (17) |
|---|---:|---:|
| Whole kites held, of 100 | 97 | 100 |
| Mean width | 5.697 mm | 5.145 mm |
| Cost per fit | 62 CPU seconds | One sensitivity solve, under a second |
| Width against the noise, rank correlation | −0.79, thinnest when the fit is worst | −0.10 |
| Rule fixed before the draws | Yes | Yes |

The two tests used different draws, so 100 against 97 is not a paired win. Conditions for the page:

- **Say what was shown.** "Held the whole kite in 100 of 100 fresh draws and the whole circle in 98 of 100. Each
  shows at least 90%." The 95% is what the rule promises in an ideal model, not a measured rate.
- **Only where the fit passes its own data check.** All 200 fits here pass. On the four shapes the ten numbers
  cannot draw, the placement study's saved fits at these same three pairs fail the check in 8 of 8, with area
  errors of 12% to 73%. A band of a few millimetres round such a fit would be confidently wrong.
- **For this layout and noise level only**, with the noise size known to the band.
- **Circles: see the speed floor below.**
- The range can stay second, for what it is.

### Is it too wide?

**No, not for what it promises.** How much of the band did the truth use? Take the truth's farthest point from
the fit, in local standard deviations. The band allows 4.28.

| | Kite | Circle |
|---|---:|---:|
| Median draw | 1.98 | 1.96 |
| 95th of 100 draws | 3.19 | 3.59 |
| Largest | 3.75 | 5.68 |
| A band that held exactly 95 of these 100 would be | 75% as wide | 84% as wide |
| Constant band tuned afterwards to hold 95 | 5.189 mm | 6.536 mm |
| This band's mean width, and what it held | 5.145 mm, 100 | 7.148 mm, 98 |

- **Kite.** It is about a quarter wider than 95% needed here. But at the same mean width as the best constant
  band it held 100 where that one holds 95. The width is in the right places.
- **"Within 2.6 mm in 95 draws" and this band are the same size.** Its mean half-width is 2.57 mm.
- **Why not trim it.** 4.28 covers every outline of ten numbers at once. The exact constant for one outline can be
  had from each fit alone, with no truth: it is 3.0 (2.96 to 3.04). With 3.0 the kite would hold 93, in line with
  95%. The circle would hold 84. So on circles the local model is too narrow, and the margin in 4.28 is what
  covers it. Any smaller constant would be tuned on these 200 draws.
- The kite's 100 of 100 would by itself pass a test of 95% (99 or more are needed). The plan made no such claim,
  so the claim stays at 90%.

### What to do about circle fits at the speed floor

**The cause is in the fit.** On a circle two of the ten numbers are spare: to first order, outline order +2 moves
the circle exactly as a shift of its centre does. The readings cannot tell them apart.

| | Kite | Circle above the floor | Circle at the floor |
|---|---:|---:|---:|
| Fits | 100 | 78 | 22 |
| Fits with two directions the readings barely see (ratio at most 0.01) | 0 | 76 | 22 |
| Order +2 in the fit, median | 8.1 mm (real) | 7.2 mm | 16.6 mm |
| Widest full width, median | 11.4 mm | 10.9 mm | 80.6 mm |
| Share of the outline wider than 20 mm, mean | 0% | 0.55% | 4.15% |
| Band width where the truth is farthest, median | 9.2 mm | 10.0 mm | 48.9 mm |

- Noise pushes the fit along the spare directions. The points slide along the outline, order +2 grows, and in 22
  of 100 fits the slide ends at the floor. It leaves a small kink there.
- The wide points sit at that kink, on about 4% of the outline. The truth is farthest from the fit there too, by
  2.7 mm on average. So the band points at the right place, with a size that is not a distance.
- **Cutting directions is not a repair.** Without the weakest one the wide points halve (37.3 mm) and no hit is
  lost. Without both they are gone (9.3 mm) but 6 of the 22 are missed.
- **A diagnosis, with no truth and one solve per saved fit:** space the points of the fitted outline evenly and
  cut back to the ten numbers.

  | | Outline moved | Widest width, median | Held | Needed half-width |
  |---|---:|---:|---:|---:|
  | Circle at the floor, before | | 80.6 mm | 22 of 22 | 2.69 mm |
  | Circle at the floor, after | 2.4 mm | 13.6 mm | 22 of 22 | 0.79 mm |
  | Circle above the floor, before | | 10.9 mm | 76 of 78 | 1.97 mm |
  | Circle above the floor, after | 0.9 mm | 12.4 mm | 78 of 78 | 1.25 mm |
  | Kite, after | 8.0 mm | 11.0 mm | 0 of 100 | 8.30 mm |

  On circles the wide points go, all 100 hold, and the outline ends nearer the truth. On the kite the same step
  breaks the fit (misfit 19 to 473), because ten numbers cannot draw an evenly spaced kite. So this is **not a
  rule to adopt**. It shows where the trouble is: in the spacing of the points, which the ten numbers leave free.
- The maintained solver does not leave it free. Its geometry update re-spaces every trial outline
  ([`spectral.geometry_update`](../../../../solvers/bem_inverse/geometry_update_methods/spectral.py#L228), the
  "Geometry update" step of the [information chain](../../../reference/inverse_information_chain.md), on the
  default path). The ring fit has no such step. The same gap shows in the placement study's
  [stuck searches](../../choose_measurements_actively/17_add_frequencies_from_a_circle/review.md).

**Advice for the page.** Draw the band on fits above the floor. On a fit at the floor, say so and do not draw its
wide points as distances: draw the band to the edge of the frame there and mark the stretch. Do not cap the
numbers. Check each circle case on the page for a speed ratio at or below 0.101. A clean circle band needs a fit
without the spare numbers. That is a change of the fit and would need its own 200 draws.

### The flat width

**It is right, and no band from the fit alone could do better.** In the local model the error of a fit is set by
the part of the noise the fit absorbed. The fit cannot see that part. What it can see, its leftover misfit, is
independent of the error.

| Rank correlation of the needed half-width with | Kite | Circle |
|---|---:|---:|
| The fit's own misfit | −0.08 | +0.15 |
| The band's mean width | +0.19 | −0.20 |
| The part of the noise the fit absorbed (not visible to the fit) | +0.62 | +0.44 |

The misfit averages 19.3 and 19.8 on 20 spare values and the absorbed part 9.7 and 10.8 on ten numbers, as the
model says. So the band tells how well this layout and noise pin the outline, the same for every draw. It does not
tell whether this draw was lucky. The range's changing width was not such a signal either: it ran the wrong way.

### What stays untested

| Not tested | Why it matters |
|---|---|
| Shapes the ten numbers cannot draw | The fit fails its data check in 8 of 8 saved fits. Whether the check always catches it, at other noise levels and pair counts, is open |
| The 28-number fit | It has a penalty, so its band is partly the penalty's width. At three pairs it has 28 numbers for 30 values. Its search does not yet reach its own minimum reliably |
| Other layouts and noise levels | One layout, one noise level, noise size known. Larger noise bends the local model more; the circle already shows it |
| A kite fit at the floor | None occurred in 100 |
| Points between the 4,096 truth samples | Small. The samples are about 0.1 mm apart |

## 4. What to correct in results.md

- **"The floor on curve speed matters here."** Add the cause: two spare numbers on a circle, in all 100 fits, of
  which 22 end at the floor. Add the size: about 4% of the outline.
- **"A flat mean width therefore gives little guidance on which individual fits are worst."** Add that nothing the
  fit sees does: its misfit ranks the fits at −0.08 and +0.15.
- **The lead.** Add one line on how much of the band was used: at most 3.75 of 4.28 on the kite, 5.68 on the two
  circle misses.
- Everything else stands.

## 5. One next step

**Put this band on the user's page as the picture of doubt for the kite, with the range second. No new run.**

- **Cost.** One sensitivity solve for each case on the page, and the page work. No draw.
- **With it:** the three sentences of "Say what was shown" above, the floor mark for any circle case, and one
  line that the band is the same for every draw.
- **No test is worth running first.** The next one that would be is the band of the 28-number fit. It should wait
  until that fit has a search that reaches its own minimum.

## What was checked

| Check | Result |
|---|---|
| Hits, widths, intervals, quarters, correlations, flags, misses | All as reported |
| Summary file and draw table against the scores | Agree |
| Commit, push and file times; revisions in the state files | Section 2 |
| Frozen records: no scoring field, values unchanged | 0 and 200 of 200 |
| All 200 bands and both scores rebuilt from the frozen records | Exact |
| Spread recomputed from each saved fit, two routes | Within 2 parts in 10¹⁴ |
| Sensitivity against a finite difference, two fits | Within 4 parts in 10⁸ |
| An inside test of my own | Same hits on all 200 |
| Not checked | No draw re-run. Whether the code met these seeds before the commit. The page's own four cases |
