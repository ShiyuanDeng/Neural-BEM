# Plan: tell a missed fit from ambiguous data (E2, a simulated line array)

**Written on 23 December 2026 by `investigator-fable`, on the coordinator's [brief](../brief_investigator_fable.md).** No fit of this plan has run.
It runs E2 of the user's [instructions](../source_experiment_instructions.md) with their names: q, F(q), eta, M(q), rival, R(a), full refitted gap.
**Not TG-002**: a simulated line array with many starts, by the user's written instructions (the coordinator's decision).
The code so far is `builder-opus`'s [`experiments/tell_missed_from_ambiguous/`](../../../../experiments/tell_missed_from_ambiguous/): scene, data, one fit, many starts. The rest is written before the run and pushed with this plan's revision.

## Questions

1. **When a default fit's answer is wrong or unsafe, does the rule name the reason?** The search missed a fit: compute more. The data cannot tell: measure more.
2. **How large a search does it need** (10, 20 or 40 starts), and what do the finite changes add?
3. **How often does a single-start refit overstate a refitted gap by three times or more?**

## Who chose what

| Choice | Who |
|---|---|
| E2 itself: line array, background 4, two groups of 20 or more, labels from a 200-start search, budgets 10, 20 and 40, the three answers, the three baselines, three price ratios, the single-start record, the pass line | The user, instructions of 22 December 2026 |
| Outside TG-002; the project solver as physics (`modal_muller` fits, nodal Kress data at a finer node count); nothing under `solvers/`; the toy gives the scene family and ideas only; the four points below | The coordinator, brief of 23 December 2026 |
| "do not cut cases, starts, draws or rules to meet a time" | The user through the coordinator, 23 December 2026 |
| Everything under "My choices" | `investigator-fable`, proposed here for the review |

## What the development seeds showed

