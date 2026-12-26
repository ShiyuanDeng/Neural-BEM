# Fits: the fast fitter, second states and the ceiling

Written by `investigator-fits`, 26 December 2026. Plan: [`plan.md`](plan.md). Rounds and rules: `rounds.md` (by `investigator-pairs`).
Code: `experiments/choose_next_pair/`: `model.py`, `fitter.py`, `valley.py` (the fitter and the valley); `round0.py`, `expected.py`, `shares.py`, `greedy.py`, `plan.py` (pools, ceilings, the plan rule);
`poorer.py`, `stuck.py` (poorer data, stuck searches); `warm.py`, `starts.py`, `carry.py` (cheaper searches); `further.py`, `figure_fits.py`, `test_fits.py`, `gpu_slot.sh`, `queue_fits.sh`.
The comparison of rules and the confirmation run are in [`results.md`](results.md), by `investigator-pairs`.
Raw outputs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/` (`fitter/`, `round0/`, `round0_further_out/`).

## In short

1. **Fitter.** A batched fit on the card does one full 32-start search of a shape in 0.45 s (10.6 s on one CPU thread). Its fields agree with the data route to 2e-12 noise sizes.
2. **Mirror twin.** Pairs with the same i + j share a mirror line; a layout that shares one cannot tell the body from its mirror image. Area cannot see it; the image can.
3. **Two rival states are rare here.** Without a shared mirror line: 3 of 160 shapes. With five frequencies the doubt is one wide valley (image spread 0.66 at two pairs), not two answers.
   Separate rivals appear only when the low frequencies are left out (1.2 GHz alone: 14 of 32 shapes with six pairs).
4. **The ceiling.** On one noise draw the best next pair looked 68% better than an average one. That was luck: on new noise the same pick is an average pair.
   Scored fairly, a pick that knew the truth wins about a fifth over one good fixed pair, at the third pair and at the fifth alike.
   Planning by refits does not reach it: with the fitted state, its valley or draws from the data as stand-in truths, the pick ends at the fixed pair (4% under it at the fifth pair on 64 shapes, -10 to +3), at 12 to 20 times the cost of a search.
   The rule confirmed by `investigator-pairs` (information gain averaged over the answer and two states a linear step away from it, `results.md`) wins 9% on 512 unopened shapes.
   Over a sequence it does not add up to more: with the truth, a per-shape sequence ends a quarter lower at six pairs (64 shapes), and five pairs do what the fixed order does with six.
5. **The best pair is the shape's own, but the effect is small.** Four fifths of the true differences between candidate pairs belong to the shape; for a given shape a pair moves the error by about a fifth, less than one noise draw does.
   Where the choice matters most in the mean (1.2 GHz alone, after six close pairs: 0.105 against 0.28 for an average pair) a fixed wide pair already takes it.
6. **Run time.** After the first fit of a shape, 8 to 16 starts and the carried answer do what 32 starts do, at a quarter to a half of the solves. The first fit needs all 32.
   One fit from the last answer alone is not enough; with the full search only when its M lies above the median of its chi-square it costs a quarter and loses about a tenth.
7. **Stuck searches.** With five frequencies the 32-start search misses the truth's basin in 11 of 64 shapes; more starts free none, an ellipse stage frees 9 (and loses 3).

![Three kinds of doubt: a mirror twin, one wide valley, separate rivals](figures/fits_three_kinds_of_doubt.png)

The three kinds of doubt met in round 0 (points 2 and 3), drawn from saved fits by `experiments/choose_next_pair/figure_fits.py`. Every drawn state passes the 95% line of its data.

## 1. The fit-side model

`model.py` solves the same physics as the data route by other means.
The data come from `modal_muller` (Fourier-Galerkin, no nodes). The model is a nodal Müller system with Kress's log rule on 48 nodes, written anew for a batch in torch.
In the terms of `docs/reference/inverse_information_chain.md` it is A1 to A4 and B7 again for a batch. It is not on the project's default path.

| Check | Result |
|---|---|
| Disc against the exact series | 1e-14 of the largest field |
| Clean tables of seeds 0 to 7 against the data route | 2e-12 noise sizes |
| Jacobian against the data route's | 1e-14; permittivity column 4e-10 (theirs is a difference) |
| 48 against 96 nodes, 64 development truths | 1e-11 (fields), 3e-11 (Jacobian) |
| GPU against CPU | 1e-14 |

- One factorisation a frequency gives the whole 72 x 72 table.
- The Jacobian in the 9 outline numbers needs no further solve (reciprocity). The permittivity column is one more back-substitution.
- GPU Bessel functions are the project's port of SciPy's Cephes routines, not `torch.special`.

**A trap found on the way.** torch's LU on the CPU is silently wrong here with more than one thread once a matrix has about 150 rows (torch 2.8 with MKL; garbage pivots, no error).
The model factorises on one thread and checks every solve by its residual. `test_fits.py` holds the case.

## 2. Run time, CPU against GPU

Source: `fitter/model_timing.json`, `fitter/one_case_timing.json`. Each GPU number was taken alone on the card.

| Job | CPU, one thread | GPU (RTX 5090) |
|---|---|---|
| One fit step, 3 pairs with Jacobian | 90 states a second under load, 300 with the CPU free | 15,000 states a second, batch of 256 or more |
| Whole table with Jacobian | 7 states a second (the data route does 14) | 1,170 states a second, batch of 64 |
| One full case: 32 starts on the main start, 3,237 solves | 10.6 s (5.6 s on 8 threads) | 0.45 s in a batch of 4 cases |

- The GPU pays: one card does the work of about 40 free CPU threads. It needs batches; a batch of one is no faster than the CPU.
- GPU memory: about 6 MB a state in the solve. torch's batched `eigh` on the GPU took 6 MB a fit and filled the card; the eigenvalues are now taken on the CPU, once a fit.
- When several processes share the card each is slower by its share. One queue (`gpu_slot.sh`, two slots) is in force since 03:36 UTC.

## 3. The fitter

`fitter.fit_many(jobs)` fits every start of every job in one batch. A job is (pairs, data, noise size, starts) and optional held rows.
It is damped Gauss-Newton on the 10 numbers of family C, the loop of `quantify_shape_uncertainty.refit.minimise` for a batch.
It reads the job's own pairs only: no truth, no unmeasured pair.

| Choice | Value | Why |
|---|---|---|
| Stages | circle first, then all 10 numbers free | without it 28 of 512 ends passed, with it 233 (16 seeds, 3 pairs) |
| Permittivity | kept inside 4.2 to 16, held on a limit while the slope pushes out | the user's "assume contrast<4" |
| No cusp | a trial outline with a point slower than 0.1 of the mean speed is refused | fields lose accuracy there; the slowest of 300 truths is 0.165 |
| Limits | 120 accepted steps, 300 trials | the longest of 102 converged fits took 63 steps |
| End check | M and the predicted drop again at 96 nodes | `passes`: valid and both M under E2's p95 line; `stationary`: both drops at most 1e-6 |

`fitter.fit_next` is the cheap refit after a new pair (section 6): one fit from the last answer, and the starts only when that fit's M is above the median of its chi-square.

What it favours: bodies the family holds. All frequencies enter at once, with no ladder. It has nothing for another topology.
It is not the project's default method (`modal_muller` + `slider`).

**Why fits stop without a minimum** (16 seeds, 3 wide pairs, 512 fits): 102 converged; 132 ran to the step limit, 107 of them with the permittivity on its limit and a poor fit; 278 found no lower step.
Of those 278, most sat at the edge of the allowed outlines (cusp limit, crossing, reach), where the valley leaves the allowed set.
A smaller part sat at outlines that 48 nodes resolve badly (M moved by up to 0.4% at 96 nodes).

## 4. Round 0: what the fits showed

All on development shapes (seeds 0 to 63), 32 starts a shape, 5% noise. Sources: `round0/report.json`, `round0/honest_main.json`,
`round0/expected_main_report.json`, `round0/stuck_main_*.json`. The scores read the truth; no fit and no choice does.

### 4.1 The mirror twin

A pair's data do not change when the body is mirrored in the line through the ring's centre at the mean angle of its two antennas.
That is reciprocity, so it is exact. Pairs with the same i + j (modulo 72) share that line.
So a layout whose pairs all share one line cannot tell the body from its mirror image: same area, another place.

- Checked on seed 0 with (0,18),(36,54): the mirrored truth fits the clean data to 6e-15; the two maps are 1.13 apart in image distance.
- Area alone cannot see it. Two answers are therefore judged by image distance (0.5 for now), with the area ratio beside it.
- The main start (0,2),(24,26) has no shared line. The mirrored start (0,18),(36,54) is kept as a separate case.

### 4.2 How often two states survive

Two answers = two passing ends at least 0.5 apart in image distance (in brackets: areas 1.3 times apart).

| Start layout | Shapes | A passing end | Two answers | Search missed the truth's basin | Median area error (fit from the truth) |
|---|---|---|---|---|---|
| main (0,2),(24,26) | 64 | 62 | 3 (2) | 11 | 0.22 (0.15) |
| mirrored (0,18),(36,54) | 48 | 48 | 45 (1) | 7 | 1.15 (0.40) |
| (0,24),(36,60), also mirrored | 48 | 46 | 39 (4) | 7 | 1.09 (0.51) |
| three wide pairs (0,24),(24,48),(0,48) | 48 | 48 | 0 (0) | 1 | 0.24 (0.22) |
| three close pairs (0,3),(24,27),(48,51) | 48 | 48 | 0 (0) | 1 | 0.10 (0.10) |

- With a shared mirror line there are two answers in 84 of 96 shapes, and it is the twin. Without one: 3 of 160.
- Three close pairs a third of the ring apart give less than half the area error of three wide pairs (0.10 against 0.24).
- So on a start without a shared line, "two rival states" is rare. What is left is one valley (section 5).

### 4.3 The ceiling: what the best possible next pair is worth

Each of 136 candidate pairs is added to the start in turn and the shape is refitted. Candidates: the 66 pairs of the 30 degree grid and the 72 pairs 10 or 20 degrees wide on the 10 degree grid, less the two pairs of the start.

**Scored on one noise draw, the ceiling flatters.** Main start, 16 shapes, mean area error: now 0.31, average candidate 0.15, best candidate 0.049.
The best candidate was a close pair in 14 of 16 shapes. That looked like a 68% gain for the right pick.

**On new noise the same pick is an average pair** (asked by `investigator-pairs`; three new draws on all pairs):

| Candidate, named with the truth on the first draw | Area error, first draw | Area error, new draws |
|---|---|---|
| Best of 136 | 0.049 | 0.147 |
| Median candidate | 0.124 | 0.144 |
| (48,50), chosen by nobody | 0.093 | 0.119 |

**The fair ceiling.** A rule has seen the start pairs, so their noise is kept; only the added pair's noise is drawn anew, six times a candidate.
Each arm is scored on draws it was not chosen on. The 12 best candidates of each shape then got 18 more draws, so that the shape's best pair is not named by luck.
Main start, 64 shapes (`round0/expected_main_report.json`; the first 16 alone are in `expected_main_report_first16.json`):

| Arm | Area error (95% interval) | Image error |
|---|---|---|
| Now, two pairs | 0.290 | 0.517 |
| Average candidate | 0.159 (0.128 to 0.193) | 0.385 |
| Close pair aimed at the fitted centre (no truth) | 0.155 (0.119 to 0.196) | 0.389 |
| Best single pair for all shapes, chosen on the other shapes | 0.136 (0.107 to 0.171) | 0.365 |
| (48,50), chosen by nobody | 0.131 (0.104 to 0.163) | 0.347 |
| Best pair of the shape with the truth, named on 3 draws, scored on 3 others | 0.117 (0.090 to 0.146) | 0.314 |
| The same, named on 15 draws, scored on 9 others | 0.107 (0.083 to 0.133) | 0.304 |
| The same, named and scored on all 24 draws (flattered) | 0.096 | 0.286 |

- **A pick that knew the truth wins about a fifth over one good fixed pair**: 0.030 lower in area error (interval 0.017 to 0.047), 0.061 lower in image error (0.037 to 0.098).
- The best single pair against the average candidate: 0.023 lower (0.010 to 0.035). Most of the gain over an average pair is in not choosing a poor pair.
- One noise draw moves the area error by 0.070; the candidates' true means differ by 0.048. So a pair named on few draws is named partly by luck.
- Good fixed pairs are close pairs away from the two start places: (16,18), (46,48), (10,12), (10,14), (44,48). Poor ones are wide pairs and pairs beside a start pair.
- A close pair aimed at the fitted centre is no better than an average pair, and worse than a fixed one by 0.018 (0.002 to 0.040). Aimed at the true centre it is the same. The body's side is not what makes a pair good.
- The first 16 shapes alone gave lower values (fixed pair 0.111, with the truth 0.087) and the same fifth. The first tables of rules (those of `investigator-pairs`, and plan-by-refits below) were scored on those 16.

**The same ceiling in three other settings** (the first 16 shapes each unless marked; `round0/expected_kept4_5_report.json`, `round0/expected_close6_f4_report.json`):

| Setting | Now | Average candidate | One good fixed pair | Best pair of the shape, with the truth | One draw moves it by | Candidates differ by |
|---|---|---|---|---|---|---|
| Third pair, five frequencies, start (0,2),(24,26) | 0.311 | 0.139 | 0.099 to 0.111 | 0.078 to 0.087 | 0.066 | 0.050 |
| The same on all 64 shapes | 0.290 | 0.159 | 0.126 to 0.136 | 0.096 to 0.107 | 0.070 | 0.048 |
| Fifth pair, five frequencies, start (0,2),(24,26),(48,50),(16,18) | 0.115 | 0.094 | 0.073 to 0.077 | 0.056 to 0.061 | 0.049 | 0.028 |
| The same on all 64 shapes (no extra draws) | 0.112 | 0.102 | 0.088 to 0.097 | 0.062 to 0.079 | 0.046 | 0.022 |
| Seventh pair, 1.2 GHz only, start of six close pairs | 2.98 | 0.280 | 0.105 | 0.071 to 0.151 | 0.49 | 0.42 |
| Third pair, five frequencies, bodies further out (centres up to 0.17 m) | 0.329 | 0.144 | 0.101 to 0.110 | 0.078 to 0.086 | 0.069 | 0.057 |

(Mean area error. Fixed pair: the lower value is the best pair over all shapes of the row, a little flattered; the higher one is (48,50) or (30,32), chosen by nobody, or the pair chosen on the other shapes. In the last row it is (0,24).
Best pair of the shape: the lower value is named and scored on the same draws, the higher one on separate draws.)

- With five frequencies the room for a per-shape pick is about a fifth of the error at the third pair and at the fifth alike: 0.01 to 0.03 in area error. It does not grow with more pairs.
- Bodies further from the middle do not open it either: the same fifth (0.086 against 0.110; `round0_further_out/expected_main_report.json`). The linear look of `investigator-pairs` had suggested a quarter there.
- With one high frequency the choice matters a great deal: 0.105 for a good pair, 0.28 for an average one, 0.6 for a poor one.
  A fixed wide pair already takes most of that: after six close pairs (0,24), (36,66), (24,66), (18,54) are good for most shapes. In the mean the per-shape number is not steady there (heavy tails) and does not clearly beat it; on the log scale it is 16% lower (next table).
- In that setting close pairs are the poor ones (average 0.33 against 0.23 for wide pairs). At five frequencies it is the other way round.
- Sixteen shapes carry each row but the two marked 64, and one heavy shape moves a mean. The intervals are in the report files.
- Limit: the ceiling's pool holds the truth's basin by construction. In the 1.2 GHz row the real search misses it in half of the shapes (section 5.2).

**Is the best pair the shape's own, or the same for all shapes?** (`shares.py`, `shares_<name>.json`; read from the tables above.)
The true differences between candidates are split, on the logarithm of the area error, into a part common to all shapes and the shape's own part. The noise of one draw is taken off.

| Setting | Common to all shapes | The shape's own | A pair moves the error by (common, own) | One noise draw moves it by | Best fixed pair against an average pair | The shape's best pair against the best fixed pair |
|---|---|---|---|---|---|---|
| Third pair, 64 shapes | 23% | 77% | 11%, 20% | 30% | -17% (-22 to -13) | -16% (-21 to -10) |
| Fifth pair, 64 shapes | 9% | 91% | 4%, 14% | 21% | 0% (-4 to +4) | -25% (-29 to -20) |
| Seventh pair, 1.2 GHz only, 16 shapes | 8% | 92% | 12%, 40% | 46% | -31% (-46 to -15) | -16% (-28 to 0) |
| Third pair, bodies further out, 16 shapes | 21% | 79% | 13%, 25% | 32% | -17% (-24 to -9) | -17% (-30 to -5) |

(Last two columns: geometric means over shapes, so a few heavy shapes do not decide. The fixed pair is chosen on the other shapes; the shape's pair is named on three draws and scored on three others, so its gain is a little understated.)

- **The best pair is the shape's own.** Four fifths or more of the true differences between candidates belong to the shape. This part repeats between two halves of the draws in every shape (correlation 0.55 to 0.67).
  A shape's ranking of the candidates agrees only weakly with the ranking of the other shapes (0.41 at the third pair, 0.24 at the fifth).
- **But it is small.** For a given shape a pair moves the error by about a fifth, less than one noise draw does. Getting all of it right is worth 16 to 25% over the best fixed pair, on this scale as on the mean.
- So the presumption that the next pair should depend on the shape is right in kind and small in size. A rule has to predict an effect of a fifth from a state that is itself only known to within a valley.
- At the fifth pair a fixed pair wins nothing over an average one (0%): after four good pairs all that is left is the shape's own.

**A rule that plans by refits** (asked by `investigator-pairs`; `plan.py`, `round0/plan_main_report.json`). It does what the ceiling does, without the truth:
simulate each candidate's data from a stand-in truth, keep the start pairs' measured data, refit warm from the fitted state, score against the stand-in.
Third pair, 16 shapes, picks scored on the real table:

| Stand-in truths | Area error | Its scores rank the candidates like the real table (rank correlation) | Solves a shape |
|---|---|---|---|
| The fitted state alone, 4 draws | 0.134 | 0.19 | 15,800 |
| The fitted state and up to 16 states of its valley | 0.110 | 0.41 | 46,700 |
| 16 states drawn from the data (added later, see below) | 0.113 | 0.42 | 76,500 |
| For comparison: (48,50) 0.110, average candidate 0.139, ceiling 0.078 to 0.087 | | | |

- With the fitted state alone the simulated answer is already right, so a pair that says nothing scores best. It does no better than an average pair.
- With the valley's states it avoids poor pairs, but it lands on a good fixed pair and wins none of the fifth, at 12 times the cost of a full search.
- So after two pairs the fitted state, even with its valley, is too far from the truth to name the shape's own best pair.

**The same rule later in the sequence** (`round0/plan_kept4_5_report.json`). If the fitted state is the weak point, the rule should do better once it is closer.
Fifth pair, after (0,2),(24,26),(48,50),(16,18): the area error is 0.115 there against 0.31 after two pairs. Same 16 shapes, picks scored on the real table of that setting:

| Stand-in truths | Area error | Rank correlation with the real table | Solves a shape |
|---|---|---|---|
| The fitted state alone, 4 draws | 0.095 | -0.08 | 13,100 |
| The fitted state and up to 16 states of its valley | 0.097 | 0.15 | 33,200 |
| 16 states drawn from the data | 0.089 | 0.18 | 54,600 |
| For comparison: (30,32) 0.077, best single pair 0.073, average candidate 0.094, ceiling 0.052 to 0.061 | | | |

- It is no better there: the first two picks are worth an average pair, and the scores no longer rank the candidates at all.
- At the third pair the rule's 0.41 was what the mean ranking of the other shapes gives too (see the split above): it had found the part common to all shapes and nothing of the shape's own. At the fifth pair there is no common part left to find.
- So a closer fitted state does not help. What the truth-aided pick uses is where the truth lies inside what still fits, and the data so far do not say that.

**Stand-ins drawn from the data** (`plan posterior`, files `plan_posterior_<name>_*.json`; third rows of the two tables).
The valley's states are the far ends of what still fits, not typical states. So the stand-ins were drawn instead: the start data with fresh noise added, refitted from the fitted state, 16 times.
For a linear model these are draws of the posterior. At the fifth pair they lie 0.10 in area error from the fitted state; the truth lies 0.12 from it, so they are a fair picture of where the truth may be.
The pick is then the pair with the lowest expected error over what the data allow, which is the plain aim of a rule without the truth.

| Setting | The pick against the fixed pair | Against an average pair | The truth-aided pick against the fixed pair | Rank correlation with the shape's own part |
|---|---|---|---|---|
| Third pair, 16 shapes, fixed pair (48,50) | 0% (-14 to +16) | -18% (-27 to -9) | -35% (named and scored on the same draws) | 0.21 |
| Third pair, 62 shapes (shapes 16 to 63 run later on the card; 2 have no passing start) | +1% (-6 to +8) | -17% (-22 to -13) | -34% (the same); -16% (-21 to -10) named on other draws | 0.18 |
| Fifth pair, 16 shapes, fixed pair (30,32) | 0% (-12 to +13) | -11% (-16 to -4) | -31% (the same) | 0.09 |
| Fifth pair, 64 shapes (shapes 16 to 63 run later on the card) | -4% (-10 to +3) | -10% (-14 to -6) | -32% (the same); -25% (-29 to -20) named on other draws | 0.07 |

(Geometric means over shapes of the pick's mean error on the real table; `plan report_log`, `round0/plan_<name>_report_log.json`.)

- It does what a sensible rule should: it avoids poor pairs. And it ends at the fixed pair, at the third pair and at the fifth, at 15 to 20 full searches a shape.
- Three choices of stand-in (the fitted state, its valley, draws from the data) all fail to name the shape's own pair.
- **On 64 shapes the pick is level with the fixed pair at the third pair (+1%, -6 to +8) and 4% under it at the fifth (-10 to +3), where the truth-aided pick is 16% and 25% under it.**
  In the mean at the fifth pair: 0.092 against 0.097 for (30,32) and 0.091 for the best single pair chosen on the other shapes.
- Reading: the room the ceiling shows belongs to knowing where the truth lies inside what still fits. The expected value over what fits carries little of it.
- For comparison, the rule that `investigator-pairs` confirmed on 512 unopened shapes (three fixed pairs, then information gain averaged over the answer and two more states) is 9% lower in area error than the free fixed layouts over its whole sequence (`results.md`).
  Its two more states are linear: the answer moved both ways along the direction of largest map change, to the 95% line of the linearised misfit, with no refit (`rules.valley_ends`; not the valley walk of `valley.py`).
  Its 9% over a whole sequence and the plan's 4% at one step are of one size. It costs no refit, not 15 searches.

**Does the room add up over a sequence?** (`greedy.py`, `round0/greedy_report.json`; 64 shapes, main start, five frequencies; the first 16 alone are in `greedy_report_first16.json`.)
At each step the oracle tries every candidate as in the fair ceiling and opens the best for that shape. The pair is then measured once with the case's own noise.
The other arm opens layout-helper's kept order (48,50), (16,18), (30,32), (8,10). Both arms have the same search: the truth's cut, the last answer and the 32 bank starts.

| Pairs | Oracle sequence, area error (median) | Kept order | Paired gap (95% interval) | Oracle lower in |
|---|---|---|---|---|
| 3 | 0.121 (0.065) | 0.133 (0.089) | -0.011 (-0.029 to +0.008) | 41 of 64 |
| 4 | 0.104 (0.043) | 0.121 (0.070) | -0.017 (-0.044 to +0.015) | 50 of 64 |
| 5 | 0.072 (0.033) | 0.094 (0.057) | -0.021 (-0.035 to -0.009) | 49 of 64 |
| 6 | 0.061 (0.028) | 0.079 (0.044) | -0.018 (-0.034 to -0.004) | 46 of 64 |

- **With the truth, a per-shape sequence ends about a quarter lower at six pairs** (23% by means, a third by medians; image error 0.222 against 0.261). The gain is there from the fifth pair on.
- It does not grow beyond that: the room of one step (a fifth) is about the room of the whole sequence. In pairs: the oracle with five pairs is where the kept order is with six.
- After the first added pair about half of the oracle's picks are wide pairs (close pairs in 48, 39, 38, 30 of 64 shapes at the four steps). The kept order has close pairs only.
- This is the measure for a rule without the truth: the rule confirmed by `investigator-pairs` wins 9% over its sequence against the free fixed layouts (`results.md`), so roughly two fifths of what the truth shows here. The two numbers have different fixed opponents, so the share is rough.

### 4.4 Stuck searches and what frees them

"Missed" = the fit from the truth passes and lies more than 1 lower in M than every end of the 32 starts. Main start: 11 of 64 shapes.
In 6 of the 11 the search still found a passing state a little higher (a stalled end in the same valley). In 5 its best end was far higher, and in 2 of those nothing passed.

Each variant searched the 11 missed shapes again with one thing changed:

| Variant | Freed, of 11 | Solves a shape | Note |
|---|---|---|---|
| 128 starts in place of 32 | 0 | 14,900 | four times the cost, nothing freed |
| Lowest frequency first, then all five | 0 | 2,600 | the same ends as before, to the digit |
| Two lowest frequencies first | 0 | 2,900 | the same |
| All 10 numbers free from the start | 6 | 1,400 | on all 64 shapes it loses 16 that the circle stage finds |
| Circle, then ellipse, then all | 9 | 4,300 | on all 64 shapes it loses 3 that the default finds: 59 found against 53 |
| 32 more starts around the best end, all free | 9 | 4,200 | keeps every end of the first search |

- More starts do not help, and the frequency ladder changes nothing: the circle fit lands in the same place either way.
- What decides the basin is the way from the circle to the outline. An ellipse stage or a second search around the best end frees 9 of 11.
- At 1.2 GHz alone it is different: there 128 starts free 4 of 8 missed shapes and the stage order frees 1 or 2 (section 5.2).
- The baseline (circle, then all) is kept for the rounds, so every arm has the same search. The count of missed shapes is reported beside each result.

## 5. Poorer data and the valley

Question (the coordinator's): besides the mirror twin, is there any other rival? And if the doubt is one valley, how wide is it?
Source: `round0/poorer_report.json` (code `poorer.py`, `valley.py`). Each shape: 32 starts, then
- its separate minima: ends that pass and are stationary, at least 0.05 apart in image distance; a minimum beside the best is called separate when five refits held on the line between the two do not all pass;
- the valley: from the chosen end, refits held at steps along the three weakest directions and the area direction, as long as they pass. The spread is the largest image distance and area ratio among those states.

### 5.1 From the main start, one change at a time

| Data | Real numbers (unknowns: 10) | Shapes | A separate far minimum | Valley, image spread (quartiles) | Valley, area ratio | Median area error |
|---|---|---|---|---|---|---|
| (0,2),(24,26), five frequencies | 20 | 64 | 0 | 0.51, 0.66, 0.75 | 1.16, 1.23, 1.41 | 0.22 |
| three frequencies | 12 | 32 | 1 | 0.56, 0.69, 0.78 | 1.18, 1.23, 1.66 | 0.31 |
| two frequencies (0.4 and 1.2 GHz) | 8 | 48 | 15 | 0.80, 0.90, 1.09 | 1.40, 1.68, 2.24 | 2.7 |
| one frequency (0.8 GHz) | 4 | 64 | 64 | 1.10, 1.27, 1.37 | 1.59, 1.93, 2.81 | 2.3 |
| four pairs, five frequencies | 40 | 64 | 0 | 0.36, 0.41, 0.55 | 1.07, 1.11, 1.17 | 0.07 |
| one start pair (0,2), five frequencies | 10 | 32 | 0 | 1.22, 1.41, 1.41 | 1.10, 1.25, 1.33 | 1.9 |
| three close pairs (0,3),(24,27),(48,51), five frequencies | 30 | 32 | 0 | 0.43, 0.48, 0.59 | 1.09, 1.16, 1.24 | 0.08 |
| mirrored start (0,18),(36,54), five frequencies | 20 | 32 | 0 besides the twin | 0.79, 0.94, 1.22 | 1.21, 1.28, 1.43 | 1.3 |

- No mirror twin anywhere: the start has no shared line.
- **While the data are more than the unknowns there is no second answer, only one valley.** 0 of 64 shapes at five frequencies, 1 of 32 at three.
- That valley is wide. At two pairs its states differ by 0.66 in image distance (median) and by 1.23 in area, all fitting the data. By the 0.5 line, 48 of 62 shapes hold "two answers" inside one valley.
- The true error lies inside the valley's reach in 49 of 62 shapes. The valley's spread follows the true image error across shapes (rank correlation +0.53).
- Rivals appear when the data are fewer than the unknowns (8 or 4 numbers for 10). That is no surprise and no home for a rule.
- With one start pair there is no separate rival either: the valley itself then reaches maps that do not overlap at all (1.41 is two disjoint maps of one size), with the area known to a quarter. One pair fixes the size, not the place.
- With the mirrored start the valley is wider than without (0.94 against 0.66) and the twin is found as a separate minimum in 7 of 32 pools.
- Weak point: only 30 of 64 shapes have a stationary passing end at five frequencies. The others end on the edge of the allowed outlines. For those the count rests on the pool: all passing ends lie within 0.5 of each other in 61 of 64 shapes.

### 5.2 Enough data, few frequencies (asked by `investigator-pairs`)

Pairs are the first of the fixed close order (0,2),(24,26),(48,50),(12,14),(36,38),(60,62),(6,8),(30,32). Shapes 0 to 31.
"Far end" counts a passing end at least 0.5 from the chosen one with no passing way found to it, stationary or not (for the first three rows on shapes 16 to 31 only).

| Frequencies | Pairs | Real numbers | A passing end, of 32 | A separate far minimum, of 32 | Far end, no way to it | Median area error |
|---|---|---|---|---|---|---|
| 0.8 GHz | 6 | 12 | 32 | 3 | 8 of 16 | 0.22 |
| 0.8 GHz | 8 | 16 | 31 | 0 | 2 of 16 | 0.13 |
| 1.2 GHz | 6 | 12 | 25 | 14 | 10 of 12 | 1.9 |
| 1.2 GHz | 8 | 16 | 17 | 3 | 7 of 17 | 1.5 |
| 0.4 + 1.2 GHz | 3 | 12 | 32 | 2 | 12 of 32 | 0.18 |
| 0.4 + 1.2 GHz | 4 | 16 | 32 | 1 | 6 of 32 | 0.17 |
| 0.4 + 1.2 GHz | 6 | 24 | 30 | 1 | 4 of 30 | 0.09 |
| 1.0 + 1.2 GHz | 3 | 12 | 25 | 10 | 16 of 25 | 0.35 |
| 1.0 + 1.2 GHz | 4 | 16 | 22 | 3 | 6 of 22 | 0.18 |
| 1.0 + 1.2 GHz | 6 | 24 | 23 | 1 | 2 of 23 | 0.08 |

- Separate rivals need a high frequency without a low one. At 0.8 GHz there are few (3 of 32, none with eight pairs). At 1.2 GHz alone they are in 14 of 32 shapes with six pairs.
- They go away with more pairs: with two high frequencies, 10 of 32 at three pairs, 3 at four, 1 at six.
- In the same settings the search fails as often as rivals appear: no passing end in 7 to 15 of 32 shapes, though the fit from the truth passes in all 32.
  At 1.2 GHz with six pairs it misses the truth's basin in 8 of the first 16; the ends that do pass are wrong answers that fit (area error 2.3 there). The next three lines are from those 16 shapes.
- The stage order does not cure that: ellipse stage frees 1 and loses 2; all free frees 2 and loses 7; a second search around the best end frees 2 and loses none.
  More starts help here: with 128 the truth's basin is found in 12 of 16 and the median area error falls from 2.3 to 1.2, at four times the cost.
- The wrong ends are real rivals: several centimetres off, larger and weaker bodies. In 3 of 16 shapes one fits better than the fit from the truth.
- So one frequency at 1.2 GHz with six pairs is the setting where "two rival states" is true. `investigator-pairs` runs the user's formula there (round 3).

### 5.3 What this says about the presumption

The user's formula starts from two states that both fit. In this scene, with 5% noise and five frequencies from 0.4 to 1.2 GHz:
- two separate states exist only when the layout shares a mirror line, or when the low frequencies are left out;
- otherwise the doubt is one valley, and its two ends can stand in for the two states (`valley.ends` gives them by refits; the confirmed rule of `investigator-pairs` uses a linear stand-in for them, `rules.valley_ends`).

## 6. Run time of a sequence: refit from the last answer

The user's second aim is the same precision in less run time. After each new pair the rounds search again from 32 starts.
`warm.py` compares that with refits from the last answer, on the same data: layout-helper's kept order
(0,2),(24,26),(48,50),(16,18),(30,32),(8,10) from two to six pairs, five frequencies.
Cost is counted in forward solves (one state at 48 nodes with its Jacobian), which does not depend on the load of the machine.

The trigger was chosen on shapes 0 to 63 and then repeated on shapes 200 to 263 (asked by `investigator-pairs`). The second table is the one to quote.

**Shapes 200 to 263** (`round0/warm4_kept_report_0200.json`):

| Search after each new pair | Area error at 3, 4, 5, 6 pairs | Solves for the four added pairs | Share of the bank's cost | Gap to the bank at six pairs (95% interval) |
|---|---|---|---|---|
| Bank: 32 starts every step | 0.225, 0.146, 0.114, 0.093 | 12,850 | 100% | |
| Warm only: one fit from the last answer | 0.369, 0.335, 0.303, 0.297 | 130 | 1% | |
| Warm; the bank as well when the warm fit does not pass (95% line) | 0.305, 0.163, 0.131, 0.115 | 1,460 | 11% | +0.022 (+0.007 to +0.044) |
| Warm; the bank as well when the warm fit's M is above the median of its chi-square | 0.299, 0.147, 0.126, 0.105 | 3,100 | 24% | +0.012 (+0.001 to +0.031) |
| The full bank at the first added pair; then warm, and the bank when M is above the median | 0.286, 0.136, 0.117, 0.092 | 5,030 | 39% | -0.001 (-0.009 to +0.005) |
| Warm and the first 4 bank starts; the other 28 when the best of those five is above the median | 0.293, 0.141, 0.116, 0.093 | 3,350 | 26% | 0.000 (0.000 to +0.001) |

**Shapes 0 to 63**, where the median was chosen (`round0/warm4_kept_report_0000.json`): bank 0.118, 0.112, 0.091, 0.076; median trigger 0.122, 0.109, 0.090, 0.076 at 29% of the cost, gap at six pairs 0.000 (-0.017 to +0.012).

- Warm alone is not enough: the answer does not follow the new data.
- A warm fit can pass and still sit above the bank's best end, so the 95% line as trigger loses 0.02.
- **The median as trigger costs a quarter of the solves and loses about 0.01 in area error (a tenth) at five and six pairs.** On the shapes it was chosen on it lost nothing; that was partly luck.
- At the third pair it loses more (0.299 against 0.225): a few shapes whose two-pair answer is far off, and whose warm fit still passes with a low M.
- The last two rows were added after that loss was seen (`round0/warm6_kept_report_0200.json`, run on the CPU), so these shapes do not test them. From four pairs on they lose nothing, at 26 to 39% of the solves.
- Every cheap arm loses at the third pair (0.29 to 0.31 against 0.225), even the one that runs the full bank there. The reason is the choice, not the search: the fit carried over from two pairs can have the lowest misfit and still be the worse answer. One or two heavy shapes carry that number.
- The simpler form, named before its run, is in section 6.1: the full bank at the first fit, then a few starts and the carried answer, no trigger.
- The trigger is the fit's own M, so no truth is read. `fitter.fit_next` does this; its quantile is an argument.
- On the card one full search of a shape takes 0.45 s (section 2), so the saving is about 0.3 s a pair and shape. It counts where a rule refits after every pair or tries many candidates.
- Limits: one fixed order, five frequencies, development shapes. Not tried at one frequency, where the search is the weak part.

### 6.1 How many starts the search needs

**Read from saved pools** (`starts.py`, `round0/starts_report.json`; no new solves). The bank is drawn at random, so its first k starts are a search with k starts.

| Start layout | Shapes | Same answer as 32 starts, with 1, 2, 4, 8, 16 starts | Mean area error with 8, 16, 32 starts |
|---|---|---|---|
| main (0,2),(24,26) | 64 | 17, 32, 43, 56, 64 | 0.620, 0.290, 0.290 |
| three close pairs (0,3),(24,27),(48,51) | 48 | 13, 26, 37, 44, 47 | 0.467, 0.177, 0.140 |
| three wide pairs (0,24),(24,48),(0,48) | 48 | 23, 40, 47, 47, 47 | 0.278, 0.278, 0.278 |

- One start reaches the search's answer in about a quarter of the shapes with close pairs, and in half with wide pairs.
- On these shapes 16 starts gave the answer of 32 in 158 of 160. 128 starts free none of the shapes that 32 miss (section 4.4).

**Checked over a sequence, on other shapes** (`carry.py`, `round0/carry_kept_report_0200.json`; shapes 200 to 263, the kept order from three to six pairs).
Every arm chooses among the ends of its first k bank starts and, if it carries, one fit from its own last answer. The 32 bank fits of a step are shared.

| Search | Area error at 3, 4, 5, 6 pairs | Solves for the three added pairs | Gap to the first row at six pairs (95% interval) |
|---|---|---|---|
| 32 starts every step | 0.225, 0.146, 0.114, 0.093 | 9,510 | |
| 32 every step and the carried answer | 0.225, 0.147, 0.115, 0.094 | 9,570 | +0.001 (0.000 to +0.004) |
| 32 at the first fit, then 16 and the carried answer | 0.225, 0.130, 0.115, 0.094 | 4,850 | +0.001 (0.000 to +0.004) |
| 32 at the first fit, then 8 and the carried answer | 0.225, 0.132, 0.115, 0.093 | 2,430 | +0.000 (0.000 to +0.001) |
| 32 at the first fit, then 4 and the carried answer | 0.225, 0.134, 0.121, 0.098 | 1,250 | +0.005 (0.000 to +0.014) |
| 32 at the first fit, then the carried answer only | 0.225, 0.201, 0.193, 0.183 | 60 | +0.090 (+0.011 to +0.228) |
| 16 every step and the carried answer | 0.289, 0.199, 0.122, 0.094 | | first fit loses 3 shapes of 64 |
| 8 every step and the carried answer | 0.503, 0.376, 0.306, 0.120 | | first fit loses 6 shapes of 64 |

- **The first fit of a shape needs the full bank.** With 16 starts it lost 3 of 64 of these shapes (0.289 against 0.225). So the 158 of 160 above was too kind.
- **After the first fit, 8 to 16 starts and the carried answer do what 32 do**, at a quarter to a half of the solves. Four starts lose a little; the carried answer alone loses a great deal.
- The carried answer is chosen in 22 to 32 of 64 shapes a step: it often has the lowest misfit.
- This is what the confirmation run of `investigator-pairs` uses: 32 starts at the first fit, then 16 and the carried answer.
- **Repeated on shapes 300 to 363** (`round0/carry_kept_report_0300.json`): 32 every step 0.158, 0.105, 0.159, 0.083; 32 first, then 16 and the carried answer 0.158, 0.108, 0.088, 0.087; with 8 the same to 0.001.
  Gap at six pairs +0.003 (-0.001 to +0.009) for 16 and +0.004 (-0.001 to +0.009) for 8, at 50% and 25% of the solves. At five pairs the bank alone loses one shape (0.159) that the carried answer keeps (0.088).
- So with the carried answer, 8 or 16 starts give what 32 give with it, on both sets. Against 32 starts without it the difference is +0.001 and +0.003, not told from zero.
- **In seconds on the card** (`carry timing`, `round0/carry_timing.json`; 64 shapes in one batch, refit with five pairs, best of three): 32 starts 0.38 s a shape; 16 and the carried answer 0.19 s; 8 and it 0.11 s; 4 and it 0.07 s. The time follows the solves.
  Our queue was empty for it, but short jobs of another project came and went on the card, so read the ratios, not the last digit.
- Limit: one fixed order, five frequencies. The arms were named before the first run; "8 is enough" was read off it and then held on the second set.

## 7. What this does not show

- **Development shapes only.** Every number here is from seeds 0 to 263. No confirmation shape (seed 1000 and above) was read.
- **Sixteen shapes carry the ceilings at 1.2 GHz and further out.** The third and the fifth pair have 64; at the fifth the extra draws exist for the first 16 only. The errors have heavy tails, so one shape can move a mean by 0.01 to 0.03. Intervals are in the report files; where a row rests on one shape it is said.
- **The ceilings are greedy and one step deep.** A pick that looked several pairs ahead could do better than the oracle sequence of section 4.3.
- **The fit family holds the truth.** Bodies are one outline of orders 0, 1, -1, -2, 2 and the fit has the same ten numbers. Other bodies, two bodies or a wrong background are not covered.
- **The valley is traced along four directions only** (three weakest and the area). Its spread is a lower bound; the true error lay inside it in 49 of 62 shapes.
- **Separate minima are counted among stationary ends.** Half of the passing ends stop on the edge of the allowed outlines and are not counted; the far-end count of section 5.2 covers those for the later steps only.
- **The search is not the project's default method.** It is a 32-start bank written for this job. The default path (`modal_muller` with `slider`, one centred start) was not run here.
- **Times are from one loaded machine.** The card was shared for most runs; only section 2's numbers were taken alone on it.

