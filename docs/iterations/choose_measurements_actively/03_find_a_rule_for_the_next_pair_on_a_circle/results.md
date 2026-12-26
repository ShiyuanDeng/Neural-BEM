# Results: a rule for the next sensor pair on a circle

Run on 26 December 2026, 02:55 to 08:00 UTC (the confirmation ran from 07:18 to 07:45), by `investigator-pairs` (lead), `investigator-fits` (model, fitter, ceilings) and `layout-helper` (fixed layouts). Plan: `plan.md`. Every round as it happened: `rounds.md`. The fits and the three kinds of doubt: `fits.md`. The fixed layouts: `layouts.md`.

## The answer in plain words

**What was asked.** One transmitter and one receiver can be put anywhere on a ring round one buried body. After each measurement, which rule should choose the next pair, so that the recovered shape is more precise for the same number of pairs, or as precise in less run time?

**The user's formula** (measure where the two best-fitting answers differ most, after the other numbers have absorbed what they can). No clear gain in area error in these tests. Where two far-apart answers exist it acts, and both intervals include zero: +0.005 [-0.024, +0.034] with start pairs that share a mirror line (then every shape has a mirrored twin by geometry; our search found a far-apart rival in 60 of 64 shapes), and +0.004 [-0.037, +0.043] at one frequency (a far-apart rival in 84% of the shapes). With five frequencies and pairs that share no mirror line, our search rarely found a far-apart rival on these fixed layouts: in 1% of the fits at three pairs and 5 to 7% later. So there the formula almost never acts (7% of the steps on development shapes, +0.000 [-0.005, +0.005]).

**The best rule found.** Fix the first three pairs. Then take the pair with the highest information gain, averaged over the fitted answer and two nearby states. Those two are estimated from a linear model: the answer moved both ways along the one direction in which the map changes most for the least rise of the misfit. They are never refitted or checked to fit the data. On 512 shapes opened once, after everything was frozen: area error **0.0942 against 0.1036** for the best fixed layouts we tried, over pairs 4 to 6. Difference -0.0094 [-0.0144, -0.0046], **9% lower** (likely range about 4 to 14%). The gain comes from the shape: the same picks given to another shape lose it. It is small, and it shrinks as pairs are added (-0.014, -0.009, -0.006): at six pairs alone it touches zero, and so does the reading from the bank starts only. It followed a failed development test, after a mend of failed searches that every arm shares. And every test shape lies inside the family of shapes the fit can draw; real shapes may fall outside it.

**The fixed layout.** Close pairs, each about 10 degrees wide: three at 0, 120 and 240 degrees; for six pairs, six along half the ring, about 30 degrees apart (`fixed_layouts.json`). It beats random pairs by 0.0155 [0.0103, 0.0208], 13%: more than the rule adds on top.

**Run time.** The rule needs a fit after every pair: 8,722 solves a shape for the fits at three to six pairs, measured. A fixed layout needs one fit at the end: about 3,500 solves for a fit of 32 starts, an estimate from the first fits here, not a measured run. So the projected cost of the 9% is about 2.5 times the solves. Read after the fact: the rule with five pairs and the fixed layout with six had similar observed errors (0.089 and 0.088); no saving of pairs is claimed. A rule for when to stop saved no pairs.

**Which assumption failed.** The formula assumes the data leave two separate answers, and that telling them apart is what is missing. Here our search mostly finds one answer, with a region of doubt round it. With the truth in hand, the best pair of each shape is only a fifth better than one good fixed pair; noise and a few failed searches cost more than the choice of pair.

## The setting

- One buried body inside a ring of 72 antenna places (radius 0.30 m, every 5 degrees). A measurement is one pair: one transmitter, one receiver, five frequencies from 0.4 to 1.2 GHz.
- The body: permittivity 5 to 15 in a background of 4, mean radius 0.02 to 0.04 m, a smooth outline with two harmonics, centre within 0.10 m of the ring's centre.
- Noise: one absolute size for every shape, 5% of the typical echo, known to the fitter.
- The fit: ten numbers (centre, radius, outline harmonics, permittivity), many starts at once, circle first (`fitter.py`, `investigator-fits`). The answer of a fit is its valid state of lowest misfit; no truth is read. The true shapes are drawn from the same ten-number family.
- The data are made by `modal_muller` (Fourier-Galerkin) and fitted with `model.py` (nodal); separate forward solvers for the same physics, agreeing to 1e-8.
- Error: area error = (missing + excess area) / true area, cut at 2; image error beside it.
- Development shapes: seeds 0 to 999. Confirmation shapes: seeds 1000 to 1511, opened once after the freeze.

