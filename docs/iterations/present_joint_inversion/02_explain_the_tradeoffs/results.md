# Recovering a star with five sensor pairs

1 January 2027 · [Open the slides with speaker notes](Recovering_a_star.pptx) · [Show just the comparison](figures/star_comparison.png) · [Full report](../../test_joint_inversion/hard_shapes.md)

[Private replay](https://claude.ai/artifact/X234NGWiD7ZGGUJdrM1kFT) · [Offline replay](../01_show_star_recovery/page/index.html) · [Replay checks](../01_show_star_recovery/results.md)

**For a live demo**, open the offline file in Chrome. It starts on
the result for star draw 4. Select **Who hears whom**, then **Play**.
Pause at **Three links fitted** to show how much of the outline was
already visible before the first choice. The online link is private
to your account.

**If you have one minute, use slides 3–5.** Start with the outlines.
Use the four repeats to show how much the result depended on noise.
End with what happened on the other shapes.

![Three fits on the same simulated star. The left fit misses the valleys, while the two staged fits follow the target closely.](figures/star_comparison.png)

## A one-minute pitch

“We want to see the outline of an object using scattered waves.
Here we have five transmitter and receiver pairs, up to 25 readings
and just under a second to recover the shape.

“The dark line is the true outline of a simulated star. On the left,
we used all five fixed pairs from the start. Look at the extra point
sticking out on the left. This was the worst of four repeats.

“In the middle we used the same readings, starting with three pairs
and adding the others one by one. Most of the error disappeared.
On the right we let the fit guide the next measurement.

“Both approaches beat the original fit on every repeat. The fraction
of area in disagreement fell from 25% on average to 7% with staging
and 5% with adaptive positions.

“On the hook, cross and C shape, adaptive positions did worse.
So the first thing I’d test on a new object is the timing of the
measurements. We already saw a large gain without moving a sensor.”

## What happened on the next four draws?

**A simpler fixed layout also helped the hook.** In a [separate comparison](../../test_joint_inversion/14_recheck_nonuniform_layout/results.md)
we put four pairs at quarter turns and a fifth at 45°. Mean loss fell
from 7.87% with adaptive positions to 4.80% with that layout. The hook
improved from 10.08% to 4.40%. The layout took 0.494 s against 0.879 s,
using 25 readings against 21.88 on average.

Compared with fixed staging on these same draws, the new layout
improved the hook four times but worsened C shape on average. The
mean gain over staging remains uncertain. Keep draws 10–13 separate
from the example on slides 3–5.

## If someone asks about speed

[Show the three time limits](../03_compare_time_limits/figures/time_limits.png).
On draws 10 and 11, staging missed the fifth pair in every fit at
0.463 s. It reached all five in every fit at 1.853 s. Mean loss fell
from 24.86% to 4.57%. The uneven layout already had all five pairs
at the start and went from 6.77% to 5.42%.

The longer deadline changed which schedule led on these eight cases.
The margin at double time remains uncertain. [Chart notes](../03_compare_time_limits/results.md)
and [all eight methods](../../test_joint_inversion/16_test_double_time/clocks.md).

## Questions to expect

**Is the example typical?** Draw 4 had the highest loss for the original
fit. Across all four fresh star draws the means were 25.29%, 6.79% and
4.52%, in slide order. Adaptive positions beat fixed staging three times.

**Did the methods do equal work?** All had a 0.927 s online limit.
On draw 4 the two fixed methods used 25 readings each. The adaptive
method used four pairs and 20 readings. Simulation and scoring were
outside the clock. Across all 16 cases, fixed staging took 0.774 s
on average against 0.516 s for the original fit.

**What counts as a failure?** An invalid result, at least 25% shape
loss or over 20% relative material error. All 80 fits returned valid
estimates. Three original fits failed the accuracy test on star.
Fixed staging and adaptive positions had zero failures. A separate
staged control that also delayed fine detail failed three times on hook.

**Can we credit the choice of positions?** Before making its first
choice, the adaptive method had already reached 6.58% mean star loss
with three preset pairs. Its final mean was 4.52%. Extra measurements
and fitting both followed that first choice. The fixed comparison
isolates the value of staging on the example. In a [separate test](../../test_joint_inversion/13_cross_position_order_and_frequency/results.md),
adapting position, outline detail and frequency together failed twice
on star. Keep a strong fixed layout in any future comparison.

**What can we generalise?** These are four known TG-002 targets with
four fresh noise draws each. Almost the entire mean gain came from
star. The paired 95% interval for the gain from staging includes zero.
With six pairs, one of the two star comparisons reversed. No measured
data or reserved shapes are in this presentation.

## Evidence and production

- [Five pairs, draws 2–5](../../test_joint_inversion/08_check_late_on_fresh_noise/results.md)
  and [per-run tables](../../test_joint_inversion/08_check_late_on_fresh_noise/tables.md)
  at `4b32dd195`. [Star draw 4](../../../../results/joint_inversion/2027-01-01_check_late_on_fresh_noise/draw_4/cbb1e156d68/block.json)
  supplies the physical outlines. Shape loss is one minus intersection
  over union. The replay's fitting loss measures data mismatch instead.
- [Six pairs, draws 6–7](../../test_joint_inversion/11_compare_at_six_links/results.md)
  at `3421c0f89`. The clock and noise draws changed. Compare methods
  within each budget. The [replay](../01_show_star_recovery/results.md)
  uses the five-pair study.
- [Plan](plan.md). No new fit. From the repository root run the gf5
  Python interpreter on [extract.py](extract.py) and redirect stdout
  to `data.json` in the presentation build folder. Each outline
  samples 160 points in millimetres and closes back at the first point.
  No alignment or rescaling to the target.
- [talk.mjs](talk.mjs) builds the editable draft from that folder
  using the presentation runtime and [final.mjs](final.mjs) finalises
  it with argument `Recovering_a_star`. The scripts use `W` for the
  workspace containing build and final, `R` for runtime dependencies
  and `SKILL_DIR` for the presentation tools. The private online editor
  was unavailable. Checked the offline PowerPoint package, chart
  workbooks, tables, layout and all seven rendered slides.
