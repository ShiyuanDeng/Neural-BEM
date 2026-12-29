# Review of the expanded passing ranges

29 December 2026 · reviewer-fable · reviews [plan.md](plan.md) and [results.md](results.md) at `cef098030`

No fit was run. [review_check.py](review_check.py) (77 seconds, one thread) and
[review_check_more.py](review_check_more.py) (a few seconds) recount the saved records and make forward
evaluations only. Outputs: [review_check.txt](review_check.txt), [review_check_more.txt](review_check_more.txt).

**Verdict: the report holds. The kite ranges are ready for a coverage test. The circle ranges are not: their
width is not settled and about a quarter of it rests on tight-cornered shapes. All four ranges are honest
worst-case bands, two to four times wider than these truths needed.**

## Checked and holds

| Statement | How it was checked | Result |
|---|---|---|
| Every shape passes at both resolutions | Misfit of all 1,024 new endpoints and 519 earlier shapes recomputed at 48 and 96 nodes | Largest is 43.773, the limit. Saved values match to 1e-14 |
| No shape crosses itself or breaks a geometry rule | 20,000-point polygons, the ring's own checks, the dense speed floor | None fails |
| Material stays believable | Read from each endpoint | Permittivity 15.4 to 16.9, truth 16 |
| The starts did not use the truth | Recomputed with [search.py:16](../../../../experiments/expand_the_passing_range/search.py#L16) from the earlier endpoints | Same four starts in every case. The rule uses speed, distance and misfit only |
| Classified before the truth was read | Code order ([run.py:137](../../../../experiments/expand_the_passing_range/run.py#L137)) and file times | 18:56:42.1, then scores at 18:56:43.2. Only `score` reads the truth |
| Plan before the run | Commit and launch times | Plan committed 18:55:41, launch 18:55:42 |
| Widths, whole hits, stability table, 26,110 evaluations | Recounted | All match |
| Follow-up on saved endpoints | Recounted | 4,025 and 3,919 with the original eight positions. First start alone holds all four |

One column needs a clearer label. "Sides at limit on all starts" counts the evaluation limit only (18, 17, 1, 0).
With the speed edge included it is 23, 26, 1 and 0 of 64, and 8, 8, 1 and 0 of the original 16.

## Findings

**R1. The four whole hits are not an independent test.** The run itself did not use the truth. But the new
search was designed after the misses on these same four cases were known. The follow-up shows what fixed them:
with the original eight positions the two known misses stay (4,025 and 3,919 points). Fresh noise draws would be
the first test the search has not seen.

**R2. Kites: "stable" is enough to go to a coverage test.** I made a stand-in for that test. Draw 150 shapes
round the saved fit, scattered as fresh truths would scatter. Keep those that pass the data check. Ask whether
the range holds their whole outline.

| Case | Draws that pass | Held by the earlier range | Held by the new range | Pushed to the edge of the check, held by the new range |
|---|---:|---:|---:|---:|
| Kite 2 | 150 of 150 | 59% | 100% | 95 of 100, largest miss 0.60 mm |
| Kite 3 | 146 of 150 | 80% | 100% | 97 of 100, largest miss 0.42 mm |
| Circle 2 | 12 of 150 | 67% | 100% | 100 of 100 |
| Circle 3 | 1 of 150 | 0% | 100% | 40 of 40 |

So near the fit the kite ranges miss almost nothing. The limits of this check: it looks round the fit only. It
cannot see a passing shape far away, and neither can four starts taken from one earlier search.

**R3. Circles: the width is not a settled number.** 138 and 144 of 256 endpoints stopped on the evaluation
limit, and the last start still added up to 1.6 mm locally. The cause is visible in the records. For a nearly
round shape, two directions of the ten numbers (c2 against the centre) change how fast the point runs along the
outline and hardly move the outline itself: 1 mm of change moves it 0.10 to 0.14 mm. The readings see these
directions 100 to 600 times more weakly than any direction of a kite. Shapes slide along them to the speed
floor. That is where the saved circle 3 fit already sat. It is also why few circle draws pass in R2: the local
spread is not a fair guide there.

**R4. About a quarter of the circle width rests on tight-cornered shapes.**

| Shapes kept | Circle 2 width, mm | Circle 3 width, mm | Sharpest corner of the shapes dropped |
|---|---:|---:|---|
| All | 8.84 | 7.24 | |
| Slowest speed above 0.101 | 8.78 | 7.09 | about 1 mm radius (14 and 32 endpoints) |
| Above 0.2 | 7.16 | 5.99 | about 3 mm radius (half of the new endpoints) |
| Above 0.5 | 6.43 | 5.45 | 20 mm and more |

The true circle has radius 50 mm. Shapes at the floor itself add little width, but they set the reach on 24 and
65 of 256 probes. The widest reaches come from the 0.1 to 0.2 class (median 5.4 and 4.7 mm against 3.3). With
smooth shapes only, the circle ranges are 6.4 and 5.5 mm and still hold the truth. So the speed floor, a chosen
setting, decides part of the circle range. The kite ranges do not depend on it.

**R5. Is the range still useful to look at?** Yes as a worst case, no as a picture of where the truth probably is.

- No shape is absurd: material is right, none crosses itself. Each edge shape sits exactly on the data limit and
  is the extreme for one point only. No single shape is that far off everywhere.
- The truth uses little of it: at most 28%, 62%, 62% and 50% of the local reach, median 13% to 25%.
- A plain band round the fit of ±1.7 to ±2.5 mm (3.3 to 5.0 mm wide) would have held each truth. The ranges are
  6.0 to 8.8 mm. The plain band was sized knowing the truth, so this is a yardstick, not a method.
- The local width does carry information in three cases: it is wider where the fit is further from the truth
  (correlation +0.73, +0.61, +0.50; circle 3 +0.02).
- For the 2 mm aim the answer is unchanged: too wide. For one point at a time, the 3.84 rise of activity 13 gave
  about ±1 mm, and that inner band is the better guide to what one would believe.

## Before a coverage test of about 4 CPU hours

1. **Run the kites first, alone.** They are stable and the stand-in predicts a pass. Circles take 78% of the
   search evaluations and their width is not settled.
2. **Settle the circles before testing them.** Raise the evaluation limit until the last two starts add nothing,
   and report the width with smooth shapes only beside the full one. A range that holds the truth because it is
   still growing proves little.
3. **Fix the pass mark first.** With 100 draws, 95 hits means anything from 89% to 98%. The test can catch a bad
   search. It cannot confirm 95% to within a point or two.
4. **Report the width with every coverage number**, and a plain band of the same mean width round each fit. If
   the plain band holds the truth as often, the search adds cost and nothing else.
5. **Run the stand-in of R2 on each fresh draw.** It costs seconds and shows whether a miss is the search's.
6. Keep every draw, as the report says, and commit the code before the first one. The full passing set already
   holds the truth in 95% of draws by construction, so the test measures only what the search misses.
