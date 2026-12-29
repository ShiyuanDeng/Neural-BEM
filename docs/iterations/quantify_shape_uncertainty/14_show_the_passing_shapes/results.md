# One page on how sure we can be of a shape from three pairs

29 December 2026 · visualiser · Sources: activities [13](../13_profile_the_outline/results.md),
[15](../15_expand_the_passing_range/results.md), [16](../16_test_kite_coverage/results.md) and
[17](../17_test_bands_from_the_fit/results.md) with [its review](../17_test_bands_from_the_fit/review.md)

**The band made from the fit leads now. It held the whole true kite in 100 of
100 fresh draws and the whole circle in 98 of 100.** Each shows at least 90%.
The range from the search comes second. The private page is at
https://claude.ai/artifact/8KSfvjDBcirjAPhk3jmigP and its source is in [page/](page/).

![First screen: one fresh kite draw with the band round its fit and the true outline inside, and the distance of the truth from each of 100 fits](figures/page.png)

**Why this update ran.** The coordinator asked for section 5 of the review of
activity 17, as a follow-up under the Iterations rule in `AGENTS.md`. This is
not a user approval of a plan.

## What it says now

1. **The band.** All 100 kite draws that tested it can be stepped through or
   played, each with its own fit, band and the truth. It is about the same for
   every draw, so it does not say which fits are lucky.
2. **The conditions.** 95% is what the rule promises in an ideal model, not a
   measured rate. The band counts only where the fit passes its own data check.
   One layout and one noise level, with the noise size known.
3. **The four saved cases.** They open on the band. The range, its animation
   and the two alike shapes are the second and third choice.
4. **The range.** Its chart of width against noise stays, with four short
   paragraphs. "Circles have no coverage test" now refers to the range only.

**Removed to keep it one page:** the chart of how far the last two search
starts moved the edge, the tight-corner figures, the four coverage boxes of
the range and the "distance to the truth" button. Their main numbers are
sentences now.

## The band on the four cases

One sensitivity solve per case with the rule of activity 17. No draws, no fits.
Each fit passes its data check, and each band holds the whole truth.

| Case | Speed ratio of the fit | Band, mean width, mm | Widest place, mm | Truth from the fit, at most, mm |
|---|---:|---:|---:|---:|
| Circle, draw 2 | 0.634 | 7.36 | 13.0 | 1.65 |
| **Circle, draw 3** | **0.0995** | **13.08** | **107.6** | 2.48 |
| Kite, draw 2 | 0.386 | 5.01 | 9.7 | 1.93 |
| Kite, draw 3 | 0.295 | 5.17 | 12.3 | 1.69 |

**Only circle draw 3 is at the speed floor** (0.101 or less). Where its band is
over 20 mm wide, on 4.9% of the outline, the page shows a marked stretch.
Outwards the shading runs to the edge of the frame. Inwards it fades out, as
running to the far edge would have crossed the whole circle. The numbers are
not capped. The 20 mm is the review's own threshold for wide points.

## Checks

- All 200 bands of activity 17 were rebuilt from the frozen fits. Widths, hits,
  covered points and distances agree with the scores.
- In the browser I stepped through all 100 kite draws and all 1,543 range
  shapes. Drawn outlines match the records within 0.001 mm, band areas within
  0.11%, range areas within 0.8%. No truth point is drawn outside its band.
- The script stops if a checked sentence on the page disagrees with the
  records.
- I looked at the page at 1280 and 390 pixels, in light and dark, and at frames
  of the new animation. No label is cut off at 1280, 720 or 390 pixels.
- The eight live files have the same hashes as [page/](page/). In claude.ai, on a
  desktop in dark mode, the page loads, circle draw 3 shows its marked stretch
  and the range plays.

## From the earlier version

The 100 ranges of activity 16 were rebuilt from their saved shapes, and every
width, hit, miss and distance came back within 0.000001 mm.

| Noise quarter | Range, mean width, mm | Width the truth needed, mm | Whole hits |
|---|---:|---:|---:|
| Smallest | 6.39 | 2.94 | 25 of 25 |
| Second | 5.93 | 2.84 | 25 of 25 |
| Third | 5.63 | 3.40 | 25 of 25 |
| Largest | 4.84 | 3.95 | 22 of 25 |

The needed width is twice the largest distance from the truth to the fit.

## Earlier versions

- `47bf29533`: led with the fit and its distance to the truth, with the kite coverage result.
- `23adff539`: the wider ranges of activity 15, led by the worst case.
- `c1be6e8f7`: corrected after [the review of activity 13](../13_profile_the_outline/review.md).
- `c495f634a`: first version, from activity 13 alone.

## Rebuild

```bash
export PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
python -m experiments.profile_the_outline.page_data cases   # the four cases, 20 seconds
python -m experiments.profile_the_outline.page_data bands   # the 200 draws that tested the band, 20 seconds
python -m experiments.profile_the_outline.page_data fresh   # the 100 draws that tested the range, 30 seconds
python -m experiments.profile_the_outline.page_data text    # only the sentences, 1 second
```

The first three use four workers each. `index.html` is written by hand.
[Script](../../../../experiments/profile_the_outline/page_data.py)
