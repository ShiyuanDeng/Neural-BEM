# Review of the results: adding frequencies from a circle

reviewer-fable, 29 December 2026. Reviewed: [results](results.md) (`3df2a6a40`), the
[runner](../../../../experiments/choose_next_pair/ladder_a.py) (`f99376e5a`) and the
[saved records](../../../../results/active_sensing/2026-12-29_add_frequencies_from_a_circle/).
The step before is [activity 16](../16_draw_all_six_shapes/results.md) and [its review](../16_draw_all_six_shapes/review.md),
whose proposal this run tested.

Checks, each with its saved output:

| Check | Script | Output | Fits |
|---|---|---|---|
| Recount, cheaper of two, saved stages | [review_check.py](review_check.py) | [txt](review_check.txt) | None |
| Single fits, 13 schedules on 14 rows | [review_check_probe.py](review_check_probe.py) | [txt](review_check_probe.txt), [table](review_check_probe_table.txt) | 938 stage fits |
| Stuck ends spaced evenly | [review_check_respace.py](review_check_respace.py) | [txt](review_check_respace.txt) | 5 continuations |

**Rows looked at with fits: 14 of 48**, fixed before any fit ran: every shape at draw 2, six pairs and at draw 3,
three pairs, plus two star rows that both finished searches miss (draw 3 at six pairs, draw 2 at four).
The other 34 rows are untouched. Truth scores and diagnoses only.

The fits were single chains, one at a time on one thread, 16 minutes in all. But there are 182 chains (13 schedules
on 14 rows), which is more than a handful. I state the count so it is judged with the findings.

## Verdict

1. **Every number recounts.** 12 of 30, 17 of 30, five gained and ten lost, only asymmetric recovered at six pairs.
2. **The coordinator's count is right**: 22 of 30 new rows, both probed rows, and the six-pair means. It is the two
   results put side by side, not new evidence. It fits the letter of TG-002. Calling it the method is the user's call.
3. **The cause has two parts, and the guess is half right.**
   - *The schedule.* Early stages fit one or two frequencies far below the noise, run the outline into corners, and
     the search is trapped there. This loses kite, peanut and circle.
   - *The start.* A C shape has no circle near it, so the ladder's start is far. A star's ten-number answer is a
     different shape, so all-at-once starts in the wrong valley.
   - Letting the outline orders grow with frequency does **not** fix it: 8 to 11 of 14.
4. **The maintained solver has a ready answer for the first part: stop a stage at the noise level.** Added to five
   schedules it gained 12 rows and lost 2. With it, the best single paths reach 12 of the 14 rows.
5. **No single path reached all 14.** From the circle the misses are both C shape rows. From the saved answer they
   are two star rows. The start still trades star against C shape.

## 1. Recount

| Statement | From the records | Holds |
|---|---|---|
| Ladder matches 12 of 30 new rows, all at once 17 | 12 and 17. The saved labels agree on all 30 | Yes |
| Five gained, ten lost | Gained: star at three pairs (both draws), asymmetric 2 at four and 3 at six, C shape 3 at four. Lost: five peanut, five C shape | Yes |
| Five paired failures became passes, ten passes became failures | 5 and 10 | Yes |
| Both probed rows match again | Yes, to the digits shown | Yes |
| By shape: peanut 1, star 2, asymmetric 7, C shape 2 | Same. By count: 5, 3, 2, 2 | Yes |
| Matches are the same answer, misses are far | Largest gap among matches 0.000013 in cost, 0.006% in outline. Smallest among misses 10.2 and 4.93% | Yes |
| 18 misses: 12 pass at 0.4 GHz, six after 0.6, two at the end; 14 at the speed floor | 12, 6, 2 and 14. None of the 12 matches at the floor | Yes |
| Only asymmetric recovered at six pairs | 13.49% to 3.63%, scores 1.656 and 1.055 inside 1.739 and 1.769. No shape under the plain line | Yes |
| Circle and kite all worse, none adopted | 16 of 16 worse, 0 adopted | Yes |
| Cost rule took 20, old rule 7. Stops 70, 152, 18 | Same | Yes |

