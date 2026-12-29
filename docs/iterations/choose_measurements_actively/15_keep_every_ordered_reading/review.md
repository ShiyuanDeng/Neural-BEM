# Review of the ordered-reading results

29 December 2026 · reviewer-fable · reviews [results.md](results.md) at `7295f7ea4`

The plan came from my [review of the duplicate rule](../14_start_with_coincident_sensors/review.md). No fit was
run here. [review_check.py](review_check.py) recounts the fit files and makes forward evaluations only (6 seconds,
one thread). Its output is [review_check.txt](review_check.txt).

**Verdict: the table and the fixes hold. Statement 1 is not stable, statement 2 holds as "none shown", statement 3
needs rewording.**

## Checked and holds

| Statement | How it was checked | Result |
|---|---|---|
| A is identical to activity 14 | The run refits all 48 and stops on any difference except times ([cross_pair.py:281](../../../../experiments/choose_next_pair/cross_pair.py#L281)). `state.json` and the absent mismatch file | 48 of 48. I did not refit |
| Means of A, B, C and R at 3 to 6 pairs | Recounted from the 180 fit records | All 32 numbers match |
| The four comparisons and their wins | Recounted by shape | 14.27/16.64 (5), 15.22/16.64 (4), 14.27/15.22 (3), 14.23/13.52 (3) |
| 4 of 12 pass in every arm at every count | Recounted | Holds. Only circle and kite ever pass |
| Stationary at six pairs: 10, 9, 10, 7 | Recounted | Holds |
| Gaps and warnings | Recounted from the picks | A 3, 3 and 1 of 36. C 14, 11 and 0 of 36 |

**My five fixes were made.**

1. One reading for each ordered link with its own noise ([cross_pair.py:47](../../../../experiments/choose_next_pair/cross_pair.py#L47), line 66).
2. Twins are allowed in the choice (line 106), the measurement (line 194), the fit and the data check (line 289).
3. B and C both have 9, 16, 25 and 36 readings (asserted at line 273). A is unchanged.
4. Readings, distinct links and firings are side by side, and R is a real fit.
5. Gaps above 1° and 90° are reported. The search warnings in C went from 21 to 0 of 36.

## The three statements for the user

**R1. "About 60% of what mixing gains comes from having more readings": the sum is right, the share is not stable.**
B saves 2.37 points over A and R saves 1.42. But the share moves a lot with small changes:

| Cut | B saves | R saves | Share |
|---|---:|---:|---:|
| All six shapes, counts 3 to 6 | 2.37 | 1.42 | 60% |
| Without one stuck A fit (c_shape, draw 2, three pairs: 72.6%) | 1.31 | 0.31 | 24% |
| Without asymmetric | 1.66 | 1.99 | 120% |
| Without c_shape | 1.75 | 0.34 | 19% |
| Draw 2 alone / draw 3 alone | 3.54 / 1.20 | 2.75 / 0.09 | 78% / 8% |
| Circle and kite only | 1.40 | 1.21 | 87% |

By count R saves 5.09, −0.12, 0.38 and 0.33 points. B minus R is −0.95 with a spread of ±0.88 over the 12
histories. So the records cannot tell a fifth from all of it.

Two things are firm. On circle and kite, the shapes the fit can draw, repeats do nearly as well as mixing (1.25%
against 1.06%). On asymmetric at four pairs, A and R both end near 40% on both draws and B ends at 14%: there the
cross links did what repeats could not.

**R2. "Placing sensors for mixed readings has no advantage at equal counts": holds as "none was shown".**
C trails B by 0.71 points (±0.40 over 12 histories). The gap is star: 3.2 and 3.5 points on the two draws. Without
star it is 0.18. On circle and kite C is level or slightly better (0.73% against 0.83%; kite at six pairs 0.7%
against 1.1% on both draws). The records show no gain and no clear harm.

**R3. "The fits, not the measurements, limit the other four shapes": say "the ten-number family" instead.**
What the saved records show:

- *The true shape fits the readings.* Each reading is the true field plus its noise draw. The noise alone is
  under the data limit in all 72 rows I checked. The fits of the four shapes are 4 to 106 times over it.
- *The ten-number family cannot draw these shapes.* Circle and kite lie inside it. For the others, 7% to 14% of
  the outline lies in orders the family lacks. The nearest family outline has area error 11.6% (peanut), 31.0%
  (star), 11.7% (asymmetric) and 18.6% (c_shape). The saved fits sit at 10% to 16%, 31% to 46%, 12% to 15% and
  19% to 23%. They are already about as close as the family allows.
- *The search does get stuck sometimes.* In 7 of 48 rows of these shapes, another saved answer for the same shape
  and draw fits the row's readings better than its own fit. The worst are c_shape draw 2 at three pairs in A
  (misfit 3,221 against 1,121) and peanut draw 2 at six pairs in C (4,000 against 2,151). None of the 24 circle
  and kite rows shows this. 24 of 30 c_shape fits and 6 of 30 star fits are not stationary.
- Even the better answers are at least 3.8 times over the limit. Since the family cannot draw the shape, no search
  would pass.

What they cannot show:

- The lowest misfit the family can reach on these readings. That needs more starts, which TG-002 does not allow.
- Whether these readings would be enough with a richer family. No fit here could use the missing orders. So
  "not the measurements" is not shown either.

## Consequence for the comparisons

Four of the six shapes cannot be drawn by the fit. Their errors are 10 to 40 times those of circle and kite, so
they set every six-shape mean. On them, the differences between arms come mostly from a few fits: the stuck A
fit on c_shape (1.1 of the 2.37 points) and the four-pair A and R fits on asymmetric. Report circle and kite
apart from the other four.

## What to correct for the user

1. Replace "about 60%" by: on the two shapes the fit can draw, repeating readings does nearly as well as mixing
   (about 87% of the gain). Over all six shapes the share is anywhere from a fifth to all of it.
2. Statement 2 can stand as "no advantage was shown". The mean deficit of C comes from star.
3. Replace statement 3 by: the ten-number shape family cannot draw peanut, star, asymmetric and c_shape, so their
   fits cannot pass with any number of readings. The search also gets stuck in 7 of 48 rows. Whether the readings
   would suffice with a richer family was not tested.
