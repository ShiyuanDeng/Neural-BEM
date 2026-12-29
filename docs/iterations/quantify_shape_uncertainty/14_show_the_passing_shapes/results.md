# One page on the range of outlines three pairs allow

29 December 2026 · visualiser · Source: [activity 13](../13_profile_the_outline/results.md)
and [its review](../13_profile_the_outline/review.md)

**We can draw where the passing outlines disagree. We cannot put a
percentage on it, because the search finds only part of them.** The private page is at
https://claude.ai/artifact/8KSfvjDBcirjAPhk3jmigP and its source is in [page/](page/).

![First screen of the page, with the fit, the true outline, the two passing outlines most alike in their readings and the shaded range](figures/page.png)

## What it shows

- The fit, the true outline and the shaded range at true scale. All four
  cases share one scale of 114 mm across. Zero-gap starts come first and
  the 10 degree starts are a switch.
- An animation of every saved passing shape, 97 to 158 per case. It steps
  from one saved shape to the next and never blends two. Each shape's
  misfit is drawn against the limit of 43.77.
- Two saved shapes side by side. It opens on the pair most alike in their
  readings among those more than 4 mm apart. The widest pair is a second
  choice.
- One close-up, of the miss in circle draw 3. It is enlarged equally in
  both directions. No width is exaggerated anywhere.

## One new number

I scored the true outline, at the true material, on the same readings
with the same formula. This is one evaluation per case, not a fit.

| Case | Misfit of the truth | Limit | Largest miss, zero-gap / 10 degree, mm |
|---|---:|---:|---:|
| Circle 2 | 28.78 | 43.77 | 0 / 0 |
| Circle 3 | 35.48 | 43.77 | 0.74 / 0.62 |
| Kite 2 | 33.20 | 43.77 | 0.50 / 0.18 |
| Kite 3 | 25.39 | 43.77 | 0 / 0 |

The truth passes in all four, and at both gaps to the digits shown. So in
circle 3 and kite 2 the readings allow the truth and the search missed it.
There the range found is certainly too small.

## Corrected after the review

The first version, `c495f634a`, had three statements that needed changing.

- **Circle 3 was a stuck search (R1).** The page said that no side failed.
  In fact 10 of 16 sides at zero gap, and 11 at 10 degrees, never left the
  fit. It already sits on our limit against sharp corners. The 64% and the
  95% of kite 2 say how complete the search was, not how sure we are.
- **The widest pairs are easy to tell apart (R2).** They are 7.7 to 12.7 mm
  apart at zero gap, without circle 3. The best possible test would be
  wrong less than 0.5% of the time. The page no longer opens on them.
- **"Three pairs are too few" is now limited (R3).** It holds for 2 mm at 95%
  reliability in circle 2 and both kites, where pairs 4 to 5 mm apart are
  told apart at most 84 to 92% of the time. It is not shown for circle 3.

Added from R5: the full set of passing shapes would hold the truth in 95%
of noise draws. The drawn range is only the part the search found.

## Checks

- Each of the 1,039 saved shapes gave back both recorded misfits within
  0.000001. The shaded regions gave back the recorded widths and misses.
- In the browser I stepped through every shape of all eight cases. Drawn
  outlines matched the records within 0.001 mm, misfits within rounding,
  and shaded areas within 0.3%.
- The script stops if a checked sentence on the page disagrees with the
  records. These cover the misses, the stuck sides, the shares of the truth
  inside, "2 of 4", "4 of 12", and the pair distances and percentages.
- I looked at the page at 1280, 720 and 390 pixels, in light and dark, and
  at 24 frames of two films. After the corrections I repeated the walk
  through every shape and looked again at all three sizes.
- The four live files have the same hashes as [page/](page/). I tested them
  on a local server only: my browser link did not answer, so I have not
  seen the page inside the claude.ai viewer.

"Fully inside" means all 4,096 sampled points of the true outline.

## Rebuild

```bash
PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python -m experiments.profile_the_outline.page_data
```

It takes 15 seconds on four workers and writes `cases.js` and the two shape
files. `index.html` is written by hand. [Script](../../../../experiments/profile_the_outline/page_data.py)
