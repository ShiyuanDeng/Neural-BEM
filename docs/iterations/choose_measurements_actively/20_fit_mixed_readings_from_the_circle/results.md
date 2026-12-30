# All 30 star fits passed, but the centred start failed the mixed-reading comparison test

30 December 2026 · [Plan](plan.md) · [Every fit, iteration count and time](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/measurements.csv) · [Run record](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/state.json) · [Outlines](figures/outlines.png)

**The planned test failed.** On peanut, asymmetric and C shape at four
through six pairs, repeated readings failed the data check **11 times
out of 18**, against **7 of 18** for ordinary readings. Mixing at the
same positions failed 7 times and mixing at jointly chosen positions
failed 6. With failures this uneven, these results cannot establish a
ranking of the measurement setups.

**All 30 distinct star fits passed and matched the diagnostic cost.**
On ordinary readings the centred start gained five star passes over
activity 18’s start from the saved answer. It lost six passes on C shape
and two on peanut. Every failure in the 180 fits was on peanut (22)
or C shape (17). Every circle and kite fit passed, but the wider fit
increased their mean area error in each setup.

## By shape and pair count

A is ordinary paired reception. B mixes at A’s positions. C mixes at
positions previously chosen for mixing. R repeats ordinary measurements
at A’s positions to match the mixed count. B and C share the three-pair
fit. The same 12 fits appear in both columns there and count once in 180.

Each cell is **saved ten / centred 28 / passing 28 only**, in percent of
true area missing or added. Each full mean uses both draws. A dash means
neither passed. The saved ten-number fit passed both draws at every count
on circle and kite and none on the other four. Thus its passing-only
means equal its full means on the first two shapes and are undefined
elsewhere. The saved answer never replaced a new fit.

| Shape | Pairs | A ordinary | B mixed at A | C joint | R repeated |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle | 3 | 2.44 / 5.26 / 5.26 | 1.00 / 2.11 / 2.11 | 1.00 / 2.11 / 2.11 | 0.76 / 2.93 / 2.93 |
| Circle | 4 | 1.20 / 4.94 / 4.94 | 0.51 / 1.84 / 1.84 | 0.50 / 1.92 / 1.92 | 0.80 / 2.54 / 2.54 |
| Circle | 5 | 0.99 / 4.16 / 4.16 | 0.31 / 1.85 / 1.85 | 0.31 / 1.52 / 1.52 | 0.46 / 2.68 / 2.68 |
| Circle | 6 | 0.73 / 3.05 / 3.05 | 0.28 / 1.85 / 1.85 | 0.27 / 1.14 / 1.14 | 0.42 / 1.97 / 1.97 |
| Kite | 3 | 4.54 / 7.70 / 7.70 | 2.54 / 8.24 / 8.24 | 2.54 / 8.24 / 8.24 | 2.77 / 12.04 / 12.04 |
| Kite | 4 | 4.86 / 7.64 / 7.64 | 1.63 / 4.38 / 4.38 | 1.51 / 4.80 / 4.80 | 2.32 / 7.02 / 7.02 |
| Kite | 5 | 3.06 / 5.43 / 5.43 | 1.10 / 5.05 / 5.05 | 1.11 / 5.10 / 5.10 | 1.58 / 5.79 / 5.79 |
| Kite | 6 | 1.87 / 4.28 / 4.28 | 1.12 / 5.17 / 5.17 | 0.68 / 4.71 / 4.71 | 0.87 / 5.19 / 5.19 |
| Peanut | 3 | 12.63 / 6.13 / 6.13 | 15.15 / 12.85 / 4.60 | 15.15 / 12.85 / 4.60 | 12.08 / 55.20 / — |
| Peanut | 4 | 13.31 / 6.56 / 6.56 | 11.79 / 28.81 / — | 11.79 / 23.78 / — | 11.54 / 41.04 / — |
| Peanut | 5 | 14.61 / 11.61 / — | 11.63 / 32.29 / — | 11.27 / 36.17 / — | 14.43 / 22.43 / — |
| Peanut | 6 | 12.11 / 4.33 / 4.33 | 12.58 / 24.72 / 2.33 | 12.71 / 45.69 / — | 11.72 / 34.21 / — |
| Star | 3 | 32.60 / 6.07 / 6.07 | 46.11 / 2.82 / 2.82 | 46.11 / 2.82 / 2.82 | 32.65 / 4.27 / 4.27 |
| Star | 4 | 38.86 / 3.81 / 3.81 | 36.79 / 3.23 / 3.23 | 37.97 / 1.61 / 1.61 | 39.03 / 2.80 / 2.80 |
| Star | 5 | 41.02 / 2.88 / 2.88 | 30.95 / 2.84 / 2.84 | 36.98 / 1.23 / 1.23 | 41.04 / 2.50 / 2.50 |
| Star | 6 | 32.23 / 2.49 / 2.49 | 32.29 / 1.82 / 1.82 | 35.15 / 1.30 / 1.30 | 32.17 / 2.07 / 2.07 |
| Asymmetric | 3 | 14.33 / 6.30 / 6.30 | 14.01 / 5.13 / 5.13 | 14.01 / 5.13 / 5.13 | 14.88 / 5.83 / 5.83 |
| Asymmetric | 4 | 34.97 / 4.46 / 4.46 | 13.80 / 3.11 / 3.11 | 13.73 / 3.14 / 3.14 | 40.33 / 4.03 / 4.03 |
| Asymmetric | 5 | 14.22 / 4.02 / 4.02 | 12.90 / 2.72 / 2.72 | 13.01 / 2.95 / 2.95 | 14.10 / 2.54 / 2.54 |
| Asymmetric | 6 | 13.49 / 3.63 / 3.63 | 12.52 / 2.07 / 2.07 | 12.81 / 2.84 / 2.84 | 13.30 / 2.36 / 2.36 |
| C shape | 3 | 46.93 / 77.71 / — | 20.33 / 42.12 / 4.56 | 20.33 / 42.12 / 4.56 | 19.79 / 66.21 / — |
| C shape | 4 | 20.33 / 13.60 / 3.15 | 19.76 / 34.35 / — | 21.23 / 2.56 / 2.56 | 20.23 / 25.95 / 1.80 |
| C shape | 5 | 19.34 / 55.60 / — | 22.32 / 1.66 / 1.66 | 22.39 / 2.53 / 2.53 | 19.32 / 57.22 / — |
| C shape | 6 | 18.68 / 54.05 / — | 21.04 / 1.51 / 1.51 | 22.71 / 2.02 / 2.02 | 18.65 / 49.40 / — |