## Main figure

![The rule against fixed layouts; the third pair; the room for a per-shape pick](figures/next_pair_on_a_circle.png)

A: the confirmation, 512 unopened shapes, mean area error by number of pairs. B: at the third pair no rule's pick beats one good fixed pair (64 development shapes, each pick scored on six fresh noise draws). C: how much a per-shape pick could win with the truth, by a linear model, over settings (96 development shapes each). Made by `figure.py` from saved fits.

## The confirmation (512 unopened shapes)

One run, launched once at 07:18 UTC after the freeze (commit `edc3ff075`), the reviewer's check and the coordinator's go. Read only after the completeness check: 8,192 unique rows of 8,192, exit 0 of all four runs. Three fixed pairs `(0,2), (24,26), (48,50)`, then pairs 4 to 6. Mean area error (cut at 2, as frozen):

| Arm | n=3 | n=4 | n=5 | n=6 | mean over n = 4 to 6 | less the fixed layouts [95%] |
|---|---|---|---|---|---|---|
| best fixed layout tried, of each count | 0.145 | 0.125 | 0.097 | 0.088 | 0.1036 | |
| **the rule** | 0.145 | 0.112 | 0.089 | 0.082 | 0.0942 | **-0.0094 [-0.0144, -0.0046]** |
| the rule's picks for another shape | 0.145 | 0.120 | 0.106 | 0.096 | 0.1074 | +0.0038 [-0.0015, +0.0092] |
| random pairs | 0.145 | 0.128 | 0.118 | 0.111 | 0.1191 | +0.0155 [+0.0103, +0.0208] |

**Primary, by bands fixed beforehand** (interval wholly below zero = more precise; wholly inside -0.01 to +0.01 = as good for practice; else undecided): **the rule is more precise.**

Said plainly:

1. It is a 9% lower error. That is small, and the gain shrinks as pairs are added: -0.0138 [-0.0201, -0.0079], -0.0085 [-0.0179, -0.0008], -0.0059 [-0.0116, +0.0002] at four, five and six pairs. Six pairs alone touch zero. So does the answer from the bank starts only: -0.0086 [-0.0190, +0.0016].
2. It followed a failed development test. The same candidate on 128 unused development shapes gave +0.003 [-0.011, +0.021] and failed its line. A few failed searches carried that mean, so a truth-free second search was added for every arm; with it the development readings were -0.005 [-0.014, +0.006] and -0.004 [-0.012, +0.005] on another 128 shapes. Then one confirmation was allowed, with bands fixed before it.
3. The first three pairs are fixed; the rule only picks pairs 4 to 6. At the third pair no rule beat a fixed pair. The gain comes from the shape: the rule less its own picks given to another shape is -0.0132 [-0.0189, -0.0074], and those swapped picks are no better than the fixed layouts.
4. The rule's picks are close pairs (10 degrees wide in 92 to 97% of the picks) at 42 to 47 different places over the shapes: it chooses where on the ring the next close pair goes.
5. It uses the user's idea in one place and not in another. Like the formula it looks at more than one state: the fitted answer and two nearby states. But those two are estimated from a linear model along one direction (`rules.valley_ends`); they are not fitted and not checked to fit the data. Six of the 1,536 picks even start from an answer that itself does not pass the misfit test. And the rule averages the information gain over the three states; it does not look for the pair that separates them. Not shown: that this average beats plain information gain at the answer alone. The two were never separated (-0.011 against -0.006 on 64 development shapes; +0.003 against +0.005 on 128).

Second read-outs: with the values as they are (no cut) -0.0155 [-0.0330, -0.0049], the same reading; no answer missing; cut values: 2 of the fixed layouts, 1 of the rule. Image error -0.0149 [-0.0228, -0.0064]. The rule is better in 65.8% of the shapes; median difference -0.0059. The rule less random pairs: -0.0249 [-0.0306, -0.0195].

