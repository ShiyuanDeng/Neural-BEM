# Adding frequencies reached the right valley on 12 of 30 new rows

29 December 2026 · [Plan](plan.md) · [Measurements by draw](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/measurements.csv) · [Run record](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/state.json)

**The ladder helped asymmetric consistently and hurt peanut and C shape.**
It matched the diagnostic cost on all seven new asymmetric rows, both
three-pair star rows, both four-pair C shape rows and one three-pair peanut.
The [all-at-once fit](../16_draw_all_six_shapes/results.md) matched on 17
of the same 30. The ladder gained five matches and lost ten. Both rows
already tried by the reviewer matched again. They are excluded from the 30.

At six pairs only **asymmetric** recovered under either ladder acceptance
rule. Its mean area error fell from 13.49% to 3.63%. Both draws passed the
unused readings after allowing for the fit’s noise. Under the plain 1.138
line no shape recovered. Neither rule used a wider answer on circle or kite.

**Added after [review](review.md#4-what-to-correct-in-resultsmd), 29 December.**
This ladder lacked the maintained solver’s noise stop. With that stop, two
single paths each reached the diagnostic cost or lower on 12 of 14 rows
the reviewer tried. From the circle, 12 matched. From the saved answer,
11 matched and one kite fit cost less. The reviewer chose these paths
after trying 13 schedules on those rows.

## Primary comparison on the 30 new rows

For diagnosis only, after freezing every prediction, we fitted all five
frequencies together from the nearest allowed drawing at true contrast.
“Match” means final misfit plus penalty within one squared noise unit of
**the cost reached by that fit**, at both 48 and 96 nodes. The drawing
itself is a different reference. The diagnostic answer was never selectable.

The 12 matches were close in more than cost. The largest cost gap was below
0.000013, the largest difference between outlines was below 0.006% of the
diagnostic area and the largest summed squared difference in paired predictions
was below 0.000004 noise units. The 18 misses all cost more by at least
10 units at both resolutions. Their outline differences started at 4.93%.
This separation supports using cost to identify the same valley here. It
does not establish global optimality.

“16” below means the raw all-at-once wider fit. “Saved” means ten numbers.
“Ladder” is the raw five-stage answer. All area errors are means. Outcome
counts give **passed and settled / passed without settling / failed**.

| Shape | Rows | 16 matches | Ladder matches | Ladder outcomes | Saved area | 16 area | Ladder area | Diagnostic area |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 8 | 6 | 1 | 1/2/5 | 13.17% | 4.87% | 14.77% | 5.06% |
| Star | 7 | 0 | 2 | 0/2/5 | 36.77% | 29.34% | 26.70% | 3.99% |
| Asymmetric | 7 | 5 | 7 | 5/2/0 | 17.80% | 9.37% | 4.58% | 4.58% |
| C shape | 8 | 6 | 2 | 1/1/6 | 26.32% | 13.08% | 66.48% | 3.81% |

| Pairs | Rows | 16 matches | Ladder matches | Ladder outcomes | 16 area | Ladder area | Cost rule area |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 8 | 5 | 5 | 3/3/2 | 17.90% | 30.63% | 16.41% |
| 4 | 7 | 3 | 3 | 2/2/3 | 17.18% | 13.99% | 12.50% |
| 5 | 8 | 5 | 2 | 0/2/6 | 11.45% | 28.69% | 16.73% |
| 6 | 7 | 4 | 2 | 2/0/5 | 8.51% | 42.36% | 13.43% |

### Where the ladder went wrong

Of the 18 misses, 12 passed at 0.4 GHz, six passed after adding 0.6 GHz
and only two passed at the end. All 18 ended with no decreasing step.
Fourteen had minimum speed at most 0.105 of mean speed, close to the
0.100 floor. None of the 12 matches was that close to the floor.
The first stage gives only 6 to 12 real values for 28 numbers.

**Corrected after [review](review.md#3-the-cause), 29 December.** The
lowest frequency often fitted well before the search got stuck. Across
all 48 rows, a later stage refused every trial on 22 of 30 misses and
none of 18 matches. The reviewer varied the start and schedule separately
on 14 rows. On those probes, C shape suffered from starting at a circle.
Kite, peanut and circle suffered from fitting early stages too far below
the noise level.

The two higher-cost answers that passed were peanut, draw 2 at three pairs
and draw 3 at four. The 30 diagnostic answers all passed. The ladder changed
five paired failures into passes and ten passes into failures compared with 16.

### Previously probed rows, excluded above

The [reviewer’s two probes](../16_draw_all_six_shapes/review_check_ladder.txt)
repeated to the reported precision. Both passed without settling. The cost
rule took both and the old rule kept the saved starts. Costs below use 48 nodes.

| Shape | Draw | Pairs | 16 cost | Ladder cost | Diagnostic cost | 16 area | Ladder area | Unused score |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Asymmetric | 3 | 4 | 440.93 | 25.20 | 25.20 | 31.53% | 4.73% | 1.612 |
| Star | 2 | 6 | 1908.90 | 65.55 | 65.55 | 32.34% | 2.55% | 1.485 |

## The two rules by shape and count

Here and below both draws enter each mean. **†** marks a mean containing one
probed row. The cost rule takes a valid ladder answer only when its penalised
cost beats the saved misfit at both resolutions. The old rule requires lower
raw misfit at both and settlement. Each keeps a passing start. On the 30 new
rows the cost rule took 20 answers and the old rule took seven. Means keep
all failures. Bold area errors at least halve the saved mean.

The cost rule improved star at three pairs, asymmetric at every count and
C shape at four. At six pairs star draw 2 improved to 2.55% but draw 3
reached 57.41%. The cost rule kept the second saved answer. C shape’s two
six-pair ladder errors were 94.51% and 76.60%. Neither was adopted.

| Shape | Pairs | Saved | 16 | Ladder | Cost rule | Old rule | Ladder outcomes | Cost outcomes | Old outcomes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 3 | 12.63% | 6.13% | 6.36% | 6.36% | 8.92% | 1/1/0 | 1/1/0 | 1/0/1 |
| Star | 3 | 32.60% | 20.02% | **6.07%** | **6.07%** | 32.60% | 0/2/0 | 0/2/0 | 0/0/2 |
| Asymmetric | 3 | 14.33% | 6.30% | **6.30%** | **6.30%** | **6.30%** | 2/0/0 | 2/0/0 | 2/0/0 |
| C shape | 3 | 46.93% | 39.13% | 103.80% | 46.93% | 46.93% | 0/0/2 | 0/0/2 | 0/0/2 |
| Peanut | 4 | 13.31% | 4.47% | 9.43% | 9.43% | 13.31% | 0/1/1 | 0/1/1 | 0/0/2 |
| Star | 4 | 38.86% | 32.05% | 34.03% | 28.82% | 38.86% | 0/0/2 | 0/0/2 | 0/0/2 |
| Asymmetric † | 4 | 34.97% | 31.91% | **4.46%** | **4.46%** | **16.82%** | 1/1/0 | 1/1/0 | 1/0/1 |
| C shape | 4 | 20.33% | 7.48% | **3.41%** | **3.41%** | 11.99% | 1/1/0 | 1/1/0 | 1/0/1 |
| Peanut | 5 | 14.61% | 4.60% | 12.95% | 12.95% | 14.61% | 0/0/2 | 0/0/2 | 0/0/2 |
| Star | 5 | 41.02% | 33.98% | 24.63% | 30.61% | 41.02% | 0/0/2 | 0/0/2 | 0/0/2 |
| Asymmetric | 5 | 14.22% | 4.02% | **4.02%** | **4.02%** | 14.22% | 0/2/0 | 0/2/0 | 0/0/2 |
| C shape | 5 | 19.34% | 3.22% | 73.17% | 19.34% | 19.34% | 0/0/2 | 0/0/2 | 0/0/2 |
| Peanut | 6 | 12.11% | 4.29% | 30.36% | 8.52% | 12.11% | 0/0/2 | 0/0/2 | 0/0/2 |
| Star † | 6 | 32.23% | 32.81% | 29.98% | 17.47% | 32.23% | 0/1/1 | 0/1/1 | 0/0/2 |
| Asymmetric | 6 | 13.49% | 6.34% | **3.63%** | **3.63%** | **3.63%** | 2/0/0 | 2/0/0 | 2/0/0 |
| C shape | 6 | 18.68% | 2.51% | 85.56% | 18.68% | 18.68% | 0/0/2 | 0/0/2 | 0/0/2 |

### Seven unsettled saved starts

These seven are all in the main 30. Six are C shape and one is star at
five pairs. The two matches are C shape at four pairs. The different shape
mix matters when comparing the two groups.

| Start | Rows | Matches | Saved | 16 | Ladder | Cost rule | Old rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unsettled | 7 | 2 | 30.44% | 18.90% | 59.25% | 25.60% | 28.05% |
| Settled | 23 | 10 | 21.08% | 12.27% | 19.75% | 11.63% | 17.62% |

## Six pairs and the two unused-reading limits

Recovery requires at least halving mean area error and both draws passing
their own unused checks. Each cell gives **observed score / corrected 95%
line**. The original plain line is 1.138 for all answers. Scores are mean
squared errors in noise units on 300 unused real components. The diagnostic
fit passed the corrected check on both draws of each of the four shapes.

The plain line allows only for unused measurement noise. The corrected line
also propagates paired noise through the fitted answer. We independently
[computed it](../../../../experiments/choose_next_pair/ladder_a.py) by solving
the linearised, penalised least-squares problem at each answer, then adding
independent unused noise. The singular values give weights for a sum of
squared standard normals. Numerical inversion gives its percentile without
simulation. This local estimate ignores active constraints and penalty bias.
The same calculation on saved activity 16 answers reproduces the reviewer’s
pass decisions. The unused data never guided a step or a choice.

| Shape | Draw | Plain line | 16 | Ladder | Cost rule | Old rule | Diagnostic |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 2 | 1.138 | 1.450 / 1.509 | 336.297 / 1.672 | 10.909 / 1.359 | 10.909 / 1.359 | 1.450 / 1.509 |
| Peanut | 3 | 1.138 | 1.246 / 1.485 | 1.971 / 1.667 | 1.971 / 1.667 | 11.000 / 1.341 | 1.233 / 1.516 |
| Star † | 2 | 1.138 | 195.007 / 1.778 | 1.485 / 1.957 | 1.485 / 1.957 | 156.987 / 1.309 | 1.485 / 1.957 |
| Star | 3 | 1.138 | 186.322 / 1.820 | 310.240 / 1.730 | 158.811 / 1.307 | 158.811 / 1.307 | 1.256 / 1.981 |
| Asymmetric | 2 | 1.138 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 | 1.656 / 1.739 |
| Asymmetric | 3 | 1.138 | 2.963 / 1.731 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 | 1.055 / 1.769 |
| C shape | 2 | 1.138 | 1.587 / 1.741 | 2302.274 / 1.839 | 72.251 / 1.359 | 72.251 / 1.359 | 1.587 / 1.741 |
| C shape | 3 | 1.138 | 1.692 / 1.704 | 885.754 / 1.657 | 71.330 / 1.362 | 71.330 / 1.362 | 1.692 / 1.704 |

### Forecasts and held-out errors before six pairs

Each cell gives **saved / 16 / ladder / cost rule / old rule** in mean
squared noise units. Positions were fixed by the saved ten-number searches.
Each [next-pair forecast](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/forecasts/) used only its own earlier readings
and the next angles. The unused ordered links at those sites were scored
separately. They have no pass decision before six pairs.

| Shape | Pairs | Next pair | Unused |
| --- | ---: | ---: | ---: |
| Peanut | 3 | 16.39 / 11.02 / 10.04 / 10.04 / 10.15 | 12.50 / 1.95 / 1.80 / 1.80 / 7.49 |
| Star | 3 | 175.02 / 163.06 / 35.70 / 35.70 / 175.02 | 207.68 / 33.04 / 4.11 / 4.11 / 207.68 |
| Asymmetric | 3 | 58.11 / 5.73 / 5.73 / 5.73 / 5.73 | 13.04 / 1.81 / 1.81 / 1.81 / 1.81 |
| C shape | 3 | 883.69 / 832.09 / 1592.65 / 883.69 / 883.69 | 344.14 / 290.96 / 1098.17 / 344.14 / 344.14 |
| Peanut | 4 | 14.09 / 1.30 / 8.77 / 8.77 / 14.09 | 12.87 / 1.43 / 3.39 / 3.39 / 12.87 |
| Star | 4 | 748.27 / 604.23 / 219.27 / 427.16 / 748.27 | 109.83 / 100.24 / 173.68 / 69.49 / 109.83 |
| Asymmetric † | 4 | 269.58 / 318.53 / 7.49 / 7.49 / 105.53 | 152.59 / 56.02 / 1.91 / 1.91 / 62.85 |
| C shape | 4 | 212.43 / 11.92 / 3.09 / 3.09 / 100.38 | 63.96 / 10.51 / 1.80 / 1.80 / 33.51 |
| Peanut | 5 | 12.39 / 1.22 / 15.46 / 15.46 / 12.39 | 13.06 / 1.40 / 5.21 / 5.21 / 13.06 |
| Star | 5 | 291.12 / 72.57 / 250.36 / 333.36 / 291.12 | 167.31 / 184.54 / 80.89 / 115.82 / 167.31 |
| Asymmetric | 5 | 28.89 / 1.10 / 1.10 / 1.10 / 28.89 | 24.73 / 1.20 / 1.20 / 1.20 / 24.73 |
| C shape | 5 | 138.91 / 3.35 / 592.15 / 138.91 / 138.91 | 68.54 / 2.10 / 794.01 / 68.54 / 68.54 |

## Circle and kite cost more and got worse

All 16 ladder fits increased area error relative to saved A. Both rules kept
the saved answers. At six pairs circle rose from 0.73% to 4.59% and kite
from 1.87% to 61.11%. The ladder’s four six-pair answers failed both the
paired and corrected unused checks. The saved four passed both. The original
wider fits from 16 passed the corrected unused checks too. The ladder used
13.95 worker-seconds on circle and 6.82 on kite.

The columns for cost compare the raw ladder to the separate diagnostic
fit, averaged at 48 nodes. Next-pair and unused scores give saved / ladder.
Only four control costs matched. Kite draw 3 at three pairs was within
one cost unit despite 7.9% outline difference. Cost alone is less decisive here.

| Shape | Pairs | Saved, both rules | 16 area | Ladder area | Ladder outcomes | Ladder cost | Diagnostic cost | Next pair | Unused |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Circle | 3 | 2.44% | 4.85% | 4.47% | 1/1/0 | 16.5 | 10.9 | 6.55 / 6.06 | 1.74 / 2.44 |
| Circle | 4 | 1.20% | 4.94% | 6.47% | 0/1/1 | 140.1 | 18.6 | 2.79 / 11.75 | 1.38 / 8.25 |
| Circle | 5 | 0.99% | 3.72% | 3.01% | 1/1/0 | 43.9 | 40.9 | 2.43 / 2.91 | 1.03 / 2.58 |
| Circle | 6 | 0.73% | 2.94% | 4.59% | 0/0/2 | 518.6 | 49.1 | — | 0.97 / 4.25 |
| Kite | 3 | 4.54% | 7.34% | 16.37% | 0/1/1 | 233.5 | 15.4 | 1.88 / 13.81 | 1.22 / 3.54 |
| Kite | 4 | 4.86% | 7.61% | 44.69% | 0/0/2 | 3727.3 | 25.3 | 1.61 / 143.38 | 1.46 / 65.01 |
| Kite | 5 | 3.06% | 8.29% | 70.49% | 0/0/2 | 13653.1 | 31.5 | 1.68 / 207.12 | 1.17 / 125.76 |
| Kite | 6 | 1.87% | 6.49% | 61.11% | 0/0/2 | 8724.8 | 44.3 | — | 1.08 / 99.41 |

| Shape | Draw | Plain line | Saved, both rules | 16 | Ladder |
| --- | ---: | ---: | ---: | ---: | ---: |
| Circle | 2 | 1.138 | 1.055 / 1.360 | 1.477 / 1.910 | 6.143 / 1.744 |
| Circle | 3 | 1.138 | 0.885 / 1.443 | 2.009 / 2.148 | 2.354 / 1.946 |
| Kite | 2 | 1.138 | 1.098 / 1.384 | 1.413 / 1.732 | 130.714 / 1.668 |
| Kite | 3 | 1.138 | 1.063 / 1.348 | 1.124 / 1.527 | 68.112 / 1.563 |

## Cost by shape and count

Two-draw means at 48 nodes. “Fixed” is the effective number of parameters
constrained locally by the paired readings against the penalty. The last
column counts matches at **both** resolutions. The [per-draw table](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/measurements.csv)
also gives costs before the diagnostic continuation, 96-node values, every
order’s penalty, noise means, predicted drops and differences in outline
and predicted signals.

| Shape | Pairs | Real values | Fixed | Ladder misfit | Penalty | 16 cost | Ladder cost | Diagnostic cost | Matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 3 | 30 | 16.9 | 18.7 | 4.4 | 16.1 | 23.1 | 16.1 | 1 |
| Star | 3 | 30 | 21.6 | 12.6 | 24.1 | 223.2 | 36.7 | 36.7 | 2 |
| Asymmetric | 3 | 30 | 18.3 | 7.2 | 5.7 | 13.0 | 13.0 | 13.0 | 2 |
| C shape | 3 | 30 | 14.9 | 13953.9 | 29.5 | 1615.6 | 13983.5 | 9.1 | 0 |
| Peanut | 4 | 40 | 18.2 | 99.8 | 4.7 | 25.7 | 104.5 | 25.7 | 0 |
| Star | 4 | 40 | 22.5 | 6394.8 | 60.1 | 1377.8 | 6454.8 | 46.7 | 0 |
| Asymmetric † | 4 | 40 | 20.3 | 13.8 | 9.2 | 328.3 | 23.0 | 23.0 | 2 |
| C shape | 4 | 40 | 20.4 | 17.2 | 4.2 | 74.4 | 21.4 | 21.4 | 2 |
| Peanut | 5 | 50 | 18.9 | 399.2 | 8.1 | 35.1 | 407.2 | 32.8 | 0 |
| Star | 5 | 50 | 21.6 | 4239.4 | 32.2 | 1318.1 | 4271.6 | 51.6 | 0 |
| Asymmetric | 5 | 50 | 20.9 | 28.8 | 8.9 | 37.7 | 37.7 | 37.7 | 2 |
| C shape | 5 | 50 | 19.9 | 33098.8 | 13.1 | 33.6 | 33111.8 | 33.6 | 0 |
| Peanut | 6 | 60 | 20.8 | 16072.8 | 3.8 | 43.7 | 16076.6 | 42.1 | 0 |
| Star † | 6 | 60 | 23.3 | 9318.4 | 23.7 | 1820.8 | 9342.1 | 62.0 | 1 |
| Asymmetric | 6 | 60 | 21.3 | 34.9 | 9.0 | 81.4 | 43.9 | 43.9 | 2 |
| C shape | 6 | 60 | 15.5 | 54695.9 | 44.0 | 44.1 | 54739.9 | 44.1 | 0 |

## Run and failures

[Runner](../../../../experiments/choose_next_pair/ladder_a.py) at `f99376e5a` ·
[Three tests](../../../../experiments/choose_next_pair/test_ladder_a.py) ·
[All stages](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/fits/) · [Scores](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/scores/) · [Diagnostic fits](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/diagnostic/) · [Summary](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/summary.json)

We followed the [committed plan](plan.md) on TG-002, draws 2 and 3, truth
contrast 4, estimated material, noise 0.0004445 per real component. Each
search kept the centre, radius and material of the saved A answer, zeroed
the other shape numbers, and started once. Each stage fitted all 28 numbers
using 0.4 GHz and then one more frequency at a time up to 1.2 GHz in 0.2 GHz
increments. We retained the same penalty, 10% speed floor, 95% paired check
and 0.000001 settle limit at 48 and 96 nodes. Area error counts missing and
excess area relative to truth. No rescue starts or truth in the search.

Three tests passed. Six one-thread CPU workers ran 48 ladders and 36 forecasts
in 9.69 seconds. Only then did the 48 separate diagnostic continuations and
scoring begin. Total wall time was 15.16 seconds. No time stop or missing row.
Across 240 stages, 70 met the internal drop target, 152 stopped without a
decreasing step and 18 reached 120 accepted steps. The first-stage settle
check was untested on C shape at three pairs on both draws and four pairs
on draw 3. All final checks were available. No default changed. There was
no placement search or mixing comparison.