### Which draws passed and which matched?

Each cell gives **passing draws / cost-matching draws**. “23” means
both draws, “2” or “3” identifies one draw, and “—” means neither.
A pass requires a valid end with raw misfit at or below the 95% line
at both 48 and 96 nodes. A match requires misfit plus penalty within
one squared noise unit of the diagnostic cost at both resolutions.
Neither condition depends on area error.

| Shape | Pairs | A ordinary | B mixed at A | C joint | R repeated |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle | 3 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Circle | 4 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Circle | 5 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Circle | 6 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Kite | 3 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Kite | 4 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 2 |
| Kite | 5 | 23 / 3 | 23 / 23 | 23 / 23 | 23 / 2 |
| Kite | 6 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Peanut | 3 | 23 / 23 | 2 / 2 | 2 / 2 | — / — |
| Peanut | 4 | 23 / 2 | — / — | — / — | — / — |
| Peanut | 5 | — / — | — / — | — / — | — / — |
| Peanut | 6 | 23 / 23 | 2 / 2 | — / — | — / — |
| Star | 3 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Star | 4 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Star | 5 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Star | 6 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Asymmetric | 3 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Asymmetric | 4 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Asymmetric | 5 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| Asymmetric | 6 | 23 / 23 | 23 / 23 | 23 / 23 | 23 / 23 |
| C shape | 3 | — / — | 3 / 3 | 3 / 3 | — / — |
| C shape | 4 | 2 / 2 | — / — | 23 / 23 | 2 / 2 |
| C shape | 5 | — / — | 23 / 23 | 23 / 23 | — / — |
| C shape | 6 | — / — | 23 / 2 | 23 / 23 | — / — |

