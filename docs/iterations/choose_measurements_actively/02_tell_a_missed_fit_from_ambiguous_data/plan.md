# Plan: tell a missed fit from ambiguous data (E2, a simulated line array)

**Written on 23 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable.md).**
**Revised the same day** after [the review](review_plan_codex.md) (hold) and [the coordinator's decision](decision_plan_coordinator.md), which accepted its four must-fix items. The first version is `dafe33985`. **No fit on a test seed has run.**
**Revised again the same day** after [the check of Part A's code](review_part_a_code_codex.md) and the coordinator's decisions on it and on a bound for one fit. The version before is `2c84e2c3b`.
**Changed on 24 December 2026, after Part A's labels were seen**: the middle group goes from 40 to 80 seeds, and the fits cut by the series budget are repeated beside the labels. Both are the coordinator's decisions; see "Changes after Part A's labels". The version before is `1041a1f50`.
It runs E2 of the user's [instructions](../source_experiment_instructions.md) with their names: q, F(q), eta, M(q), rival, R(a), full refitted gap.
**Not TG-002**: a simulated line array with many starts, by the user's written instructions (the coordinator's decision).
The code is `builder-opus`'s [`experiments/tell_missed_from_ambiguous/`](../../../../experiments/tell_missed_from_ambiguous/). Its changes after the review follow [this brief](../brief_builder_opus_after_review.md).

## Questions

1. **When a default fit's answer is wrong or unsafe, does the rule name the reason?** The search missed a fit: compute more. The data cannot tell: measure more.
2. **How large a search does it need** (10, 20 or 40 starts), and what do the finite changes add?
3. **How often does a single-start refit overstate a refitted permittivity gap by three times or more?**

**Scope: one body.** The rule has no look-ahead births and no label reads "one body against two". E2 here answers the question for one outline. **The user's word, 24 December 2026:** the coordinator asked "Shall I start the final part of E2 with one body only, without look-ahead births?" and the user said "ok"; see "Left out".

## Who chose what

| Choice | Who |
|---|---|
| E2 itself: line array, background 4, two groups of 20 or more, labels from a 200-start search, budgets 10, 20 and 40, the three answers, the three baselines, three price ratios, the single-start record, the pass line | The user, instructions of 22 December 2026 |
| Outside TG-002; the project solver as physics (`modal_muller` fits, nodal Kress data at a finer node count); nothing under `solvers/`; the toy gives the scene family and ideas only; the four points below | The coordinator, brief of 23 December 2026 |
| "do not cut cases, starts, draws or rules to meet a time" | The user through the coordinator, 23 December 2026 |
| The strict meaning of Missed and its rate check; Part C as the permittivity question; the cost counts; the launcher stops after Part A; the middle group kept, with its reading; the data check kept | The coordinator, [decision](decision_plan_coordinator.md) on the review, 23 December 2026 |
| After the rate check: the pass line reads the strict group; the seed limit is 1,200 for every group; the stuck share is a main read-out; the launch runs at `nice -n 10` and leaves the other user their threads | The coordinator, the same decision, last section, 23 December 2026, 14:30 UTC |
| After the check of Part A's code: which errors are an end, MIDDLE's order, the fixed samples, what completes the pass line, the work counts, the lock | The coordinator, the same decision, "Decision on the check of Part A's code", 23 December 2026 |
| A bound on one fit: a budget on its summed series terms, counted in the fit's own forward solve, and the rule for its number | The coordinator, the same decision, "The bound", 23 December 2026 |
| The middle group at 80 seeds, decided after seeing Part A's labels; what the results must report about the labels | The coordinator, the same decision, "Part A's labels checked, and a larger middle group", 24 December 2026 |
| The repeat of the fits cut by the series budget, at 16 million terms, beside the labels | `investigator-fable`'s proposal; the coordinator's go and terms, the same section, 24 December 2026 |
| One body only, without look-ahead births, for Parts B and C | The user: "ok" to the coordinator's question "Shall I start the final part of E2 with one body only, without look-ahead births?", 24 December 2026; the same decision, "Go for Parts B and C" |
| Everything under "My choices" that the decision did not replace | `investigator-fable` |

## Changes after Part A's labels (24 December 2026)

**Part A ended on 24 December at 04:42 UTC**, exit 0, one launch: 46,729 fits on seeds 100 to 459 (3 blocks), none parked. Labels: `3e4a07fcd`. The coordinator and I each recounted all 231 labels from `fits.csv.gz`: all agree.
The pass line is complete: 20 Missed (24 found in 121 searches) and 20 Ambiguous (in 30 searches). No fit of the rule has run on a test seed, and no `rule/` folder exists.

### 1. The middle group goes from 40 to 80 seeds (the coordinator)

- **This change is made after seeing the labels, and the results say so.** The first 40 MIDDLE cases gave 6 ambiguous, 25 unique and 9 stuck. The reading needs 8 cases on each side, so as planned the group would give counts only.
- **It is made before any fit of the rule on a test seed**, so it cannot favour the rule. It can only decide whether the middle group has a reading at all.
- The added cases are the MIDDLE case of seeds 140 to 179, 200 starts each, without selection. **All 80 are read, whatever the added 40 give. No further extension**: under 8 on a side again means counts only.
- The reading of the first 40 alone is shown beside it. Its limits (80% of a side, 8 cases a side) do not change.
- **The user's pass line does not change**: its cases, its prices and its limits stay as they are.
- **How:** the same run folder and the frozen code, with `--middle 80`. The run refuses other sizes, so `part_a.json` is kept as `part_a_middle_40.json` and the run writes the new one.
  Checked beforehand on the records (no fit run): with 80 the search opens start 0 of the 40 added MIDDLE cases and nothing else, and the rounds of the other four groups are the same case for case.
- **After it:** the 231 old labels and the pass line must be unchanged in the new `labels.json`; then both files are committed again.
- **Budget:** 8,000 fits. Part A's MIDDLE fits took 18.9 s in the mean with their check (41.9 core-hours for 8,000): about 2 hours at 20 workers. No stop on time.

### 2. The fits cut by the series budget are repeated at 16 million terms (my proposal, the coordinator's go)

- **Why:** on the test seeds the largest summed series of a passing fit is 2,808,592 terms (seed 110 MANY), against 744,554 on the development seeds; 8 passing fits are above 1 million. So a fit cut at 4 million could have passed.
  The sentence "no passing fit comes within a factor of four of the budget" holds for the development seeds only.
- **Which fits:** every fit that met the budget, read from the records: 19 of Part A's 46,729 (none passes), and those of the 40 added MIDDLE cases. None is chosen by its case.
  The 19 lie in 12 cases: 3 Missed cases of the pass line (seeds 103, 187, 310; 6 fits), 6 "stuck everywhere" cases (10 fits), 1 "agreeing area" case and 2 unique MIDDLE cases.
- **How:** the same case data, start, code and settings; only the budget is 16,000,000, set in a script outside Part A's files. Its own folder, `results/active_sensing/2026-12-24_repeat_the_cut_fits/`.
  Each repeat must pass through the state where the first run was cut, or the difference is explained.
- **It changes no label, no pass-line case and no price.** The results give, under "label doubts", how many repeats pass and which labels would differ. A fit cut again at 16 million stays unknown and is named.
- **Parts B and C keep the 4 million budget**, as planned.
- **When:** after the middle group's extension has ended, in one round on its workers: at most 20 workers in all, `nice -n 10`, no stop on time.

### 3. What the results must report about the labels (the coordinator)

- The stuck share of the searched MANY defaults that end valid and fail the check: 80 of 121. It is not a share of all seeds.
- Eight of the 20 Missed cases have 8 or fewer passing starts of 200, one a single one. "Unique" is weak there, and the rule can be right without finding a passing end: say how often it found one.
- The cases with a cut fit, and which labels one more passing end could change.
- Unknown work: 11% of the fits, against about 6% in development. The cost totals with every failed call at zero and at one factorisation cover it (`7232eaaba`, `bfa0dd84e`).
- **Two traces are not always ambiguous:** 10 of the 30 FEW cases searched are unique. They are off the pass line, and the trace-count baseline is wrong on them. So "the trace count gives the answer away" held on the six development seeds only.

## What the development seeds showed

**Seeds 0 to 99 are development seeds. No test case uses them.** I looked at them before writing this plan, and the truth was read on seeds 0 to 19.
- **Model check** (`builder-opus`, 480 fits that start at the truth or at the truth's circle): the truth's own M is the same at both resolutions to 4e-14, so the modal fit adds no model error to nodal data.
  With the discrepancy stop off, a fit started at the truth walks away (M/N up to 507): the early stages fit the noise of a few numbers. With it on, band 3 keeps the truth in 20 of 20 MANY and 18 of 20 FEW cases and is the cheapest.
- **200 starts on six seeds, in three layouts** (seeds 0 to 3, and 11 and 16 where the default start left the material range; 60 starts on the four-trace layout MIDDLE, below). Throwaway runs, not committed. A few slow fits had not ended when the table was made.

| Layout | Seed | Starts ended | Valid ends | Pass | Passing areas over the truth's | Largest over smallest | Start 0 | Outcome | Mean factorisations a fit |
|---|---|---|---|---|---|---|---|---|---|
| FEW | 0 | 200 | 198 | 180 | 0.62 to 1.24 | 2.02 | passes | **ambiguous** | 136 |
| FEW | 1 | 200 | 199 | 192 | 0.42 to 1.26 | 2.97 | above the check, M/N 23.19 | **ambiguous** | 215 |
| FEW | 2 | 200 | 200 | 191 | 0.36 to 1.55 | 4.25 | passes | **ambiguous** | 454 |
| FEW | 3 | 200 | 200 | 192 | 0.50 to 1.55 | 3.10 | passes | **ambiguous** | 300 |
| FEW | 11 | 200 | 196 | 190 | 0.45 to 1.12 | 2.50 | invalid end state | **ambiguous** | 253 |
| FEW | 16 | 199 | 197 | 166 | 0.40 to 1.11 | 2.79 | invalid end state | **ambiguous** | 239 |
| MIDDLE | 0 | 60 | 60 | 56 | 0.94 to 0.97 | 1.03 | passes | **unique** | 94 |
| MIDDLE | 1 | 60 | 60 | 48 | 0.91 to 1.04 | 1.14 | passes | **unique** | 217 |
| MIDDLE | 2 | 60 | 53 | 35 | 1.00 to 1.02 | 1.02 | passes | **unique** | 146 |
| MIDDLE | 3 | 60 | 55 | 50 | 0.45 to 1.03 | 2.30 | passes | **ambiguous** | 132 |
| MIDDLE | 11 | 60 | 59 | 35 | 0.42 to 1.04 | 2.49 | invalid end state | **ambiguous** | 182 |
| MIDDLE | 16 | 60 | 57 | 31 | 0.91 to 1.07 | 1.18 | invalid end state | **unique** | 399 |
| MANY | 0 | 200 | 200 | 0 | none |  | above the check, M/N 1.74 | **stuck** | 210 |
| MANY | 1 | 199 | 196 | 167 | 0.99 to 1.02 | 1.03 | passes | **unique** | 137 |
| MANY | 2 | 199 | 172 | 137 | 0.98 to 0.99 | 1.02 | passes | **unique** | 234 |
| MANY | 3 | 200 | 199 | 146 | 0.92 to 0.99 | 1.08 | passes | **unique** | 151 |
| MANY | 11 | 199 | 182 | 134 | 0.96 to 1.02 | 1.06 | invalid end state | **unique** | 121 |
| MANY | 16 | 200 | 183 | 164 | 0.99 to 1.02 | 1.03 | invalid end state | **unique** | 195 |

"Pass" is the data check below. "Outcome" is the label rule of Part A: ambiguous when two passing areas are 1.3 apart, unique when none are, stuck when no start passes. "Invalid end state": the fit ended with a permittivity below the background.

- **Two traces: ambiguous in 6 of 6.** Between 84% and 96% of the valid ends pass, at areas a factor of 2.0 to 4.3 apart. Five of the six stay ambiguous at the tighter limit 1.21 N (the reviewer's recount); seed 0 does not.
- **Eight traces: ambiguous in 0 of 6.** Where a fit passes, the areas lie within 8% of each other and of the truth. In three seeds the default fit passes. In two it ended in an invalid state, which is a failed fit and not a fit that ended elsewhere; 67% and 82% of all starts pass there. One seed is stuck.
- **Fits that end elsewhere exist on MANY**: on seeds 1, 2, 3, 11 and 16, 19 to 53 of about 200 starts end valid, above the check, at another area (the coordinator's count). Start 0 was none of them on these six seeds. Hence the rate check below.
- **Stuck:** on MANY seed 0 all 200 starts end at one state: M/N = 1.74, 0.98 of the true area, by "no decreasing step". The truth has M/N = 1.10 there.
- **So in the user's two layouts the number of traces gives the answer away.** A policy that reads the trace count and the default fit's check, and searches nothing, is right on all twelve cases.
- **Four traces lie in between:** ambiguous in 2 of 6 seeds (areas a factor of 2.3 and 2.5 apart), unique in 4 (within 18%). Both stay ambiguous at 1.21 N. These searches had 60 starts, not 200. This is why the plan has the middle group.

### The rate check for the strict meaning of Missed

Asked by the coordinator's decision (item 1). [`rate_check.py`](../../../../experiments/tell_missed_from_ambiguous/rate_check.py) on MANY, development seeds 0 to 99: start 0 on every seed; where it ended valid and failed the check, the first 20 drawn starts too. 720 fits, no truth read.
Record: [`rate.json`](../../../../results/active_sensing/2026-12-23_check_strict_missed_rate/rate.json) (`e631c0bce`).

| Start 0's end on MANY | Seeds 0 to 19 | Seeds 20 to 99 | All 100 |
|---|---|---|---|
| passes | 10 | 41 | 51 |
| invalid end state (permittivity out of range, every one) | 4 | 14 | 18 |
| fails the check | 6 | 25 | 31 |

| What the 31 failing cases look like, from 21 starts | Seeds 0 to 19 | Seeds 20 to 99 | All |
|---|---|---|---|
| stuck: no start passes | 5 | 19 | 24 |
| agreeing in area | 1 | 2 | 3 |
| **strictly missed** | 0 | 4 | **4** |
| ambiguous | 0 | 0 | 0 |

- **The strict rate is 4% of seeds** (95% interval 1.1% to 9.9%): seeds 38, 77, 79 and 93. Three defaults shrank to 7% to 16% of the passing area and one ended at 1.5 times it; their M/N is 9 to 809.
- **So the pass line reads the strict group** (the decision's rule), **and the seed limit is 1,200, for every group** (the coordinator, 14:30 UTC). Twenty cases come with a chance of 0.83 in 600 seeds and above 0.99 in 1,200 at a 4% rate; of 0.02 and 0.82 at 2%.
- **Twenty-one starts are not 200.** A case that looks stuck may have a passing end among 200 starts. These counts say what the cases look like; they are not labels.
- **Stuck is the common failure of a valid default**: 24% of seeds, median M/N 2.6. So the stuck share is a main read-out of Part A.
- **These fits are slow**: 16 s and 323 factorisations in the mean, because no stage stops early.

### The fits that do not end, and the bound on one fit

Asked by the coordinator's decision ("A bound on one fit"). [`series_cap.py`](../../../../experiments/tell_missed_from_ambiguous/series_cap.py) runs development fits again from the same starts and records the log series of every outline on the way. No truth is read.
Summary: [`series_cap.json`](../../../../results/active_sensing/2026-12-23_add_up_the_series_terms/series_cap.json), from a replay of all 4,015 development fits with every series counted and no cap on one. One line a fit is in `fits.csv.gz` beside it (`83842c16f`). A first replay, under a cap of 131,072 on one series, is in `2026-12-23_measure_the_longest_series/`.

- **A few fits do not end.** The outline creeps towards touching itself. The log series of an outline then needs more terms, without an upper length, and its time grows with them.
  Seed 1 MANY start 1: 20,700 to 113,500 terms over 22 outlines, 3 to 13 s each, a step accepted at nearly every one while the loss stays flat (0.01595 to 0.0157). It ran over 30 minutes without an end. Seed 2 MANY start 173 and seed 6 FEW start 0 are of the same kind.
- **A cap on one series changes good fits.** All 2,629 passing fits of the development searches, with the longest series on the whole path:

| Passing fits whose path needs more than | 16,384 terms | 32,768 | 65,536 | 131,072 | Fits |
|---|---|---|---|---|---|
| FEW | 33 | 7 | 1 | 1 | 1,111 |
| MIDDLE | 11 | 4 | 2 | 1 | 691 |
| MANY | 1 | 1 | 0 | 0 | 827 |

- **Two good fits have one very long trial.** Seed 3 FEW start 45 tries one outline of 176,120 terms and seed 11 MIDDLE start 43 one of 242,045. The search steps back from it, and both end passing (M 17.4 and 48.8, after 120 s and 51 s).
  A cap ends a fit at the first trial above it, so both would fail the check under any cap up to 131,072. The other 2,627 fits end in the same state bit for bit below their longest series.
- **A cap on one series does not bound the time either.** Seed 2 MANY start 173 ran 19 minutes under a cap of 131,072 without an end: many outlines, each below the cap.
- **The sum of a fit's series tells the two kinds apart.** A good fit has at most one long trial; a fit that does not end has many in a row.
  The largest sum of a passing fit is 744,554 terms on FEW (seed 3 start 45), 581,972 on MIDDLE and 346,874 on MANY. No other passing fit is above 500,000, and all 2,629 end in the same state bit for bit when every series is counted.
  The three fits that had not ended, under the budget as built: seed 1 MANY start 1 stops at 3,069,902 terms after 711 s and seed 2 MANY start 173 at 3,998,684 after 876 s, both valid and failing the check. Seed 6 FEW start 0 ends by itself at 1,731,811 terms after 316 s.
  Without a budget seed 2 MANY start 173 does end, after 809 outlines and 7.6 million terms. None of the other 1,383 development fits that do not pass has a sum above 4 million; the largest is 2,596,823.
  **So the budget ends 2 of the 4,015 development fits, both on MANY, and no passing one.**
- **So the bound is a budget on that sum**, under "The scene, the data and the fit". Its number follows the coordinator's rule: the smallest whole million at least four times the largest sum of a passing development fit, and 4,000,000 while that sum stays at or below 1 million. Four times 744,554 is 2,978,216; the budget is 5.4 times the largest sum.

### The dry run of Part A's final code

`builder-opus`, development seeds only, in throwaway folders that are not committed. It tests the code path, not the question.
- **On `a01453d8a`** (the budget built; seeds 0 to 12, 40 starts, 2 cases a group, 496 fits), with one stop and one relaunch in it: a second launch on the running folder was refused, the stop and a relaunch over the stop file ended with their codes, the relaunch ended the run, and no fit was parked.
  **391 of 391 fits with an earlier record end in the same state and misfit bit for bit**; one fit met the budget (seed 1 MANY start 1, 677 s, fails the check).
- Every fixed group filled: 2 FEW cases (both ambiguous), 2 control (both found), 2 not valid (one default invalid, one stuck), 2 MIDDLE (both unique). **The Missed group stayed short:** its four cases are stuck on all 40 starts, so the pass line was correctly reported as not complete.
- **On the freeze `789c5e96c`** (the two items of the second check): 24 saved fits, 8 a layout and 12 of them numerical failures, repeat bit for bit and none is parked. The five fits above repeat with the same ends and sums. A small dry run on seed 0 ended with 80 of 80 fits the same (FEW ambiguous, MANY stuck).
- **Seed 93 gives the Missed label end to end** (40 starts, on the freeze): start 0 on MANY ends valid and fails the check (M 64,733 for N = 80) at an area of 2.31 cm². 3 of 40 starts pass, their areas within 0.3%, at 34.18 cm²: 14.8 times start 0's. FEW is ambiguous (12 of 40 pass). The pass line of that run is complete at one case each.

## The scene, the data and the fit

- **Scene:** free space, background permittivity 4, one body with one permittivity. Antennas on the line y = 0: 21 transmitters from −0.30 to 0.30 m, 20 receivers at the midpoints. A trace is one transmitter and one receiver at 0.4, 0.6, 0.8, 1.0 and 1.2 GHz: 10 real numbers.
- **Truth of a seed:** centre x in ±0.10 m, depth 0.08 to 0.16 m, mean radius 0.02 to 0.04 m, permittivity 5 to 16, a band-2 outline (ellipse part up to 0.35 of the radius, second modes up to 0.15), redrawn if it crosses itself or comes within 0.02 m of the line.
- **Layouts:** FEW = 2 traces near the middle (N = 20 real numbers). MANY = 8 traces over the line (N = 80). **MIDDLE** = 4 of MANY's traces, its second, fourth, fifth and seventh (N = 40); see "The middle group".
  One seed gives one case a layout, of the same body.
- **Data:** the nodal Kress route on the exact truth curve at 128 and 256 nodes, which must agree to 1e-8; the finer is kept. **Noise is added**: Gaussian, fixed by the seed and the trace.
- **eta is known simulator metadata**: 5% of the root mean square of the case's clean real numbers, set when the data are made and frozen in the case file. Nothing here estimates the noise from the observations. The fit's weighting, its discrepancy stop and the data check all use this declared eta.
- **"Not the same solver settings for making and fitting data":** nodal data, modal fit.
- **One fit** is the project's default method: `modal_muller` + `slider`, real data only, recovered contrast, band-1 warm-up on the lowest frequency, localization `none`. Then a ladder over the frequencies and one stage on all five, at band 3.
  The project's damping, step limits and iteration caps are unchanged. The discrepancy stop is on: a stage ends at M ≤ 1.21 N on its own data. No cap on one log series.
- **A budget on the series work of one fit: 4,000,000 terms.** The terms of the log series of a fit's outlines are added up, each new outline once. The fit ends at the first trial outline whose series would take the sum past the budget.
  It keeps its last accepted state, which is checked like any other end: it may pass, fail or be invalid. The fit is flagged, and every fit's sum is in its record.
  The sum is counted in the fit's own forward solve, which hands the solver what is left as its cap for that outline. Nothing under `solvers/` changes. Misfits, predictions and checks never count.
  It is deterministic: no end depends on the machine's load. The same budget holds for the label starts, the rule's starts, the finite changes and Part C.
- **The project's 1,800 s limit on one fit is switched off** (a policy field, set from `experiments/`; `a5d92cfbb`), so that no end state depends on the machine's load. The work limit of 13,412 units stays.
- **Starts:** start 0 is the default start, the project's centred 65 mm circle at (0, 0.12) m with the weak-scatterer permittivity. Every other start is a circle with centre, radius and permittivity drawn over the truth's ranges. No start reads the truth.

## The coordinator's four points

1. **Which misfit.** The project's loss has no prior on q. The fits minimise M(q) alone, and the data check and the labels read M(q) alone.
2. **Noise.** E2 adds 5% noise. The data check is the matching noise test, below.
3. **Single-start and many-start gaps** are separate records for every candidate (Part C).
4. **Upper bounds.** Every refitted gap is the lowest misfit that a search found: an upper bound. A label is one-sided in the same way: "unique" means that 200 starts found no rival.

## The data check, the quantity of interest and "differs"

- **Valid:** the outline does not cross itself (512 points), stays below y = 0.02 m, and the permittivity is in 4.2 to 60.
- **Passes the data check:** valid, and M ≤ the 95% point of the chi-square law with N degrees of freedom, at the fit's resolution and again at twice the resolution. That is 31.41 for N = 20, 55.76 for N = 40 and 101.88 for N = 80.
- **It is a declared noise tolerance.** The true object's prediction passes it in 95% of noise draws, in every layout. It gives no 95% guarantee about a fitted state, or about a pair chosen among 200 ends, and it does not count the fitted numbers: the stopped, nonlinear search has no known number to subtract.
  It sits above the solver's stop (24.2, 48.4 and 96.8), so a fit that stopped by discrepancy is not thrown out by the recomputation at twice the resolution.
- **Quantity of interest:** the area of the body, in Parts A and B.
- **Two states differ** when the larger area is at least 1.3 times the smaller (the instructions' 30%).

### What an end can be

Every end of a fit is exactly one of these. One function names it, and the labels, the rule and the tables all use it.

| Kind | Meaning | Passes |
|---|---|---|
| passes | valid, and M within the limit at both resolutions | yes |
| fails the check | valid, M computed at both resolutions, above the limit at one | no |
| invalid end state | a state came back and is not valid | no |
| check not computed | a valid state whose M could not be computed at one resolution | no |
| no end | the fit raised a known numerical failure and returned no state | no |

- **An end that is valid and passes at both resolutions is eligible, whatever the fit's stop reason.**
- The last three kinds are counted apart, per case and per part.
- **A fit that met the series budget** is one of these kinds by its last accepted state. It is flagged, and its numbers are reported per group.
- **Only a known numerical failure is an end.** The list is by name (`failures.py`): what the solver itself treats as one. Every other error writes no record and the fit is run again, twice: a resource failure (memory, files, threads), also when another error wraps it, and any unknown error.
- **A fit that raised three times is parked**: its error goes to `<run>/errors/`, all other fits go on, and the part ends with an error that names the parked fits. The same command runs them again.
  The labels are not collected while a searched case has a fit without a record. A killed worker ends the part at once; the launcher goes on by itself (see "Commands").
- In 6,477 development records no fit raised an unknown error and none was without an end; one check at twice the resolution raised, and 387 fits ended by a numerical failure with a state.

## Part A: the labels, from 200 starts

Test seeds are 100, 101, 102, … in order. A case is (seed, layout). Its 200 starts are start 0 and 199 drawn starts.
P is the set of end states that pass the data check.

The outcome is the same rule in every layout: **ambiguous** (two states of P differ), **unique** (P is not empty, no two differ) or **stuck** (P is empty). The label is that outcome, the layout and the kind of start 0's end.

| Label | Layout | The 200 starts | Start 0's end | Right answer |
|---|---|---|---|---|
| **Missed** | MANY | unique | fails the check, **and its area differs** from the passing end with the lowest M | compute more |
| Default failed, agreeing area | MANY | unique | fails the check, and its area does not differ from that end | compute more |
| Default invalid | MANY | unique | invalid end state | compute more |
| Default without a check | MANY | unique | no end, or check not computed | compute more |
| **Ambiguous** | FEW | ambiguous | any | measure more |
| Found (control) | MANY | unique | passes | stop |
| Stuck everywhere | MANY | stuck | does not pass | compute more |
| Few and unique | FEW | unique | passes / does not pass | stop / compute more |
| Few and stuck | FEW | stuck | does not pass | compute more |
| Many and ambiguous | MANY | ambiguous | any | measure more |

- **Missed has the strict meaning** (the coordinator's decision, item 1): the instructions' "the default start ends elsewhere". A failed check alone, an invalid state or an error does not show a missed area.
- **"Default failed, search passed"** is the name of the first four rows together. It was the "Missed" of the first version of this plan. It is reported with its four rows.
- **The right answer follows the outcome and start 0's check alone:** ambiguous, measure more; unique or stuck, stop if start 0 passes and compute more if not. For a stuck case "compute more" is a convention: no passing end was found.
- **The pass line reads Missed and Ambiguous only**, the two groups of the instructions, the first 20 of each in seed order. The other rows are reported with the same read-outs.

**How seeds are taken, fixed here.** Blocks of 120 seeds. In a block, start 0 is fitted on FEW and MANY of every seed: 240 fits. Then, in seed order:
- FEW cases are searched until 20 are Ambiguous.
- MANY cases whose start 0 **fails the check** are searched until 20 are Missed. A case can only count when its 200 starts have ended.
- The first 20 MANY cases whose start 0 passes are searched: the control. **Exactly 20, across blocks.**
- The first 20 MANY cases whose start 0 is an invalid end state, has no end or has no check are searched: they fill the rows "default invalid" and "default without a check". The number 20 is mine. Exactly 20 too.
- FEW cases and failing MANY cases are searched in rounds of 10, so a few cases beyond the twentieth Ambiguous or Missed may be searched; they are reported too.
  A round opens when the earlier rounds can no longer hold enough cases, whatever their unfinished fits give. The cases searched are the same as if every round had waited for its last fit.
- In every case start 0 is fitted first; the other 199 starts are queued when its record exists, also after a relaunch.
- A new block opens while a group is short, **up to 1,200 seeds** (the coordinator, after the rate check; fixed before any test seed). A group still short then is reported as short, and the pass line is not read as passed.
- **What completes the pass line:** 20 Missed and 20 Ambiguous, nothing else. The state and size of every group, MIDDLE included, are reported beside it. A short control or "not valid" group is reported as short and does not void the user's line.
- **A case whose start 0 is parked is passed over**, so that the search goes on. After the relaunch the cases are those the records alone give. A case searched only because of the parked one keeps its fits and is listed, without a label.

This order uses the kind of start 0's own end, which is part of the label, and nothing else. The membership test of the selection and of the scheduling is the same. Every case searched is reported, with its label.
- **Labels come from these searches only.** If a later step finds a passing state that differs from a "unique" case's states, the label stays and the case is counted under "label doubts".
- **One table without verdict:** the same cases with the check at 1.21 N and at the 99% point: the labels, with those that appear only there, and how often start 0's pass and the right answer change.

### The middle group (mine; kept by the coordinator's decision)

In the user's two layouts the trace count gives the answer away: on the development seeds two traces were always ambiguous, eight never. With four traces both outcomes occurred. So one more group is labelled and scored, **without selection**:
- **The MIDDLE case of the first 40 test seeds (100 to 139)**, each with 200 starts. **Since 24 December: the first 80 (100 to 179)**, decided after Part A's labels; see "Changes after Part A's labels". No case is chosen by start 0's end or by anything else. Its fits fill the pool while no other fit waits.
- Its outcome and its right answer follow the rule above.
- It has its own reading under "Pass or fail". It cannot replace the user's line, in either direction.

## Part B: the rule, at 10, 20 and 40 starts

**The situation:** the default fit of a case has ended. The rule may spend its budget and then names what that fit needs: "compute more", "measure more" or "stop".

**Its search.** Budget B is start 0 plus B − 1 starts from a second stream of the same distribution. The rule never sees the 199 label starts.
Then **finite changes**, once: taken from the FDTD repository's `inversion/shapes.py` and scaled to the body. **There are no births**: every change keeps one outline.
- They are applied to one state: the passing end with the lowest M, or the valid end with the lowest M if none passes.
- **Cut:** remove the cap of depth 0.4 of the body's extent at its far end, for the four directions along and across the line. **Extend:** push that far end outward by 0.4 of the extent, the same four directions; the push reaches back over 0.48 of the extent, the FDTD code's limit. **Open:** erode and dilate by 0.3 of the mean radius, keeping the largest part.
  Nine changes at most. A change that moves less than 1% of the area, leaves less than half of it, or is not valid is skipped and counted. It is judged on the outline as stored, the one that is refitted.
- The changed outline is stored at band 8, as every state is. **The refit begins with the warm-up, which crops it to band 4 and then moves it as it would a circle.** So a sharp cut is partly smoothed before the first full step.
- The finite changes of a budget start from that budget's own best state: up to 27 refits a case over the three budgets.
- The rule runs on every case that Part A searched. **The permittivity is moved so that area times contrast stays the same** (ours, not the FDTD repository's): size and permittivity trade against each other, and without it the warm-up would simply undo the change.
- Each changed state is refitted with the same fit. The ends join the rule's states.

**Its answer, fixed here:**

| The rule's passing states | Start 0's end | Answer |
|---|---|---|
| two of them differ | any | measure more |
| at least one, no two differ | passes | stop |
| at least one, no two differ | does not pass | compute more |
| none | does not pass | compute more |

**"Compute more" names the reason, not what is left to do**: the default fit failed for want of search. It counts as correct even when the budget found nothing.
So once the rule sees no differing pair, the default check alone separates "compute more" from "stop". Three read-outs show what the budget did beside each answer: whether it holds a passing state, whether a passing state differs in area from start 0's end, and whether the finite changes altered the answer.

**Baselines:**
- **Always compute** and **always measure**: the same answer for every case.
- **Unseen minima, a heuristic on area classes**, on the same B starts without finite changes: n valid ends in w area classes (sorted by area; a class ends where the next area is 1.3 times its smallest). The expected number of classes is w (n − 1) / (n − w − 2).
  "Compute more" if it exceeds w by 0.5 or more, or if n ≤ w + 2. Otherwise "measure more" if two passing ends differ, else "stop". The 0.5 is fixed here. The ends of a stopped fit need not be minima.
- **The rule without finite changes** is shown beside the rule.
- **Trace count** (mine), no search at all: "measure more" on FEW; on any other layout "stop" if start 0's end passes and "compute more" if not. It shows what the search adds to what is known beforehand.

**Cost**, in solves: a solve is one factorisation. Right-hand sides and seconds are counted and shown, at no price.
- **What is counted:** a fit's own solves, the 5 solves of its check at twice the resolution, and the 1 solve that sets the default start's permittivity.
- **Start 0 is sunk for every policy**: it has ended before any of them acts. So no policy pays for it, and "compute more" costs the case's **continued search**, its other 199 starts. Start 0 stays in the work actually done.
- A policy pays for its own fits, then for its answer: "compute more" is the continued search; "measure more" is 8 traces; "stop" is nothing.
- **A wrong answer also pays for the right one.** The rule's own starts are not taken off the price of the continued search.
  So a wrong "stop" costs the right answer and nothing more: this price rule has no penalty for it. The share correct is what guards against a wrong "stop".
- **Three prices of a trace:** 8 traces cost a tenth of, the same as, and ten times the mean continued search of the 40 pass-line cases. The mean is taken from Part A with the counts above, before the rule runs.
- **Work that is unknown after an error is flagged, not counted as zero.** The calls that ended are counted; a call that raised, in the fit, its final misfit or its check, is unknown work, and such fits are counted beside every total. A trial refused by the series budget costs no solve and is not unknown work.
  About 6% of the fits of the development dry run had a failed solve inside the fit. If the unknown work could decide the cost test, the results say so.
- **On lines of their own:** data generation (10 nodal solves a case), Part C's scoring solves, and the report's truth scoring.

## Part C: single-start against many-start refitted permittivity gaps

On the 20 Ambiguous cases of the pass line. **Parts A and B are about area. Part C is about permittivity** (the coordinator's decision, item 3): the user's report asks to "hold the rival's permittivity at its wrong value and let everything else adapt", and the permittivity is what the solver can hold.
- **Object 1** is the passing end of the 200 starts with the lowest M. **The rival for Part C** is the passing end with the lowest M whose contrast (permittivity minus 4) differs from object 1's by a factor of 1.3 or more.
  A case without such an end has no rival and no gap; it is counted and not replaced.
- **Candidates a:** the 8 traces of MANY and, as an anchor, the first FEW trace again. The data at a are object 1's prediction, without noise, at the case's eta.
- **Full refitted permittivity gap G(a):** the lowest M found on the old traces plus a, with the permittivity held at the rival's value and the outline free. **The area moves freely.** The area of the state behind each gap is reported over the rival's and over object 1's.
- **The refit** minimises: one stage on all frequencies at band 3, discrepancy stop off, no warm-up and no ladder (they walk away with the stop off), at most 44 iterations. A refit that ends at that cap is flagged. Its stop reason and its accepted steps are kept.
- **Six different starts** for each candidate, by actual state (outlines 1% of the area apart or more): the rival; the circle of its area at its centre; that circle at 0.8 and at 1.25 of the radius; the rival moved by a tenth of the shortest wavelength (12.5 mm) each way along the line. Reserve: the same shift in depth, deeper first, then circles at 0.64 and 1.56.
  **A refit that raised is not one of the six**: the next start of the list takes its place. Fewer than six that ended: the candidate is incomplete; the number is not lowered.
- **Sharing:** every retained end, which is every valid end, is scored on every candidate, and each candidate is refitted once more from the two best ends of the other candidates. A shared attempt that is missing or raised is recorded.
- **One hold for all of it:** the single start, the six starts, the shared refits and the unchanged rival all carry the rival's permittivity. The unchanged rival counts as a feasible point in both gaps. The single-start gap uses the refit from the rival alone.
- **Floor and excess:** G0 is the lowest M on the old traces among all retained states of the case. The excess is G(a) − G0, with the same G0 for the single-start and the many-start gap.
- **The record (the instructions' step 5):** over the complete candidates, at most 180, how often the single-start G is at least 3 times the many-start G. **That count reads G.** The same count for the excess is second, and only where the two differ by at least 1, so that two values near zero do not count.
- **Reported with it:** the eligible cases, the cases without a rival, the incomplete candidates and why, the refits that raised, the refits without an accepted step, the refits at the cap, and the denominator.
- **"Lowest known", descriptive only:** the label's passing ends whose contrast differs from object 1's by 1.3 or more on the rival's side are scored on every candidate, and the lowest is shown beside G. Those ends have other permittivities, so they say nothing about overstatement under the hold. No count is made against them.
- Every gap is recomputed at twice the resolution. R(a) is saved beside it.
- **One development case, before this change** (seed 2 FEW, `builder-opus`, with the earlier rival by area): 72 refits, 71 ended by "no decreasing step" and 1 at the cap. The single-start gap was up to 2.7 times the many-start gap. The new version gets its own dry run before Part C starts.

## Read-outs

- Per group and budget: the share answered correctly, for the rule, the rule without finite changes, the three baselines and the trace count.
- "Default failed, search passed": its four rows, with the same shares.
- The middle group: see "Pass or fail"; how many of its 40 cases have each label.
- Total cost of each over the 40 pass-line cases, at the three prices; wall time, factorisations and right-hand sides of each part, with the lines of their own named under "Cost".
- Missed: how often the budget holds a passing state, and how often one that differs in area from start 0's end.
- Every group: how often the finite changes alter the answer.
- **The stuck share, a main read-out:** how often no start of 200 passes, on all MANY cases searched, with the number of cases and how they were chosen (every case whose start 0 fails the check, in seed order up to the last round; the first 20 whose start 0 is not valid; the control cannot be stuck).
- Stuck everywhere: how often a start or a finite change of the budget reaches a passing state.
- Ambiguous: where the two differing states came from (starts or a finite change), and whether the same seed's MANY case is unique.
- Label doubts, without relabelling; skipped finite changes; ends of each kind; fits with unknown work.
- Part C's counts, with the gaps of every candidate.

## Pass or fail, fixed before any test fit

**The user's line, at 20 starts:** the rule is correct on at least 16 of the 20 Missed cases and on at least 16 of the 20 Ambiguous cases, **and** its total cost at the middle price is below that of "always compute" and of "always measure". Otherwise it fails. A group that is short after 1,200 seeds: not passed.
Budgets 10 and 40, the other prices, the other rows, the middle group and Part C are shown beside it and cannot replace it.

**If the user's line passes, the results say this and no more** (the review's wording): "The rule met the two selected-group thresholds and cost less than both constant actions at the stated prices. Layout and the default check alone answered every selected case at lower cost."
The no-search comparison stands beside the line. The cost test cannot show a saving over a policy that knows the layout.

**The middle group's reading, at 20 starts** (the coordinator's decision), split by the right answer:
- One side is the cases whose right answer is "measure more". The other side is all the others, where the exact answer of the three is needed: "compute more" for a stuck case, "stop" for a unique case whose start 0 passes.
- A side holds when the rule is correct on at least 80% of it, rounded up to whole cases.
- With fewer than 8 cases on either side there is no overall reading: counts only. Otherwise the reading holds when both sides hold.
- Shown with it: the table of the right answer against the answer given, the number of stuck cases, and the same reading without them.
- If the user's line passes and this reading fails, the results say so first: the fixed-layout test failed. That alone does not name the cause.

**What I expect, written before the run:**

- **Missed is the easy half, by construction.** Start 0 fails the check there, so the rule answers "compute more" unless two of its own passing states differ: a false rival that the 200 starts did not find. On the development MANY seeds the passing areas lay within 8% of each other. I expect 18 or more of 20.
- **The strict meaning adds a read-out, not a harder test:** how often 20 starts repair the miss. In the four cases of the rate check 1, 2, 3 and 13 of 21 starts passed. So I expect a repair in most cases at 20 starts, not in all.
- **Ambiguous looks easy too.** With two traces nearly every start of a development seed passed, at another area. Ten starts should find two that differ. I expect 18 or more of 20.
- **So I expect the user's line to pass, and the trace count to pass it as well**, at no search cost. If the Missed group ends short, the line is not passed.
- **The middle group is where the rule can fail**: a unique case called ambiguous by a false rival, or an ambiguous case whose second side a short search does not find. I do not know which way it goes.
- **Cost:** at the middle price the cost test adds little once both groups pass. At 20 starts the rule's own fits are about a seventh of a continued search: 19 starts and up to 9 refits against 199 starts.
- **Stuck everywhere will be the largest group of failed defaults on MANY**, about a quarter of the seeds. No answer of the three helps there within 200 starts; "compute more" is the convention.
- **Part C:** G contains the floor, near N = 20 on these cases, so a threefold count on G needs a large single-start excess. I expect few such candidates for G and more for the excess.

## My choices, and what the decision made of them

| # | Choice | Why | After the review |
|---|---|---|---|
| 1 | The data check is the 95% chi-square point of N, at both resolutions | The brief's point 2; the same coverage in every layout; clear of the solver's stop | Kept, as a declared tolerance |
| 2 | Band 3, discrepancy stop on, no cap on one log series; a budget of 4,000,000 on a fit's summed series terms | The model check; a cap on one series changes good fits at every length measured, and two passing fits have one trial above 131,072 terms; a fit that does not end is many long series in a row | Accepted; the budget and its rule are the coordinator's decision on the bound |
| 3 | "Missed" needs start 0's end outside P; it need not differ in area | A failed check is a failed fit | **Replaced**: Missed is strict; the old group is "default failed, search passed" |
| 4 | The answer names the reason for the default fit's state | The instructions' two groups; the practical state is read out beside it | Accepted, with three more read-outs |
| 5 | The rule's starts are a second stream | A short search must not be a part of the search that made the label | Accepted |
| 6 | The finite changes, their sizes and the permittivity move | The FDTD repository's three moves, scaled to bodies of a quarter wavelength | Accepted |
| 7 | Seeds in blocks, searched in an order set by start 0's end | Missed cases are rare; the order reads nothing but the label's own first fit | Accepted, with the strict membership; the limit is 1,200 seeds |
| 8 | Prices tied to the mean search | The middle is the point of equal price, not a number picked to pass | Accepted, on the continued search and the corrected counts |
| 9 | Part C holds the permittivity and checks the area | No area hold exists without a change under `solvers/` | **Replaced**: Part C is the permittivity gap; the area is free |
| 10 | The unseen-minima baseline counts area classes of valid ends, threshold 0.5 | End states are not minima when the stop is on; classes are what the answer needs | Accepted, named a heuristic |
| 11 | A third layout of four traces, 40 seeds without selection, with its own reading | In the user's two layouts the trace count gives the answer; here it does not | Accepted for good |
| 12 | The trace-count baseline | It costs nothing and shows whether the search earns its solves | Accepted |
| 13 | New: 20 cases of "default invalid or without a check" are searched | The decision asks for those rows; a fixed number, like the control | For the coordinator's check |

## Left out

- **Look-ahead births and "one body against two": left out, by the user's word.** On 24 December 2026 the coordinator asked "Shall I start the final part of E2 with one body only, without look-ahead births?" and the user said **"ok"**. They are not built. The default method fits one outline, and a second body needs the region path (`fit_regions`), another fit with other settings.
  So E2 covers one body and reads "ambiguous" from area alone. The results say that look-ahead births and "one body against two" were left out, and that two bodies were not tested. No two-body attempt is added to the label searches; the labels stay as committed (`7c83ebfbc`).
  The launcher stopped after Part A. Parts B and C start by their own command, after the coordinator's second go of 24 December ([decision](decision_plan_coordinator.md), "Go for Parts B and C"), on the package at `9bd5f4357`.
- **Quick refitted gap and information gain**: E2's instructions do not ask for them.
- **Polarisation**: one field component, as in the instructions' E4.

## Run budget

Timed on development seeds on 23 December, with about 22 of the machine's 24 threads busy:
- **One fit with its check**, in the complete first dry run (seeds 0 to 3, 200 starts, 2,398 fits in 39 minutes at 10 workers): FEW 8.3 s in the mean (median 2.9 s), MANY 9.5 s (2.0 s), MIDDLE 7.2 s (1.6 s). The review counted 11.5 s FEW, 7.7 s MIDDLE and 9.6 s MANY on the earlier searches.
- **Cases whose default fails the check are slow:** 16 s a fit in the rate check, 8 s in the dry run of the final code (4 cases, 40 starts). Most of them are stuck.
- **A slow tail:** 54 of those 2,398 fits ran over 60 s, with 14% (FEW), 47% (MANY) and 31% (MIDDLE) of the time, on outlines that nearly touch themselves; the longest that ended took 400 s, and two did not end.
  **The series budget ends such a fit** after about 15 minutes on the shared machine (711 s and 876 s for the two that had not ended). A stop waits for the running fits, so it can take that long.
- **What the fits at the budget add** (asked by the coordinator): 2 of the 4,015 development fits meet it, 0.05%; both are MANY, 2 of 1,894 or 0.11%, and none of 1,201 FEW or 920 MIDDLE fits. Three quarters or more of Part A's fits are MANY, so I use the MANY rate.
  At 13 minutes a fit (636 to 876 s measured) that is about 40 fits and 9 core-hours at 54,000 fits, and about 90 fits and 19 core-hours at 99,000: 5% more. At the upper 95% limit of the rate (0.33%) it is 29 and 60 core-hours. All fits of all cases go through one pool, so a slow fit holds nothing back. A fit peaks near 0.6 GB.
- **A block** is 240 default fits and about 37 searches of failing MANY defaults (31% of seeds). The other groups are fixed: about 30 FEW searches, 20 control, 20 not valid, 40 MIDDLE.

| Part A, by how soon 20 Missed cases are found | Seeds | Searches | Fits | Core-hours | At 14 workers |
|---|---|---|---|---|---|
| a 10% rate | 240 | about 170 | 35,000 | 105 | 8 h |
| the 4% of the rate check | 600 | about 265 | 54,000 | 190 | 14 h |
| **worst case: the group is still short** | 1,200 | about 480 | 99,000 | 390 | **28 h** |

- **Part B:** 39 new starts and at most 27 refits a case, on every case searched: 17,500 fits at 265 cases (about 4 h), 32,000 at 480 (about 8 h). **Part C:** about 75 one-stage refits a case, 20 cases: minutes (96 s of fits on one development case).
- **Machine:** the launch runs at `nice -n 10`, one thread a worker, under the memory guard (nothing starts below 8 GB free). Another user has jobs on the machine again. The worker count leaves them their threads: 23 minus the threads they use at the launch, at most 20; 14 if they use 9, as earlier today.
- **No stop on time.** These are estimates from development seeds; the results give the real totals.

## Commands and outputs

Code: `experiments/tell_missed_from_ambiguous/`, with tests: the fit and its series budget (`line_fit.py`), the label search over one pool (`label.py`, `pool.py`), which errors are an end (`failures.py`), the checks and labels (`checks.py`), the finite changes (`finite_changes.py`), the rule, the baselines and the cost (`rule.py`), the refitted gaps (`gaps.py`), the report (`report.py`), the launcher (`launch.sh`), the rate check (`rate_check.py`) and the series measurement (`series_cap.py`).
Run folder: `results/active_sensing/<launch date>_tell_missed_from_ambiguous/`, called `<run>` below.

**Two goes, two commands.** The launcher stops after Part A.

```bash
# 1. After the coordinator's first go: Part A and the labels. It stops there.
setsid nohup nice -n 10 experiments/tell_missed_from_ambiguous/launch.sh <launch date> <workers> a --test-seeds >/dev/null 2>&1 &
#    then commit <run>/labels.json and <run>/fits.csv.gz

# 1b. 24 December, the middle group at 80 seeds: the same folder and code, after  git mv <run>/part_a.json <run>/part_a_middle_40.json
setsid nohup nice -n 10 experiments/tell_missed_from_ambiguous/launch.sh 2026-12-23 <workers> a --test-seeds --middle 80 >/dev/null 2>&1 &
#    then check the 231 old labels and the pass line, and commit <run>/labels.json, <run>/fits.csv.gz and <run>/part_a.json

# 2. After the coordinator's second go (24 December, with the user's word on births: one body only): Parts B and C.
setsid nohup nice -n 10 experiments/tell_missed_from_ambiguous/launch.sh <launch date> <workers> bc >/dev/null 2>&1 &
#    then commit <run>/answers.json, <run>/rule_fits.csv.gz and <run>/gaps.json

# 3. Last, the report. It is the only step that reads the truth.
PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -m experiments.tell_missed_from_ambiguous.report \
    --out <run> --figures docs/iterations/choose_measurements_actively/02_tell_a_missed_fit_from_ambiguous_data/figures
```

- `<workers>` is set at the launch as "Run budget" says, and written in the log. The sizes are the code's defaults: blocks of 120 seeds, up to 10 blocks, 200 starts, 40 MIDDLE seeds.
- State: `<run>/launch.state` and `<run>/part_*.state.json`. Log: `<run>/launch.log`. To stop: `touch <run>/stop`; the running fits end first. To continue: `rm <run>/stop`, then the same command: a fit with a record is not run again. **There is no stop on time.**
- On a test-seed run every part refuses uncommitted code, and Parts B and C refuse to start before the labels are committed.
- **One launcher a run folder:** the launcher and every process it starts hold a lock on `<run>/launch.lock`, so a second launch is refused while any of them lives.
- **After a killed worker** the launcher waits a minute and goes on by itself, at most twice in one launch; then it ends with an error. **With parked fits** the part ends with exit 8 when all others have ended; the same command runs the parked ones again.
- Only `report.py` reads the truth, and only to describe the cases. No label, start, rule or threshold reads it.
- **Part A's code is frozen at `789c5e96c`**: accepted by the coordinator after two checks by `reviewer-codex`. A change to it before the launch is told to the coordinator first.
- **This plan fixes the rule and every number in it before Part A starts on the test seeds.** The labels never read the rule. The code of Parts B and C is tested on development seeds only and pushed before their go; each part records its commit in the log.
- Committed: one compact line per fit, the labels, the rule's answers, the gaps and the summary, about 5 MB at most. Step-by-step records stay local with checksums.
- Report: `results.md` here, with one figure: per group and budget, the share correct of each policy.

## Limits known beforehand

- **One scene family, one body, one noise level, antennas on one line.** No births: the one-body question only.
- **The labels are one-sided**, and most of the 200 starts end at the same state, so 200 starts are far fewer than 200 looks.
- **Missed is detected by the check alone, and the trace count separates the user's two groups.** The test of the rule is the middle group and the false rivals.
- **The middle group is 40 cases of one layout**, split by chance between the answers; one side may be too small to read. Its development searches had 60 starts.
- **The check is a declared tolerance and does not count fitted numbers.** With N = 20 it lets through fits well above the best one. eta is the simulator's, not an estimate.
- **Part C answers the permittivity question**, not the area question of Parts A and B.
- **A wrong "stop" has no penalty in the price rule.** The share correct is what guards against it.
- **A fit that meets the series budget ends early**, at a state the fit without a budget might have left. On the development seeds no passing fit comes within a factor of four of the budget. Such fits are flagged and counted per group.
- **The fit can stall at a state no start of the search left** (stuck everywhere). That is a limit of the default method on this scene, found on the development seeds; the damping and the caps are not tuned here.
