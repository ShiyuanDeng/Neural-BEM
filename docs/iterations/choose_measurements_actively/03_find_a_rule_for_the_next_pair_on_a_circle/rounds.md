# Rounds: find a rule for the next sensor pair on a circle

One entry a round: what was tried, what happened, the cause, the one change that follows. Failed rounds stay in.
Plan: [`plan.md`](plan.md). Fits and the search for second states: [`fits.md`](fits.md) by `investigator-fits`.
Raw outputs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/`.

## Round 0, the practice check (26 December, 03:00 to 03:45 UTC)

**Tried.** Two start pairs `(0,18), (36,54)` (transmitters at 0 and 180 degrees, receiver 90 degrees on), 64 development shapes (seeds 0 to 63), 32 starts a shape, 5 frequencies, the fixed noise size. Pools counted two ways; the rules' scores set against `investigator-fits`' ceiling (each of 136 candidate pairs added, refitted, scored with the truth).

**What happened.**

1. **A mirror twin** (`investigator-fits`' finding, confirmed by the coordinator). A pair's data do not change when the body is mirrored in the line through the ring's centre and the middle of the pair: the mirror swaps transmitter and receiver. That line depends on `(i + j) mod 72` only. My two start pairs share it (18 and 90), so every shape had an exact second answer. Seed 0: the mirrored truth gives the two pairs' data to 6e-15, area ratio exactly 1, image distance 1.13.
2. **E2's test of "two answers" cannot see it.** After the two pairs, by the 1.3 area line 1 of 64 shapes had two answers; by image distance 0.5 or more, 63 of 64. No shape was without a passing state. The answer's area error had a median of 1.14 (a body in the wrong place counts 2); a fit started from the truth, 0.39.
3. **The ceiling says there is something to gain.** First 8 shapes, mirrored start, area error after one added pair: before 1.08; best pick 0.051; median pick 0.136; mean pick 0.191. The best pick is a pair 10 degrees wide in 5 of 8 shapes.
4. **The user's formula, triggered by the twin, did no better than a median pair there.** Area error at each rule's pick on the same 8 shapes: plain information gain 0.110; held version 0.140; the user's formula 0.160; raw gap 0.245; a truth-based linear pick 0.098. Rank correlation of any score with the ceiling's order: 0.2 to 0.36.
5. **Close pairs are the informative ones.** A truth-based linear look on 64 shapes: the best pair to add is 5 to 25 degrees wide in 59 of 64 shapes and sits on the body's side of the ring (median 28 degrees off its direction). The best single fixed pair reaches 0.77 to 0.87 of the per-shape best in predicted area error.
6. Speed: 33 starts of one shape take 0.45 s on the GPU alone. Shared by nine processes it was far slower.

**Corrected at 04:15 UTC: items 3 and 4 were mostly luck in the noise.** The "best pick" was the lowest of 136 noisy outcomes. `investigator-fits` scored the picks again on fresh noise (see round 1): the pair that is best on one noise draw is an average pair on the next. On 16 mirrored shapes the user's formula is +0.013 [-0.035, +0.068] from the median pick, information gain -0.030 [-0.063, +0.002] (`round0/rules_against_ceiling_two_wide.txt`); neither is a solid number, and the 64-shape run of the mirrored start replaces them.

**Faults of mine, kept here.**

- The first launch died at once: the fitter ran out of GPU memory at 2176 fits a call (folder `round0_rules_failed_memory`). `investigator-fits` fixed the cause at 03:25.
- The second launch ran at 512 fits a call and took 18 minutes for its second step. I stopped it at 03:31 to relaunch with the fixed fitter, believing that step was written. It was fitted but not yet written, so that step is lost (folder `round0_rules_stopped_after_first_step` holds the first step only). The relaunch is `round0_mirrored_start`.

**Cause.** For the formula's poor pick on the mirrored start: wrong target. Any pair with another mirror line removes the twin, so separating the twins as far as possible buys nothing; the pair that separates them most is a wide one, and the wide ones are the least informative about the outline. For the rare trigger by area: the test, not the formula; two pairs already fix the area (linear spread of log area 0.12) while the place and the outline are loose.

**The one change that follows.** The main start has no shared mirror line: `(0,2), (24,26)`. "Two answers" is judged by image distance, with the area ratio beside it. The mirrored start stays a separate case with its own table and is never pooled with the main one.

Evidence: `round0_rules_stopped_after_first_step/rows.jsonl` (counts after two pairs), `round0_rules_stopped_after_first_step/against_ceiling_two_wide.json`, `round0/` (ceiling and pools, `investigator-fits`), `checks/blind.json`.

## Round 1, the main start (26 December, 03:35 to 04:45 UTC)

**Tried.** Start `(0,2), (24,26)`: two close pairs, no shared mirror line. 64 development shapes (seeds 0 to 63), 32 starts, five frequencies, four added pairs. Eight arms on the same shapes, starts and noise: my fixed close order `fixed:close`, a random pair, information gain (all numbers, and aimed at the outline), the user's formula with its held and raw versions on the two ends of the valley around the answer, and a pick made with the truth's linear model. Beside it, by `investigator-fits`: the ceiling scored on fresh noise.

**What happened.** Mean area error (64 shapes; run `round1_main_start`, tables in its `tables.md`):

| Arm | n=3 | n=4 | n=5 | n=6 | mean over the added pairs | less `fixed:close` [95%] | image error, less `fixed:close` [95%] |
|---|---|---|---|---|---|---|---|
| `fixed:close` | 0.121 | 0.107 | 0.099 | 0.087 | 0.103 | | |
| a random pair | 0.163 | 0.146 | 0.116 | 0.093 | 0.130 | +0.026 [+0.015, +0.040] | +0.043 [+0.022, +0.075] |
| information gain | 0.138 | 0.098 | 0.082 | 0.075 | 0.098 | -0.005 [-0.019, +0.010] | -0.007 [-0.031, +0.026] |
| information gain aimed at the outline | 0.143 | 0.104 | 0.086 | 0.076 | 0.102 | -0.001 [-0.014, +0.012] | -0.002 [-0.023, +0.023] |
| the user's formula on the valley's two ends | 0.146 | 0.117 | 0.089 | 0.078 | 0.107 | +0.004 [-0.005, +0.013] | +0.003 [-0.010, +0.017] |
| its held version | 0.135 | 0.110 | 0.100 | 0.088 | 0.108 | +0.005 [-0.009, +0.022] | +0.009 [-0.014, +0.043] |
| the raw gap between the valley's two ends | 0.122 | 0.097 | 0.078 | 0.074 | 0.093 | -0.011 [-0.020, -0.001] | -0.018 [-0.033, -0.004] |
| a pick with the truth's linear model (no rule) | 0.142 | 0.085 | 0.067 | 0.062 | 0.089 | -0.014 [-0.024, -0.006] | -0.027 [-0.041, -0.015] |

1. **Two answers hardly exist here.** Pools of the fixed order with two passing states 0.5 or more apart in image: 5% of shapes after two pairs, then 9%, 6%, 5%, 2%. By the 1.3 area line: 3% and below. So the formula as written (two fitted rivals) has almost nothing to act on; its line above is the version on the valley's ends, which always has two states.
2. **The honest ceiling: most of round 0's "something to gain" was luck.** `investigator-fits` chose the best of 136 third pairs with the truth and scored it again on fresh noise (16 shapes, start noise fixed, six draws a candidate, twelve finalists with 24 draws). Area error after the third pair: an average candidate 0.139; the best single fixed pair 0.111; `(48,50)` 0.110; the best pair of each shape 0.078 to 0.087. One noise draw moves a shape's error by 0.066, more than the candidates' true means differ (0.050). So a per-shape pick of the third pair has about a fifth to win over one good fixed pair, and two thirds of the win over an average pair is "pick a good fixed pair". At the fifth pair the room is 13% by means (0.067 against 0.077). A close pair aimed at the fitted centre gets 0.116: no better than the fixed pair.
3. **No rule finds that fifth at the third pair.** Scored by the six-draw means (`round0/rules_against_ceiling_main.txt` and the recount by expected error): raw gap on the valley's ends 0.105, information gain aimed at the outline 0.104, the truth's linear model 0.105, information gain 0.119, the aimed close pair 0.125, the user's formula on the valley's ends 0.126, against 0.110 for `(48,50)`. None is separated from the fixed pair.
4. **Where the rules lose.** By quarter of the fit's own predicted area error after two pairs (lowest to highest), information gain less the fixed pair at n = 3: -0.006, -0.007, +0.028, +0.056. The rules pick close pairs on the body's side (median 30 degrees off its direction), which helps where the fit is already sure and hurts where it is not; there the third view from a new side is worth more.
5. **The limit is noise, not the search.** At n = 3 a fit started from the truth has the same error as the 32-start search (0.126 against 0.121), and the error follows the shape's relative noise (rank correlation +0.8). The fit's own predicted area error (linear model at the answer, no truth) follows the real error with rank correlation +0.89 at n = 3.
6. **My fixed order was a weak opponent from the fourth pair on.** `fixed:close` repeats its three directions from the opposite side. `layout-helper`'s kept order and free layouts are better there (its `layouts.md`); they are the opponents from here on. The gains of the raw gap and of the truth's linear model in the table are against the weak order.

**Faults of mine, kept here.** The run died twice in my scoring, not in the fits: an outline at a valley end crossed itself and the polygon overlay raised. Each time one fitted step was lost and the run waited in the GPU queue again (`--resume` now goes on after the last whole step; the overlap code repairs the outline or counts on a grid and never raises; a test covers it).

**Cause.** For the user's formula on the valley's ends: wrong target. It keeps only the part of the gap that the other nine numbers cannot absorb, which is one direction of doubt; the error is spread over several. For information gain: the shortcut is wrong where the fit is unsure (item 4), and the room is small (item 2). For the aimed close pair: nothing to gain at n = 3.

**The one change that follows.** The opponent becomes the helper's kept order and free layouts, on the same shapes. The rule that goes on is the raw gap between the valley's two ends; beside it, information gain taken as the mean over the answer and the two ends, since the cause found is "one state is not enough where the fit is unsure".

Evidence: `round1_main_start/` (rows, tables, `predicted.json`), `round0/honest_main.json`, `round0/expected_main_report.json`, `round0/expected_kept4_5_report.json`, `round0/rules_against_ceiling_main.txt`, `checks/blind_main_start.json`.

## Round 2 (26 December, from 04:45 UTC)

The coordinator's reading of round 1, kept: the raw gap's -0.011 is one of seven arms against a weak order; corrected for seven comparisons its interval is [-0.025, +0.003], and on the 41 never-stuck shapes it crosses zero. It is "not yet a gain". Round 2 tests it against the helper's free layouts, on shapes it was not picked on too.

### Part 1: the pick of the third pair, closed

**Tried.** Every rule's third-pair pick scored on `investigator-fits`' fair table (16 shapes, start noise fixed, each of 136 candidates refit on six fresh noise draws of the added pair). Then the strongest rule we could think of, run by `investigator-fits` (`plan.py`): plan by refits. Take a stand-in truth, simulate each candidate's data from it, refit, score against the stand-in, pick the candidate with the lowest mean error. Two versions: the stand-in is the fitted state alone; or the fitted state and up to 16 states of its valley that still fit the two start pairs.

**What happened.** Mean area error after the third pair (`round0/rules_against_expected_main.md`, `round0/plan_main_report.json`):

| Pick | area error | less the fixed pair `(48,50)` [95%] |
|---|---|---|
| an average candidate | 0.139 | |
| the fixed pair `(48,50)` | 0.110 | |
| the best single pair of the 16 shapes | 0.099 | |
| the best pair of each shape, with the truth | 0.078 to 0.087 | |
| information gain | 0.119 | +0.008 [-0.019, +0.042] |
| information gain aimed at the outline | 0.104 | -0.006 [-0.023, +0.011] |
| information gain, mean over the answer and the valley's ends | 0.115 | +0.005 [-0.024, +0.039] |
| the same, aimed at the outline | 0.106 | -0.004 [-0.020, +0.011] |
| the user's formula on the valley's ends | 0.126 | +0.016 [-0.009, +0.048] |
| its held version | 0.126 | +0.016 [-0.010, +0.046] |
| the raw gap between the valley's ends | 0.105 | -0.006 [-0.025, +0.016] |
| the user's formula as written (2 shapes with two answers) | 0.124 | +0.009 [-0.011, +0.030] |
| a close pair aimed at the fitted centre | 0.125 | +0.015 [-0.007, +0.041] |
| the truth's linear model | 0.105 | -0.005 [-0.023, +0.014] |
| plan by refits, stand-in = the fitted state | 0.134 | +0.024 [-0.006, +0.061] |
| plan by refits, stand-ins = the fitted state and its valley | 0.110 | +0.000 [-0.022, +0.030] |

1. No pick without the truth is below the fixed pair. The best ones (raw gap, outline information) equal the truth's linear model, and that model itself wins only 0.005 of the 0.02 to 0.03 that exist.
2. Plan by refits with the fitted state alone is as poor as an average pair (0.134): in its own simulation the answer is already right, so a pair that says nothing scores best. With the valley's states it ranks the candidates better than any linear score (rank correlation with the real table 0.41 against 0.19) and lands exactly on a good fixed pair. It costs 46,700 solves a shape, twelve full searches.
3. The averaging over the valley did not cure information gain's failure where the fit is unsure (0.115 against 0.119).

**Repeated on 40 shapes** (05:14 UTC, the fair table had grown; `round0/rules_against_expected_main.md`). The fixed pair `(48,50)` 0.141, an average candidate 0.172, the best pair of each shape 0.121 (named on half of the draws, scored on the others). At its pick, less the fixed pair: the raw gap on the valley's ends +0.001 [-0.011, +0.014]; information gain +0.010 [-0.006, +0.027]; the user's formula on the valley's ends +0.009 [-0.011, +0.029]; its held version +0.018 [+0.003, +0.035]; the aimed close pair +0.034 [+0.010, +0.063]; the truth's linear model -0.004 [-0.019, +0.012]. New there, each rule's score against the whole table (rank correlation over the 136 candidates, mean over shapes): information gain +0.46, the truth's linear model +0.48, the raw gap +0.36, the user's formula on the valley's ends +0.23, the aimed pair +0.11. So the scores do rank the candidates, and the picks sit in the better third (28 to 31% of the candidates are better than the pick, 24% for the truth's linear model). But one good fixed pair sits there too.

**On all 64 shapes of the fair table, with the shape's own part** (06:15 UTC). `investigator-fits` split the true differences between candidate pairs into what a pair is worth for every shape and what it is worth for this shape only (`fits.md` 4.3): at the third pair 23% is common and 77% the shape's own; a pair moves the error by 11% (common) and 20% (own), one noise draw by 30%. The fair ceiling on 64 shapes: the fixed pair `(48,50)` 0.131, the best single pair chosen on other shapes 0.136, the best pair of each shape 0.107 [0.083, 0.133] (gap -0.030 [-0.047, -0.017]). The rules on the same table (`round0/rules_against_expected_main.md`): at its pick, less the fixed pair: information gain +0.005 [-0.006, +0.017], its valley mean +0.003 [-0.008, +0.015], the raw gap -0.002 [-0.012, +0.007], the user's formula on the valley's ends +0.007 [-0.007, +0.021], the aimed pair +0.026 [+0.008, +0.049], the truth's linear model -0.009 [-0.020, +0.002]. Rank correlation of a rule's scores with the shape's own part of the table (the common part taken off): information gain +0.18 [+0.11, +0.24], its valley mean +0.18, the raw gap +0.16, the user's formula on the valley's ends +0.13, the truth's linear model +0.22 [+0.15, +0.28]. With the whole table: +0.50 for information gain and for the truth's linear model, against +0.41 for the plain mean ranking of the other shapes.

So the rules do see a little of the shape's own part, and nearly as much as the linear model at the truth does. The limit is not only the unknown state: even with the truth, the linear criterion predicts a shape's own ranking of pairs at +0.22.

**Cause.** After two pairs the fitted state, even with every state its data allow, is too far from the truth to name the shape's own best pair. What the states do tell (avoid the poor pairs) a fixed layout tells as well. The gain that exists at the third pair, 0.139 to 0.110, is the layout's.

### Part 2: when is a per-shape pick worth anything? A linear look

**Tried** (coordinator's question, `room.py`, no fits, reads the truth): 96 new shapes a setting; each candidate scored by the area error that the linear model at the truth predicts after adding it; the best pair of the shape against the best single fixed pair chosen on the other half of the shapes. Settings: noise 5%, 2%, 1%; centres up to 0.17 m from the ring's centre in place of 0.10 m; longer bodies (ellipse part 0.6 of the radius in place of 0.35); third and fifth pair.

**What happened** (`room/room.md`). Room for a per-shape pick, in percent of the fixed pair's error [95%]:

| Bodies | third pair: 5% noise | 2% | 1% | fifth pair: 5% noise | 2% | 1% |
|---|---|---|---|---|---|---|
| as now | 15 [12, 18] | 15 [11, 20] | 25 [20, 31] | 10 [8, 13] | 11 [8, 15] | 13 [9, 17] |
| further out | 25 [21, 30] | 21 [17, 25] | 23 [19, 28] | 13 [12, 16] | 14 [13, 16] | 17 [14, 20] |
| longer | 16 [13, 21] | 17 [14, 21] | 21 [17, 25] | 11 [9, 13] | 12 [9, 15] | 13 [9, 18] |
| further out and longer | 27 [22, 32] | 20 [17, 24] | 23 [18, 28] | 15 [12, 18] | 15 [13, 18] | 16 [13, 19] |

In 94 to 98% of the shapes the best pair is 10 or 20 degrees wide. Where fits exist the look agrees with them (as now, 5%: 15% here; 22% and 20% by fits at the third and fifth pair).

**Reading.** Lower noise, bodies further out and longer bodies do not open the room: it stays between a tenth and a quarter.

**The largest value checked by fits** (05:38 UTC, `investigator-fits`, `round0_further_out/expected_main_report.json`): bodies further out, third pair, 16 shapes, six draws and the refinement, as a separate case. An average candidate 0.144; `(48,50)` 0.109; the best single pair chosen on the other shapes 0.110; the best pair of each shape with the truth 0.086 [0.064, 0.112] (0.078 named and scored on all draws). Paired gap to the best single pair -0.024 [-0.037, -0.012]. So by fits the room further out is the same fifth as in the main setting (0.086 against 0.110 there, 0.087 against 0.111 here), not the quarter of the linear look. The pools there: no rival in 16 of 16; the search misses the truth's basin in 3 of 16. `layout-helper`'s layouts for that setting (`layouts_further_out.md`, `fixed_layouts_further_out.json`): a few stuck searches decided the mean at first; with a second search from a grid when no state passes (needed in 5% of the cases) three and four pairs on a half ring win, as its linear screen said (n = 4: 0.102 against 0.134, -0.032 [-0.051, -0.014]). So the best fixed layout does depend on where the bodies can be. Four seeds still end at misfits of 135 to 1124 there; a round in that setting would need a denser start grid.

**What follows.** The run of the rules in the further-out setting was planned only for a setting where the room is clearly larger. By fits it is not, so that run is not made. The room is about a fifth in every setting we could build near the user's shapes: this is one of the two pieces of evidence against the presumption that the next pair should depend on the shape.

### Part 3: the rules against the helper's free layouts, on the shapes of round 1 and on new shapes

**Tried.** The opponent is now `layout:free`: for each number of pairs the layout `layout-helper` chose on seeds 100 to 163 (run `round1_free_layouts`). Round 1's arms on seeds 0 to 63 against it; then, on seeds 200 to 263 that no rule was picked on, the raw gap on the valley's ends, plain information gain, and information gain as the mean over the answer and the valley's two ends (run `round2_new_shapes`). Start `(0,2), (24,26)`, four added pairs, 32 starts.

**What happened.** Mean area error over the added pairs, less `layout:free` [95%]:

| Arm | seeds 0 to 63 (free: 0.099) | seeds 200 to 263 (free: 0.127) |
|---|---|---|
| my fixed close order | +0.004 [-0.006, +0.014] | |
| a random pair | +0.030 [+0.015, +0.049] | |
| the user's formula on the valley's ends | +0.008 [+0.002, +0.014] | |
| the raw gap on the valley's ends | -0.007 [-0.013, -0.000] | +0.003 [-0.009, +0.018] |
| information gain | -0.001 [-0.010, +0.011] | -0.006 [-0.017, +0.010] |
| information gain, mean over the valley | -0.006 [-0.012, +0.001] | -0.011 [-0.018, -0.003] |
| the same, aimed at the outline | -0.002 [-0.011, +0.008] | -0.006 [-0.017, +0.006] |
| the truth's linear model (no rule) | -0.011 [-0.019, -0.003] | |

By number of pairs, mean area error (free layout / information gain / mean over the valley): seeds 0 to 63: n=3 0.115 / 0.138 / 0.130, n=4 0.112 / 0.098 / 0.092, n=5 0.091 / 0.082 / 0.079, n=6 0.080 / 0.075 / 0.073 (the valley mean on these seeds: run `round2_valley_mean`, 05:49 UTC; its image error is -0.013 [-0.023, -0.001] from the free layouts). Seeds 200 to 263: n=3 0.165 / 0.165 / 0.162, n=4 0.148 / 0.113 / 0.114, n=5 0.102 / 0.091 / 0.099, n=6 0.091 / 0.115 / 0.089.

1. **The raw gap is closed.** Its gain on seeds 0 to 63 was the pick among seven arms, as the coordinator said: on new shapes it is at +0.003.
2. **The user's formula on the valley's ends is above the free layouts** (+0.008 [+0.002, +0.014]).
3. **Information gain averaged over the valley is below the free layouts on the new shapes**, but it is one of four arms there. The pattern on both seed sets: the information rules lose or tie at the third pair and win at the fourth and fifth.
4. My fixed close order was not as weak as I wrote in round 1: on these shapes it is +0.004 from the free layouts.
5. The coordinator recounted the new-shapes rows and tried to explain the gain of the valley mean away. It holds when corrected for four arms ([-0.021, -0.001]) and with the answer from the bank starts only (-0.013 [-0.026, -0.001]); its picks are close pairs, 21 to 30 different ones a step, so it is not a missing wide pair. But nearly all of it sits at the fourth pair: by number of pairs -0.003, -0.034, -0.003, -0.002. So it may be one weak fixed fourth pair on these shapes and no adaptation; a swapped-picks control (each shape gets another shape's picks) is added to the next run to tell the two apart.

**Cause, as far as known.** The rule needs a fit that is already sure: after two pairs it is not (parts 1 and round 1 item 4), after three it is more so.

**The one change that follows.** Three fixed pairs first, then the rule for pairs 4 to 6, on 128 shapes no run has used (plan, round 2 fourth part).

Evidence: `round1_main_start/tables_against_free_layouts.md`, `round2_new_shapes/tables.md`, `round1_free_layouts/`.

### Part 4: three fixed pairs first, then the rule, on 128 shapes no run had used

**Tried.** The one change that part 3 pointed to: the rule starts later. Three fixed pairs `(0,2), (24,26), (48,50)`, then information gain as the mean over the answer and the valley's two ends chooses pairs 4, 5 and 6. Seeds 264 to 391, 32 starts. Opponent: the free layout of each count. The primary arm and its line were written in the plan before the run (below `layout:free` in mean area error over n = 4 to 6, paired 95% interval below zero).

**What happened** (run `round2_three_fixed_then_rule`, 06:03 UTC). Mean / median area error / share of shapes below 0.10:

| Arm | n=4 | n=5 | n=6 | mean over n = 4 to 6 | less the free layouts [95%] | image error, less the free layouts [95%] |
|---|---|---|---|---|---|---|
| free layout of each count | 0.126 / 0.091 / 0.56 | 0.112 / 0.071 / 0.64 | 0.101 / 0.064 / 0.63 | 0.113 | | |
| information gain, mean over the valley (primary) | 0.150 / 0.076 / 0.65 | 0.106 / 0.064 / 0.65 | 0.094 / 0.062 / 0.66 | 0.117 | +0.003 [-0.011, +0.021] | -0.005 [-0.025, +0.020] |
| information gain | 0.152 / 0.076 / 0.64 | 0.108 / 0.064 / 0.64 | 0.094 / 0.053 / 0.66 | 0.118 | +0.005 [-0.010, +0.022] | -0.002 [-0.023, +0.022] |
| the truth's linear model (no rule) | 0.121 / 0.072 / 0.62 | 0.097 / 0.063 / 0.67 | 0.086 / 0.058 / 0.70 | 0.101 | -0.012 [-0.018, -0.005] | -0.021 [-0.034, -0.008] |

With the answer from the bank starts only: the primary +0.002 [-0.011, +0.019], information gain +0.004 [-0.009, +0.020], the truth's linear model -0.005 [-0.014, +0.005].

1. **The primary fails its line.** The rule is level with the free layouts: +0.003 [-0.011, +0.021]. By the plan it does not go to a confirmation.
2. **By number of pairs:** +0.024 at the fourth pair, -0.006 at the fifth, -0.007 at the sixth. The gain at n = 4 that carried the result on seeds 200 to 263 is not there on new shapes; it was the one weak draw the coordinator pointed at.
3. **Where the fourth pair's loss comes from.** The rule's medians are better (0.076 against 0.091 at n = 4) and it is better in 60% of the shapes, but its picks leave the search stuck more often: 8 shapes against 3 at n = 4, and two of them (seeds 266, 363) end with no passing state and an area error of 1.5 and 1.8 above the fixed layout. Those two shapes are the whole +0.024. On the 115 shapes where neither arm is stuck or without a passing state: -0.001 [-0.014, +0.014] at n = 4, -0.008 [-0.023, +0.008] at n = 5, -0.009 [-0.020, +0.002] at n = 6.
4. **Diagnosis with the truth:** if every stuck search had found the end of the fit from the truth, the free layouts would give 0.128, 0.113, 0.101 and the rule 0.129, 0.107, 0.094: a difference of 0.004, about 4%.
5. **The pick with the truth's linear model wins 0.012 of 0.113** (a tenth; 13 to 15% at the fifth and sixth pair). That is the most a rule of this kind could reach, and the rule reaches less than half of it.

**Cause.** The same as before, now with three pairs known: the fitted state and its valley are not near enough to the truth for the linear model around them to name the shape's own best pair; where they are (later pairs), the room itself is a tenth of the error.

**What follows.** For the pick at five frequencies the answer is a fixed layout. The swapped-picks control still runs on these shapes (does the rule's better median come from the shape or from a better spread of pairs?). Open lines: the stop rule, one frequency where separate answers exist (round 3), the mirrored start, a fixed order with one wide pair (`layout-helper`).

Evidence: `round2_three_fixed_then_rule/` (rows, `tables.md`), `checks/blind_three_fixed.json` (same: true).

### Part 5: the swapped-picks control, and a fixed order with a wide pair

**Tried.** (1) The coordinator's control on the 128 shapes of part 4: each shape gets the pairs 4 to 6 that the rule picked for the shape 37 places further on; start pairs, noise, starts and the carried answer are the shape's own (run `round2_swapped_picks`). It tells adaptation from "a good spread of pairs". (2) `layout-helper`, by fits on seeds 100 to 163: the kept order with one wide pair (60, 90, 120 or 150 degrees) at the fourth or at the sixth place, because the greedy sequence with the truth picks wide pairs in half of the shapes after the third pair.

**What happened.** Mean / median area error / share below 0.10:

| Arm | n=4 | n=5 | n=6 | mean over n = 4 to 6 |
|---|---|---|---|---|
| free layout of each count | 0.126 / 0.091 / 0.56 | 0.112 / 0.071 / 0.64 | 0.101 / 0.064 / 0.63 | 0.113 |
| the rule's own picks | 0.150 / 0.076 / 0.65 | 0.106 / 0.064 / 0.65 | 0.094 / 0.062 / 0.66 | 0.117 |
| the rule's picks for another shape | 0.134 / 0.088 / 0.55 | 0.121 / 0.078 / 0.63 | 0.110 / 0.066 / 0.61 | 0.122 |

1. The rule's own picks less another shape's picks: -0.005 [-0.020, +0.012]; better in 64% of the shapes. At the fifth and sixth pair its own picks are 0.015 lower (0.106 against 0.121, 0.094 against 0.110); at the fourth the two shapes with failed searches turn it round.
2. Another shape's picks less the free layouts: +0.008 [-0.001, +0.019]. So the rule's picks are no better spread than the fixed layout; what the rule has over the fixed layout at the fifth and sixth pair comes from the shape.
3. Wide pairs (`layouts.md`): at the fourth place all four are worse (0.114 to 0.134 against 0.099 at n = 4, and still worse at n = 5 and 6). At the sixth place they tie (0.077 to 0.086 against 0.081; the best -0.003 [-0.013, +0.004]). No fixed order with a wide pair wins; `fixed_layouts.json` is unchanged.

**Reading.** The adaptation is real in kind and small in size, as `investigator-fits`' split of the fair table says: the rule's own picks beat its picks for another shape in most shapes, by about a tenth at the later pairs, and one failed search costs more than that. The confirmation on unopened shapes (plan, section "Confirmation") reads this in bands fixed beforehand, with the truth-free mend of failed searches on for every arm.

Evidence: `round2_swapped_picks/` (rows, `against_rule.md`), `layout-helper`'s `layouts.md`.

### Part 6: the search mend, on development shapes (no test: the line of part 4 stays failed)

**Tried.** What part 4 taught: a few failed searches eat the rule's small gain, and a pool without a passing state is seen without the truth. So a truth-free mend, the same for every arm: when no state of a pool passes, fit it again. Two versions on the nine shapes of seeds 264 to 391 that had such a pool: from a grid of 280 circle starts (`round2_search_mend`); and first from 32 starts round the pool's best end with all ten numbers free (`investigator-fits`' remedy from its stuck-search work), then from the grid if still nothing passes (`round2_search_mend_both`). Every other shape is unchanged by construction, so the mended table of the 128 shapes is the old rows with these nine replaced.

**What happened.**

| | grid only | round the best end, then the grid |
|---|---|---|
| pools without a passing state, free layouts (n = 4 to 6, nine shapes) | 4 -> 4 | 4 -> 3 |
| the same, the rule | 9 -> 7 | 9 -> 6 |
| the rule's area error on the nine shapes at n = 4 | 0.451 -> 0.077 | 0.451 -> 0.077 |
| the rule less the free layouts, 128 shapes, with the mend | -0.005 [-0.014, +0.006] | -0.005 [-0.014, +0.006] |
| by number of pairs | -0.003, -0.006, -0.007 | -0.002, -0.006, -0.007 |
| the truth's linear model less the free layouts | -0.012 [-0.018, -0.005] | -0.011 [-0.018, -0.005] |

The two heavy shapes of part 4 are freed by the grid at their three-pair start (2 of 2 pools then pass); later pools without a passing state mostly stay so (the fit from the truth does not pass there either, or the grid lands in the same place). The second version frees two pools more.

**Reading.** With failed searches mended the rule sits 0.005 below the free layouts on these 128 shapes, about 4%, interval across zero. That is the size the confirmation has to decide on 512 unopened shapes: "more precise", "as good for practice" (inside 0.01), or undecided. The mend frozen for it: round the best end, then the grid, for every arm.

Evidence: `round2_search_mend/`, `round2_search_mend_both/`.

### Part 7: another pair or stop (the user's second aim: the same precision with less)

**Tried.** One rule for the number of pairs, not for the pick. Go along the kept order (to 12 pairs) and stop a shape as soon as the fit's own predicted area error is below a line; that number reads no truth and followed the real error across shapes with a rank correlation of +0.89 (round 1). Opponent: the same count for every shape, at the same mean count; and the free layout of that count. The line is set on seeds 0 to 63 for a mean of 3, 4, 5, 6 and 8 pairs and tried unchanged on seeds 200 to 263. Run `round2_budget_curves` (128 shapes, `fixed:kept12`, 32 starts), `budget.py`.

**What happened.** The kept order by number of pairs, seeds 0 to 63, mean area error: 0.290, 0.121, 0.112, 0.092, 0.077, 0.078, 0.073, 0.065, 0.059, 0.057, 0.054 at 2 to 12 pairs (median 0.222 to 0.033).

| mean pairs (set on seeds 0 to 63) | on the other 64 shapes: mean pairs | area error: stop rule | same count for all | difference [95%] | share below 0.10: rule, same count |
|---|---|---|---|---|---|
| 3 | 3.1 | 0.241 | 0.180 | +0.061 [+0.016, +0.109] | 0.19, 0.44 |
| 4 | 4.3 | 0.185 | 0.138 | +0.048 [-0.012, +0.117] | 0.38, 0.59 |
| 5 | 5.5 | 0.135 | 0.104 | +0.031 [+0.001, +0.069] | 0.53, 0.72 |
| 6 | 6.6 | 0.109 | 0.095 | +0.015 [-0.007, +0.039] | 0.69, 0.72 |
| 8 | 8.6 | 0.080 | 0.084 | -0.003 [-0.012, +0.004] | 0.77, 0.77 |

On the shapes the lines were set on it is the same picture (+0.065, +0.013, +0.019, +0.014, -0.008).

1. **The stop rule loses at every mean count up to six and ties at eight.** It saves no pairs.
2. It also costs more computing: it refits after every pair (one pool of 3,350 solves a count), where a fixed layout of n pairs is fitted once.

**Cause.** The mean error is carried by shapes whose answer is wrong while its own linear model says it is sure; the rule stops exactly those early. And the error falls steeply with the first pairs for every shape, so an equal count is already near the best split of a budget.

**What follows.** Closed. For the run-time aim the result that stands is `investigator-fits`': a warm refit with the bank only when the warm fit's misfit is high costs a quarter of the solves for about a tenth more error (its `fits.md`), and 16 starts give the answer of 32 in 158 of 160 shapes.

Evidence: `round2_budget_curves/` (rows, `predicted.json`, `budget_tables.md`), `round1_main_start/budget.md` (the first try on counts 2 to 4: +0.030 [+0.005, +0.058] at a mean of 3 pairs).

### Part 8: the user's formula exactly as written, and two more arms, in the main setting

**Tried.** On the 64 shapes of round 1 (start `(0,2),(24,26)`, four added pairs, five frequencies), against the free layouts on the same shapes (run `round1_more_arms`, table `round1_main_start/with_more_arms.md`): (1) the user's formula as written: it acts only when the pool holds two passing states 0.5 or more apart in image, and takes the pair where they differ most (profiled gap); otherwise the next pair of the fixed close order; (2) a close pair aimed at the fitted centre, in a direction not yet seen; (3) the two-state mixture's information gain on the valley's ends.

**What happened.** Mean area error over the four added pairs, less the free layouts (0.099):

| Arm | difference [95%] | share of steps where two far-apart states existed |
|---|---|---|
| the user's formula as written, else the close order | +0.000 [-0.005, +0.005] | 7% |
| the user's formula on the valley's ends (always acts) | +0.008 [+0.002, +0.014] | 100% |
| close pair aimed at the fitted centre | +0.002 [-0.007, +0.015] | |
| mixture's information gain on the valley's ends | -0.006 [-0.013, +0.001] | 100% |
| the fixed close order alone | +0.004 [-0.006, +0.014] | |

**Reading.** In this setting the formula as written almost never acts: two answers far apart exist in 7% of the steps, and there its pick changes nothing that can be measured. Made to act always (on the two ends of the valley round the answer) it is a little worse than a fixed layout: the pair where two near states differ most is not the pair that tells most about the outline. The assumption that fails is the formula's first: that the data leave two separate answers. Round 3 looks at the one setting where they do (one frequency).

Evidence: `round1_more_arms/`, `round1_main_start/with_more_arms.md`.

## Round 3: one frequency, where two answers do exist (the user's formula where it can act)

**Tried.** The one setting `investigator-fits` found with real rivals: 1.2 GHz alone. Start: six pairs of a fixed order that mixes wide and close pairs (`mixed12`); then six added pairs, 64 shapes (seeds 0 to 63). First fit from a dense grid of starts, the eight best separate states carried on, so a rival stays in the pool until the data refuse it. Opponent: the same mixed order (the close-only order would lose to anything that picks a wide pair). Arms: the user's formula exactly as written (it acts when the pool holds two passing states 0.5 or more apart in image, else the fixed order), its two variants (held, raw gap), information gain, the mixture's information gain when two answers exist, three committee rules, a random pair, the truth's linear model. Run `round3_one_frequency`, table `round3_one_frequency/report.md`. A changed setting: never pooled with the five-frequency rounds.

**What happened.** Two answers far apart in image exist in 84% of the shapes after the six start pairs (five frequencies: 3 to 9%). The fixed mixed order alone: 45%, 19%, 12%, 8%, 6%, 8% after pairs 7 to 12. Mean area error over the six added pairs, less the fixed mixed order (0.201):

| Arm | difference [95%] | steps where it acted |
|---|---|---|
| close pairs only (fixed) | +0.223 [+0.101, +0.346] | |
| random pair | +0.046 [-0.032, +0.121] | |
| **the user's formula as written** | **+0.004 [-0.037, +0.043]** | 27% (104 of 384; in 54 of 64 shapes) |
| held version of the formula | -0.023 [-0.075, +0.021] | 26% |
| raw gap between the two answers | -0.017 [-0.068, +0.026] | 26% |
| information gain | -0.021 [-0.080, +0.037] | every step |
| mixture's information gain, else information gain | -0.033 [-0.086, +0.018] | 28% |
| committee rules (three) | +0.024, -0.016, -0.006 | 25 to 27% |
| the truth's linear model (reads the truth) | -0.011 [-0.077, +0.049] | |

1. **No rule is separated from the fixed mixed order**, the user's formula included. The intervals are five times wider than at five frequencies: the error here is carried by wrong answers of 1 or more.
2. At the first step, on the 54 shapes where the formula acted: its pick leaves a rival in 43% of them, the fixed pair in 54%. So it does what it was made for. But the area error one pair later is not lower: +0.015 [-0.226, +0.255] (held version -0.127 [-0.329, +0.067]).
3. Only 36% of the answers after six pairs lie in the truth's basin, and in 26 of 64 shapes the whole pool misses it (a dense grid of starts; 128 starts raise it, `fits.md`). One more pair of any mixed kind brings the answer there in 59 to 72%.
4. Information gain is better at the later pairs: over pairs 10 to 12 it is -0.046 [-0.113, -0.005] and its answer lies in the truth's basin in 97% of the shapes at 12 pairs against 84%. This cut was made after seeing the table: a lead, not a result.
5. A wide pair matters here: the close-only order is twice as bad, and the formula's picks are over 90 degrees wide in 56% of its steps.

**Cause.** The formula assumes the two answers it compares are the truth and one rival. At one frequency the pool mostly holds several wrong states, and the answer itself is wrong in two of three shapes; the pair where two wrong states differ most removes one of them, not the error. And any wide pair removes rivals almost as fast (54% against 43% left). So even where two answers exist, "tell the two apart" is not the bottleneck: finding the truth's basin is.

**What follows.** The formula is closed for this job: in the main setting it almost never acts (round 2 part 8), and here it acts and gains nothing measurable on 64 shapes. What stays open and outside this job: information gain at one frequency with a better search (lead 4).

Evidence: `round3_one_frequency/` (rows, `report.md`).

## Dry run of the confirmation's own commands (development shapes; a reading, no line)

**Tried.** `confirm.sh` exactly as frozen, on development seeds 392 to 519 (128 shapes no run had used): three fixed pairs, then pairs 4 to 6; arms free layouts, the rule (`information@valley`), its picks for another shape, random pairs; 32 bank starts at the first fit, then 16 and the carried answer; the mend on (32 starts round the best end, then the grid, when no state passes). Runs `dry_confirm_a`, `dry_confirm_b` and their `_swapped`; report `dry_confirm_a/confirmation.md`. Purpose: the run's time and a test of the whole path to the report.

**What happened.** Mean area error by number of pairs and over n = 4 to 6:

| Arm | n=4 | n=5 | n=6 | mean | less the free layouts [95%] |
|---|---|---|---|---|---|
| free layout of each count | 0.119 | 0.104 | 0.099 | 0.107 | |
| the rule | 0.116 | 0.104 | 0.091 | 0.104 | -0.004 [-0.012, +0.005] |
| the rule's picks for another shape | 0.128 | 0.108 | 0.095 | 0.110 | +0.003 [-0.007, +0.013] |
| random pairs | 0.141 | 0.139 | 0.129 | 0.136 | +0.029 [+0.016, +0.043] |

The rule less its picks for another shape: -0.007 [-0.016, +0.004], better in 64% of the shapes. The rule better than the free layouts in 61% of the shapes. The mend was called in 0 to 2 pools of 128 a count. Two answers far apart in image: 1% of the pools at three pairs, 2 to 8% later. By the confirmation's bands this reading would be "undecided" (the lower end is at -0.012).

**Time.** A half of 64 shapes took 232 to 382 s, its swapped picks 109 to 123 s, with another job on the card. So the 512 shapes need about 35 to 40 minutes on two slots, tables included.

**Reading.** The third set of unused development shapes gives the same picture as the mended 128 of part 6: the rule about 0.004 to 0.005 below the fixed layouts (3 to 4%), not separated from zero on 128 shapes; adapting to the shape is worth about 0.006. The confirmation on 512 shapes can decide between "more precise" and "as good for practice".

Evidence: `dry_confirm_a/`, `dry_confirm_b/`, `dry_confirm_a_swapped/`, `dry_confirm_b_swapped/`, `dry_confirm.log`.

## The mirrored start again, on 64 shapes (the solid number round 0 owed)

**Tried.** Round 0's start `(0,18), (36,54)`, whose two pairs share a mirror line, on 64 shapes (seeds 0 to 63), two added pairs, 32 starts, nine arms. Run `round0_mirrored_gpu` (the first relaunch `round0_mirrored_start` died in my overlap code; two tries on the CPU were far too slow, their parts are in `round0_mirrored_cpu`). A separate case, never pooled with the main start. The fixed order here (`fixed:even`) is my own, not a searched layout.

**What happened.** After the two start pairs 94% of the shapes have two answers far apart in image; 56 of the 60 rivals are the exact mirror twin. Mean area error over the two added pairs, less the fixed order (0.191; 1.115 before any added pair):

| Arm | n=3 | n=4 | difference [95%] | steps where it acted |
|---|---|---|---|---|
| fixed order | 0.199 | 0.182 | | |
| random pair | 0.266 | 0.191 | +0.038 [+0.003, +0.076] | |
| farthest pair | 0.367 | 0.171 | +0.078 [+0.027, +0.133] | |
| **the user's formula as written** | 0.224 | 0.167 | **+0.005 [-0.024, +0.034]** | 55% |
| its held version | 0.202 | 0.162 | -0.009 [-0.031, +0.012] | 52% |
| raw gap between the two answers | 0.228 | 0.156 | +0.001 [-0.024, +0.024] | 55% |
| information gain | 0.201 | 0.110 | -0.035 [-0.068, -0.001] | every step |
| information gain aimed at the outline | 0.188 | 0.114 | -0.040 [-0.065, -0.017] | every step |
| the truth's linear model (reads the truth) | 0.183 | 0.104 | -0.047 [-0.072, -0.024] | |

1. Here the formula has what it asks for: two answers in nearly every shape, and it acts at the first step almost always. It gains nothing over a fixed third pair. Any pair with another mirror line removes the twin (16% of the shapes keep a far-apart rival after the fixed third pair), so the pair that separates the twins most buys nothing more.
2. Information gain is better than this fixed order, and nearly as good as the truth's linear model. But the order was not searched: `layout-helper` found better third pairs from this start, and the comparison that counts for a claim is against the best fixed layout, as in round 2.

**Reading.** The mirror twin is the cleanest case of "two answers", and it is removed by geometry, not by a rule: do not let the pairs share a mirror line. The formula's first assumption holds here and its second fails: telling the two apart is easy, and it is not what limits the error.

The eight CPU workers of the same run were stopped by me at 07:24 UTC, after the run on the card had delivered the whole table; they were duplicates. Their partial rows stay in `round0_mirrored_cpu/`.

Evidence: `round0_mirrored_gpu/` (rows, `report.md`).

## The confirmation: 512 unopened shapes (26 December, 07:18 to 07:45 UTC)

**Tried.** The frozen run (plan, "Confirmation", freeze commit edc3ff075, conditions of "Before the launch"): seeds 1000 to 1511, opened once; three fixed pairs `(0,2), (24,26), (48,50)`, then pairs 4 to 6; arms: the free fixed layout of each count, the rule (`information@valley`), the rule's picks for another shape, random pairs; 32 bank starts at the first fit, then 16 and the carried answer; the mend when no state passes. One launch, no resume. Runs `confirm_a`, `confirm_b`, `confirm_a_swapped`, `confirm_b_swapped`; frozen report `confirm_a/confirmation.md`; checks `confirm_a/confirm_check.md`.

**Completeness, read first.** 8,192 unique rows of 8,192 (512 seeds x 4 arms x counts 3 to 6), none missing or doubled, exit 0 of all four runs. The coordinator recounted the rows: the same.

**What happened.**

| Arm | n=3 | n=4 | n=5 | n=6 | mean over n = 4 to 6 | less the free layouts [95%] |
|---|---|---|---|---|---|---|
| free fixed layout of each count | 0.145 | 0.125 | 0.097 | 0.088 | 0.1036 | |
| **the rule** | 0.145 | 0.112 | 0.089 | 0.082 | 0.0942 | **-0.0094 [-0.0144, -0.0046]** |
| the rule's picks for another shape | 0.145 | 0.120 | 0.106 | 0.096 | 0.1074 | +0.0038 [-0.0015, +0.0092] |
| random pairs | 0.145 | 0.128 | 0.118 | 0.111 | 0.1191 | +0.0155 [+0.0103, +0.0208] |

**Primary, by the bands fixed beforehand: the rule is more precise** (interval wholly below zero). It is not "as good for practice" in the band's sense: the lower end is past -0.01. Size: 9% lower area error.

Second read-outs, named as such:

- With the values as they are (no cut at 2): -0.0155 [-0.0330, -0.0049], the same reading. No answer missing; cut values: 2 of the free layouts (largest 11.4), 1 of the rule.
- Image error: -0.0149 [-0.0228, -0.0064]. With the answer from the bank starts only (16 starts at the later counts): -0.0086 [-0.0190, +0.0016], which touches zero.
- The rule is better in 65.8% of the shapes; median of the paired differences -0.0059; medians over shapes 0.0585 against 0.0679.
- The rule less its own picks given to another shape: -0.0132 [-0.0189, -0.0074], better in 68.4% of the shapes. So the gain comes from the shape, not from a good spread.
- The free layouts less random pairs: -0.0155 [-0.0208, -0.0103] (13%); the rule less random pairs: -0.0249 [-0.0306, -0.0195] (21%).
- By number of pairs: -0.0138 [-0.0201, -0.0079], -0.0085 [-0.0179, -0.0008], -0.0059 [-0.0116, +0.0002]: the gain shrinks as pairs are added, and six pairs alone touch zero.
- Two answers (the answer and another passing state 0.5 or more apart in image): 0.8% of the pools at three pairs (upper 95% limit 2.0%); 5.7%, 6.8%, 5.1% at four to six pairs of the free layouts (upper limits 8.0%, 9.4%, 7.4%); 58 of 512 shapes at any count (11.3%, upper limit 14.4%). For these layouts and five frequencies only.
- The mend was called in 10 to 16 of 2,048 pools an arm; 2 to 13 stayed without a passing state.
- What the rule picks: a pair 10 degrees wide in 92 to 97% of its picks, at 42 to 47 different places over the shapes. It chooses where on the ring the next close pair goes.
- Work a shape: 8,722 solves for the fits at three to six pairs (3,578 at the first fit, about 1,700 at each later one) and 0.17 s to score a pick; a fixed layout of six pairs fitted once needs about 3,500.

Checks after the result (the coordinator's, from the rows; mine agree): seeds 1000 to 1255 alone -0.0079 [-0.0128, -0.0028], seeds 1256 to 1511 alone -0.0109 [-0.0194, -0.0028]; without the 5 largest gains and the 5 largest losses -0.0089 [-0.0117, -0.0060]; without the 5 largest gains only -0.0062 [-0.0099, -0.0023].

A reading made after the fact, not a test: the rule at five pairs (0.089) is as precise as the free layout at six (0.088): +0.0013 [-0.0046, +0.0074]. At four against five it is not (+0.0142 [+0.0029, +0.0255]).

**Reading.** On shapes it was never tuned on, the rule is more precise than the best fixed layouts found, by 9%, and the gain is the shape's own (its picks lose it on another shape). It is small, it shrinks with the number of pairs, and it costs a fit after every pair. It followed a failed development test (part 4), after a mend of failed searches that every arm shares (part 6); the three development readings before it were +0.003, -0.005 (mended) and -0.004, none separated from zero on 128 shapes.

Evidence: `confirm_a/`, `confirm_b/`, `confirm_a_swapped/`, `confirm_b_swapped/`, `confirm.log`, `checks/blind_full_freeze.json`.

## Corrections after the review of the report (26 December, 07:55 UTC; no number changes)

- **"The two ends of the valley"**, as this log calls them from round 1 on, are two states estimated from a linear model round the fitted answer (`rules.valley_ends`): the answer moved both ways along the direction in which the map changes most for the least rise of the linearised misfit, by a step set from the 95% line, with a least size, and halved when the state is not an allowed shape. They are never refitted or checked to fit the data, and 6 of the confirmation's 1,536 picks start from an answer that itself does not pass. `investigator-fits`' valley walk (`valley.py`) is a different thing and is not used by the rule. Found by `reviewer-codex`.
- "Two answers exist in x% of the pools" means throughout: our search found the answer and another passing state 0.5 or more apart in image. On the mirrored start every shape has a twin by geometry; the search found a far-apart rival in 60 of 64 shapes, 56 of them the twin.
- The cost of a fixed layout fitted once (about 3,500 solves) is an estimate from the first fits; in the confirmation the fixed layouts were fitted at every count too (8,732 solves against the rule's 8,722). "About 2.5 times the solves" is a projection.
- The rule at five pairs and the fixed layout at six had similar observed errors; no saving of pairs is claimed.
- Data and fit come from separate forward solvers for the same physics (`modal_muller` and `model.py`, agreeing to 1e-8; the scene code is common). Every true shape lies inside the fitted family; real shapes may fall outside it.
