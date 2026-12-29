# Repeats nearly matched cross-reception on circle and kite

29 December 2026. [Plan](plan.md) · [Summary](../../../../results/active_sensing/2026-12-29_ordered_readings/summary.json) · [Fits and readings](../../../../results/active_sensing/2026-12-29_ordered_readings/fits/)

**Corrected after [review by reviewer-fable](review.md) on 29 December 2026** (commit
`22d6f602d`). The saved fits are unchanged. The tables now separate the two shapes the
fit can draw from the other four. Keep paired placement as the reference.

- On circle and kite, repeating paired readings recovered about **87%** of the area
  improvement from cross-reception. Across all six the share is too unstable to tell
  a fifth from all of it.
- **Joint placement showed no advantage** at equal reading and firing counts.
  Star accounted for most of its deficit. Search warnings fell from 21 of 36 to zero.
- **More readings cannot supply missing shape detail.** The ten-number family cannot
  draw peanut, star, asymmetric or C shape. Their fits cannot pass by adding readings
  alone under these conditions. Whether the readings suffice with a wider family is open.

## What the fit could draw

The [outline check](review_check.txt) used the known curves without measurement noise.
Missing plus excess area on the nearest outlines was **11.6%** of the true area on peanut, **31.0%** on
star, **11.7%** on asymmetric and **18.6%** on C shape. Circle and kite were exact.
The drawing errors give no lower bound on measured misfit.

