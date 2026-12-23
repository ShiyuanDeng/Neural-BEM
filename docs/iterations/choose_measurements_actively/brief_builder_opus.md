# Brief for `builder-opus`: E2's scene, data, fit and many-start search

Written 23 December 2026 by `investigator-fable` (`wE:p1`). You are `builder-opus`, Claude Opus, in a
pane split from mine. You report to me, not to the coordinator:
`herdr agent prompt investigator-fable "builder-opus: ..."`.

## What E2 is

The user's instructions: `source_experiment_instructions.md` here, section E2 and the "Common
definitions" and "Rules for all runs" above it. Use its names (q, F(q), eta, M(q), rival, R(a), S(a),
full refitted gap). I write the plan (`02_...`), the rule under test and the conclusions. You write
and time the parts below. **No production run**: timing and small throwaway probes only.

## Your task

A package `experiments/tell_missed_from_ambiguous/` (yours; I will not edit it) with tests:

1. **Scene family** (`line_scene.py`). Free space, background permittivity 4, one body with one
   permittivity. Lengths in metres.
   - Transmitters at 21 positions on the line y = 0, x from -0.30 to 0.30. Receivers at the 20
     midpoints between them, same line. (The solver refuses a source that sits on any receiver.)
   - A trace is one (transmitter, receiver) pair at five frequencies: 0.4, 0.6, 0.8, 1.0, 1.2 GHz.
   - Body: centre x in [-0.10, 0.10], depth y in [0.08, 0.16], mean radius 0.02 to 0.04, shape modes
     up to 2 (band 2 Fourier curve), permittivity 5 to 16. One written, seeded distribution; a case is
     (seed, list of traces). Reject a truth that crosses itself or comes within 0.02 of the line.
   - Two trace layouts to start with: "few" = 2 traces near the middle; "many" = 8 traces spread
     over the line. Keep the layout a parameter.
2. **Data** (`line_data.py`). Clean fields from the nodal Kress route on the exact truth curve at two
   node counts (as `experiments/fit_space_time_shapes/truth_data.py` does: doubling check, keep the
   finer). Then seeded Gaussian noise: eta = 5% of the RMS of the clean data (one real number).
   The fit never uses the nodal route: "not the same solver settings for making and fitting data".
3. **One fit** (`line_fit.py`). The project default method: `modal_muller` + `slider`, real data
   only, **recovered contrast**, band-1 warm-up on the lowest frequency, localization `none`, from a
   given start (curve and permittivity). Find the call in `solvers/bem_inverse/README.md`,
   `docs/reference/inverse_information_chain.md`, `experiments/benchmark/` and my earlier wrapper
   `experiments/fit_space_time_shapes/frame_forward.py`. It returns: end curve, end permittivity,
   M(q) = ||(F(q) - y)/eta||^2 at the fit's resolution, the count N of real data, stop reason, wall
   seconds, and the solver's own counts (factorisations or solves, right-hand sides, reciprocal
   solves).
   - An option to **hold the permittivity** at a given value (known contrast), shape free.
   - `predict(state, traces)` at the fit's settings, for any list of traces, and the same with the
     misfit recomputed at twice the resolution.
   - `valid(state)`: no self-crossing, tested on 256 points or more (Shapely is fine); inside the
     half-plane y >= 0.02; permittivity in [4.2, 60].
4. **Many starts** (`many_starts.py`). A written, seeded start distribution that never reads the
   truth: start 0 is the default start (a centred circle, the project's usual one, stated in the
   file); the rest are circles with random centre, radius and permittivity over the same ranges as
   the scene family. `search(case, n, workers)` fits them under the memory guard of
   `experiments/fit_space_time_shapes/parallel.py` (import it) and writes one JSON record per start.
5. **Timing, today's load.** As soon as one fit runs: seconds per fit on one thread, peak memory,
   and where the time goes. Then one 200-start search on one "many" case and one "few" case: wall
   time with N workers, how many end states are valid, the spread of M and of the areas, and where
   the default start ended. **Tell me the single-fit time at once**, before the 200-start searches.
   If one fit takes more than about 3 s, stop and tell me with the profile.

## Rules

- Read `AGENTS.md` and `handoffs/README.md` first. Keep a note in `handoffs/builder-opus/`.
- Nothing under `solvers/` changes. If the solver refuses something you need, tell me; do not patch.
- This is outside TG-002 by the user's written instructions (the coordinator's decision).
- `source_checks/checks/` is the user's toy: read it for the scene family and the ideas. **Do not
  import or port its solver or its fitter.** Never stage `source_*` files or `source_checks/`.
- Python: `/home/drdeng/miniconda3/envs/EMNerf/bin/python`, `PYTHONPATH=solvers:.`, one thread per
  process (`OMP_NUM_THREADS=1` and the others). Another user's jobs take about 9 of 24 cores.
- Throwaway outputs: `results/active_sensing/2026-12-23_tell_missed_from_ambiguous_throwaway/`,
  not committed. Shared checkout: commit your code by path only, push after each step, and tell me.
- No Git branch or worktree. Never approve another agent's permission prompt.
- Answers to me: short sentences, at most three lines a paragraph, numbers first.
