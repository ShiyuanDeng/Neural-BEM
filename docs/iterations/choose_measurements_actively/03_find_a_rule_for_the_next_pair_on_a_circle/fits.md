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

## 4. Round 0

Sections 4 and 5 are filled when the runs end; the numbers so far are in `rounds.md`.
