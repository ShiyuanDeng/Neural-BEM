# One page on the range of outlines three pairs allow

29 December 2026 · visualiser · Sources: [activity 13](../13_profile_the_outline/results.md),
[activity 15](../15_expand_the_passing_range/results.md) and [its review](../15_expand_the_passing_range/review.md)

**We can draw the worst case that the readings allow. It is not a picture of
where the truth probably is, and it has no percentage.** The private page is at
https://claude.ai/artifact/8KSfvjDBcirjAPhk3jmigP and its source is in [page/](page/).

![First screen of the page, with the fit, the true outline and the shaded worst-case range of kite draw 3](figures/page.png)

**Why this update ran.** The user wrote "anything that can keep running
without my input". The coordinator went ahead under the Iterations rule in
`AGENTS.md`. This is not a user approval of this plan.

## What it says now

- **Worst case.** The shading is where passing outlines disagree. A plain
  band of 1.7 to 2.5 mm either side of the fit would also have held each
  truth. A button draws that band.
- **Kites settled, circles not.** The last two starts moved the kite edges by
  at most 0.11 mm, and the circle edges by up to 1.59 mm.
- **All four truths are inside, but this is no independent test.** The
  search was redesigned after it missed two of these same cases.
- **A place is kept for the coverage result on the kite.** It says "No result
  yet" and predicts nothing.

## What it shows

- The fit, the truth and the range at true scale, zero gap only. All cases
  share one scale of 114 mm across. No width is enlarged.
- An animation of every saved passing shape of both searches, 362 to 414
  per case. It steps from one to the next and never blends two. Each misfit
  is drawn against the limit of 43.77.
- The part of the circle ranges that only shapes with tighter corners reach.
- A close-up of circle draw 3, where the first search missed the truth.

The 10 degree starts are now one line under the sources. Only the first
search was run there, so its narrower ranges next to the wider ones would
mislead. The widest pair is gone too: it belonged to the first search.

## Numbers I recounted

No fits. The shapes were scored again and the regions rebuilt.

| Case | Width, first → now, mm | Plain band either side, mm | Smooth shapes only, mm | Without corners under 5 mm radius, mm |
|---|---:|---:|---:|---:|
| Circle 2 | 3.72 → 8.84 | 1.65 | 6.43 | 7.44 |
| Circle 3 | 2.75 → 7.24 | 2.48 | 5.45 | 6.14 |
| Kite 2 | 4.88 → 6.09 | 1.93 | | |
| Kite 3 | 4.88 → 6.00 | 1.69 | | |

- **"About 2 mm" is an average.** Circle 3 needs 2.5 mm either side, so a
  2.0 mm band would have missed it. The page gives the range 1.7 to 2.5.
- **The quarter is not all from very tight corners.** It counts every shape
  outside the smooth class, with corners up to 43 mm radius. Corners under
  5 mm alone make up about a sixth. The page says both.
- **Most edge shapes sit at the data limit, not all.** Of 256 per case, 65%
  to 95% have a misfit of at least 43.7. The others stopped a little below.

The first two follow the review's own tables, with finer detail. The true
outline passes the check in every case, at 28.78, 35.48, 33.20 and 25.39.

## Checks

- Each of the 1,543 shapes gave back both recorded misfits within 0.000001.
  The regions gave back the recorded widths, counts and misses, including
  4,025 and 3,919 points with only the eight first positions.
- In the browser I stepped through every shape of all four cases. Drawn
  outlines matched the records within 0.001 mm, misfits within rounding,
  and shaded areas within 0.8%.
- The script stops if a checked sentence on the page disagrees with the
  records. It caught three slips of mine before the update.
- I looked at the page at 1280, 720 and 390 pixels, in light and dark, and at
  24 frames of two films. A full film takes 46 seconds and ran smoothly.
- No label is cut off in any view at the three sizes.
- The six live files have the same hashes as [page/](page/). I opened the page in
  claude.ai on a desktop in dark mode, changed the case and pressed Play. It works.

"Fully inside" means all 4,096 sampled points of the true outline.

## Earlier versions

- `c495f634a`: first version, from activity 13 alone.
- `c1be6e8f7`: corrected after [the review of activity 13](../13_profile_the_outline/review.md).
  Circle 3 was a stuck search, the widest pairs are easy to tell apart, and
  "too few for 2 mm" holds in three of the four cases.

## Rebuild

```bash
PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python -m experiments.profile_the_outline.page_data
```

It takes 20 seconds on four workers and writes `cases.js` and four shape
files. Add `--text` to check only the sentences, in one second. `index.html`
is written by hand. [Script](../../../../experiments/profile_the_outline/page_data.py)
