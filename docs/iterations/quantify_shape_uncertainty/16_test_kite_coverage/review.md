# Review of the results: the kite coverage test

reviewer-fable, 29 December 2026. Reviewed: [results](results.md) (`a3c81a060`), run on revision
`d7e87848d` with the seven changes of [the plan review](review_plan.md), and the
[saved records](../../../../results/shape_uncertainty/2026-12-29_test_kite_coverage/coverage/).

Read only. [My recount](review_check.py) ([output](review_check.txt)) reads the saved records and
runs no draw, fit, solve or scoring.

## Verdict

Every number recounts and the classification was frozen before scoring. The report is careful.
One sentence needs a correction, and one fact is missing that changes what to show the user:
**the range is widest when the noise is small and narrowest when the fit is worst.**

## 1. Recount

| Statement | From the records | Holds |
|---|---|---|
| 97 of 100 whole hits | 97, at 5.697 mm mean width. Missed draws 11, 18, 84 | Yes |
| 94 of 94 passing truths held | 94 of 94. Miss rate under 3.93% | Yes |
| Forecast 92.72 against 94 | 92.72, also from held over passing per draw | Yes |
| Matched band 92 | 92. Five wins and no loss for the range, p = 0.0625 | Yes |
| Fixed 5.660 mm band 98 | 98. Missed draws 44 and 84. Against the range: one win, two losses | Yes |
| All fits pass and settle, no failure | 100, 100, no error. 93 ranges stopped growing | Yes |

**Frozen before scoring: yes.** The roster was saved 1.05 seconds before the first score and
10.4 seconds before the scores file. Each draw was classified before it was scored. Every frozen
value is unchanged in the scores, and the frozen roster holds no truth, hit or needed width.

## 2. What the records add

**The width runs the wrong way.** By size of the noise in each draw:

| Noise quarter | Mean width of the range | Half-width the truth needed | Share of the half-range used | Hits |
|---|---:|---:|---:|---:|
| Smallest | 6.39 mm | 1.47 mm | 0.46 | 25 of 25 |
| Second | 5.93 mm | 1.42 mm | 0.48 | 25 of 25 |
| Third | 5.63 mm | 1.70 mm | 0.60 | 25 of 25 |
| Largest | 4.84 mm | 1.98 mm | 0.85 | 22 of 25 |

The rank correlation of width with noise size is −0.79. With what the truth needed it is −0.12.
The range is the set of shapes that pass a fixed limit. When the noise is large the fit sits near
that limit, so few shapes pass and the range is thin. That is when the fit is furthest off. All
three misses are in the noisiest quarter, at widths of 3.0 to 3.9 mm.

**What the fixed band's 98 rests on.** Its width is draw 0's range, 5.660 mm. That is close to
the mean of 5.697 mm, which was not known beforehand. Had the width come from another draw's
search, the band would hold 95 or more in 81 of 100 cases and fewer than 91 in 12. The worst case
is 39. So the 98 rests on one typical search on this same kite, layout and noise level.

**How far the truth was from the fit.** On average 1.64 mm. Within 2.39 mm in 91 draws, 2.59 mm
in 95 and 2.73 mm in 98. Never more than 3.59 mm.

## 3. What may be said to the user

1. **"The range held the whole kite in 97 of 100 fresh draws. That shows at least 90%. It cannot
   confirm 95%."** Holds as written.
2. **"When the true shape passed the data check, the range held it every time (94 of 94)."**
   Holds. The search is complete enough for this kite.
3. **Does the search earn its cost? Not on each measurement.** It costs 62 CPU seconds a draw. A
   band of one fixed width holds as many (98 against 97) at the same width. Against a plain band
   of its own width the range won five times and lost none, which is a hint and no more.
4. **Correct "needs only a fit".** The fixed band needs a fit and a width, and the width came
   from a search. Say: one search set the width once; after that the fit alone was enough here.
5. **As a picture of doubt the range should not lead.** It is twice as wide as needed in an
   ordinary draw and thin when the fit is poor. It shows which shapes fit the readings, not
   where the true shape probably is.
6. **Lead with the fit and how far the truth was from it:** within 2.6 mm in 95 of 100 draws and
   never beyond 3.6 mm, for this kite, layout and noise level. Show the range second, with point 5.

## 4. One next step

**Test a band made from the fit alone on 100 fresh draws each of kite and circle, with no search.**
At each point of the fitted outline the half-width is the spread of that point under the fit's
own local model, times 4.28 (the 95% point for ten numbers, 18.31, square-rooted). Fix that rule,
the pass mark of 91 and the fixed 5.660 mm band as the rival before the draws.

Cost: 200 fits and 200 sensitivity solves, about ten CPU minutes. No search.

Why this one. The band's width comes from each fit, so nothing is borrowed from a search. It
does not thin out when the noise is large. It does not depend on the directions that keep the
circle search from settling, since only moves of the outline count. The same formula with the
penalty gives the wider fit its band. If it fails the mark, the fixed band stays the honest choice
and its width must be said to come from one search.

## What was checked

| Check | Result |
|---|---|
| Hits, widths, intervals, paired counts, stand-in totals | All as reported |
| Table file against the scores | Agree on all hit columns |
| Order of classification and scoring | File times and unchanged frozen values |
| Seven changes of the plan review | In the run revision and in the report |
| Not checked | No draw re-run. No band rebuilt from the saved shapes |
