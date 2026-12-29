# A page with videos of grid against free placement

29 December 2026, by a Claude session (`claude-opus-5-6`). The user asked for "a visualised doc with a video of our latest
results", explaining the rule at each frame and comparing grid with free. No plan was written first.

**Current version.** The videos show the [rerun without the material limit](../11_rerun_without_the_material_limit/results.md),
its original grid and original free choices, first noise draw, on six shapes. Making the page needs no new reading or fit:
the rule's own score is evaluated again on the saved fits, and saved answers are scored on saved readings.

## Where it is

- [page/index.html](page/index.html), with videos 1280 pixels wide. Open it in a browser from a checkout.
- https://claude.ai/artifact/PpspWdGXBVa8wzovGSS6MP, private to its owner, with videos 2240 pixels wide.

**Redrawn the same day after the user's questions.** The map now shows one sensor's angle against the other's, with a line
where both are equal. The first version showed direction against gap, so that line was its bottom edge. The ring now shows
the best score a sensor there can reach with any partner, where it used to show close pairs only.

**Enlarged the same day at the user's request.** The user asked for bigger videos with the two nearby shapes and the
covariance ellipsoid, and whether to plot it in parameter space or as physical shapes. The videos show both:

- **Ellipsoid, in the space of the ten numbers.** Its volume is what the score counts. It is drawn on the two axes the
  pair shrinks most, turned so that the axes shrink independently. They carry 79% of the gain on average (63% to 92%).
  Bars give the width left on all ten axes, and their product is the volume left.
- **Band on the outline, in millimetres.** Every point closer to the fit than one standard deviation there. Its area is not
  the score, and it leaves out the material.
- **Small outlines** show what each of the two axes does to the shape.

**Close-up redrawn the same day, after the user saw outlines that cross themselves.** The computed shapes were fine; the
drawing folded them. It kept only the movement across the fit and enlarged it six times.

| Drawn outlines that crossed themselves | Old drawing | Same, without enlargement | Now |
|---|---:|---:|---:|
| Nearby shapes | 22 of 72 | 8 of 72 | 0 of 72 |
| Edges of the doubt band | 40 of 96 | 19 of 96 | 0 of 168 |
| Small outlines beside the ellipse | 70 of 144 | not tested | 0 of 144 |

- **Now three views, none of them stretched:** a close-up in true proportions where the doubt is largest, a small whole
  outline that shows where that is, and a plot of the distances in millimetres all the way round.
- **The nearby and small outlines are the computed ones.** A small outline moves by up to 28% of the shape's size, and by
  less where it would stop being valid. The band is a filled region, so it has more edges than before and cannot fold.
- **The fits and the true shapes** do not cross themselves either: 0 of 90. `prepare` stops if a fit, a nearby shape or
  a small outline crosses itself, at the 1,024 points drawn or at 16,384. `check` counts every outline as drawn.
- The scores, errors and doubts on the page did not change.

**Doubt is not error.** The median distance from fit to true outline is 0.5 to 1.3 times the median doubt on the circle and
kite, and 2.7 to 26 times on the other four shapes, whose fits all fail the data check.

## The nearby shapes on the circle are not good alternatives

The true drawing made this visible. The rule steps to the nearby shapes by a straight-line estimate, meant to end at the
limit of the data check. On the circle that step mostly slides points along the outline, which the estimate counts as
almost no change. Their mismatch was worked out on the saved readings, with no new fit.

| Six choices each, grid and free | Largest distance from the fit | Mismatch over the check's limit |
|---|---:|---:|
| Circle, filmed draw | 2.6 to 10.1 mm | 5 to 593 times |
| Circle, second draw | 0.7 to 2.3 mm | 0.6 to 4 times |
| Kite, both draws | 0.9 to 2.1 mm | 1.0 to 1.1 times |

On the other four shapes the fit itself fails the check, and the nearby shapes add at most 13% to its mismatch. So the
averaged score on the filmed circle includes two shapes that the readings rule out. Whether that changed a choice was not
tested.

## Findings from the first version, on the runs with the limit

The videos then showed [activity 08](../08_check_states_before_choosing_pairs/results.md), and the charts added
[activity 06](../06_choose_tx_and_rx_continuously/results.md).

**The C shape loss came from a stuck fit.** At pair four the grid's answer explains the free sensors' own readings about
three times better than the free fit does. The readings supported a better shape that the search did not find.

| C shape, four pairs, misfit on the free sensors' readings | Free fit | Grid's answer |
|---|---:|---:|
| First draw (index 2) | 4,810 | 1,433 |
| Second draw (index 3) | 4,968 | 1,647 |

**Without the C shape the six-shape run is a tie:** 13.68% on the grid and 13.65% free, against 14.71% and 17.59% with it.

**A higher score at pair four did not predict lower error.** Over both runs free scored higher in 20 of 20 matched starts,
by 0.075 on average. It gave the lower area error in 10 of 20.

**Free placement mostly closed the gap.** In 56 of 60 choices both sensors landed on one spot (gaps under 0.0004°). The
grid took its smallest gap, 10°, in 56 of 60. The other four on each side were wide pairs, all on the peanut.

These counts pool two runs whose fitting code differed slightly. They describe the saved runs and are no general test.

## How it was made

[video_grid_and_free.py](../../../../experiments/choose_next_pair/video_grid_and_free.py): `prepare`, `check`, `render`,
`page`, then `copies` for the posters and the small videos.
`prepare` stops unless every recorded pick gets its recorded score. All 72 matched, to within 3 in a trillion. It needs
the code of the filmed run: commit `5bafd63d6` or later, with the same scoring code. It also stops unless the ten axes add
up to the score of the fit alone.
