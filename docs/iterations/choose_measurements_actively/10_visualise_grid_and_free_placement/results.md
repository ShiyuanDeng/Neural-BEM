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
- **Band on the outline, in millimetres.** One standard deviation, drawn six times larger, with the nearby shapes at the
  same enlargement. Its area is not the score, and it leaves out the material.
- **Small outlines** show what each of the two axes does to the shape.

**Doubt is not error.** The median distance from fit to true outline is 0.5 to 1.3 times the median doubt on the circle and
kite, and 2.7 to 26 times on the other four shapes, whose fits all fail the data check.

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

[video_grid_and_free.py](../../../../experiments/choose_next_pair/video_grid_and_free.py): `prepare`, `render`, `page`.
`prepare` stops unless every recorded pick gets its recorded score. All 72 matched, to within 3 in a trillion. It needs
the code of the filmed run: commit `7edd73431` with `source.patch` from the run folder. It also stops unless the ten axes add
up to the score of the fit alone.
