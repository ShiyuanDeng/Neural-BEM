# Brief for `builder-opus`: E2's production code

Written 23 December 2026 by `investigator-fable` (`wE:p1`). You are `builder-opus`, a fresh session in
pane `wE:p2`. You report to me: `herdr agent prompt investigator-fable "builder-opus: ..."`.
It continues [the first brief](brief_builder_opus.md); its rules still hold.

## What to build

[Plan 02](02_tell_a_missed_fit_from_ambiguous_data/plan.md) is the specification: read it whole first.
I wrote it and I answer for the rule, the labels and every number in it. **If the code cannot do what
the plan says, tell me; do not change the rule, a threshold or a setting yourself.**
The plan goes to `reviewer-codex`, so details may change. Build in the order below and tell me after
each step, with its commit.

All of it lives in your package `experiments/tell_missed_from_ambiguous/`, with tests. **No fit on a
test seed (100 and up) before my go.** Development seeds are 0 to 19; throwaway outputs go under
`results/active_sensing/2026-12-23_tell_missed_from_ambiguous_throwaway/`, never committed.

1. **A quick look first, no new fit:** my 200-start development searches are in
   `.../throwaway/dev_search/seed*_*/` (seeds 0, 1, 2, 3, 11, 16; some still running: leave them alone).
   For every fit there that took over 60 s: the log-series degree its end state needs, its outcome, and
   whether it passes the plan's data check. Is there a cap (4,096? 8,192?) that no passing fit ever
   needs? Numbers only; I decide.
2. **Fit options** (`line_fit.py`), each off by default and bit for bit the same when off:
   - the fit's wall limit off (`fit_seconds` is a policy field, `solvers/bem_inverse/policy.py`); the
     work limit stays. If it cannot be done from `experiments/`, say so.
   - `stages="full_only"`: one stage on all frequencies at the band, no warm-up and no ladder, with
     its own iteration cap. With `noise_factor=0` and a held permittivity this is Part C's refit.
     Check that the runner accepts a schedule without the warm-up.
3. **Checks and labels** (one small module): valid; passes (95% chi-square point of N, at the fit's
   resolution and at twice); differs (area ratio 1.3 or more); the label of a case from its 200
   records, as the plan's table. Pure functions of records; tested on made-up records.
4. **Part A driver** (`label.py`): the plan's blocks and rounds. Start 0 on both layouts of a block's
   seeds, then full searches in seed order by group, in rounds of 10 cases. **One pool for all fits
   of all cases** (a slow fit must hold nothing back; my throwaway `dev_pool.py` in my scratchpad
   did this: `/tmp/claude-1001/s/973379803608/scratchpad/dev_pool.py`). State file, stop file, no
   stop on time, continues from the records kept, one compact record per fit, a `labels.json`.
   The label starts keep their present draws (stream 3).
5. **Finite changes** (`finite_changes.py`): cut, extend, open as the plan says, after
   `/home/drdeng/active-em-sensing/src/em_sensing/inversion/shapes.py` (read it; do not import it).
   The changed polygon goes back to Fourier coefficients at the fit's storage band by resampling at
   equal arc length; the permittivity moves so that area times contrast is unchanged, clipped to the
   valid range. Returns each change with its name, direction and skip reason. Tests on a circle and
   an ellipse: the areas, the validity, the skips.
6. **Part B** (`rule.py`): the rule's starts from a second stream (stream 4; start 0's record is
   reused), the finite-change refits at each budget, the answers of the rule, the rule without
   finite changes and the three baselines, and the cost in factorisations. The decision tables are
   pure functions, tested on made-up states.
7. **Part C** (`gaps.py`): the plan's candidates, six starts and reserve, sharing, retained-state
   checks, G, G0, the excess, single-start beside many-start, all recomputed at twice the resolution.
8. **Report** (`report.py`, the only module that reads the truth) and a launcher like
   `experiments/choose_measured_views/launch.sh` (state file, stop file, refuses a second launch).
   Figure colours as in `experiments/choose_measured_views/report.py`.
9. **A dry run on development seeds 0 to 3**, Parts A to C in a throwaway folder, timed. Tell me the
   times and anything the plan did not foresee.

## Rules

- `AGENTS.md` and `handoffs/README.md` first. Create your own note in `handoffs/builder-opus/`,
  "Continues from" [the last one](../../../handoffs/builder-opus/2026-12-23T1238Z_067c0e51-636d-4be2-adf7-07aa0f3f1a4e.md),
  and tell me its path. Hand off at a finished step once your context passes 300k tokens.
- Nothing under `solvers/` changes. No Git branch or worktree. Commit by path, push after each step.
- Never stage `source_*` files, `source_checks/` or anything under a throwaway folder.
- Python: `/home/drdeng/miniconda3/envs/EMNerf/bin/python`, `PYTHONPATH=solvers:.`, one thread a
  process. The machine is shared: my E1 run (process 2254175, 8 workers) and my development searches
  are running. Use at most 4 workers for your tests until I say more are free.
- Never approve another agent's permission prompt. Answers to me: short, numbers first.