All 48 ladder answers recomputed from their saved states agree to the last digit: misfit at both resolutions, area
error and unused score. The line for the unused readings, redone with 200,000 simulated draws for each six-pair ladder
answer, agrees within 0.003. The plan was committed at 21:19, the run started at 21:20:52, and the
[runner](../../../../experiments/choose_next_pair/ladder_a.py#L257) finishes every search before the first diagnosis.

## 2. Keeping the cheaper of the two finished searches

**The count holds.** Per row, keep the answer of 16 or of 17 with the lower misfit plus penalty.

| Check | Result |
|---|---|
| New rows matched | 22 of 30, at either resolution |
| Probed rows | 2 of 2 |
| Six-pair mean area error | C shape 2.51%, asymmetric 3.63%, peanut 4.29%, star 17.915% |
| Six-pair answers inside their own unused line | 7 of 8. Star draw 3 is outside (186 against 1.82) |
| Recovered by the plan's definition | C shape, asymmetric and peanut. Star is not: one draw outside, and 17.9% is above half of 32.2% |
| Mean area error on the 30 new rows | Saved 23.26%, 16 alone 13.82%, ladder alone 28.97%, cheaper of two 11.06%, fit from the right outline 4.37% |

**What it is worth.**

- **It is the union of the two results.** In all 22 rows that either search matches, the cheaper answer is the
  matching one. So 22 is 17 plus the five the ladder gained. In seven rows the two searches end at the same answer and
  there is nothing to choose.
- **It is sound in direction.** The cost is the fit's own target. No truth, no threshold, nothing tuned. Taking the
  lower of two ends of the same target cannot make the fit worse.
- **Its failures show without the truth.** Of the eight rows it does not match, six fail their own paired check: five
  star and C shape draw 2 at three pairs. The other two are peanut answers that pass, cost 3 to 5 units more and have
  about the same area error (4.00% against 5.43%, 3.56% against 3.65%). So 24 of 30 kept answers pass their own check.
- **It is a description of these 32 rows, not a forecast.** It was made after the results, and the ladder itself was
  designed on these rows. It also says nothing where both searches fail, which is most of star (5 of 7 new rows).
- **It needs the guard that both rules already have**: keep a saved answer that passes. Without it circle and kite get
  worse, 6.05% against 2.46%, since the cheaper wider answer beats the saved misfit in 16 of 16 rows.

**Is it compatible with TG-002?** By the letter, yes. The rule is "one start for every case" and no "grid-search
initializer" ([benchmark README](../../../../experiments/benchmark/README.md)). Both searches leave from the same
saved answer of the one centred start: 16 widens it, 17 keeps its centre, radius and material. There is no second
start and no grid. In sense it is still two tries with the better one kept, and the answer can come from either.
This investigation's own fitter already has that pattern
([`fit_next_many`](../../../../experiments/choose_next_pair/fitter.py#L307): a second search only when the first
fails its check, the trigger being the fit's own misfit). My advice: report it as "two searches from the same start,
the cheaper kept", marked as made after the results, and ask the user before it is called the method. A single
search that does both jobs would be better. Finding 3 shows what one needs and that none is in hand yet.

## 3. The cause

"Match" below is 17's own test: final cost within one unit of the cost reached from the right outline, at 48 and 96
nodes. "The floor" is the fit's rule that no point of the outline may be slower than 0.1 of the mean speed.

### What the saved stages show (all 48 rows, no fit)

The ladder ends above the right valley's cost in 30 of the 48 rows and matches in 18.

| After the first stages | 30 misses | 18 matches |
|---|---:|---:|
| First stage fits to under half a noise unit per value | 24 | 16 |
| At the floor after stage 1 or 2 | 21 | 6 |
| Material after stage 1 outside 14 to 18 (truth 16) | 12 | 2 |
| Area error after stage 1 larger than the starting circle's | 12 | 2 |
| A later stage in which every trial is refused | **22** | **0** |

So nearly every first stage fits its 6 to 12 values far below the noise, matched or not. What separates the two groups
is what follows: in 22 of the 30 misses the outline reaches the floor and from then on every proposed move is refused,
while the misfit of the added frequencies climbs into the thousands. In no match does that happen.

### What the maintained solver does here

In the terms of the [information chain](../../../../docs/reference/inverse_information_chain.md) all three are at
C12, where the policy picks the next stage and its stopping test. The band they set is B6's update band `M`.

| Guard | Code | Default path |
|---|---|---|
| **Warm-up.** The lowest frequency alone moves and scales a circle and fits the material, nothing else | [`RealOnlyPolicy.operations`](../../../../solvers/bem_inverse/real_only_policy.py#L116), band 1 | Yes, since 19 November 2026 |
| **Band by frequency.** A stage frees normal moves up to floor(3 × exterior wavenumber of its highest frequency) | [`_ladder_band`](../../../../solvers/bem_inverse/real_only_policy.py#L76) | Yes |
| **Noise stop.** With declared noise a stage ends once its loss is at most 1.1² of the expected noise loss | [`CumulativePolicy._config`](../../../../solvers/bem_inverse/policy.py#L120) | Yes, whenever noise is declared |

On the ring's five frequencies the band rule gives 2, 3, 5, 6, 7. The ring fit has none of the three.
[`ladder`](../../../../experiments/choose_next_pair/ladder_a.py#L62) frees all 28 numbers in every stage, and
[`continue_fit`](../../../../experiments/choose_next_pair/checked_fit.py#L166) stops only when no drop is predicted,
no step decreases, or at 120 steps. The noise line of 1.21 per value exists in the ring code
([`fitter.LINES`](../../../../experiments/choose_next_pair/fitter.py#L43)) but stops nothing.

One difference matters. The maintained band counts **normal moves**: harmonic 5 moves outline orders −4 and +6
together. The ring fit's numbers are the outline orders themselves.

### Single fits on 14 rows

Each schedule is one chain of stages with the run's own loop. Schedule A is 17 as run; it gives the saved answers
again on all 14 rows. "Stop" means every stage but the last ends once its misfit is at most 1.21 per value.
"Lower" is an answer more than one unit cheaper than the right valley's: it happens on kite at six pairs, where 28
numbers fit noise. "Area" is the mean area error with each row capped at 100%. "Star" is star rows reached, of 4.

| Schedule | Start | Match | Area | Star | Misses |
|---|---|---:|---:|---:|---|
| A. 17 as run: 28 numbers from 0.4 GHz on | Circle | 7 | 33.7% | 2 | Circle, kite, peanut, C shape at six; C shape at three; star 3 at six, star 2 at four |
| G. A with the stop | Circle | 9 | 23.4% | 2 | Kite at six (passes, 4.6% area); both C shape; star 3 at six, star 2 at four |
| D. Ten numbers on 0.4 GHz, then all 28 | Circle | 11 | 15.5% | 4 | Kite and peanut at six; C shape at three |
| M. D with the stop | Circle | 12 | 11.8% | 4 | Asymmetric at three; C shape at three |
| H. Circle on 0.4 GHz, then all 28 | Circle | 9, 1 lower | 14.5% | 4 | Circle and peanut at six; both C shape |
| **I. H with the stop** | Circle | **12** | 13.9% | 4 | Both C shape |
| B. Warm-up, then orders by size, band 2, 3, 5, 6, 7 | Circle | 8 | 19.0% | 0 | Peanut at six; all four star; C shape at three |
| C. B without the warm-up | Circle | 8 | 18.6% | 0 | Same six |
| J. Warm-up, then the maintained normal bands | Circle | 9, 1 lower | 17.2% | 1 | Star 2 and 3 at six, star 2 at four; C shape at three |
| K. J with the stop | Circle | 11 | 14.7% | 2 | Star 2 and 3 at six; C shape at three |
| E. A from the saved ten-number answer | Saved | 8 | 15.8% | 1 | Circle, kite, peanut at six; star 2 and 3 at six, star 2 at four |
| **L. E with the stop** | Saved | **11, 1 lower** | **6.6%** | 2 | Star 2 at six, star 3 at three |
| F. All frequencies at once, orders in steps | Saved | 9, 1 lower | 9.0% | 0 | All four star |

For scale on the same 14 rows: all at once (16) is at or below the right valley's cost on 10, area 12.2%, and misses
the four star rows. The fit from the right outline has 4.8%. Four rows match under every schedule: circle, kite and
peanut at three pairs and asymmetric at six.

### Why the ladder loses kite, peanut and circle

**Its early stages fit too little data with too much freedom, and the corners they draw trap the search.**

- **It is the stage, not the start.** Started *at* the saved kite answer, which passes and is 2.4% from the truth,
  the 28-number ladder (E) walks in its first stage to 61.5% area error and material 18.3, at the floor. From the
  third stage on nothing moves. Much the same happens from the saved peanut and circle answers.
- **Ten numbers on one frequency are still too many.** With ten numbers and 12 values at 0.4 GHz (D), kite goes to
  64.6% and material 18.1 at the floor, peanut to 25.3% at the floor. At low frequency a smaller body of stronger
  material gives nearly the same readings, and the fit slides along that trade.
- **A circle-only first stage alone moves the trouble on** (H): circle and peanut reach the floor in later stages
  and end short of the right valley's cost.
- **The noise stop is what helps.** Against the same schedule without it:

  | Pair | Gained | Lost |
  |---|---|---|
  | A to G | Circle and peanut at six | None |
  | D to M | Kite and peanut at six | Asymmetric at three |
  | H to I | Circle and peanut at six | None |
  | J to K | Star 2 at four | None |
  | E to L | Circle, kite, peanut at six; star 3 at six, star 2 at four | Star 3 at three |
  | All | **12** | **2** |

  On kite at six pairs the first stage of A takes 120 steps to 72.6% area error and material 21.5. With the stop it
  takes 5 steps and ends at 20.4% and material 16.0.
- **The stop has a weak spot: three pairs.** Both lost rows have three pairs. On star 3 at three pairs (L) stages 2
  to 4 end after 4, 9 and 6 steps on a shape 20% to 35% off; without the stop (E) stage 3 runs its 120 steps and
  finds the lobes. My reading, not tested: with three pairs a stage of one to three frequencies has 6 to 18 values
  for 28 numbers, so reaching the noise level says little about the shape.
- **The stop does nothing where a stage cannot reach the noise level.** C shape from its circle and star 3 at six
  under G run to the floor exactly as before.
- **The corners are real.** Spacing the points of a stuck outline evenly along its length, as the maintained solver
  does inside every trial, moves it by 2% to 32% and mostly leaves an outline the fit does not allow. Only 2 of 11
  stuck ends then continued to the right valley. So the stuck outlines are not smooth shapes with bunched points.

### Why the ladder loses C shape

**Its start.** The circle of a saved C shape answer is far from the data: its misfit at 0.4 GHz is 655 to 1,528 per
value over the eight C shape rows, against 1 to 365 for the other five shapes. A crescent has no circle near it.

- From the saved ten-number answer the same ladder matches on both C shape rows (E, L, F).
- From the circle, C shape at six pairs matches whenever the first freed stage has ten numbers (B, C, D, J, K, M) and
  fails when it has 28 (A, G, H, I).
- C shape draw 3 at three pairs matches from no circle start, 0 of 10 schedules. With a warm-up the material goes to
  the lower limit of 4.2 in two steps, where the body is nearly invisible, and nothing moves afterwards. Without one
  the outline sticks or blows up (area error 97% to 417%).

### Why all-at-once loses star

**It starts from the ten-number answer, and for a star that is a different shape.** A five-lobed outline has orders
−4, 1 and 6 only; the true one has −4 and +6 in equal parts, 6.25 mm each. The ten-number family has neither.

- The saved star answers are 32% to 41% from the truth in area, no nearer than their own circles (33% to 47%). They
  carry 14 to 21 mm in order +2 or −2, which a star does not have. All-at-once keeps it: 11 to 22 mm at its end.
- Searches from the saved star answer mostly stay there: all at once (16) 0 of 4 probed rows and 0 of 8 in all,
  orders in steps (F) 0 of 4, the ladder (E) 1 of 4, the ladder with the stop (L) 2 of 4.
- From the circle with a guarded first stage, star matches on **16 of 16** fits (D, H, I, M, four rows each). Two of
  these rows no finished search had reached: draw 3 at six pairs (2.44%) and draw 2 at four (3.21%).
- The plain ladder from the circle (A) gets 2 of 4. On the other two it is at the floor by its second stage.
- The floor alone is not the reason. The saved peanut answers are at the floor in 6 of 8 rows, as the star's are, and
  all-at-once still matches 4 of those 6.
- Not separated: no schedule ran all frequencies at once from the circle. So for star, "from the circle" and "one
  frequency at a time" are still one change.

### The guess: let the orders grow with frequency

**Wrong as stated, right in one part.**

- **Right:** the first stage must not have 28 numbers on one frequency. Cutting only that stage to ten numbers takes
  the ladder from 7 to 11 of 14.
- **Wrong:** growing the orders with frequency by the maintained rule. Read as outline orders by size (B, C) it gives
  8 of 14 and loses all four star rows, two of which the plain ladder had. It splits the star's pair: −4 is freed at
  0.8 GHz and +6 at 1.0 GHz.
- **Still wrong with the maintained normal bands** (J, K), which keep the pairs: 9 and 11 of 14, star 1 and 2 of 4.
  The star's harmonic is freed at 0.8 GHz, but the 0.6 GHz readings already show the lobes. A stage that cannot
  reach the noise level with the orders it has runs to the floor instead.

So of the maintained solver's three guards, the noise stop carries over, the warm-up helps only with it, and the
band rule does not carry over. In the maintained solver a trial outline is re-spaced and its moves are normal moves.
Here the numbers are raw orders and a half-freed shape draws corners.

### What is still open

**The start.** With the stop, the two cleanest single paths each lose one shape:

| Path | Matches | Loses | Keeps of 16's 10 rows | Adds |
|---|---:|---|---:|---|
| I. From the circle: circle on 0.4 GHz, then all 28, stop | 12 | Both C shape rows, at 38% and 100% area error | 8 | All four star rows |
| L. From the saved answer: all 28 from 0.4 GHz on, stop | 12 | Star 2 at six (13%), star 3 at three (20%) | 10 | Star 3 at six, star 2 at four |

Their union is 14 of 14, but that is two searches again. L is the smaller change and fails more gently: its two
misses are nearer the truth than the saved answers (32%), and both fail their own paired check.
These two were picked from 13 schedules on 14 rows, after seeing them. That is a guess to test, not a result.

## 4. What to correct in results.md

- "This test changed both the starting shape and the schedule, so it cannot separate their effects"
  ([line 60](results.md)): on 14 rows they now separate. C shape is the start. Kite, peanut and circle are the
  schedule.
- "It can fit the lowest frequency well and still lead the next stages away": it does, and the saved stages show how.
  In 22 of the 30 rows the ladder misses, a later stage refuses every trial. Worth one sentence.
- The title and the lead hold. Add that the ladder as run lacked the maintained solver's noise stop, and that with
  it two single paths matched 12 of 14 probed rows.

## 5. One next test

**Run the ladder with the noise stop on all 48 rows, in two arms that differ only in how they begin**: from the saved
ten-number answer (L), and from its circle with a first stage that moves only centre, radius and material (I).
Every stage but the last ends once its misfit is at most 1.21 per value. Same penalty, floor, checks, scoring and
cost test as 17. Each arm is judged alone.

- **Cost.** In the runner: a stop option and an option to hold numbers in a stage, about 40 lines and two tests. The
  run is 480 stage fits, under ten minutes on one thread. The fits from the right outline are 17's saved ones.
- **Report the 34 untouched rows on their own.** 21 of them are new rows of the four shapes. On those 21, all at once
  matches 11, the ladder as run 8, the cheaper of the two 15.
- **What would prove it wrong.**
  1. Neither arm matches more than 11 of the 21: the stop is not the fix, and the 14 rows misled.
  2. Arm L misses three or more untouched rows that all-at-once matches, or arm I three or more that the ladder as
     run matches: the stop costs more than the 14 rows showed. There it cost none of these.
  3. An untouched circle, kite, peanut or asymmetric row ends with every trial refused in either arm: the trap has
     another cause.
- **What would settle the path.** One arm alone reaches 15 of the 21 or more: that arm is the single search, and the
  cheaper-of-two count is not needed.
- **If each arm again loses only its own shape** (I the C shape, L the star), the start is the open question, and
  whether to keep two searches from one start goes to the user.

## What was checked

| Check | Result |
|---|---|
| Every count in the report | Finding 1 |
| All 48 ladder answers recomputed | Exact |
| Unused-readings line by simulation, eight answers | Within 0.003 |
| Plan before run, search before diagnosis | Yes |
| Cheaper of two: count, six pairs, variants, failures, controls | Finding 2 |
| All 240 saved stages: floor, material, refused trials | Finding 3 |
| 13 schedules on 14 rows, 938 stage fits | Finding 3 |
| Even spacing of 11 stuck ends | 2 of 11 recover |
| One fit of mine failed outright | C shape 3 at three pairs under B: a singular matrix in the trial search, which the runner does not catch. My script counts it as "no step". 17's own run had no failure |
| Not checked | The other 34 rows with any new schedule. Other noise levels. All frequencies at once from the circle. A start for C shape that is neither its circle nor the saved answer |
