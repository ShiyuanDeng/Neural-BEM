# Replay grid choices after a failed fit

28 December 2026. Written before this follow-up by uncertainty-astra.

The user asked for rule fixes and a small comparison here without
workers. The [comparison](../08_check_states_before_choosing_pairs/results.md)
showed that following a fixed list after every failed fit was costly.
The original grid did better but sometimes scored an impossible
alternative. I chose this diagnostic after seeing those results.

## Question

Can the grid choose the same pairs on failed histories using just
the physically allowed centre? A failed data check remains a warning.
A local sensitivity ranking at that point has no claim to calibrated
uncertainty.

## Saved evidence only

1. Reuse exactly the [recorded histories](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/steps.jsonl)
   for six TG-002 shapes at contrast 4 and draw indices 2 and 3.
   Keep the centred start, real frequencies, recovered contrast,
   warm-up, fitter, noise and controls of the previous comparison.
   No measurements, noise draws, restarts or refits.
2. Keep the checked grid for usable starts. On a failed data or
   stationarity check use the fit alone if it still passes the
   physical checks. Verify its measured misfit and keep the failed
   status explicit. No alternatives are scored in this case. Use
   the saved fixed fallback only for a physically unusable centre.
3. Replay each path from the three common pairs. Choose before
   looking up a continuation. Require exactly the same ordered
   history, noise draw and new pair. Stop that path immediately if
   the choice is missing. No nearest-neighbour substitution.
4. Separately check a safeguard when reporting the current answer.
   Compare the previous and current fits on all current readings
   using the [saved comparison](../../../../results/active_sensing/2026-12-28_checked_ring_pairs/previous.json).
   If the previous fit wins by more than one misfit unit at both
   resolutions, report it as a provisional answer for that count.
   Keep the original fit for the next choice. Never use area errors
   for either decision. This can be checked on each saved path.

Count first decisions after failed fits that agree with the old grid,
all supported transitions and complete paths. Only report overall
area error for a policy with all 36 transitions present. Keep the
same cap and weights as before. The practical target is to cover
all 12 paths, avoid physically invalid alternatives and come within
0.25 percentage points of the original grid on these saved data.
This is a diagnostic on opened results. There is no fresh test here.

## Budget and command

One serial CPU process, one thread, at most 36 saved decisions and
five minutes. Use the repository root in EMNerf.

```bash
export PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 SC_FREQUENCY_THREADS=1 NEXT_PAIR_DEVICE=cpu CUDA_VISIBLE_DEVICES=""
python -m pytest -q experiments/choose_next_pair/test_provisional_grid.py
python -m experiments.choose_next_pair.provisional_grid --out results/active_sensing/2026-12-28_replay_grid_choices
```

Keep hashes, decisions, coverage and the outcome in
[the diagnostic folder](../../../../results/active_sensing/2026-12-28_replay_grid_choices/).
Write `results.md` here. No changes to earlier results or to the
default inverse. Stop after these saved checks.
