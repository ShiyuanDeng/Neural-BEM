# Use modal Müller and slider for the 28-number placement fit

30 December 2026. The user chose physical x/y addition for nearby states
and asked to convert the 28-number fitter to modal Müller and slider,
including iterations after the warm-up.

## Questions and settings

Can we keep the same 28 numbers, release schedule, material and carried
states while computing the fields and steps through the maintained solver?
Do the two physical neighbours move the correct points, with both x/y
components and their own log-permittivity changes?

Keep the three-pair centred 65 mm start, contrast 2 estimated, no
localisation, lowest real frequency band-1 warm-up and cumulative five
frequencies. Release 6, 12, 16, 22, 28 numbers including material.
Keep the higher-order penalty, speed floor, material floor, noise stop
and final check. One thread. Use modal trace cutoffs 24 and 48, with
coefficient windows 48 and 96. Keep the directional uncertainty rule.
The user chose the two methods. I chose these resolution settings and
the checks below.

Apply B6 slider in the active Cartesian subspace, so held entries stay
fixed. Each shape step uses the slider geometry check. For neighbours,
use the fitted boundary and its full displacement with the same labels.
Check the x/y result at uneven spacing against independent evaluation.

## Checks and limits

Use unit checks of the physical moves, modal derivatives, slider geometry,
held orders, costs, material, and paired and mixed scoring. Use only
TG-002. No truth in fitting or pair choice. Verify against the recorded
three-pair mixed C-shape observations of [activity 24](../24_choose_pairs_during_each_fit/results.md).
Run one continuing fit through the five releases and one further pair,
using the saved fourth reading. Check a candidate gain without searching
for a new location. No fresh noise, benchmark campaign or new videos.

Require a finite recorded cost and geometry, exact carry and holds, a
nonzero slider update, the same acquisition order and independent
modal replay of the final cost within 1e-6 relative. Report failures
and the data check separately. Budget ten CPU minutes for this test.
Record the result in results.md here and raw output below.

```bash
export PYTHONPATH=solvers:. NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PATH="$HOME/miniconda3/envs/gf5/bin:$PATH"
python -m unittest experiments.choose_next_pair.test_modal_fit experiments.choose_next_pair.test_adaptive_pairs
python -m experiments.choose_next_pair.check_modal_fit --out results/active_sensing/2026-12-30_modal_slider_placement
```
