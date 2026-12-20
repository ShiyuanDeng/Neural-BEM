# Review: plan 03, tracking a turning target from a known first frame

Written 20 December 2026 by `opus-diagnostic` (Opus 5.5, Herdr w6:p2), at the coordinator's request.
It reviews [plan.md](plan.md) at `84377afe4`. I read the plan, [assessment ideas 2 and 3](../01_assess_what_to_borrow_from_fourier_shape_tracking/assessment.md), the [start study results](../../assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/results.md) and the code named below.
A driver for this plan landed while I reviewed (`2be362d11`). I read it only where it settles a point in the plan.
**No fit and no forward solve ran.** One geometry-only check ran: [script](review_opus_diagnostic_start_errors.py), [output](review_opus_diagnostic_start_errors_output.txt).

## Verdict: fix

There is one must-fix. It changes the reading rules and the heatmap only. It needs no extra fits.

## Must fix

**1. Starts already within 5% would be read as corrections.** The pass rule only checks the end error. Several planned starts pass before any fit:

- **1 mm shift:** 7 of 9 starts are already at or below 5%: 3.1% to 5.0% (kite 4.995%). Only hook (5.4%) and Aphex Twin (8.9%) start above it.
- **45° turn of cog:** the start is at 0.000%, because cog repeats every 45°.
- **The known-turn arm on every frame:** frame 0 is given exactly, so the turned start is the exact truth of frame 1 (0.000%). It stays near 0% while the fits hold.

So "the largest tested step for which every smaller step passed" would credit 1 mm to cases where the fit had nothing to correct. The heatmap title, "after correcting a moved start", says the same. A "9 of 9 at 1 mm" slide on Monday would overstate the result.

**Fix:**

- Record the start error next to every end error in every reading.
- Label a pass **held** when its start was already at or below 5%, and **corrected** when it started above 5%.
- Build the tested range from corrected passes only. Say the 1 mm column is not a test for those seven cases.
- In the heatmap, print start → end in each cell and mark held cells. Add the zero-move anchor column the plan names; the driver leaves it out.
- Say that the known-turn arm only tests whether a 0% start stays at 0% on new data. Its passes show that exact motion holds the fit, not how far motion can be wrong.

The 2 mm test is fair as planned. Every 2 mm start is above 5% (6.1% to 17.7%), so the 2 mm claim is a real test. Every Part A turn except cog's 45° also starts above 5% (7.6% to 118%).

## Checked and sound

- **The full-catalog entry is not cropped.** `one_fit('full', ...)` checks that the first stage is `full_1_M11` storing band 192, and refuses a start above band 192 before the fit ([driver](../../../../experiments/comparison/check_truth_band_starts.py#L157)). Every full-catalog stage stores band 192 (`release_storage='fixed'`, `storage_band=192`, [policy](../../../../solvers/bem_inverse/policy.py#L82)). So a returned curve also comes back in whole on the next frame. On 19 December all nine truth starts entered with a coefficient difference of exactly 0. `full_4_M25` crops once to band 64 and pads back; truth bands are 32 or less, so nothing true is lost.
- **New frames need no `solvers/` change.** `generate_catalog` takes any outline. The driver commit moves it into a function and touches only `experiments/`. With `Execution(device='cpu', acceleration='reference', frequency_threads=4)`, the nodal Kress solve passes `cpu` down to the dense solve, so CUDA is not used. The default `Execution()` would use CUDA. The sealed asymmetric catalog took 75.6 s and passed N1024/N2048 at 2.5e-14. Ten frames should take about 13 minutes on the CPU.
- **The rigid turn is right.** The driver's `moved` gives the constant term p + e^{iθ}(c₀ − p), multiplies every other coefficient by e^{iθ}, and keeps their order. One package unit is 50 mm, so 1 mm is 0.02, and the unit scale is real and positive, so lab +x and counterclockwise are kept. My own version agrees to 1.1e-16, and a zero turn is exact. Shifts of 8 mm stay well inside the ±300 mm domain box.
- **The anchors can be reused.** No commit has touched `solvers/` since the 19 December start study.
- **Cold arm.** The cold arm uses the weak-scatterer start, as the saved default fits did (asymmetric started at the floor, 0.05). The base check and the archive match protect this.
- **Score.** The driver scores in lab coordinates, against the truth of each frame. A pass is an unrounded error of 0.05 or less, as planned.

## Notes

- **Frame-0 control:** write its rule into the plan. The driver passes it if every frequency differs from the sealed data by at most 1e-8 relative, on the same frequencies. A failure stops Part B. The forward code has changed since TG-002 was sealed (`2d735c432`), so this control can genuinely fail.
- **Direction of turn:** Part A turns the start counterclockwise. In Part B the target turns counterclockwise, so the previous-answer start lags *clockwise*. The start errors are the same size (8.2%, 23.3%, 46.7% for asymmetric; 7.6%, 22.6%, 61.4% for hook), but the data differ. Either turn Part A's start clockwise, or say that Part A predicts the size of Part B's lag, not its exact test.
- **Driver, failed entry:** `entry_record` returns `None` when the runner wrote no `accepted.json`. `None != 0` then raises, and the launcher exits. The plan says to mark the gap and continue. Record such a fit as "no usable state" instead.
- **Driver, data size:** `fit_slot` keeps all runner records. The start driver kept two files per fit (15 MB for 41 fits). About 96 fits without pruning could add hundreds of MB to git. Prune as `KEPT` does.
- **"Usable":** the meaning is only in code: a simple outline and a finite, positive contrast. Write it into the plan.
- **GPU sharing:** the launcher only guards RAM. If activity 02's fits share the RTX 5090, 120 s fits get less work done. Check `nvidia-smi` before each fit and log it, or run the two activities one after the other.
