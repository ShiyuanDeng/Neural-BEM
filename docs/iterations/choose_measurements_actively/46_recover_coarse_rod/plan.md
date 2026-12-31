# 46 · Recover a coarse outline from six real Fresnel links

31 December 2026 · investigator-fresnel · [Prior comparison](../45_test_slider_release_on_measured_rod/results.md)

“keep fixing that. aim to reduce area error to not visible. say 5%. you have the whole night to do so. just keep iterating. me bed time”

The coordinator set the primary measure, the three reports, the six-link limit,
and the diagnostic circle. Work ends by 08:00 UTC. Activity 47 is reserved.
No shared defaults or page changes.

## Questions and choices before fitting

Can fewer numbers recover the gross shape without losing support on the
acquired fields? Does [45's online return][old] use weak directions to
explain individual links? Is the remaining discrepancy shared across links?
Use only acquired data and numerical checks for decisions.

- Reuse [41's start][start] and [reader][reader]. Same pinned 2001 TM table,
  air, incident-only calibration, Tx 720 mm with −2.5° correction, Rx 760 mm,
  2 through 6 GHz. One centred 26 mm start with relative permittivity 2.
  Keep the three accepted 2 GHz band-1 modal Müller and slider moves and
  zero-move transfer. No localisation, grid search or restart.
- Use all five frequencies immediately after transfer to avoid the documented
  low-frequency material ambiguity. Continue on each new link. Use 48 nodes
  and check at 96. Keep the 20% working scale per frequency from the current
  links only. Unknown noise. Minimise to numerical stability. Do not stop on
  crossing that scale. Recover centre, radius and log material without penalties
  on these four. Keep the inherited material floor and validity limits.
- **General method first.** Allow radial sine and cosine departures of orders
  2 through 5 in one star-shaped outline. Order 1 is represented by translation.
  Fit all eight departures together, with quadratic smoothing. Use the 41
  low-order width of 0.005 internal lengths at order 2 and inverse-square
  order decay after that. Inspect support after projecting out the four
  coarse columns, and record departures and residual coherence by frequency.
- **Diagnostic only.** A free circle fits just the four coarse numbers.
  A success with this shape assumption alone cannot establish the goal.
- For each method run fresh choices first. Start at 0°→120°, 120°→240°,
  240°→0°. For each addition use the maximum local information gain in
  that method's coordinates, based on the current return. Use 41's design
  widths for coarse coordinates, the fit widths for shape. Use the ordered
  measured pool less the same 144 withheld keys and previous purchases.
  Save all gains before decoding the winning link. Verify with a second
  determinant in measurement space. Fixed adds 60°→180°, 180°→300°,
  300°→60°. Separately replay 45's fresh sequence for matched comparisons.
- Check 45's full return against these replays. Compare acquired residual,
  local effective degrees of freedom, predicted error deleting each acquired
  link in a linear model, actual withheld error after freezing, and geometry.
  A lower training error with larger predictive error suggests overfit.
  The deletion check is local and 45 did not settle. It cannot prove causality.

## Limits and reports

One batch, one CPU thread. Six paths with two shared three-link fits, at most
20 new stages. Limit each to 120 accepted moves and 300 trials. Require
decreasing cost, positive radial and chord bounds, simple outlines on fine
shifted grids, and less than 1% field change across resolutions. Flag limits,
stalls and failures. Save every trial. Charge the saved prefix to each path.
Report accepted steps, rejected trials, fitting and choice clocks separately
from file work, independent checks and scoring.

Freeze all returns and predictions, commit and push before scoring.
Earlier reports exposed nominal geometry and summary scores. No reference
data, error scores, or withheld readings may enter fitting, choice or tuning.
Score once on 144 reserved links at 96 and 48 nodes. Report the root mean
square of five relative complex field errors. Use polygon missing plus
excess divided by reference area, with no translation of the fit. Primary
success requires at most 5% at publication placement from a valid, settled
fresh general return. Separately put the disk at [43's estimated centre][43]
and at the recovered centroid for shape including size. Neither is truth.

From the root in gf5 with its lib directory on LD_LIBRARY_PATH

```bash
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m experiments.choose_next_pair.coarse_rod freeze
python -m experiments.choose_next_pair.coarse_rod score
```

Save [the batch][out] and write results.md here. Preserve failures by path.

[start]: ../../../../results/active_sensing/2026-12-30_recover_fresnel_rod/fits/shared_3.json
[reader]: ../../../../experiments/choose_next_pair/fresnel_pairs.py
[old]: ../../../../results/active_sensing/2026-12-31_test_slider_release_on_measured_rod/online/late_scheduled/return.json
[43]: ../43_update_measured_rod_film/results.md
[out]: ../../../../results/active_sensing/2026-12-31_recover_coarse_rod/

## 03:11 UTC · Circle check stopped before any circle choice

The radial paths [froze successfully](../../../../results/active_sensing/2026-12-31_recover_coarse_rod/closed.json).
The [failure record](../../../../results/active_sensing/2026-12-31_recover_coarse_rod/state.json)
shows that the independent radius check called Python min on a scalar.
The same three-link circle stage ran three times because the check prevented
caching. This added two duplicate stages (about 0.096 s), no distinct fits.
The three saved 13-step endpoints agree. No holdout access.

Use a scalar-safe minimum and verify every accepted circle state, then
resume from the first saved stage. Keep the original freeze, add nine
circle continuations under circle_completion/ and seal all paths together.
There will still be at most 20 distinct stages, with the two accidental
repeats recorded separately. Use the same module with the command
`complete` before `score`. No change to the method, data or comparisons.
