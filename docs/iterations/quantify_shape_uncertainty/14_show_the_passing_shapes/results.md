# One page on how sure we can be of a shape from three pairs

29 December 2026 · visualiser · Sources: activities [13](../13_profile_the_outline/results.md),
[15](../15_expand_the_passing_range/results.md) and [16](../16_test_kite_coverage/results.md) with
[its review](../16_test_kite_coverage/review.md)

**The fit leads now. In 95 of 100 fresh draws the true kite was within 2.6 mm
of it.** The range comes second: it shows which shapes fit the readings, not
where the truth probably is. The private page is at
https://claude.ai/artifact/8KSfvjDBcirjAPhk3jmigP and its source is in [page/](page/).

![First screen: 100 fits from fresh noise drawn round the true kite, and the distance of the truth from each fit](figures/page.png)

**Why this update ran.** The coordinator asked for it as a follow-up under the
Iterations rule in `AGENTS.md`, after the user wrote "anything that can keep
running without my input". This is not a user approval of a plan.

## What it says now

1. **The fit.** All 100 fresh fits are drawn round the true kite at true
   scale. The truth was within 2.6 mm in 95 draws and never beyond 3.6 mm,
   for this kite, layout and noise level only.
2. **The range.** The four cases, the animation of every saved passing shape
   and the misfit bars are kept. No width is enlarged and no shapes are blended.
3. **The coverage result.** It fills the "No result yet" box: 97 of 100 whole
   kites, at least 90% shown, 95% not confirmed. A plain band of one fixed
   width held 98, its width taken from one search on the same kite.
4. **The width runs the wrong way.** One small chart shows it: 6.39 to
   4.84 mm by noise quarter, with all three misses in the noisiest.
5. **"Stopped growing" replaces "settled".** The circles have no coverage test,
   and the page says so twice.

**Removed to keep it one page:** the close-up of the first search's miss, its
table, and the chart of the 30 measured numbers. The history is one line now.
The old "plain band" button is now "distance to the truth", so that it is
not mistaken for the fixed band.

## Numbers I recounted

No fits. All 100 ranges of activity 16 were rebuilt from their saved shapes,
which its review had left unchecked. Every width, hit, miss and distance
came back within 0.000001 mm.

| Noise quarter | Mean width, mm | Width the truth needed, mm | Whole hits |
|---|---:|---:|---:|
| Smallest | 6.39 | 2.94 | 25 of 25 |
| Second | 5.93 | 2.84 | 25 of 25 |
| Third | 5.63 | 3.40 | 25 of 25 |
| Largest | 4.84 | 3.95 | 22 of 25 |

The needed width is twice the largest distance from the truth to the fit.
The page adds one count from the review's output: the truth was within 2 mm
of the fit in 77 of the 100 draws.

From activity 15, for the circles: smooth shapes alone give 6.43 and 5.45 mm
instead of 8.84 and 7.24. That is about a quarter less. Corners under 5 mm
radius make up about a sixth.

## Checks

- In the browser I stepped through all 100 fits and all 1,543 range shapes.
  Drawn outlines matched the records within 0.001 mm, misfits within
  rounding, and shaded areas within 0.8%.
- The script stops if a checked sentence on the page disagrees with the
  records.
- I looked at the page at 1280, 720 and 390 pixels, in light and dark. No
  label is cut off in any view.
- The seven live files have the same hashes as [page/](page/). I opened the page in
  claude.ai on a desktop in dark mode and scrolled to the range. Both load.

## Earlier versions

- `23adff539`: the wider ranges of activity 15, led by the worst case.
- `c1be6e8f7`: corrected after [the review of activity 13](../13_profile_the_outline/review.md).
- `c495f634a`: first version, from activity 13 alone.

## Rebuild

```bash
export PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1
python -m experiments.profile_the_outline.page_data cases   # the four cases, 20 seconds
python -m experiments.profile_the_outline.page_data fresh   # the 100 draws, 50 seconds
python -m experiments.profile_the_outline.page_data text    # only the sentences, 1 second
```

The first two use four workers. `index.html` is written by hand.
[Script](../../../../experiments/profile_the_outline/page_data.py)
