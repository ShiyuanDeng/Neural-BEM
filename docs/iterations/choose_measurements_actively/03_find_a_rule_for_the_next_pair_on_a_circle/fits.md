# Fits: the fast fitter, second states and the ceiling

Written by `investigator-fits`, 26 December 2026. Plan: [`plan.md`](plan.md). Rounds and rules: `rounds.md` (by `investigator-pairs`).
Code: `experiments/choose_next_pair/` (`model.py`, `fitter.py`, `valley.py`, `round0.py`, `poorer.py`, `test_fits.py`, `gpu_slot.sh`).
Raw outputs: `results/active_sensing/2026-12-26_next_pair_on_a_circle/` (`fitter/`, `round0/`).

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
Each arm is scored on draws it was not chosen on. Main start, first 16 shapes (the other 48 follow):

| Arm | Area error | Image error |
|---|---|---|
| Now, two pairs | 0.311 | 0.528 |
| Average candidate | 0.139 | 0.360 |
| Best single pair for all shapes, chosen on the other shapes | 0.111 | 0.327 |
| (48,50) | 0.110 | 0.319 |
| Close pair aimed at the fitted centre (no truth) | 0.116 | 0.333 |
| Best pair of the shape, named with the truth | 0.098 | 0.291 |

- Best of the shape against best single pair: 0.013 lower in area error (95% interval 0.001 to 0.027), 0.037 lower in image error (0.010 to 0.072).
- Best single pair against the average candidate: 0.028 lower (0.010 to 0.046).
- One noise draw moves the area error by 0.066; the candidates' true means differ by 0.050.
- So at three pairs a rule that knew the truth could win about 12% over one good fixed pair. Most of the gain is in not choosing a poor pair.
- Good fixed pairs are close pairs away from the two start places ((10,14), (10,12), (44,48), (46,48)). Poor ones are wide pairs and pairs beside a start pair.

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
| Circle, then ellipse, then all | 9 | 4,300 | |
| 32 more starts around the best end, all free | 9 | 4,200 | keeps every end of the first search |

- More starts do not help, and the frequency ladder changes nothing: the circle fit lands in the same place either way.
- What decides the basin is the way from the circle to the outline. An ellipse stage or a second search around the best end frees 9 of 11.
- The baseline (circle, then all) is kept for the rounds, so every arm has the same search. The count of missed shapes is reported beside each result.

## 5. Poorer data and the valley

Filled when the runs end.