Checks after the result (the coordinator's recount from the rows; mine agree): seeds 1000 to 1255 alone -0.0079 [-0.0128, -0.0028]; seeds 1256 to 1511 alone -0.0109 [-0.0194, -0.0028]; without the 5 largest gains and the 5 largest losses -0.0089 [-0.0117, -0.0060]; without the 5 largest gains only -0.0062 [-0.0099, -0.0023].

Two answers found by our search (the answer and another passing state 0.5 or more apart in image), fixed layouts: 0.8% of the fits at three pairs (upper 95% limit 2.0%); 5.7%, 6.8%, 5.1% at four to six pairs (upper limits 8.0%, 9.4%, 7.4%); 58 of 512 shapes at any count (11%, upper limit 14%). For these layouts and five frequencies only.

Evidence: `confirm_a/confirmation.md` (the frozen report), `confirm_a/confirm_check.md` (completeness, the error without its cut, the second search by stage), runs `confirm_a`, `confirm_b`, `confirm_a_swapped`, `confirm_b_swapped`.

## What each round tried, found and changed

| Round | Tried | Found | Changed next |
|---|---|---|---|
| 0, mirrored start | Two wide start pairs, 64 shapes; the rules against a ceiling made with the truth | The two pairs shared a mirror line, so every shape had an exact mirrored twin: 63 of 64 shapes had two answers by image, 1 of 64 by the old area test. The "ceiling" was mostly luck in one noise draw | Start pairs without a shared mirror line; "two answers" judged by image distance; ceilings scored on fresh noise |
| 1, main start | Start `(0,2), (24,26)`, four added pairs, 64 shapes, eight arms | Our search finds two answers far apart in 2 to 9% of the fits. With the truth, the best third pair of each shape is only a fifth better than one good fixed pair; no rule finds that fifth. One rule looked better (-0.011) but against a weak fixed order | The opponent becomes the best fixed layout of each count, searched by `layout-helper` |
| 2.1, third pair | Every rule's pick scored on six fresh noise draws, 64 shapes; a plan by simulated refits | No pick beats the fixed pair `(48,50)`: -0.002 to +0.026. The plan by refits (15,800 to 46,700 solves a shape) equals the fixed pair at best | The third pair is fixed; the rule acts from the fourth pair |
| 2.2, the room | Linear look and fits: closer, further out, longer bodies, less noise | The room for a per-shape pick is 10 to 27% everywhere; by fits further out it is the same fifth | No changed setting is run with rules |
| 2.3, against free layouts | Seven arms on 64 shapes, the two best on 64 new shapes | The raw gap fails on new shapes (+0.003). Information gain as a mean over the answer and two nearby linear-model states holds: -0.011 [-0.018, -0.003] | One candidate: three fixed pairs, then that rule |
| 2.4, the development test | The candidate on 128 unused shapes, line fixed beforehand | **Failed its line**: +0.003 [-0.011, +0.021]. Better in 70% of the shapes; two failed searches carry the mean | A truth-free mend of failed searches, the same for every arm |
| 2.5, controls | The rule's picks given to another shape; fixed orders with one wide pair | Own picks beat swapped picks by 0.015 at pairs 5 and 6. No fixed order with a wide pair wins | Swapped picks become an arm of the confirmation |
| 2.6, the mend | When no state passes: 32 starts round the best end, then a grid of 276 | The rule moves from +0.003 to -0.005 [-0.014, +0.006] on the same 128 shapes | Frozen for the confirmation |
| 2.7, stop rule | Stop a shape when the fit's own predicted error is low, up to 12 pairs | Loses at every mean count up to six (+0.061 to +0.015), ties at eight | Closed: no pairs saved |
| 2.8, formula as written | The user's formula with its own trigger, main setting | Acts in 7% of the steps (development shapes); +0.000 [-0.005, +0.005] | Round 3 looks where it can act |
| 3, one frequency | 1.2 GHz alone, six mixed start pairs, six added, 64 shapes, twelve arms | The search finds two answers in 84% of the shapes at the start. The formula acts in 27% of the steps with no clear gain: +0.004 [-0.037, +0.043]. No rule is separated from a fixed mixed order | The formula is closed for this job |
| mirrored repeat | The mirrored start of round 0 on 64 shapes, nine arms | Every shape has a mirror twin by geometry; the search found a far-apart rival in 60 of 64 shapes, 56 of them the twin. The formula acts in 55% of the steps with no clear gain: +0.005 [-0.024, +0.034]. Information gain beats my unsearched fixed order there (-0.035 [-0.068, -0.001]) | Kept as a separate case |
| dry run | The frozen launcher on 128 unused development shapes | The rule -0.004 [-0.012, +0.005] against the free layouts | Run time known: 35 to 40 minutes |
| confirmation | 512 unopened shapes, one primary with fixed bands | **The rule is more precise: -0.0094 [-0.0144, -0.0046], 9%.** Its own picks beat swapped picks; the fixed layouts beat random pairs by 13% | The answer above |

## Every rule that was tried, with its result

Every rule reads only the measurements taken so far and the fits made from them. Blind checks scrambled every hidden value and got the same fits and picks, the last one at the full frozen settings (`checks/blind*.json`). Numbers are mean area error less the reference of that run, with 95% intervals; negative is better. Unless said, five frequencies, the main start, development shapes, reference = the best fixed layout tried, of each count.

"Valley's ends" in this table means two states estimated from a linear model round the fitted answer (`rules.valley_ends`): the answer moved both ways along the direction in which the map changes most for the least rise of the misfit. They are not refitted and not checked against the data.

| Rule | Result |
|---|---|
| The user's formula as written (acts when two fitted answers are far apart in image, else a fixed pair) | Main setting: +0.000 [-0.005, +0.005], acts in 7% of the steps (development shapes). Mirrored start: +0.005 [-0.024, +0.034], acts in 55%. One frequency: +0.004 [-0.037, +0.043], acts in 27% |
| The formula on the valley's ends (always acts) | +0.008 [+0.002, +0.014]: a little worse than the fixed layouts |
| Its held version | Valley's ends +0.009 [-0.001, +0.023]; mirrored start -0.009 [-0.031, +0.012]; one frequency -0.023 [-0.075, +0.021] |
| The raw gap between two answers | Valley's ends -0.007 [-0.013, -0.000] on 64 shapes, then +0.003 [-0.009, +0.018] on 64 new shapes: failed. Mirrored start +0.001; one frequency -0.017 [-0.068, +0.026] |
| The formula, held and raw versions with the old area test as trigger | Round 0 only: the area test saw two answers in 1 of 64 shapes, so they had nothing to act on |
| The two-state mixture's information gain | Valley's ends -0.006 [-0.013, +0.001]; one frequency -0.033 [-0.086, +0.018] |
| Information gain at the answer | -0.001 [-0.010, +0.011]; -0.006 [-0.017, +0.010] on new shapes; +0.005 [-0.010, +0.022] after three fixed pairs. Mirrored start, against an unsearched order: -0.035 [-0.068, -0.001]. One frequency: -0.021 [-0.080, +0.037] |
| Information gain aimed at the area | Third pair only: +0.006 [-0.004, +0.016] against the fixed pair |
| Information gain aimed at the outline | +0.003 [-0.008, +0.015]; as a mean over the valley -0.006 [-0.017, +0.006] on new shapes |
| **Information gain, mean over the answer and the valley's two ends** (the rule) | -0.006 [-0.012, +0.001]; -0.011 [-0.018, -0.003] on new shapes. After three fixed pairs: +0.003 [-0.011, +0.021] on 128 unused shapes (failed its line); with the search mend -0.005 [-0.014, +0.006]; dry run -0.004 [-0.012, +0.005]. **Confirmation: -0.0094 [-0.0144, -0.0046]** |
| The farthest pair from those measured | Mirrored start: +0.078 [+0.027, +0.133] |
| The pair with the largest echo | Round 0's first step only; that run was lost and it was not taken further |
| A close pair aimed at the fitted centre | +0.002 [-0.007, +0.015]; at the third pair +0.026 [+0.008, +0.049] against the fixed pair |
| Three committee rules (several fitted states vote) | One frequency: +0.024 [-0.018, +0.067], -0.016 [-0.056, +0.022], -0.006 [-0.059, +0.045] |
| Plan by simulated refits (`investigator-fits`): stand-in truth = the fitted state, refitted states of its own valley walk (`valley.py`), or draws from the data | Third pair: 0.134 (fitted state alone, 15,800 solves a shape), 0.110 (valley walk, 46,700 solves a shape) and 0.113 (draws from the data; `investigator-fits`' number, not checked by the reviewer) against 0.110 for the fixed pair. Fifth pair: 0.095, 0.097, 0.089 against 0.077 for the fixed pair. It avoids poor pairs and ends at the fixed pair |
| Stop rule: stop a shape when the fit's own predicted error is low | Loses at a mean of three to six pairs (+0.061 [+0.016, +0.109] to +0.015 [-0.007, +0.039]); ties at eight |
| Control: random pairs | +0.030 [+0.015, +0.049]; confirmation +0.0155 [+0.0103, +0.0208] |
| Reference, not a rule: a pick with the truth's linear model | -0.011 [-0.019, -0.003]; -0.012 [-0.018, -0.005] after three fixed pairs |

## The assumptions that failed, with the evidence

1. **"The data leave two separate answers to choose between."** With five frequencies and start pairs that do not share a mirror line our search rarely finds them: the answer and another passing state 0.5 or more apart in image in 1% of the fits at three pairs and 5 to 7% at four to six (confirmation; upper limits 2% and 7 to 9%). Our search found them much more often when the layout makes them (a shared mirror line: round 0) or when the data are poor (one frequency: round 3).
2. **"Telling the two answers apart is what lowers the error."** At one frequency the formula's pick does leave a rival less often than the fixed pair (43% against 54%), but the error one pair later is not lower. There the fits end in several wrong states and the answer itself is wrong in two of three shapes; the bottleneck is finding the truth's basin, and any wide pair helps that almost as much.
3. **"The best next pair depends much on the shape."** It depends a little. With the truth, the best pair of each shape is a fifth better than one good fixed pair (0.107 against 0.136 at the third pair, 64 shapes, fresh noise). One noise draw moves a shape's error by more than the pairs differ. The rules' scores follow the shape's own part of the ranking at +0.18, the truth's linear model at +0.22.
4. **"The state fitted so far is good enough to plan the next pair."** A plan by simulated refits from the fitted state ranks nothing at the third pair (rank correlation 0.19) and nothing at the fifth (-0.08 to 0.15), though the state is four times closer there. With stand-ins drawn from the data it avoids poor pairs (11% under an average pair) and ends exactly at the fixed pair (0% [-12%, +12%]). `investigator-fits`' wording: the room the ceiling shows belongs to knowing where the truth lies inside what still fits; the expected value over what fits does not carry it (`fits.md`).
5. **"The fit's own doubt can say when to stop."** The shapes that carry the mean error are those whose answer is wrong while its linear model is sure; a stop rule stops exactly those early.

## Run time, the user's second aim

- A rule needs a fit after every pair; a fixed layout is fitted once at the end. Measured in the confirmation, solves a shape for the fits at three to six pairs: the rule 8,722; the fixed layouts 8,732, because that arm was also fitted at every count (its layouts change from count to count, 10 different pairs through six, and each fit starts from the answer of the count before). A fixed layout of six pairs fitted once was not run. One fit of 32 starts takes about 3,500 solves (the first fits here took 3,578), so the rule's projected cost is about 2.5 times the solves. That is a projection, not a measured run time. Scoring a pick took 0.17 s.
- A reading made after the fact, not a test: the rule at five pairs and the fixed layout at six had similar observed errors (0.089 and 0.088; difference +0.0013 [-0.0046, +0.0074]). At four pairs against five the rule is worse (+0.0142 [+0.0029, +0.0255]). No saving of pairs is claimed.
- The stop rule saves no pairs (round 2 part 7).
- What does save computing, for every arm alike (`investigator-fits`, `fits.md`): 32 starts at a shape's first fit and then 16 with the carried answer give the same error for half the solves (+0.001 [0.000, +0.004] at six pairs, 64 shapes). A warm refit with the bank only when the warm fit's misfit is high costs a quarter of the solves for about a tenth more error.
- Timings were taken on a shared graphics card and are rough: a fit of 32 starts takes 0.5 to 0.9 s.

## What the result does not show

- **Every true shape lies inside the family the fit can draw.** Since the plan of 02:58 UTC the truth is drawn from the same ten-number family that is fitted (centre, radius, outline harmonics, permittivity). So the best fit can be exact but for noise. Real shapes may fall outside the family; neither the rule nor the layouts were tried there.
- **Simulated data and our own fitter.** The data are made by one program (`modal_muller`, Fourier-Galerkin) and fitted by another (`model.py`, nodal), separate forward solvers for the same physics, agreeing to 1e-8 (the scene code is common). The ring and the sensor places are known exactly. Nothing here is a measurement.
- **One body** in a uniform background, in two dimensions, contrast below 4. Two bodies or layered ground were not run.
- **One noise size**, 5% of the typical echo. Less noise was looked at with the linear model only (the room for a per-shape pick stays 15 to 25%).
- **The fixed layouts are the best of those tried**: close pairs chosen with a linear screen and then by fits on 64 shapes, checked on 36 more; one wide pair at the fourth or sixth place did not win. A better fixed layout may exist, and it would shrink the rule's 9%.
- A full ring with every pair free and no cost of moving. A line or a half ring was not run here.
- Pairs 4 to 6 at five frequencies. One frequency only on 64 development shapes with wide intervals. Beyond six pairs only fixed orders were run, and the gain was already shrinking at six.
- The search is many starts of a local fit. A failed search costs more than any pick wins; the mend lowers that and does not remove it (2 to 13 fits of 2,048 an arm stayed without a passing state).
- The fair ceilings stand on 64 shapes (third pair) and 16 shapes (fifth pair, further out, one frequency).
- That the average over the two linear-model states is what makes the rule work. Plain information gain was not in the confirmation.
- That the two extra states of the rule fit the data. They are linear estimates, never refitted.
- Timings were taken on a shared graphics card and are rough; the solve counts are exact.

## Failures and faults, kept

- Round 0's start pairs shared a mirror line; its "ceiling" and its ranking of rules were mostly noise luck. Both are corrected in `rounds.md`.
- Runs lost steps three times: out of GPU memory at 2,176 fits a call; a run stopped by me before its step was written; a polygon overlay that raised on a self-crossing outline. Folders `round0_rules_failed_memory`, `round0_rules_stopped_after_first_step`, `round0_mirrored_start` are kept.
- The mirrored repeat was started on the CPU twice and was far too slow; its parts are kept in `round0_mirrored_cpu`.
- I called my first fixed order weak; against the free layouts it is only +0.004 worse.
- The first stop-rule try and the raw gap's first "gain" were both against that order; both failed on new shapes or a better opponent.
- The development test of the final candidate failed its line (round 2 part 4). The confirmation came after it and after the search mend; both are said in the first lines.
- I called the rule's two extra states "the two ends of the valley" and, in a first version of this report, "states that still fit the data". They are linear estimates (`rules.valley_ends`), not fitted. `investigator-fits`' valley walk (`valley.py`) is not used by the rule, though the freeze table names it.
- A first version of this report said the same model makes and fits the data. That was wrong: they are separate forward solvers for the same physics.
- The freeze text said the grid of the second search has 280 starts; it has 276 (`reviewer-codex`). The frozen report's column "fitted again from the grid" counts either stage of the second search; `confirm_check.md` gives the split.

## Evidence

- Code: `experiments/choose_next_pair/` (`run_round.py`, `rules.py`, `report.py`, `confirm.sh`, `confirm_report.py`, `confirm_check.py`, `check_blind.py`, `budget.py`, `against_expected.py`, `room.py`, `figure.py`; the model, fitter, valley walk and ceilings are `investigator-fits`'; `layouts.py` is `layout-helper`'s).
- Runs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/`, one folder a run, each with `rows.jsonl`, its manifest and log. The freeze is commit `edc3ff075`.
- Checks: `checks/blind*.json` (same fits and picks with hidden values scrambled), `test_rules.py` (10 tests).

## Video

[`figures/next_pair_step_by_step.mp4`](figures/next_pair_step_by_step.mp4) (63 s, added by the coordinator after the
activity closed) shows two shapes of the confirmation run pair by pair: the sensor pairs, the guess and what is still unsure.
Seed 1282 has the error path nearest to the rule's median path; seed 1488 is a harder one, chosen because the rule lost to the fixed
layout there. The unsure area comes from 200 refits a step with one more draw of the noise. Two halves of the refits agree
within 2% to 8% of the body's area from three pairs on, and only roughly with one or two pairs (one pair: 13 against 21 body areas
unsure). It is an illustration and changes no number above. Code: `experiments/choose_next_pair/video_sample.py` and `video.py`.

[`figures/rule_against_fixed_layout.mp4`](figures/rule_against_fixed_layout.mp4) (27 s) puts the rule and the fixed layouts (`layout:free`) side by
side on seed 1282, from the three pairs they share. Area error at 3, 4, 5, 6 pairs: rule 0.104, 0.061, 0.055, 0.046; fixed 0.104,
0.102, 0.138, 0.050. The seed is typical for the rule's own error and not for the gap: 11% of the 512 shapes show a bigger win for
the rule. Code: `video_sample.py --fixed` and `video_compare.py`.
