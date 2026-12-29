# Independent noise removed the search warnings and the lead for joint placement

29 December 2026. [Plan](plan.md) · [Summary](../../../../results/active_sensing/2026-12-29_ordered_readings/summary.json) · [Fits and readings](../../../../results/active_sensing/2026-12-29_ordered_readings/fits/)

**Keep the paired placement rule as the reference.** On six shapes with two noise draws,
listening across pairs helped at the earlier counts. Once B and C had the same number of
readings and firings, choosing positions for joint gain gave higher mean area error at four,
five and six pairs. The warning count in C fell from 21 of 36 choices to zero.

Three connected pairs still lost to six ordinary pairs on every shape mean. At six pairs
the lowest mean error came from repeated paired readings, which required the most firings.

## Recovery at each count

All runs here start with 0° gaps. A is the original paired rule. B listens across pairs at A's
positions. C places pairs for joint gain. R repeats A's readings with fresh noise.
Entries show mean area error followed by mean absolute relative contrast error. Lower is better.

| Pairs | A paired | B cross at A | C joint | R repeat A |
|---|---:|---:|---:|---:|
| 3 | 18.91%, 3.39% | 16.52%, 2.49% | 16.52%, 2.49% | 13.82%, 1.28% |
| 4 | 18.92%, 3.62% | 14.05%, 1.23% | 14.45%, 2.17% | 19.04%, 3.13% |
| 5 | 15.54%, 2.38% | 13.20%, 1.94% | 14.18%, 2.55% | 15.16%, 2.32% |
| 6 | 13.19%, 1.86% | 13.31%, 2.08% | 14.05%, 3.19% | 12.86%, 1.89% |

Every arm passed the 95% data check in **4 of 12 fits** at each count. Only circle and kite passed.
All fits were valid. At six pairs, 10 A, 9 B, 10 C and 7 R fits were stationary. These are outcomes
of the given optimiser and shape family. They do not establish the best attainable recovery.

![Actual area errors and local information gains at A's fits](figures/recovery.png)

## How much did extra readings explain?

| Mean area comparison | Counts | First | Second | Shapes won by first |
|---|---|---:|---:|---:|
| B against A | 3–6 | 14.27% | 16.64% | 5/6 |
| R against A | 3–6 | 15.22% | 16.64% | 4/6 |
| B against R | 3–6 | 14.27% | 15.22% | 3/6 |
| C against B | 4–6 | 14.23% | 13.52% | 3/6 |

Repeating A recovered 1.42 of the 2.37 percentage points saved by B on average, about 60%.
This is a comparison of actual fits. The remaining 0.95 points depended heavily on asymmetric,
where B beat R by 7.35 points. Excluding that shape reverses their order. Only B against A and
R against A met the planned four-win and lower-mean rule among the four comparisons above.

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
6 distinct links and 3 firings against 6. Despite the extra readings, their area error was
16.52% against 13.19%. The largest disadvantage was on star, 46.11% against 32.23%.
At equal firings, three connected beat three paired (18.91%). At equal readings, three
connected lost to three repeated (13.82%), which used nine firings. Six ordinary pairs can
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