Seeds 0 to 19 are development seeds. **No test case uses them.** I looked at them before writing this plan, and the truth was read there.
- **Model check** (`builder-opus`, 480 fits that start at the truth or at the truth's circle): the truth's own M is the same at both resolutions to 4e-14, so the modal fit adds no model error to nodal data.
  With the discrepancy stop off, a fit started at the truth walks away (M/N up to 507): the early stages fit the noise of a few numbers. With it on, band 3 keeps the truth in 20 of 20 MANY and 18 of 20 FEW cases and is the cheapest.
- **Most starts of one case end at the same state.** The warm-up fits a circle to the lowest frequency, and with eight traces that circle is the same from almost every start.
- **Eight traces settle the area** where a fit passes: seed 1, 167 passing ends of 199, areas within 3% of each other and of the truth.
- **Stuck everywhere:** on MANY seed 0 every start so far ends at one state with the right area and M/N = 1.74, "no decreasing step". The truth has M/N = 1.10. The model check points to about a third of the MANY seeds.
- **The default start**, one fit per seed: on MANY it passes in 10 of 20, ends valid but above the check in 6, and blows up in 4 (permittivity below the background, an invalid state). On FEW it passes in 7 of 20, three of them with an area 37% to 48% off the truth.
- **Two traces leave the area open** in two of three seeds so far: passing areas from 0.42 to 1.29 of the truth (seed 2), 0.63 to 1.12 (seed 1), 1.08 to 1.20 (seed 0).

The 200-start development searches of seeds 0, 1, 2, 3, 11 and 16 are still running; their table is added to this plan before the review.

## The scene, the data and the fit

- **Scene:** free space, background permittivity 4, one body with one permittivity. Antennas on the line y = 0: 21 transmitters from −0.30 to 0.30 m, 20 receivers at the midpoints. A trace is one transmitter and one receiver at 0.4, 0.6, 0.8, 1.0 and 1.2 GHz: 10 real numbers.
- **Truth of a seed:** centre x in ±0.10 m, depth 0.08 to 0.16 m, mean radius 0.02 to 0.04 m, permittivity 5 to 16, a band-2 outline (ellipse part up to 0.35 of the radius, second modes up to 0.15), redrawn if it crosses itself or comes within 0.02 m of the line.
- **Layouts:** FEW = 2 traces near the middle (N = 20 real numbers). MANY = 8 traces over the line (N = 80). One seed gives one FEW case and one MANY case of the same body.
- **Data:** the nodal Kress route on the exact truth curve at 128 and 256 nodes, which must agree to 1e-8; the finer is kept. **Noise is added**: Gaussian, eta = 5% of the root mean square of the case's clean real numbers, fixed by the seed and the trace.
- **"Not the same solver settings for making and fitting data":** nodal data, modal fit.
- **One fit** is the project's default method: `modal_muller` + `slider`, real data only, recovered contrast, band-1 warm-up on the lowest frequency, localization `none`. Then a ladder over the frequencies and one stage on all five, at band 3.
  The project's damping, step limits and iteration caps are unchanged. The discrepancy stop is on: a stage ends at M ≤ 1.21 N on its own data. No log-series cap.
- **The project's 1,800 s limit on one fit is switched off** (a policy field, set from `experiments/`), so that no end state depends on the machine's load. The work limit stays. If it cannot be switched off without a change under `solvers/`, it stays and the fits that end by it are listed.
- **Starts:** start 0 is the default start, the project's centred 65 mm circle at (0, 0.12) m with the weak-scatterer permittivity. Every other start is a circle with centre, radius and permittivity drawn over the truth's ranges. No start reads the truth.

## The coordinator's four points

1. **Which misfit.** The project's loss has no prior on q. The fits minimise M(q) alone, and the data check and the labels read M(q) alone.
2. **Noise.** E2 adds 5% noise. The data check is the matching noise test, below.
3. **Single-start and many-start gaps** are separate records for every candidate (Part C).
4. **Upper bounds.** Every refitted gap is the lowest misfit that a search found: an upper bound. A label is one-sided in the same way: "unique" means that 200 starts found no rival.

## The data check, the quantity of interest and "differs"

- **Valid:** the outline does not cross itself (512 points), stays below y = 0.02 m, and the permittivity is in 4.2 to 60.
- **Passes the data check:** valid, and M ≤ the 95% point of the chi-square law with N degrees of freedom, at the fit's resolution and again at twice the resolution. That is 31.41 for N = 20 and 101.88 for N = 80.
  The true object passes it in 95% of noise draws, in both layouts. It claims nothing sharper: it does not count the fitted numbers.
  It sits above the solver's stop (24.2 and 96.8), so a fit that stopped by discrepancy is not thrown out by the recomputation at twice the resolution.
- **Quantity of interest:** the area of the body.
- **Two states differ** when the larger area is at least 1.3 times the smaller (the instructions' 30%).
- **"One body against two" is left out.** See "Left out".

## Part A: the labels, from 200 starts

Test seeds are 100, 101, 102, … in order. A case is (seed, layout). Its 200 starts are start 0 and 199 drawn starts.
P is the set of end states that pass the data check.

| Label | Layout | The 200 starts | Start 0's end | Right answer |
|---|---|---|---|---|
| **Missed** | MANY | P is not empty and no two of its states differ | not in P | compute more |
| **Ambiguous** | FEW | two states of P differ | any | measure more |
| Found (control) | MANY | P is not empty and no two differ | in P | stop |
| Stuck everywhere | MANY | P is empty | not in P | compute more |
| Few and unique | FEW | P is not empty and no two differ | in P / not in P | stop / compute more |
| Many and ambiguous | MANY | two states of P differ | any | measure more |

- **The pass line reads Missed and Ambiguous only**, the two groups of the instructions, the first 20 of each in seed order. The other rows are reported with the same read-outs.
- **How seeds are taken, fixed here:** blocks of 120 seeds. In a block, start 0 is fitted on both layouts of every seed. Then, in seed order:
  FEW cases are searched until 20 are Ambiguous; MANY cases whose start 0 does not pass are searched until 20 are Missed; the first 20 MANY cases whose start 0 passes are searched for the control.
  The searches go in rounds of 10 cases a group, so a few cases beyond the twentieth may be searched; they are reported too.
  A new block opens while a group is short, up to 600 seeds. A group still short then is reported as short, and the pass line is not read as passed.
- This order uses start 0's own end, which is part of the label, and nothing else. Every case searched is reported, with its label.
- **Labels come from these searches only.** If a later step finds a passing state that differs from a "unique" case's states, the label stays and the case is counted under "label doubts".
- **One table without verdict:** the labels again with the check at 1.21 N and at the 99% point.

## Part B: the rule, at 10, 20 and 40 starts

**The situation:** the default fit of a case has ended. The rule may spend its budget and then names what that fit needs: "compute more", "measure more" or "stop".

**Its search.** Budget B is start 0 plus B − 1 starts from a second stream of the same distribution. The rule never sees the 199 label starts.
Then **finite changes**, once: taken from the FDTD repository's `inversion/shapes.py` and scaled to the body.
- They are applied to one state: the passing end with the lowest M, or the valid end with the lowest M if none passes.
- **Cut:** remove the cap of depth 0.4 of the body's extent at its far end, for the four directions along and across the line. **Extend:** push that far end outward by 0.4 of the extent, the same four directions. **Open:** erode and dilate by 0.3 of the mean radius, keeping the largest part.
  Nine changes at most. A change that moves less than 1% of the area, leaves less than half of it, or is not valid is skipped and counted.
- The changed outline is stored at the fit's own band. **The permittivity is moved so that area times contrast stays the same** (ours, not the FDTD repository's): size and permittivity trade against each other, and without it the warm-up would simply undo the change.
- Each changed state is refitted with the same fit. The ends join the rule's states.

**Its answer, fixed here:**

| The rule's passing states | Start 0's end | Answer |
|---|---|---|
| two of them differ | any | measure more |
| at least one, no two differ | passes | stop |
| at least one, no two differ | does not pass | compute more |
| none | does not pass | compute more |

**"Compute more" names the reason, not what is left to do**: the default fit failed for want of search. Whether the budget has already found a passing fit is read out beside it.

**Baselines:**
- **Always compute** and **always measure**: the same answer for every case.
- **Unseen minima**, on the same B starts without finite changes: n valid ends in w area classes (sorted by area; a class ends where the next area is 1.3 times its smallest). The expected number of classes is w (n − 1) / (n − w − 2).
  "Compute more" if it exceeds w by 0.5 or more, or if n ≤ w + 2. Otherwise "measure more" if two passing ends differ, else "stop". The 0.5 is fixed here.
- **The rule without finite changes** is shown beside the rule.

**Cost**, in solves: a solve is one factorisation, as the fit counts them. Right-hand sides are counted and shown, at no price.
- A policy pays for its own fits. Then for its answer: "compute more" is the case's full 200-start search; "measure more" is 8 traces; "stop" is nothing.
- **A wrong answer also pays for the right one.** The rule's own starts are not taken off the price of the full search.
- **Three prices of a trace:** 8 traces cost a tenth of, the same as, and ten times the mean full search of the 40 pass-line cases. The middle price is where neither "always" baseline has the price on its side. The mean is taken from Part A, before the rule runs.

## Part C: single-start against many-start refitted gaps

On the 20 Ambiguous cases of the pass line. **Object 1** is the passing end of the 200 starts with the lowest M. **The rival** is the passing end with the lowest M among those that differ from object 1.
- **Candidates a:** the 8 traces of MANY and, as an anchor, the first FEW trace again. The data at a are object 1's prediction, without noise, at the case's eta.
- **Full refitted gap G(a):** the lowest M found on the old traces plus a, over states that still differ from object 1 on the rival's side.
- **What is held.** The dispute is the area; the solver can hold the permittivity, not the area. Size and permittivity trade against each other, so each refit holds the rival's permittivity, and **every retained solution is checked to be valid and still on the rival's side of the 1.3 line**. One that is not is left out and counted.
  This asks "can a body that differs still fit?". It is weaker than holding the area at the rival's exact value and can only give a smaller gap.
- **The refit** minimises: one stage on all frequencies at band 3, discrepancy stop off, no warm-up and no ladder (they walk away with the stop off), at most 44 iterations. A refit that ends at that cap is flagged.
- **Six different starts**, by actual state: the rival; the circle of its area at its centre; that circle at 0.8 and at 1.25 of the radius; the rival moved by a tenth of the shortest wavelength (12.5 mm) each way along the line. Reserve: the same shift in depth, then circles at 0.64 and 1.56. Fewer than six valid ones: the candidate is incomplete; the number is not lowered.
- **Sharing:** every retained end state is scored on every candidate, and each candidate is refitted once more from the two best end states of the other candidates.
- **The unchanged rival counts as a feasible point** in both gaps. The single-start gap uses the refit from the rival alone.
- **Floor and excess:** G0 is the lowest M on the old traces among all retained states of the case. The excess is G(a) − G0.
- **The record (the instructions' step 5):** over all candidates, how often the single-start gap is at least 3 times the many-start gap. Counted for G and for the excess; for the excess only where the two differ by at least 1, so that two values near zero do not count.
- Every gap is recomputed at twice the resolution. R(a) is saved beside it.

## Read-outs

- Per group and budget: the share answered correctly, for the rule, the rule without finite changes and the three baselines.
- Total cost of each over the 40 pass-line cases, at the three prices; wall time, factorisations and right-hand sides of each part.
- Missed: how often the budget already holds a passing state.
- Stuck everywhere: how often a finite change reaches a passing state. No restart can.
- Ambiguous: where the two differing states came from (starts or a finite change), and whether the same seed's MANY case is unique.
- Label doubts; skipped finite changes; fits that failed.
- Part C's counts, with the gaps of every candidate.

## Pass or fail, fixed before any test fit

**The user's line, at 20 starts:** the rule is correct on at least 16 of the 20 Missed cases and on at least 16 of the 20 Ambiguous cases, **and** its total cost at the middle price is below that of "always compute" and of "always measure". Otherwise it fails.
Budgets 10 and 40, the other prices, the other rows and Part C are shown beside it and cannot replace it.

**What I expect, written before the run:**
- **Missed is the easy half.** With a declared noise level the data check alone shows that the default fit failed. The rule can go wrong there in one way only: a passing state that differs, which the 200 starts did not find. I expect 18 or more of 20.
- **On the development seeds a "missed" default fit is mostly one that blew up.** The cases closest to the report's G04 are "stuck everywhere", and the label cannot call them missed, because no start passes. They are a read-out, not part of the line.
- **Ambiguous is the real test**: does a short search find both sides? I do not know. The warm-up pulls starts together, which works against it.
- **At the middle price the cost test adds little** once both groups pass: the rule's own fits are about a fifth of a full search.

## My choices, for the review

| # | Choice | Why |
|---|---|---|
| 1 | The data check is the 95% chi-square point of N, at both resolutions | The brief's point 2; the same coverage in both layouts; clear of the solver's stop |
| 2 | Band 3, discrepancy stop on, no log-series cap | The model check; a cap at 1,024 removed fits that passed |
| 3 | "Missed" needs start 0's end outside P; it need not differ in area | A failed check is a failed fit; an end that passed and differed would make the case ambiguous |
| 4 | The answer names the reason for the default fit's state | The instructions' two groups; the practical state is read out beside it |
| 5 | The rule's starts are a second stream | A short search must not be a part of the search that made the label |
| 6 | The finite changes, their sizes and the permittivity move | The FDTD repository's three moves, scaled to bodies of a quarter wavelength |
| 7 | Seeds in blocks, searched in an order set by start 0's end | Missed cases are rare; the order reads nothing but the label's own first fit |
| 8 | Prices tied to the mean full search | The middle is the point of equal price, not a number picked to pass |
| 9 | Part C holds the permittivity and checks the area | No area hold exists without a change under `solvers/` |
| 10 | The unseen-minima baseline counts area classes of valid ends, threshold 0.5 | End states are not minima when the stop is on; classes are what the answer needs |

## Left out, for the coordinator to accept or change

- **Look-ahead births and "one body against two".** The default method fits one outline. A second body needs the region path (`fit_regions`), another fit with other settings. Here two states differ by area alone.
- **Quick refitted gap and information gain**: E2's instructions do not ask for them.
- **Polarisation**: one field component, as in the instructions' E4.

## Run budget

Timed on the development seeds under today's load (other users and E1 on the machine):
- One fit: FEW median 1 to 7 s, mean 2 to 13 s; MANY median 0.8 to 2.3 s, mean 3 to 7 s. A fit peaks near 0.9 GB.
- **A slow tail:** about one fit in 200 runs for minutes (one MANY start passed 440 s) on outlines that nearly touch themselves. All fits of all cases go through one pool, so a slow fit holds nothing back.
- Part A: about 480 default fits a block, then about 30 FEW searches, about 115 MANY searches of failed defaults and 20 of the control for two blocks: about 33,000 fits, 35 to 50 core-hours without the tail.
- Part B: 39 new starts and at most 27 refits a case, about 100 cases: at most 6,600 fits. Part C: about 75 one-stage refits a case, 20 cases.
- 14 workers, one thread each, under the memory guard. **No stop on time.** These are estimates; the first block is timed and the totals are corrected in the results.

## Commands and outputs

Written by `builder-opus` on my brief and pushed before any test fit, with tests: the label search over one pool (`label.py`), the finite changes (`finite_changes.py`), the rule, the baselines and the cost (`rule.py`), the refitted gaps (`gaps.py`), the report (`report.py`) and a launcher with a state file and a stop file.
Run folder: `results/active_sensing/<launch date>_tell_missed_from_ambiguous/`. The exact commands are added here with the code, before the go.
- Only `report.py` reads the truth, and only to describe the cases. No label, start, rule or threshold reads it.
- **This plan fixes the rule and every number in it before Part A starts on the test seeds.** The labels never read the rule. The rule's code is tested on the development seeds only and pushed before Part B; each part records its commit.
- Committed: one compact record per fit, the labels, the rule's answers, the gaps and the summary, about 5 MB at most. Step-by-step records stay local with checksums.
- Report: `results.md` here, with one figure: per group and budget, the share correct of each policy.

## Limits known beforehand

- **One scene family, one body, one noise level, antennas on one line.**
- **The labels are one-sided**, and most of the 200 starts end at the same state, so 200 starts are far fewer than 200 looks.
- **Missed, as defined, is detected by the check alone.** The test of the rule is the Ambiguous group and the false rivals.
- **The check does not count fitted numbers.** With N = 20 it lets through fits well above the best one.
- **Part C's hold is the permittivity**, with the area checked, not held.
- **A wrong "stop" is priced like any wrong answer.** The share correct, not the cost, is what guards against it.
- **The fit can stall at a state no start leaves** (stuck everywhere). That is a limit of the default method on this scene, found on the development seeds; the damping and the caps are not tuned here.