Of 180 fits, **141 passed**. All 136 strict matches passed. The other
five passes were outside the one-unit band. R on kite draw 3 at four
and five pairs was cheaper by 1.50 and 1.21 units at 48 nodes. Three
were higher, A on kite draw 2 at five by 5.47, A on peanut draw 3 at
four by 23.92 and B on C shape draw 3 at six by 1.80.

All 39 flagged fits cost more than the diagnostic reference. The
diagnostic fit passed on all 180 sets of readings. On the 39 flagged
rows its mean area error was 3.67%. This shows that the same observations
admit a much closer fit. The diagnostic start used truth only after the
search ended. It cannot supply an answer in practice.

## Shape groups and star separately

Each cell gives **saved ten / centred 28 / passing 28 only**, then
**passes out of fits** in parentheses. All means weight individual draws
equally. The other four are peanut, star, asymmetric and C shape. The
last two groups break that group down. Star is shown without a ranking.

| Group | Pairs | A ordinary | B mixed at A | C joint | R repeated |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle and kite | 3 | 3.49 / 6.48 / 6.48 (4/4) | 1.77 / 5.17 / 5.17 (4/4) | 1.77 / 5.17 / 5.17 (4/4) | 1.77 / 7.49 / 7.49 (4/4) |
| Circle and kite | 4 | 3.03 / 6.29 / 6.29 (4/4) | 1.07 / 3.11 / 3.11 (4/4) | 1.00 / 3.36 / 3.36 (4/4) | 1.56 / 4.78 / 4.78 (4/4) |
| Circle and kite | 5 | 2.02 / 4.79 / 4.79 (4/4) | 0.71 / 3.45 / 3.45 (4/4) | 0.71 / 3.31 / 3.31 (4/4) | 1.02 / 4.23 / 4.23 (4/4) |
| Circle and kite | 6 | 1.30 / 3.66 / 3.66 (4/4) | 0.70 / 3.51 / 3.51 (4/4) | 0.47 / 2.93 / 2.93 (4/4) | 0.64 / 3.58 / 3.58 (4/4) |
| Other four | 3 | 26.62 / 24.05 / 6.17 (6/8) | 23.90 / 15.73 / 4.17 (6/8) | 23.90 / 15.73 / 4.17 (6/8) | 19.85 / 32.88 / 5.05 (4/8) |
| Other four | 4 | 26.87 / 7.11 / 4.69 (7/8) | 20.53 / 17.37 / 3.17 (4/8) | 21.18 / 7.77 / 2.44 (6/8) | 27.78 / 18.45 / 3.09 (5/8) |
| Other four | 5 | 22.30 / 18.53 / 3.45 (4/8) | 19.45 / 9.88 / 2.41 (6/8) | 20.91 / 10.72 / 2.23 (6/8) | 22.22 / 21.17 / 2.52 (4/8) |
| Other four | 6 | 19.13 / 16.13 / 3.49 (6/8) | 19.61 / 7.53 / 1.88 (7/8) | 20.84 / 12.96 / 2.05 (6/8) | 18.96 / 22.01 / 2.22 (4/8) |
| Star | 3 | 32.60 / 6.07 / 6.07 (2/2) | 46.11 / 2.82 / 2.82 (2/2) | 46.11 / 2.82 / 2.82 (2/2) | 32.65 / 4.27 / 4.27 (2/2) |
| Star | 4 | 38.86 / 3.81 / 3.81 (2/2) | 36.79 / 3.23 / 3.23 (2/2) | 37.97 / 1.61 / 1.61 (2/2) | 39.03 / 2.80 / 2.80 (2/2) |
| Star | 5 | 41.02 / 2.88 / 2.88 (2/2) | 30.95 / 2.84 / 2.84 (2/2) | 36.98 / 1.23 / 1.23 (2/2) | 41.04 / 2.50 / 2.50 (2/2) |
| Star | 6 | 32.23 / 2.49 / 2.49 (2/2) | 32.29 / 1.82 / 1.82 (2/2) | 35.15 / 1.30 / 1.30 (2/2) | 32.17 / 2.07 / 2.07 (2/2) |
| Three without star | 3 | 24.63 / 30.05 / 6.22 (4/6) | 16.49 / 20.03 / 4.85 (4/6) | 16.49 / 20.03 / 4.85 (4/6) | 15.58 / 42.42 / 5.83 (2/6) |
| Three without star | 4 | 22.87 / 8.20 / 5.04 (5/6) | 15.11 / 22.09 / 3.11 (2/6) | 15.58 / 9.83 / 2.85 (4/6) | 24.03 / 23.67 / 3.28 (3/6) |
| Three without star | 5 | 16.06 / 23.74 / 4.02 (2/6) | 15.62 / 12.22 / 2.19 (4/6) | 15.56 / 13.88 / 2.74 (4/6) | 15.95 / 27.40 / 2.54 (2/6) |
| Three without star | 6 | 14.76 / 20.67 / 3.98 (4/6) | 15.38 / 9.43 / 1.90 (5/6) | 16.08 / 16.85 / 2.43 (4/6) | 14.56 / 28.66 / 2.36 (2/6) |

