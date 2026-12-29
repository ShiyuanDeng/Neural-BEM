# From the saved answer, the ladder matched 17 of 21 rows across eight histories

29 December 2026 · [Plan](plan.md) · [Review that set the tests](../17_add_frequencies_from_a_circle/review.md#5-one-next-test) · [Run record](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/state.json)

**Title corrected after [review](review.md#5-what-to-correct-in-resultsmd).**
The 21 new rows share readings within eight histories, two draws per shape.
The reviewer had seen at least one row from each history before choosing
the paths. Excluding asymmetric, the saved-answer path matched **12 of 16**.

**From the saved answer, 17 of 21 matched. From its circle, 13 of 21
matched.** Only the first path cleared the planned 15. It kept every
match of the all-at-once fit on these rows and gained six. Its four misses
were three stars and one C shape. Starting from the circle reached every
star but missed five C shapes and three peanuts.

At six pairs the cost rule recovered peanut and asymmetric in both arms.
It also recovered C shape from the saved answer and star from its circle.
The plain unused-reading limit gave no recoveries. Both rules kept all
16 passing circle and kite answers in each arm.

## Tests fixed before the run

A match compares the **raw** final misfit plus penalty with the cost of
[17’s separate diagnostic fit](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/diagnostic/)
from the nearest allowed drawing at true contrast. The absolute gap must be
at most one squared noise unit at both 48 and 96 nodes. Lower costs outside
that range count separately. Selection uses neither this comparison nor truth.

1. **Both arms beat 11 of 21.** The earlier all-at-once fit matched 11,
   the original ladder 8 and the cheaper of those earlier fits 15.
   The saved-answer path clears the single-search test by two.
2. **Neither lost three earlier matches.** Across the 34 untouched rows
   the saved-answer path lost 0 of 22 all-at-once matches. The circle
   path lost 1 of 11 original ladder matches, C shape draw 3 at four
   pairs. On the 21 the losses were 0 of 11 and 1 of 8.
3. **The circle arm failed the refusal test.** From the circle both untouched five-pair
   peanuts refused all 15 trials in each of the last two stages. Both
   finished at the 10% speed floor. Draw 2 reached 0.711 per value in
   stage two but stalled at 1.506 in stage three. Draw 3 stalled at 1.428
   already in stage two. The stop cannot help a stage that stays above
   1.21. Fitting below the noise cannot explain every trapped search.

   **Corrected after [review](review.md#5-what-to-correct-in-resultsmd).**
   From the saved answer, both five-pair star draws also refused every
   trial in the final stage. This arm passed test 3 only because the
   planned test covered circle, kite, peanut and asymmetric, excluding star.

The two arms each missed more than one shape. The review’s condition for
returning a two-search decision to the user did not arise. **Side count
only** — the cheaper raw cost of these two arms would match 20 of 21,
whether compared at 48 or 96 nodes. No answer, forecast or recovery
reported below uses that choice.

## The 21 new rows

Means are percentages of true area missing or added. The saved ten-number
mean was 24.09%. Raw means were 8.41% from the saved answer and 21.53%
from its circle. Applying the cost rule gave 8.41% and 11.71%.

| Shape | Rows | All at once | Original ladder | From saved | From circle | Saved area | From saved raw / cost | From circle raw / cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 6 | 4 | 0 | 6 | 3 | 13.94% | 5.22 / 5.22% | 8.02 / 9.02% |
| Star | 4 | 0 | 1 | 1 | 4 | 38.42% | 12.46 / 12.46% | 4.14 / 4.14% |
| Asymmetric | 5 | 3 | 5 | 5 | 5 | 19.55% | 4.32 / 4.32% | 4.32 / 4.32% |
| C shape | 6 | 4 | 2 | 5 | 1 | 28.47% | 12.29 / 12.29% | 61.00 / 25.61% |

On these matches the largest absolute cost gap was below 0.000014.
Outline differences were below 0.005% of diagnostic area and summed
squared differences in paired predictions below 0.000003 noise units.
The smallest outline gap on a miss exceeded 9%. On the controls a cost
match still allowed 5.31% outline difference.

From the saved answer the misses were star draw 2 at three, both stars
at five and C shape draw 2 at three. All failed the paired check. From
the circle only C shape draw 2 at four matched among six new C shapes.
Peanut draw 3 at four passed its paired check despite costing 23.92
more at 48 nodes. Both five-pair peanuts failed.

## The 34 untouched rows and the 14 reviewed rows

The first three rows of the table partition the 34. The earlier probe is asymmetric
draw 3 at four. The 14 include draw 2 at six and draw 3 at three on each
shape, plus star draw 3 at six and draw 2 at four. The reviewer selected
the paths after seeing those rows.

Counts under each arm give **matched / lower / higher**. Paired outcomes
give **passed and settled / passed unsettled / failed** for the raw fit.
The fit with an unknown final settlement also failed the paired check.

| Group | Rows | From saved | Paired | From circle | Paired |
| --- | ---: | ---: | ---: | ---: | ---: |
| New four-shape rows | 21 | 17/0/4 | 11/6/4 | 13/0/8 | 6/8/7 |
| Earlier asymmetric probe | 1 | 1/0/0 | 0/1/0 | 1/0/0 | 0/1/0 |
| Untouched circle and kite | 12 | 11/1/0 | 3/9/0 | 11/0/1 | 4/8/0 |
| **All untouched** | **34** | **29/1/4** | **14/16/4** | **25/0/9** | **10/17/7** |
| **Reviewed** | **14** | **11/1/2** | **6/6/2** | **12/0/2** | **6/6/2** |
| All | 48 | 40/2/6 | 20/22/6 | 37/0/11 | 16/23/9 |

The two lower answers from the saved start were circle draw 3 at five
and kite draw 2 at six, cheaper by 1.63 and 4.13 at 48 nodes. From the
circle, kite draw 2 at five cost 5.47 more. Every wider circle and kite
answer in both arms increased area error. All were diagnostic only.

The reviewed rows repeat the earlier result. From the saved answer the
two higher costs were star draw 2 at six and draw 3 at three. From the
circle both were C shape. The earlier asymmetric probe outside the 14
gave 4.72% and 4.73% area error respectively.

## Six pairs

The cost rule adopts a valid fit on a failed start if its cost beats saved
misfit at both resolutions. The old rule requires settlement and a lower
raw misfit at both. Both retain passing starts. **†** marks a reviewed
draw, **‡** the earlier asymmetric probe. Every six-pair mean includes
at least one reviewed draw. Both star draws at six were reviewed.

| Shape | Saved | From saved raw | Cost | Old | From circle raw | Cost | Old |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut † | 12.11% | 4.33% | 4.33% | 4.33% | 4.33% | 4.33% | 4.33% |
| Star † | 32.23% | 7.82% | 7.82% | 32.23% | 2.49% | 2.49% | 32.23% |
| Asymmetric † | 13.49% | 3.63% | 3.63% | 3.63% | 3.63% | 3.63% | 3.63% |
| C shape † | 18.68% | 2.70% | 2.70% | 10.63% | 68.92% | 18.68% | 18.68% |
| Circle † | 0.73% | 2.94% | 0.73% | 0.73% | 3.05% | 0.73% | 0.73% |
| Kite † | 1.87% | 6.49% | 1.87% | 1.87% | 4.28% | 1.87% | 1.87% |

Recovery requires at least halving mean area error and passing both
draws on 300 unused real values. The old rule recovered only peanut
and asymmetric in either arm. From the saved answer star improved in
area under the cost rule but draw 2 scored 20.558 against 1.797.

### Unused readings, by draw

Each cell gives **mean squared error / own 95% line** in noise units.
The plain line is shown beside it. The adjusted line adds the fit’s
response to paired noise to fresh unused noise. We used 17’s linearised
penalised least squares at 48 nodes and numerical inversion of the
weighted chi-square distribution. This approximation ignores active
bounds and penalty bias. The unused readings were scored at 96 nodes
after all searches, decisions and forecasts were frozen.

| Shape | Draw | Plain | From saved raw | Cost | Old | From circle raw | Cost | Old |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut † | 2 | 1.138 | 1.450 / 1.509 | 1.450 / 1.509 | 1.450 / 1.509 | 1.450 / 1.509 | 1.450 / 1.509 | 1.450 / 1.509 |
| Peanut | 3 | 1.138 | 1.233 / 1.516 | 1.233 / 1.516 | 1.233 / 1.516 | 1.233 / 1.516 | 1.233 / 1.516 | 1.233 / 1.516 |
| Star † | 2 | 1.138 | 20.558 / 1.797 | 20.558 / 1.797 | 156.987 / 1.309 | 1.485 / 1.957 | 1.485 / 1.957 | 156.987 / 1.309 |
| Star † | 3 | 1.138 | 1.256 / 1.981 | 1.256 / 1.981 | 158.811 / 1.307 | 1.256 / 1.981 | 1.256 / 1.981 | 158.811 / 1.307 |
| Asymmetric † | 2 | 1.138 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 |
| Asymmetric | 3 | 1.138 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 |
| C shape † | 2 | 1.138 | 1.681 / 1.713 | 1.681 / 1.713 | 72.251 / 1.359 | 137.698 / 1.923 | 72.251 / 1.359 | 72.251 / 1.359 |
| C shape | 3 | 1.138 | 1.692 / 1.704 | 1.692 / 1.704 | 1.692 / 1.704 | 2419.048 / 1.138 | 71.330 / 1.362 | 71.330 / 1.362 |
| Circle † | 2 | 1.138 | 1.477 / 1.910 | 1.055 / 1.360 | 1.055 / 1.360 | 1.461 / 1.970 | 1.055 / 1.360 | 1.055 / 1.360 |
| Circle | 3 | 1.138 | 2.009 / 2.148 | 0.885 / 1.443 | 0.885 / 1.443 | 1.995 / 2.150 | 0.885 / 1.443 | 0.885 / 1.443 |
| Kite † | 2 | 1.138 | 1.413 / 1.732 | 1.098 / 1.384 | 1.098 / 1.384 | 1.170 / 1.573 | 1.098 / 1.384 | 1.098 / 1.384 |
| Kite | 3 | 1.138 | 1.124 / 1.527 | 1.063 / 1.348 | 1.063 / 1.348 | 1.125 / 1.530 | 1.063 / 1.348 | 1.063 / 1.348 |

## Both draws by shape and count

Each row gives the number of strict matches out of two, mean area errors
and paired outcomes. The last three columns use the same outcome order
as above. All failures remain in the means. Area error is capped at 200%,
also the charge for an invalid end. All ends here were valid.

### From the saved answer

[Measurements by draw](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved/measurements.csv) · [Stages](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved/fits/) · [Scores](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved/scores/) · [Summary](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved/summary.json)

| Shape | Pairs | Matches | Saved | Raw | Cost | Old | Raw paired | Cost paired | Old paired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut † | 3 | 2 | 12.63% | 6.13% | 6.13% | 8.92% | 1/1/0 | 1/1/0 | 1/0/1 |
| Peanut | 4 | 2 | 13.31% | 4.47% | 4.47% | 4.47% | 2/0/0 | 2/0/0 | 2/0/0 |
| Peanut | 5 | 2 | 14.61% | 5.31% | 5.31% | 5.31% | 2/0/0 | 2/0/0 | 2/0/0 |
| Peanut † | 6 | 2 | 12.11% | 4.33% | 4.33% | 4.33% | 2/0/0 | 2/0/0 | 2/0/0 |
| Star † | 3 | 0 | 32.60% | 16.89% | 16.89% | 32.60% | 0/0/2 | 0/0/2 | 0/0/2 |
| Star † | 4 | 2 | 38.86% | 3.81% | 3.81% | 38.86% | 0/2/0 | 0/2/0 | 0/0/2 |
| Star | 5 | 0 | 41.02% | 15.91% | 15.91% | 41.02% | 0/0/2 | 0/0/2 | 0/0/2 |
| Star † | 6 | 1 | 32.23% | 7.82% | 7.82% | 32.23% | 0/1/1 | 0/1/1 | 0/0/2 |
| Asymmetric † | 3 | 2 | 14.33% | 6.30% | 6.30% | 6.30% | 2/0/0 | 2/0/0 | 2/0/0 |
| Asymmetric ‡ | 4 | 2 | 34.97% | 4.46% | 4.46% | 16.82% | 1/1/0 | 1/1/0 | 1/0/1 |
| Asymmetric | 5 | 2 | 14.22% | 4.02% | 4.02% | 14.22% | 0/2/0 | 0/2/0 | 0/0/2 |
| Asymmetric † | 6 | 2 | 13.49% | 3.63% | 3.63% | 3.63% | 2/0/0 | 2/0/0 | 2/0/0 |
| C shape † | 3 | 1 | 46.93% | 31.69% | 31.69% | 39.13% | 1/0/1 | 1/0/1 | 1/0/1 |
| C shape | 4 | 2 | 20.33% | 3.41% | 3.41% | 11.99% | 1/1/0 | 1/1/0 | 1/0/1 |
| C shape | 5 | 2 | 19.34% | 3.22% | 3.22% | 11.14% | 1/1/0 | 1/1/0 | 1/0/1 |
| C shape † | 6 | 2 | 18.68% | 2.70% | 2.70% | 10.63% | 1/1/0 | 1/1/0 | 1/0/1 |
| Circle † | 3 | 2 | 2.44% | 4.85% | 2.44% | 2.44% | 0/2/0 | 2/0/0 | 2/0/0 |
| Circle | 4 | 2 | 1.20% | 4.94% | 1.20% | 1.20% | 2/0/0 | 2/0/0 | 2/0/0 |
| Circle | 5 | 1 | 0.99% | 3.72% | 0.99% | 0.99% | 1/1/0 | 2/0/0 | 2/0/0 |
| Circle † | 6 | 2 | 0.73% | 2.94% | 0.73% | 0.73% | 1/1/0 | 2/0/0 | 2/0/0 |
| Kite † | 3 | 2 | 4.54% | 7.34% | 4.54% | 4.54% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite | 4 | 2 | 4.86% | 7.93% | 4.86% | 4.86% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite | 5 | 2 | 3.06% | 8.29% | 3.06% | 3.06% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite † | 6 | 1 | 1.87% | 6.49% | 1.87% | 1.87% | 0/2/0 | 2/0/0 | 2/0/0 |

### From its circle

[Measurements by draw](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/measurements.csv) · [Stages](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/fits/) · [Scores](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/scores/) · [Summary](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/summary.json)

| Shape | Pairs | Matches | Saved | Raw | Cost | Old | Raw paired | Cost paired | Old paired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut † | 3 | 2 | 12.63% | 6.13% | 6.13% | 8.92% | 1/1/0 | 1/1/0 | 1/0/1 |
| Peanut | 4 | 1 | 13.31% | 6.56% | 6.56% | 9.89% | 1/1/0 | 1/1/0 | 1/0/1 |
| Peanut | 5 | 0 | 14.61% | 11.61% | 14.61% | 14.61% | 0/0/2 | 0/0/2 | 0/0/2 |
| Peanut † | 6 | 2 | 12.11% | 4.33% | 4.33% | 4.33% | 2/0/0 | 2/0/0 | 2/0/0 |
| Star † | 3 | 2 | 32.60% | 6.07% | 6.07% | 32.60% | 0/2/0 | 0/2/0 | 0/0/2 |
| Star † | 4 | 2 | 38.86% | 3.81% | 3.81% | 38.86% | 0/2/0 | 0/2/0 | 0/0/2 |
| Star | 5 | 2 | 41.02% | 2.88% | 2.88% | 41.02% | 0/2/0 | 0/2/0 | 0/0/2 |
| Star † | 6 | 2 | 32.23% | 2.49% | 2.49% | 32.23% | 0/2/0 | 0/2/0 | 0/0/2 |
| Asymmetric † | 3 | 2 | 14.33% | 6.30% | 6.30% | 6.30% | 2/0/0 | 2/0/0 | 2/0/0 |
| Asymmetric ‡ | 4 | 2 | 34.97% | 4.46% | 4.46% | 16.82% | 1/1/0 | 1/1/0 | 1/0/1 |
| Asymmetric | 5 | 2 | 14.22% | 4.02% | 4.02% | 8.82% | 1/1/0 | 1/1/0 | 1/0/1 |
| Asymmetric † | 6 | 2 | 13.49% | 3.63% | 3.63% | 3.63% | 2/0/0 | 2/0/0 | 2/0/0 |
| C shape † | 3 | 0 | 46.93% | 91.43% | 46.93% | 46.93% | 0/0/2 | 0/0/2 | 0/0/2 |
| C shape | 4 | 1 | 20.33% | 13.60% | 11.76% | 20.33% | 0/1/1 | 0/1/1 | 0/0/2 |
| C shape | 5 | 0 | 19.34% | 77.96% | 19.34% | 19.34% | 0/0/2 | 0/0/2 | 0/0/2 |
| C shape † | 6 | 0 | 18.68% | 68.92% | 18.68% | 18.68% | 0/0/2 | 0/0/2 | 0/0/2 |
| Circle † | 3 | 2 | 2.44% | 5.26% | 2.44% | 2.44% | 2/0/0 | 2/0/0 | 2/0/0 |
| Circle | 4 | 2 | 1.20% | 4.94% | 1.20% | 1.20% | 2/0/0 | 2/0/0 | 2/0/0 |
| Circle | 5 | 2 | 0.99% | 4.16% | 0.99% | 0.99% | 1/1/0 | 2/0/0 | 2/0/0 |
| Circle † | 6 | 2 | 0.73% | 3.05% | 0.73% | 0.73% | 1/1/0 | 2/0/0 | 2/0/0 |
| Kite † | 3 | 2 | 4.54% | 7.70% | 4.54% | 4.54% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite | 4 | 2 | 4.86% | 7.64% | 4.86% | 4.86% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite | 5 | 1 | 3.06% | 5.43% | 3.06% | 3.06% | 0/2/0 | 2/0/0 | 2/0/0 |
| Kite † | 6 | 2 | 1.87% | 4.28% | 1.87% | 1.87% | 0/2/0 | 2/0/0 | 2/0/0 |

Across 48 rows the cost and old rules adopted 32 and 16 from the saved
answer, 23 and 10 from the circle. On the 21 new rows they adopted 21
and 11, then 14 and 6. The seven unsettled saved starts comprise six
C shapes and one star. Their mean saved error was 30.44%. From the
saved answer five matched, with raw, cost and old errors of 13.28%,
13.28% and 23.53%. From the circle two matched, with 50.10%, 22.51%
and 30.44%.

### Predictions before six pairs

Each cell gives **raw / cost / old** mean squared error per real value
in noise units. Forecasts used only that prefix and the next recorded
angles. Unused readings at the existing sites had no pass decision here.
[From saved forecasts](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_saved/forecasts/) · [From circle forecasts](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/forecasts/)

| Shape | Pairs | From saved next | Unused | From circle next | Unused |
| --- | ---: | ---: | ---: | ---: | ---: |
| Peanut † | 3 | 11.02 / 11.02 / 10.15 | 1.95 / 1.95 / 7.49 | 11.02 / 11.02 / 10.15 | 1.95 / 1.95 / 7.49 |
| Peanut | 4 | 1.30 / 1.30 / 1.30 | 1.43 / 1.43 / 1.43 | 1.42 / 1.42 / 9.77 | 1.73 / 1.73 / 6.47 |
| Peanut | 5 | 1.16 / 1.16 / 1.16 | 1.43 / 1.43 / 1.43 | 5.54 / 12.39 / 12.39 | 14.99 / 13.06 / 13.06 |
| Star † | 3 | 131.21 / 131.21 / 175.02 | 26.61 / 26.61 / 207.68 | 35.70 / 35.70 / 175.02 | 4.11 / 4.11 / 207.68 |
| Star † | 4 | 6.37 / 6.37 / 748.27 | 1.92 / 1.92 / 109.83 | 6.37 / 6.37 / 748.27 | 1.92 / 1.92 / 109.83 |
| Star | 5 | 118.51 / 118.51 / 291.12 | 30.94 / 30.94 / 167.31 | 5.85 / 5.85 / 291.12 | 1.85 / 1.85 / 167.31 |
| Asymmetric † | 3 | 5.73 / 5.73 / 5.73 | 1.81 / 1.81 / 1.81 | 5.73 / 5.73 / 5.73 | 1.81 / 1.81 / 1.81 |
| Asymmetric ‡ | 4 | 7.49 / 7.49 / 105.53 | 1.91 / 1.91 / 62.85 | 7.49 / 7.49 / 105.53 | 1.91 / 1.91 / 62.85 |
| Asymmetric | 5 | 1.10 / 1.10 / 28.89 | 1.20 / 1.20 / 24.73 | 1.10 / 1.10 / 22.16 | 1.20 / 1.20 / 13.22 |
| C shape † | 3 | 168.73 / 168.73 / 832.09 | 202.99 / 202.99 / 290.96 | 1816.64 / 883.69 / 883.69 | 1086.85 / 344.14 / 344.14 |
| C shape | 4 | 3.09 / 3.09 / 100.38 | 1.80 / 1.80 / 33.51 | 61.00 / 115.14 / 212.43 | 38.88 / 32.25 / 63.96 |
| C shape | 5 | 3.35 / 3.35 / 71.76 | 2.10 / 2.10 / 35.35 | 753.39 / 138.91 / 138.91 | 1209.60 / 68.54 / 68.54 |
| Circle † | 3 | 2.51 / 6.55 / 6.55 | 2.78 / 1.74 / 1.74 | 4.73 / 6.55 / 6.55 | 2.88 / 1.74 / 1.74 |
| Circle | 4 | 7.68 / 2.79 / 2.79 | 3.88 / 1.38 / 1.38 | 7.68 / 2.79 / 2.79 | 3.88 / 1.38 / 1.38 |
| Circle | 5 | 2.62 / 2.43 / 2.43 | 2.87 / 1.03 / 1.03 | 2.80 / 2.43 / 2.43 | 2.99 / 1.03 / 1.03 |
| Kite † | 3 | 2.33 / 1.88 / 1.88 | 1.32 / 1.22 / 1.22 | 2.76 / 1.88 / 1.88 | 1.40 / 1.22 / 1.22 |
| Kite | 4 | 3.60 / 1.61 / 1.61 | 1.72 / 1.46 / 1.46 | 3.29 / 1.61 / 1.61 | 1.74 / 1.46 / 1.46 |
| Kite | 5 | 1.73 / 1.68 / 1.68 | 1.53 / 1.17 / 1.17 | 1.65 / 1.68 / 1.68 | 1.21 / 1.17 / 1.17 |

## Run and failures

[Runner](../../../../experiments/choose_next_pair/noise_ladder.py) · [Four checks](../../../../experiments/choose_next_pair/test_noise_ladder.py) · [First launch and failure](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/failed_search.json) · [Completion](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/state.json)

The [plan](plan.md) and corrections were pushed in `9344cc3cb` before
fitting. The test command changed to Python’s unittest because pytest
was unavailable. Three checks passed before the first launch, four
including rejection of a bad field trial before resuming.

On 29 December 2026 eight one-thread CPU workers used the same 48 frozen
TG-002 paired histories per arm. Draws 2 and 3, true contrast 4 with
material fitted, noise 0.0004445 per component. From the saved answer
all 28 numbers were free throughout. From its circle only centre, radius
and material moved first. All 28 moved thereafter. Each path added one
frequency at a time from 0.4 to 1.2 GHz in steps of 0.2 GHz. Stages one
through four stopped at misfit at most 1.21 per value when reached.

The order penalties, 10% speed floor, 120 accepted steps and 300 trials
per stage were unchanged. Paired passes used the 95% unpenalised check
and settlement required predicted drop at most 0.000001, both at 48
and 96 nodes. No truth or unused readings in the search. No rescue
starts, time stop, default changes, placement or mixing comparison.

- At 22:23:19 UTC the first launch (`9d8fc57f0`) ran for 7.72 seconds.
  It saved 95 paths and 71 forecasts. The first stage from the circle
  on C shape draw 2 at five pairs hit an infinite residual in a trial
  field solve. The failure and completed paths were pushed in `09d27c6af`
  before any scoring.
- At 22:24:21 UTC the [resumed run](../../../../results/active_sensing/2026-12-29_stop_at_the_noise_level/from_circle/fits/c_shape_2_5_A.json)
  (`0b8487c93`) replayed only the interrupted prefix from the same
  input, rejected that trial and raised damping. It finished the path
  and forecast, then scored all 96 in 2.52 seconds including the resume.
  The affected fit failed the paired check with 55.70% area error.
  Both rules kept its saved answer.
- Checked 96 starts, 480 recorded stages, 72 forecasts, all controls,
  diagnostic hashes and both noise lines. No singular step occurred.
  The singular-matrix check counts one simulated failed trial. Four
  other local trial solves failed in stage two from the circle on
  C shape draw 3 at five. Settlement was untested in stages two and
  five there. Its final paired check failed.
- Across 240 stages per arm, the counts for noise stop, internal drop
  target, no decreasing step and step limit were 183, 15, 39, 3 from
  the saved answer and 137, 40, 58, 5 from the circle. Respectively 65
  and 18 stages already met the noise line at entry.
- On the 34 untouched rows the review’s flag (at most one step and at
  least 15 refusals) and literal refusal of every trial identified the
  same rows. From the saved answer these were both five-pair stars.
  From the circle they were both five-pair peanuts and five C shapes.
  On C shape draw 3 at five, stage four refused every trial and the
  final stage accepted one. The review’s flag also marks that last stage.
