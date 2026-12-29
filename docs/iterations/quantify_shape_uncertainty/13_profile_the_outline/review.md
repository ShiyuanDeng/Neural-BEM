# Review of the outline profile

29 December 2026 · reviewer-fable · reviews [plan.md](plan.md) and [results.md](results.md) at `b9948193b`

## Plan review, before the run: go with fixes

Given in the pane on 29 December and accepted by the coordinator. I replayed the one timed position (circle
draw 2, position 0) in memory. The fixes asked for:

- 120 steps and 400 evaluations for each target. On an unresolved target, step halfway back to the last settled
  one instead of ending the side. Drop the 3 s wall limit as an outcome.
- Record "geometry edge while passing" as its own outcome, apart from a solver stop.
- A hit counts only with mean width of 4 mm or less. Also record where the rise above the best fit crosses 3.84.
- Classify each case before reading the truth, and say how many of the 16 sides must resolve.
- Make the source record a parameter, label the run by its starting gap, rerun on zero-gap starts.

## Results review: the numbers hold, three statements need a caveat

No fit was run. [review_check.py](review_check.py) recounts the saved records and makes forward evaluations only
(3 seconds, one thread). Its output is [review_check.txt](review_check.txt).

### Checked and holds

| Statement | How it was checked | Result |
|---|---|---|
| Zero-gap range held 100%, 64%, 95%, 100% of the truth | Counted shape by shape with my own 6,000-point polygons | 4,096, 2,605, 3,888 and 4,096 of 4,096 |
| 10 degree range | Same | 4,096, 2,747, 4,003 and 4,096 |
| Shapes 4 to 12 mm apart both pass the data check | Distance from 20,000 points a curve, misfit recomputed at 48 and 96 nodes | Zero gap 7.7, 4.6, 12.7, 12.7 mm. Every misfit is under 43.77 |
| The passing shapes differ in outline, not in material | Read each shape's permittivity | 15.5 to 16.8 against a true 16 |
| Side outcomes, decisions, 602 and 600 targets, the medians 2.625 and 0.969 mm | Recounted from the position files | All match |
| Sides classified before the truth was read | Code order, file times, who reads the truth | Holds, see below |
| No wall limit | Code and saved statuses | Holds, see below |
| The other plan fixes | Code | Made |
| My replay of circle 2, position 0 | Compared with the saved sides | Inner side 2.22 to 2.25 mm and outer side stopping at 0.78 mm: same |

**Classified before the truth.** Only `score.py` reads the truth
([score.py:63](../../../../experiments/profile_the_outline/score.py#L63)). The run writes the classification and
only then scores ([run.py:190](../../../../experiments/profile_the_outline/run.py#L190)). The files are six
seconds apart in both sets. The first launch died before either step, so the 0.1% amendment was made with no
score read. The 10 degree set was scored before the zero-gap set was profiled, but the code did not change
between them (only `plot.py` was added later) and the labels are mechanical.

**No wall limit.** Neither the profile nor the reused fitter reads a clock. The limits are 400 evaluations
([profile.py:117](../../../../experiments/profile_the_outline/profile.py#L117)) and 120 steps (line 129), with
the halfway retreat at line 190. The most evaluations any target used was 315. Fifteen targets ended on the step
limit, all on circle draw 2. No target ended on the evaluation limit.

### Findings

**R1. Must reach the user: the 64% case is a stuck search, not a limit set by the readings.**
The saved fit of circle draw 3 sits on the sharp-corner limit (slowest speed 0.0994 and 0.0995 of the mean,
limit 0.1). On 11 of 16 sides at 10 degrees and 10 of 16 at zero gap, all five tries from 0.5 mm down to 0.03 mm
stalled on that limit. Those sides never left the fit. The range comes from the other five or six sides.

The true circle fits these readings: its misfit is 35.5 against the limit 43.77. So a complete range would hold
it. The same goes for kite draw 2 (truth 33.2, range held 95%). In all four cases the truth passes (28.8, 35.5,
33.2, 25.4, the same at both gaps because the noise draws are paired). The percentages therefore measure how
complete the search was. "Miss" is right by the plan's rule, and it means the search missed.

**R2. Must reach the user: "4 to 12 mm apart" mixes two kinds of pair.**
The widest pairs (7.7 to 12.9 mm) predict readings 5.3 to 9.9 noise units apart. A direct comparison of two such
shapes would pick the wrong one less than 0.5% of the time. Both pass because the check admits any shape within
6.6 units of the data. The pairs that are hard to tell apart are 4 to 5 mm apart (R3).

**R3. "Three pairs are too few" follows for three of the four cases, in a weaker form.**
Take two shapes more than 4 mm apart. No answer is within 2 mm of both. If their predictions are d noise units
apart, no method can be right about both more often than the last column. The plan's bar of two units is the
84% row; missing it by 0.03 changes little.

| Case | Zero gap: mm apart, d | Best possible | 10 degree: mm apart, d | Best possible |
|---|---:|---:|---:|---:|
| Circle 2 | 4.0, 2.18 | 86% | 4.0, 2.49 | 89% |
| Circle 3 | 4.1, 4.01 | 98% | 4.0, 4.94 | 99% |
| Kite 2 | 5.0, 2.74 | 91% | 5.0, 2.75 | 92% |
| Kite 3 | 4.1, 2.03 | 84% | 4.4, 2.14 | 86% |

So 2 mm with 95% reliability is out of reach for circle 2 and both kites. It is not shown for circle 3: there the
shapes found can be told apart 98% of the time, and the search was stuck (R1). The claim covers four cases chosen
for passing, two shapes, the pairs at 0, 120 and 240 degrees, and the ten-number family.

One point at a time is tighter: the rise of 3.84 is crossed at a median 0.97 mm. "Too few" is about the whole
outline at once.

**R4. The 0.1% adjustment does not matter for the numbers.**
It moves the outline by at most 0.022 mm and raises the misfit by 0.12 and 0.14 (limit 43.77). It applies to the
targets that start from the saved fit: 60 of 102 and 56 of 111. The stuck sides end exactly on the limit (speed
0.10000), so the search moved back from the adjusted start. The adjustment only let circle 3 run.

Keep the step small. The readings are sharp in this direction: a 1% shrink (0.22 mm) costs 12 to 14 in misfit
and a 2% shrink (0.44 mm) fails the data check at 73 and 81.

**R5. "No confidence percentage" holds for the drawn range, and the reason can be said plainly.**
The full set of shapes that pass the check would hold the truth in 95% of noise draws, by how the check is built.
The drawn range is the part of that set the search found. The search is incomplete (R1), so the range has no
percentage.

**R6. Minor.** `results.md` says the fourth 10 degree case first failed on the dense speed check. The log line
reads "saved score mismatch". Both are the same event: at `5a9719862` a speed refusal came back as an infinite
misfit.

### What to correct for the user

1. The 64%: the search was stuck on the sharp-corner limit on 10 of 16 sides, and the true circle fits the
   readings. It is a search miss.
2. "4 to 12 mm": the fair figure is 4 to 5 mm. The 8 to 13 mm pairs are easy to tell from each other.
3. "Three pairs are too few": holds for 2 mm at 95% reliability in three of four cases. Not shown for circle 3.