### Why the comparison failed

The [review’s test](../18_stop_at_the_noise_level/review.md#6-one-next-test)
counts flags on three shapes from four pairs on. It rejects the path
for comparing setups if any setup with extra readings has more flags
than ordinary readings. R crossed that limit. The pattern also changed
between shapes even where totals looked similar.

| Failed data checks | A ordinary | B mixed at A | C joint | R repeated |
| --- | ---: | ---: | ---: | ---: |
| Peanut | 2/6 | 5/6 | 6/6 | 6/6 |
| Asymmetric | 0/6 | 0/6 | 0/6 | 0/6 |
| C shape | 5/6 | 2/6 | 0/6 | 5/6 |
| Total | 7/18 | 7/18 | 6/18 | 11/18 |

B and A both failed seven times. B lost more peanuts and A lost more
C shapes. In C every peanut failed and every C shape passed. None of
these setups reproduced the zero flags on the same 18 ordinary rows
when activity 18 started from the ten-number answer.

### Differences on the same rows

Area error differences are percentage points, first setup minus second.
Negative means the first had less error. B against A and R uses 3–6
pairs. C against B uses 4–6 because their initial observations are shared.
The last two columns restrict both setups to exactly the same passing
rows. We leave star out of these comparisons.

| Group | Comparison | Rows | All rows | Both pass | Both-pass difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle and kite | B minus A | 16 | -1.50 | 16 | -1.50 |
| Circle and kite | B minus R | 16 | -1.21 | 16 | -1.21 |
| Circle and kite | C minus B | 12 | -0.16 | 12 | -0.16 |
| Peanut, asymmetric, C shape | B minus A | 24 | -4.72 | 10 | -1.70 |
| Peanut, asymmetric, C shape | B minus R | 24 | -14.59 | 8 | -0.43 |
| Peanut, asymmetric, C shape | C minus B | 18 | -1.06 | 10 | +0.48 |

For the three shapes, only asymmetric remains in the eight common
B and R passes. For B and A the ten common passes are eight asymmetric
and two peanut. For C and B they are six asymmetric and four C shape.
The C minus B difference changes sign when restricted to common passes.
The large differences in the full means include failures of the search.

## What the centred start changed in ordinary readings

Compare the raw 28-number answers on identical A observations with
[18 from the saved answer](../18_stop_at_the_noise_level/results.md).
Each entry gives **all area / passing area** in percent, with passes
and matches out of eight in separate columns. No selection rule was
applied. The new fit includes a fresh warm-up and a circle-only first
stage. The earlier fit freed all 28 numbers immediately, so these
differences include the change in first-stage freedom.

| Shape | 18 area | 18 pass | 18 match | Centred area | Pass | Match |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Circle | 4.11 / 4.11 | 8 | 7 | 4.35 / 4.35 | 8 | 8 |
| Kite | 7.51 / 7.51 | 8 | 7 | 6.26 / 6.26 | 8 | 7 |
| Peanut | 5.06 / 5.06 | 8 | 8 | 7.16 / 5.67 | 6 | 5 |
| Star | 11.11 / 3.35 | 3 | 3 | 3.81 / 3.81 | 8 | 8 |
| Asymmetric | 4.60 / 4.60 | 8 | 8 | 4.60 / 4.60 | 8 | 8 |
| C shape | 10.25 / 3.47 | 7 | 7 | 50.24 / 3.15 | 1 | 1 |
| All | 7.11 / 4.87 | 42 | 40 | 12.74 / 4.86 | 39 | 37 |

At six pairs star fell from 7.82% to 2.49% and C shape rose from
2.70% to 54.05%. Neither six-pair C shape passed in A. These outcomes
are all retained. No ten-number fit was used to initialise, rescue,
accept or reject an answer.

## Outlines at three and six pairs

The dark outline is truth. Blue and orange show the two fitted draws.
A cross of the matching colour marks a failed data check. The scale is
fixed within each shape across all panels.

![Fitted outlines for both draws, with failed data checks marked](figures/outlines.png)

## Iterations and elapsed time

A fit covers the fresh warm-up and all five stages. An iteration is one
accepted update, including those in the warm-up. Times are worker seconds
including the warm-up, excluding file operations and scoring. C here
counts only the 36 distinct fits after the shared three-pair start.

| Setup | Fits | Pass | Match | Settled | Mean iterations | Mean seconds | Total seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 48 | 39 | 37 | 16 | 71.69 | 0.642 | 30.81 |
| B | 48 | 39 | 38 | 12 | 69.81 | 0.764 | 36.68 |
| C | 36 | 30 | 30 | 9 | 68.58 | 0.789 | 28.39 |
| R | 48 | 33 | 31 | 8 | 75.19 | 0.762 | 36.58 |
| All | 180 | 141 | 136 | 45 | 71.50 | 0.736 | 132.46 |

There were 12,870 iterations including 1,082 warm-up iterations.
Individual fits took 17–152 iterations and 0.276–1.520 seconds. The
warm-ups accounted for 23.44 worker seconds. Settlement means a predicted
drop at most 0.000001 at both resolutions. It was checked separately
from passing the data check.

## Run record

[Runner](../../../../experiments/choose_next_pair/mixed_circle.py) · [Table and figure code](../../../../experiments/choose_next_pair/report_mixed_circle.py) · [Checks](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/checks.json) · [Timing](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/timing.json) · [Fits](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/fits/) · [Scores](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/scores/)

- The plan was pushed in `31374a8f7` before the checks. The first input
  check mistakenly compared C’s three-pair prefix with B at four. We
  fixed the lookup to include the count before fitting anything. Verified
  positions, ordered slots, unchanged earlier readings and repeated noise.
- On six-pair peanut draw 2 for B, C and R the largest relative prediction
  error against independent modal predictions was below 9 × 10⁻¹⁵.
  The largest relative error against centred differences across 84
  derivative columns was below 9.5 × 10⁻⁹. Both passed the 0.001 limit.
- On 30 December the first mixed B fit took 1.113 seconds on one CPU
  thread, 149 iterations including six in warm-up. Saved in `84f3a545f`
  and counted once. Eight one-thread CPU workers finished the remaining
  179 fits in 17.15 seconds. With diagnosis the second launch took 29.12
  seconds. No missing fit or rescue start.
- Each count began at the centred 65 mm TG-002 circle with contrast 2.
  We estimated material from scattered fields at true contrast 4, draws
  2 and 3, noise 0.0004445 per real value. The modal Müller and slider
  band-1 warm-up moved centre, radius and material at 0.4 GHz. The first
  stage kept those freedoms. The next four freed all 28 numbers, adding
  0.6, 0.8, 1.0 and 1.2 GHz cumulatively. Same penalty, 10% speed floor,
  120 iterations and 300 trials per stage as in 18.
- Of 900 stages, 497 reached the early noise stop at 1.21 per real value,
  150 met the internal predicted-drop target, 230 had no decreasing trial
  and 23 reached the iteration limit. No singular trial or failed field
  solve was recorded.
- After freezing the 180 fits we used [17’s A diagnostics](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/diagnostic/)
  and [132 new diagnostic continuations](../../../../results/active_sensing/2026-12-30_fit_mixed_readings_from_the_circle/diagnostic/)
  from the nearest allowed drawing at true material on all frequencies.
  These comparison costs are separate from fit counts and times.
  No placement changed, no activity 14 rescoring ran and defaults stayed
  unchanged. Only two draws per shape were available.
