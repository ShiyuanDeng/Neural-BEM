# Wider outlines cut area error on three shapes and two pass the corrected recovery test

29 December 2026 · [Plan](plan.md) · [Review](review_plan.md) · [Per-draw measurements](../../../../results/active_sensing/2026-12-29_replay_wider_a/measurements.csv) · [Run record](../../../../results/active_sensing/2026-12-29_replay_wider_a/state.json)

**Correction after the run by [reviewer-fable](review.md#4-what-to-correct-in-resultsmd).**
The original unused-reading limit of **1.138** allowed only for noise in the
unused readings. Under that rule none of the four shapes recovered with
either acceptance rule. The reviewer added noise carried into the predictions
by fitting noisy paired readings. With this later correction, **peanut and
C shape recover under the cost rule**. The old rule recovers only C shape.
The fitted answers and their errors have not changed.

At six ordinary pairs the cost rule at least halved mean area error on peanut,
asymmetric and C shape. Star got slightly worse. The old rule halved error
only on C shape. Adding detail hurt circle and kite.

**We changed the acceptance rule after seeing one row’s area error.** It was
[peanut, draw 2, three pairs](../../../../results/active_sensing/2026-12-29_time_one_wider_a/scores/peanut_2_3_A.json).
We fixed the rules before this batch and ran that row again with the corrected
step solver. Both decisions below use the same new fits. No default changed.

## Six pairs and the unused readings

The cost rule takes a valid wider answer if its measured misfit plus penalty
beats the saved misfit at both resolutions. The old rule requires a settled
answer with lower measured misfit at both. Both keep a passing start. A shape
improves when its two-draw mean area error at least halves (bold). Recovery
also requires **both** draws to pass on 300 unused real values at six pairs.

Each entry under unused readings gives draw 2 then draw 3. The original limit was
**1.138** for mean squared error in noise units. At the true field the expected score is one. Each score uses the 30 off-diagonal ordered links from
[activity 15](../15_keep_every_ordered_reading/results.md) at the same A sites.
They entered neither fitting nor acceptance.

| Shape | Saved area | Cost rule | Old rule | Unused, cost | Unused, old | Unused, right outline |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 12.11% | **4.29%** | 9.56% | 1.450 / 1.246 | 1.450 / 11.000 | 0.917 / 0.817 |
| Star | 32.23% | 32.81% | 32.23% | 195.007 / 186.322 | 156.987 / 158.811 | 1.060 / 0.917 |
| Asymmetric | 13.49% | **6.34%** | 13.49% | 1.656 / 2.963 | 20.703 / 17.479 | 1.098 / 0.893 |
| C shape | 18.68% | **2.51%** | **2.51%** | 1.587 / 1.692 | 1.587 / 1.692 | 1.102 / 1.039 |

### Corrected unused-reading check after review

The reviewer [simulated 20,000 local noise draws per answer](review_check_more.txt)
to estimate a separate 95% line. Each pair of entries is draw 2 then draw 3.
The original 1.138 line rejected all eight cost-rule answers. For star the reviewer
reported neither draw inside and gave no numerical lines. The star values
come from [activity 17’s independent calculation](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/measurements.csv) on these saved answers.

| Shape | Unused score | Corrected line | Draws inside |
|---|---:|---:|---:|
| Peanut | 1.450 / 1.246 | 1.51 / 1.49 | 2/2 |
| Star | 195.007 / 186.322 | 1.78 / 1.82 | 0/2 |
| Asymmetric | 1.656 / 2.963 | 1.75 / 1.73 | 1/2 |
| C shape | 1.587 / 1.692 | 1.75 / 1.70 | 2/2 |

For peanut, C shape and asymmetric draw 2, the paired readings identified
very similar predictions to those reached from a [diagnostic start at the
right outline](review_check.txt). On peanut draw 3 the predictions differ by
0.6 squared noise units over the 60 paired values. The costs differ by 3.3
(50.0 against 46.7). On the other four rows the costs match to the precision
shown. The residual area errors are consistent with noise
moving loosely constrained shape numbers. The typical outline movement is
1.4–1.7 mm on peanut, 0.5 mm on C shape and 1.0 mm on asymmetric draw 2.
Asymmetric draw 3 also failed its own paired check. These local noise limits
are estimates. The two draws give little information about other noise draws.

## Three through six pairs

The 32 saved starts below all failed their own data check. Each row gives
two-draw mean area errors and counts in the order **passed and settled /
passed without settling / failed**. No settle check was missing. All answers
enter the means. The final column counts individual draws whose error at least
halved under the cost rule.

| Shape | Pairs | Saved | Cost rule | Old rule | Cost outcomes | Old outcomes | Draws halved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Peanut | 3 | 12.63% | **6.13%** | 8.92% | 1/1/0 | 1/0/1 | 1 |
| Star | 3 | 32.60% | 20.02% | 32.60% | 0/0/2 | 0/0/2 | 0 |
| Asymmetric | 3 | 14.33% | **6.30%** | **6.30%** | 2/0/0 | 2/0/0 | 2 |
| C shape | 3 | 46.93% | 39.13% | 39.13% | 1/0/1 | 1/0/1 | 1 |
| Peanut | 4 | 13.31% | **4.47%** | **4.47%** | 2/0/0 | 2/0/0 | 2 |
| Star | 4 | 38.86% | 32.05% | 38.86% | 0/0/2 | 0/0/2 | 0 |
| Asymmetric | 4 | 34.97% | 31.91% | 34.97% | 0/0/2 | 0/0/2 | 0 |
| C shape | 4 | 20.33% | **7.48%** | 20.33% | 0/1/1 | 0/0/2 | 1 |
| Peanut | 5 | 14.61% | **4.60%** | 14.61% | 0/2/0 | 0/0/2 | 2 |
| Star | 5 | 41.02% | 33.98% | 41.02% | 0/0/2 | 0/0/2 | 0 |
| Asymmetric | 5 | 14.22% | **4.02%** | 14.22% | 0/2/0 | 0/0/2 | 2 |
| C shape | 5 | 19.34% | **3.22%** | 11.14% | 1/1/0 | 1/0/1 | 2 |
| Peanut | 6 | 12.11% | **4.29%** | 9.56% | 1/1/0 | 1/0/1 | 2 |
| Star | 6 | 32.23% | 32.81% | 32.23% | 0/0/2 | 0/0/2 | 0 |
| Asymmetric | 6 | 13.49% | **6.34%** | 13.49% | 0/1/1 | 0/0/2 | 1 |
| C shape | 6 | 18.68% | **2.51%** | **2.51%** | 2/0/0 | 2/0/0 | 2 |

At three pairs peanut and asymmetric improved under the cost rule. C shape
draw 2 stayed at 72.63% after all 15 proposed moves were refused. At four
pairs both asymmetric fits still failed. The sites and ten-number starts
changed with count. Each row continued its own saved fit independently.

The cost rule adopted **31 of 32** wider fits. C shape at three pairs on
draw 2 was the only exception and its outline did not move. The old rule
adopted **10 of 32**. Across the 32 the cost rule gave 10 settled passes,
9 unsettled passes and 13 failures. The old rule gave 10 settled passes and
22 failures. On the previously timed peanut row the new fit hit 120 steps at 8.12%
area error. Its predicted drop at 96 nodes was 0.00000272, above 0.000001.

### Forecasts by count

Entries are **saved / cost rule / old rule**. Each is a two-draw mean squared
error per real component in noise units. The next-pair forecast uses the
frozen next angles before seeing that pair’s data. The unused score uses
60, 120 or 200 real values at three, four or five pairs. Only six pairs
get a pass decision. [All forecasts](../../../../results/active_sensing/2026-12-29_replay_wider_a/forecasts/) include the raw wider
answers whether adopted or discarded.

| Shape | Pairs so far | Next pair | Unused at current sites |
| --- | ---: | ---: | ---: |
| Peanut | 3 | 16.39 / 11.02 / 10.15 | 12.50 / 1.95 / 7.49 |
| Star | 3 | 175.02 / 163.06 / 175.02 | 207.68 / 33.04 / 207.68 |
| Asymmetric | 3 | 58.11 / 5.73 / 5.73 | 13.04 / 1.81 / 1.81 |
| C shape | 3 | 883.69 / 832.09 / 832.09 | 344.14 / 290.96 / 290.96 |
| Peanut | 4 | 14.09 / 1.30 / 1.30 | 12.87 / 1.43 / 1.43 |
| Star | 4 | 748.27 / 604.23 / 748.27 | 109.83 / 100.24 / 109.83 |
| Asymmetric | 4 | 269.58 / 318.53 / 269.58 | 152.59 / 56.02 / 152.59 |
| C shape | 4 | 212.43 / 11.92 / 212.43 | 63.96 / 10.51 / 63.96 |
| Peanut | 5 | 12.39 / 1.22 / 12.39 | 13.06 / 1.40 / 13.06 |
| Star | 5 | 291.12 / 72.57 / 291.12 | 167.31 / 184.54 / 167.31 |
| Asymmetric | 5 | 28.89 / 1.10 / 28.89 | 24.73 / 1.20 / 24.73 |
| C shape | 5 | 138.91 / 3.35 / 71.76 | 68.54 / 2.10 / 35.35 |

### Seven unsettled starts

Six of the seven were C shape and one was star. A further search as well
as the extra detail could help these rows. The split also changes the mix
of shapes. The 25 settled starts show that the improvement extends beyond
these seven.

| Saved start | Rows | Saved area | Cost rule | Old rule | Cost outcomes | Old outcomes | Cost above right |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unsettled | 7 | 30.44% | 18.90% | 23.59% | 3/1/3 | 3/0/4 | 3 |
| Settled | 25 | 21.85% | 13.85% | 19.34% | 7/8/10 | 7/0/18 | 10 |

| Shape | Draw | Pairs | Saved | Cost rule | Old rule | Wider outcome |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| C shape | 2 | 3 | 72.63% | 72.63% | 72.63% | 0/0/1 |
| C shape | 2 | 4 | 20.30% | 3.15% | 20.30% | 0/1/0 |
| C shape | 2 | 6 | 18.51% | 2.27% | 2.27% | 1/0/0 |
| C shape | 3 | 3 | 21.22% | 5.64% | 5.64% | 1/0/0 |
| C shape | 3 | 4 | 20.36% | 11.80% | 20.36% | 0/0/1 |
| C shape | 3 | 6 | 18.84% | 2.75% | 2.75% | 1/0/0 |
| Star | 3 | 5 | 41.18% | 34.08% | 41.18% | 0/0/1 |

## Cost of widening circle and kite

**Every one of the 16 wider answers increased area error.** Neither rule
adopted any. At six pairs circle went from 0.73% to 2.94% and kite from
1.87% to 6.49%. All four saved answers passed the unused check. Only kite
draw 3 passed after widening under the original line. Under the reviewer’s
corrected lines all four saved and all four wider answers pass. Their higher
unused scores are within the noise carried by the 28 numbers. The extra
fits took 6.99 worker-seconds on
circle and 2.98 on kite.

Here both rules equal saved A. The wider column shows the diagnostic fits.
All saved outcomes were 2/0/0. The paired scores in the last columns are
saved / wider. There is no next pair at six.

| Shape | Pairs | Saved, both rules | Wider | Wider outcomes | Next pair | Unused |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Circle | 3 | 2.44% | 4.85% | 0/2/0 | 6.55 / 2.51 | 1.74 / 2.78 |
| Circle | 4 | 1.20% | 4.94% | 2/0/0 | 2.79 / 7.68 | 1.38 / 3.88 |
| Circle | 5 | 0.99% | 3.72% | 1/1/0 | 2.43 / 2.62 | 1.03 / 2.87 |
| Circle | 6 | 0.73% | 2.94% | 1/1/0 | — | 0.97 / 1.74 |
| Kite | 3 | 4.54% | 7.34% | 0/2/0 | 1.88 / 2.33 | 1.22 / 1.32 |
| Kite | 4 | 4.86% | 7.61% | 0/2/0 | 1.61 / 3.27 | 1.46 / 1.72 |
| Kite | 5 | 3.06% | 8.29% | 0/2/0 | 1.68 / 1.73 | 1.17 / 1.53 |
| Kite | 6 | 1.87% | 6.49% | 0/2/0 | — | 1.08 / 1.27 |

## Where the search stopped short

The right outline is the [drawing approximation](plan.md#what-the-outlines-need)
at true contrast. It is feasible. **All 13 wider failures cost more than this
outline at both resolutions** — eight star, three asymmetric and two C shape.
The other 35 answers cost less. A cheaper answer may follow noise, as on
circle and kite. The right outline passed the paired check on all 32 problem
rows. On circle, draw 3 at five pairs, it just missed (68.07 for 50 values,
15.9 numbers fixed, limit 67.50). A noisy data check can reject the right answer.

The table gives two-draw means at 48 nodes. “Fixed” estimates how many of the
28 numbers the readings constrain locally at the wider fit, accounting for
the penalty. “Values” counts measured real components. The 95% paired check uses
all of them at both resolutions. “Cost” adds the penalty to misfit. “Above” counts individual
wider costs above the right outline. The [per-draw table](../../../../results/active_sensing/2026-12-29_replay_wider_a/measurements.csv)
gives both resolutions, effective counts at all three outlines, predicted
drops and charges for each order.

| Shape | Pairs | Values | Fixed | Wider misfit | Penalty | Wider cost | Right cost | Above |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Circle | 3 | 30 | 16.5 | 9.4 | 1.7 | 11.1 | 32.1 | 0 |
| Circle | 4 | 40 | 17.7 | 16.4 | 2.2 | 18.6 | 44.0 | 0 |
| Circle | 5 | 50 | 18.0 | 37.9 | 2.2 | 40.1 | 61.7 | 0 |
| Circle | 6 | 60 | 17.9 | 46.8 | 2.3 | 49.1 | 69.5 | 0 |
| Kite | 3 | 30 | 14.5 | 14.7 | 0.7 | 15.4 | 29.3 | 0 |
| Kite | 4 | 40 | 15.2 | 24.6 | 0.7 | 25.3 | 42.8 | 0 |
| Kite | 5 | 50 | 16.7 | 29.6 | 1.9 | 31.5 | 48.6 | 0 |
| Kite | 6 | 60 | 17.2 | 40.0 | 2.3 | 42.3 | 58.5 | 0 |
| Peanut | 3 | 30 | 16.4 | 14.6 | 1.4 | 16.1 | 32.3 | 0 |
| Peanut | 4 | 40 | 16.7 | 24.4 | 1.4 | 25.7 | 46.2 | 0 |
| Peanut | 5 | 50 | 17.0 | 32.2 | 2.9 | 35.1 | 59.9 | 0 |
| Peanut | 6 | 60 | 16.9 | 41.5 | 2.3 | 43.7 | 70.6 | 0 |
| Star | 3 | 30 | 20.2 | 167.8 | 55.4 | 223.2 | 54.0 | 2 |
| Star | 4 | 40 | 21.0 | 1352.8 | 25.0 | 1377.8 | 72.0 | 2 |
| Star | 5 | 50 | 22.4 | 1251.4 | 66.7 | 1318.1 | 80.5 | 2 |
| Star | 6 | 60 | 22.6 | 1737.8 | 83.0 | 1820.8 | 85.8 | 2 |
| Asymmetric | 3 | 30 | 18.3 | 7.2 | 5.7 | 13.0 | 40.7 | 0 |
| Asymmetric | 4 | 40 | 22.0 | 236.1 | 92.2 | 328.3 | 46.0 | 2 |
| Asymmetric | 5 | 50 | 20.9 | 28.8 | 8.9 | 37.7 | 58.8 | 0 |
| Asymmetric | 6 | 60 | 21.1 | 71.1 | 10.3 | 81.4 | 63.3 | 1 |
| C shape | 3 | 30 | 17.7 | 1614.3 | 1.3 | 1615.6 | 45.9 | 1 |
| C shape | 4 | 40 | 21.0 | 64.2 | 10.2 | 74.4 | 52.5 | 1 |
| C shape | 5 | 50 | 21.0 | 28.8 | 4.8 | 33.6 | 68.2 | 0 |
| C shape | 6 | 60 | 21.3 | 39.2 | 4.9 | 44.1 | 75.4 | 0 |

Star’s right outline pays 25.0 of its 29.9 penalty units for order +6.
The six-pair fits paid 14.9 and 16.5 for that order. Their measured misfits
alone far exceeded the right outline’s full cost. The [single-row checks](review.md#2-why-the-search-stops-far-above-a-cheaper-allowed-outline)
ruled out the penalty as the cause on the probed rows. Giving all extra
orders the same penalty scale left the search stuck. Ten of the 13 failures
ended near the speed floor. Lowering that floor also failed to fix the search.
Starting from the saved answer’s circle and adding one frequency at a time
[reached the right valley](review_check_ladder.txt) on star draw 2 at six pairs
and asymmetric draw 3 at four. Starting at the circle with all frequencies
together did not. The pinched C shape start on draw 2 at three pairs left
only 0.73 mm between two distant parts of the curve. The largest change in misfit on doubling resolution was 140.92
on asymmetric, draw 3 at four pairs. Both resolutions failed there.

## Run and checks

[Code](../../../../experiments/choose_next_pair/replay_wider_a.py) at `85cbf41ad`,
[tests](../../../../experiments/choose_next_pair/test_replay_wider_a.py),
[fits including failures](../../../../results/active_sensing/2026-12-29_replay_wider_a/fits/), [scores](../../../../results/active_sensing/2026-12-29_replay_wider_a/scores/) and
[summary](../../../../results/active_sensing/2026-12-29_replay_wider_a/summary.json). The user’s “go” covered the run following the plan check.

We reused TG-002 A sites, draws 2 and 3 and the saved ten-number fits from
the single centred start. The first three Tx and Rx sites coincide at 0°,
120° and 240°. The fit estimated contrast, whose true value was 4. Five real frequencies ran from
0.4 to 1.2 GHz, with noise 0.0004445 per component. The original band-1
warm-up used modal Müller and slider at the lowest frequency, no localisation.
The wider fit started 18 new shape numbers at zero and used the activity 07
penalty. The full range was −7 through +6. We scored area as missing plus excess
over truth. Truth only entered scoring.

All four tests passed. Eight one-thread CPU workers completed 48 fits and
36 forecasts in 4.30 seconds wall time, with 25.45 seconds summed fit time.
No time stop. The reviewed local step solver had zero failures. Eleven fits
reached the internal drop target, 33 stopped with no decreasing step and
four reached the 120-step limit. None reached 300 trials. The final settle
test uses predicted drops at both 48 and 96 nodes, independently of the
stop reason. No rows were lost. No placement or mixing comparison was rerun.
The maintained solver and default ten-number fit are unchanged.