In the [review's 72 checks](review_check.py), the true field with its noise passed every
time. All 48 fits on the other four shapes failed. In 7 of those 48 another saved answer
for the same shape and draw matched the readings better. Even the best saved alternatives
were at least 3.8 times over the limit. The search sometimes stalled too. The review
did not establish a global minimum or test other noise levels.

## Recovery at each count

All arms start with 0° gaps. A takes one reading per pair. B listens across pairs at A's
positions. C places pairs for joint gain. R repeats A's readings with fresh noise.
Each cell gives **mean area error, mean absolute relative contrast error** over both
draws of each shape. Lower is better. “Other four” means peanut, star, asymmetric and C shape.

| Shapes | Pairs | A paired | B cross at A | C joint | R repeat A |
|---|---:|---:|---:|---:|---:|
| Circle and kite | 3 | 3.49%, 0.66% | 1.77%, 0.62% | 1.77%, 0.62% | 1.77%, 0.20% |
| Circle and kite | 4 | 3.03%, 0.58% | 1.07%, 0.39% | 1.00%, 0.31% | 1.56%, 0.34% |
| Circle and kite | 5 | 2.02%, 0.63% | 0.71%, 0.29% | 0.71%, 0.23% | 1.02%, 0.33% |
| Circle and kite | 6 | 1.30%, 0.29% | 0.70%, 0.21% | 0.47%, 0.23% | 0.64%, 0.29% |
| Other four | 3 | 26.62%, 4.76% | 23.90%, 3.42% | 23.90%, 3.42% | 19.85%, 1.82% |
| Other four | 4 | 26.87%, 5.14% | 20.53%, 1.65% | 21.18%, 3.10% | 27.78%, 4.53% |
| Other four | 5 | 22.30%, 3.25% | 19.45%, 2.76% | 20.91%, 3.70% | 22.22%, 3.31% |
| Other four | 6 | 19.13%, 2.64% | 19.61%, 3.01% | 20.84%, 4.67% | 18.96%, 2.69% |

Every arm passed the 95% data check at every count on **4 of 4** circle and kite fits
and **0 of 8** others. All fits were valid. At six pairs, 10 A, 9 B, 10 C and 7 R fits
were stationary. The [original figure](figures/recovery.png) and [recount](review_check.txt)
pool all six shapes. The four large drawing errors dominate those means.

## How much did extra readings explain?

Cells give mean area errors in comparison order, then the number of shapes won by the
first arm. Draws and counts have equal weight within each shape.

| Comparison | Pairs | Circle and kite | Other four | All six |
|---|---|---:|---:|---:|
| B against A | 3–6 | 1.06% vs 2.46%, 2/2 | 20.87% vs 23.73%, 3/4 | 14.27% vs 16.64%, 5/6 |
| R against A | 3–6 | 1.25% vs 2.46%, 2/2 | 22.20% vs 23.73%, 2/4 | 15.22% vs 16.64%, 4/6 |
| B against R | 3–6 | 1.06% vs 1.25%, 2/2 | 20.87% vs 22.20%, 1/4 | 14.27% vs 15.22%, 3/6 |
| C against B | 4–6 | 0.73% vs 0.83%, 2/2 | 20.98% vs 19.86%, 1/4 | 14.23% vs 13.52%, 3/6 |
| B against A | 3 vs 6 | 1.77% vs 1.30%, 0/2 | 23.90% vs 19.13%, 0/4 | 16.52% vs 13.19%, 0/6 |

**Repeats.** On circle and kite R saved 1.21 percentage points against A and B saved
1.40, a ratio of 87% before rounding. The pooled ratio of **60%** (1.42 of 2.37 points)
is unstable. It drops to 24% without one stalled A fit on C shape and 19% without
C shape. It rises to 120% without asymmetric. The two draws alone give 78% and 8%.
At four pairs on asymmetric both A and R had about 40% area error and B had
about 14%. Only B against A and R against A met the planned lower-mean and four-win rule.

**Joint placement.** C trailed B by 0.71 points overall. On star alone it trailed by
3.19 and 3.52 points on the two draws. Removing star leaves just 0.18 points. On
circle and kite C led by 0.10 points. Neither a general benefit nor clear harm is shown.

At six pairs R beat A on all six shape means, by only 0.33 points overall. The local information
calculation at A's fits favoured R over B at all four counts on average. It gave 8.95 extra nats
for R and 7.17 for B at six. These [predicted gains](../../../../results/active_sensing/2026-12-29_ordered_readings/steps.jsonl)
do not directly predict an area error or account for poor local fits.

## What did the measurements cost?

Each cell gives **readings / distinct links / cumulative firings**, per frequency. Each reading is
one complex number. The five frequencies give five times as many complex observations. Distinct
links count unordered pairs of exact angles. Numerically different but very close angles can
still have nearly identical sensitivities. The count never enters the score or fit as a weight.

| Pairs installed | A | B | C | R |
|---|---|---|---|---|
| 3 | 3 / 3 / 3 | 9 / 6 / 3 | 9 / 6 / 3 | 9 / 3 / 9 |
| 4 | 4 / 4 / 4 | 16 / 10 or 13 / 7 | 16 / 13 / 7 | 16 / 4 / 16 |
| 5 | 5 / 5 / 5 | 25 / 19 or 22 / 12 | 25 / 22 / 12 | 25 / 5 / 25 |
| 6 | 6 / 6 / 6 | 36 / 26, 30 or 33 / 18 | 36 / 33 / 18 | 36 / 6 / 36 |

Each added receiver in B and C listens to every earlier transmitter on one more firing each.
The new transmitter fires once for all receivers. Earlier links keep their first reading.
With all sites installed in advance the firing count could differ.

**Three connected against six ordinary.** Three connected give 9 readings against 6, the same
6 distinct links and 3 firings against 6. Three connected lost on every shape mean.
The largest disadvantage was on star, 46.11% against 32.23%.
At equal firings, three connected beat three paired in both groups. At equal readings,
three connected tied repeats to two decimals on circle and kite and lost on the other
four as a group. Repeats used nine firings. Six ordinary pairs can
adapt the last three locations. The three connected pairs have only the fixed starting sites.

## Placement and search

| Rule | Gaps above 1° | Gaps above 90° | Choices with warnings |
|---|---:|---:|---:|
| Paired A, also used by B and R | 3/36 | 3/36 | 1/36 |
| Joint C, earlier 0° run with merging | 19/36 | 15/36 | 21/36 |
| Joint C, independent ordered readings | 14/36 | 11/36 | 0/36 |

The earlier [0° run](../14_start_with_coincident_sensors/results.md) gave C an advantage of
0.43 points over B across counts 4–6. Now C trailed by 0.71 points. The earlier step in the
score at a gap of 0.001° has gone. Both the past fits and the score changed, so the reversal
cannot be assigned to the search alone. The 14 wider choices still argue for testing before
restricting joint placement to one angle. Short lines in the figure show the shorter arc.

![Angles selected in both draws](figures/angles.png)

## What was held fixed

The [paired replay](../../../../experiments/choose_next_pair/cross_pair.py#L268) checked all
48 A results against [activity 14](../14_start_with_coincident_sensors/results.md) before any
other fit. All readings, angles, choices, scores, fit records and errors matched exactly apart
from elapsed times. The [run record](../../../../results/active_sensing/2026-12-29_ordered_readings/state.json) identifies the
original files and hashes. All four arms use the same three 0° gaps, six TG-002 shapes at
contrast 4, two draws each and the same ten-number fit after one centred warm-up.

- **A** keeps one reading per pair. **B** keeps A's sites and listens across pairs.
- **C** starts with B's nine readings and then chooses new pairs by the expected information
  from all newly available readings jointly. The original nearby shapes still enter this score.
- **R** keeps A's sites and repeats each pair to reach the same observation count as B and C.
  This is a real fit at each count. Each original reading stays. The other readings have fresh noise.

The [ordered slots](../../../../experiments/choose_next_pair/cross_pair.py#L47) preserve Tx
and Rx roles. The same slot gets the same noise in B, C and R. In R the first index chooses the
pair, the second numbers its exposures. The [clean field](../../../../experiments/choose_next_pair/continuous_data.py#L59)
can be reused. The [score](../../../../experiments/choose_next_pair/cross_pair.py#L95),
[fit and data check](../../../../experiments/choose_next_pair/cross_pair.py#L268) count every
reading, even for reciprocal twins. Five complex values per link give ten real numbers for
the check. Independent noise on each component has standard deviation 0.0004445.

The report checked that earlier readings never changed, B and R retained A's observations
and the clean fields recovered after subtracting noise agreed for repeated links. This models
independent measurement errors. Common transmitter errors or receiver drift could change the result.
The 10° option changes only the starting layout. To reproduce the old merging rule, use the
recorded version of the code at commit b497480f7.

The detached run took 147 seconds with one CPU thread. It completed 48 A checks, 48 R fits,
48 B fits and 36 additional C fits. C shared the first B fit in each case. All 33 tests passed
after correcting a test expectation that overlooked one reciprocal twin. The maximum relative
[field check](../../../../results/active_sensing/2026-12-29_ordered_readings/checks.json) error was below 1.62e-13.
