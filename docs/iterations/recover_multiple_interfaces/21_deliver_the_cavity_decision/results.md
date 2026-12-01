# One command from an observation to a cavity decision

Delivered on 1 December 2026 by `investigator-claude`. [Plan](plan.md), pushed at `4b7b3ca22` before any run. The coordinator did the read-only checks; W7's pane was at a usage limit.

## What you can run

From a Git checkout of this repository:

```bash
cd results/multiple_interfaces/2026-12-01_test_the_fine_mesh && tar xzf inputs.tar.gz && cd -     # sample inputs, once
export PYTHONPATH=solvers:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python -B -m experiments.decide_cavity.decide \
    --input results/multiple_interfaces/2026-12-01_test_the_fine_mesh/inputs/v1938.npz \
    --output /tmp/cavity_v1938
```

It prints the decision and writes the output folder. It takes 5 to 9 seconds on one CPU thread. It needs the input file and a new output folder, and nothing else: no scene name, cohort, truth or earlier result.

The method is the original 64-node Fourier-boundary schedule and the cavity rule of activity 16, exactly as run in [activity 19](../19_test_the_fine_mesh/results.md): 24 fit receivers and 8 held back, clearance at 64 nodes, air ceiling 1.15. [Command](../../../../experiments/decide_cavity/decide.py)

## What it accepts

One `singletx-observation/1` file on the native SingleTX-EISP acquisition: transmitter 0 at (3, 0) m, 32 receivers on a 3 m circle, 0.4 GHz, the 64 × 64 grid on −1 to 1 m, background 1, and the MNIST material range 1.0 to 2.5. Any other file is refused before a fit. A CYLINDER file, with range 1.0 to 1.5, is refused this way.

Two practical limits:

- It must run inside a Git checkout. The pinned fit caller records the commit it runs from.
- The output folder must not exist. Nothing is overwritten.

## What it returns

| `decision` | Meaning | Selected map | Exit code |
|---|---|---|---:|
| `cavity` | Every test of the rule passed | The nested map | 0 |
| `cavity_not_supported` | Both fits are valid and at least one test failed | The outer-only map | 0 |
| `invalid_fit` | A fit failed or is unusable. No decision is made | The outer-only map if that fit is valid, else none | 3 |
| `unsupported_input` | The file is not a supported observation. Nothing is fitted | None | 2 |

**`cavity_not_supported` is not evidence that the object is solid.** In three blind cohorts this rule missed 8 of 20 rings on clean rows, and it called no cavity in any of 40 filled-copy observations. The decision file repeats this in words.

**The output folder.**

| File | Content |
|---|---|
| `decision.json` | `decision` and its `meaning`; `failed_tests`; `rule_margins`, one signed margin per test of the rule; `misfit`, the training and held-back misfit of each hypothesis; `fitted`, the core, host, their contrast ratio, the inner radius and the clearance; `held_back_gain`; `fits`, the status, moves, work and settings hash of each fit; `cost` |
| `selected_map.npz` | The selected 64 × 64 map in `relative_permittivity`; row and column follow the grid of the input file |
| `outer_only/`, `outer_plus_nested/` | The pinned caller's own output: `result.json` with the fitted scene, `prediction.npz`, and `trajectory/` with every trial |

A margin above zero means that test passed. The ceiling and radius tests also pass at zero.

## Why a new entry point

No existing command had this behaviour for one file. The frozen path was three pieces run as a batch over a cohort manifest: the pinned fit caller, the endpoint check with the held-back replay, and the pinned rule. The new command calls those three, unchanged, for one file. It adds no setting and changes no solver code.

## Cold check from committed source

**Files, chosen by rule in the plan:** the clean ring of the first activity 19 scene called YES, the clean ring of the first scene called NO, and the noisy filled copy of the first scene.

**Where it ran:** a copy made with `git archive` from commit `cad430f5c`: the solver, the experiment code and the activity 19 archives and receipts. Nothing from the working folder was used. A throwaway Git repository was initialised in the copy, because the fit caller asks Git for the current commit; so the commit written inside these three maps is the copy's own.

| File | What it is | Frozen call | Cold decision | Failed tests | Work units | Wall time |
|---|---|---|---|---|---:|---:|
| `v1938` | Scene 188, clean ring | YES | `cavity` | — | 221 | 6.8 s |
| `v1914` | Scene 183, clean ring | NO | `cavity_not_supported` | Core ceiling | 312 | 8.9 s |
| `v1907` | Scene 183, filled copy, 5% noise | NO | `cavity_not_supported` | Both held-back gain tests | 138 | 4.8 s |

**Compared with the frozen activity 19 evidence, for each file:** the call, the reasons, the selected hypothesis, every margin of the rule, the core, host and inner radius, both held-back misfits, both training misfits, both settings hashes, both work counts, and the three map arrays.

- **Every check matches for all three files.** The largest numeric difference is exactly 0. Both hypothesis maps and the selected map equal the frozen arrays element for element.
- **Refusal.** A copy of `v1938` with its material range set to 1.0 to 1.5 returned `unsupported_input`, exit code 2, and wrote only `decision.json`.
- **Invalid fit.** The six unit tests pass in the copy without a fit. They include: a missing nested fit gives `invalid_fit` with the outer map, never a negative decision; a failed outer fit gives `invalid_fit` with no map.
- **Existing folder.** A second run into the same folder stopped with an error and overwrote nothing.

[Parity record](../../../../results/multiple_interfaces/2026-12-01_deliver_the_cavity_decision/cold_check/parity.json) · [Cold-check record](../../../../results/multiple_interfaces/2026-12-01_deliver_the_cavity_decision/cold_check/cold_check.json) · the three `decision.json` files are beside them.

**To repeat the parity check** after running the three files into one folder, with `maps.tar.gz` of activity 19 extracted:

```bash
python -B -m experiments.decide_cavity.check_parity --runs RUNS_DIR \
    --evidence results/multiple_interfaces/2026-12-01_test_the_fine_mesh
```

## What this does and does not show

- The command reproduces the frozen calls and maps of activity 19 for three files, from committed source alone.
- It says nothing new about how well the rule works. That record is in activities 16, 18 and 19: about six rings in ten found on centred zeros of this release, no spurious hole in filled copies so far.
- The rule is for one enclosed cavity in one object, from one transmitter, on this acquisition and material range. Other objects were not tested.

## Failures and departures

- No run failed. Three cold runs, two fits each, one run per file.
- The plan's "isolated copy" needed a throwaway Git repository for the reason given above. That is the only step beyond `git archive` and extracting two archives.

## Evidence

- Code: [decide.py](../../../../experiments/decide_cavity/decide.py), [test_decide.py](../../../../experiments/decide_cavity/test_decide.py), [check_parity.py](../../../../experiments/decide_cavity/check_parity.py).
- Sample inputs: the committed `inputs.tar.gz` of activity 19; the three files above are in it. Frozen maps for the comparison: its `maps.tar.gz`.
