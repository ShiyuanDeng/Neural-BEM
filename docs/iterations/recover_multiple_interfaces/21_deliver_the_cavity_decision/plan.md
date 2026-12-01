# Deliver one observation-to-cavity-decision command

Written 1 December 2026 by `investigator-claude`, before any run.
It follows activities [19](../19_test_the_fine_mesh/results.md) and [20](../20_check_the_core_estimate/results.md). The method stays the original 64-node schedule and the cavity rule of activity 16, exactly as run in activity 19. Nothing scientific is compared here. This activity makes that path runnable from one input and checks it against the frozen evidence.

## What is delivered

One command: one neutral observation file in, one output folder out.

```bash
PYTHONPATH=solvers:. python -B -m experiments.decide_cavity.decide --input OBS.npz --output OUT_DIR
```

It needs no scene name, cohort, truth or earlier result.

## Who chose what

| Choice | Who |
|---|---|
| One runnable path for the original 64-node SingleTX Fourier BEM. Reuse an existing single-input command if one has the exact frozen behaviour; else the thinnest experiment-side entry point. No solver change, no threshold change, no new comparison, no fresh cohort | The user, through the coordinator, 1 December 2026 |
| Outputs: both fitted hypotheses, the 24/8 receiver split, the cavity decision with reasons, the selected map and the cost. Tell "cavity not supported" apart from evidence of a solid object, and an invalid fit from a negative decision | The coordinator |
| Cold check from an isolated copy of committed source on three opened activity 19 inputs: a ring the original called YES, a ring it missed, and a filled control it called NO; one run per file; compare calls, maps, receiver residuals and reasons with the frozen evidence | The coordinator |
| Which three files, the names of the outcomes and the exit codes | Me, fixed here |

## What exists already

No single command does it. The frozen path has three steps in three places: the pinned fit caller, once per hypothesis (`experiments/diagnose_ring_recovery/fit_hypothesis.py`); the endpoint check with the held-back replay (`experiments/revise_ring_schedule/evaluate.py`); and the pinned rule (`experiments/replicate_ring_recovery/cavity_call.py`). Activities 18 and 19 ran them as a batch over a cohort manifest.

The new entry point calls those three, unchanged, for one file. It adds no setting.

## Behaviour

1. **Check the input.** It must be a `singletx-observation/1` file on the native acquisition: transmitter 0, 32 receivers, the 64 × 64 grid on −1 to 1 m, background 1, and the native MNIST material range 1 to 2.5. Anything else stops here with `unsupported_input` and a reason; nothing is fitted. A CYLINDER file, whose range is 1 to 1.5, is refused this way.
2. **Fit both hypotheses** with the pinned caller and the original schedule: outer boundary only, and outer plus one nested interface. 24 receivers are used; receivers 3, 7, …, 31 are held back.
3. **Replay each endpoint** on the eight held-back receivers and apply the pinned rule, with clearance at 64 nodes and the 1.15 ceiling.
4. **Write the decision.**

| `decision` | Meaning | Selected map | Exit code |
|---|---|---|---:|
| `cavity` | Every test of the rule passed | The nested map | 0 |
| `cavity_not_supported` | Both fits are valid and at least one test failed; the failed tests are listed | The outer-only map | 0 |
| `invalid_fit` | A fit failed, is unusable, or does not carry the frozen settings. No decision is made | The outer-only map if that fit is valid, else none | 3 |
| `unsupported_input` | The file is not a supported observation | None | 2 |

`cavity_not_supported` is not evidence that the object is solid. Over three blind cohorts this rule missed 8 of 20 rings on clean rows. The decision file says so in words.

**Output folder.**

| File | Content |
|---|---|
| `decision.json` | The decision, its reasons, every margin of the rule, both receiver misfits per hypothesis, the fitted materials and inner radius, the settings hashes, the cost |
| `selected_map.npz` | The selected 64 × 64 relative-permittivity map, a copy of the chosen hypothesis's map |
| `outer_only/`, `outer_plus_nested/` | What the pinned caller writes: `result.json` with the fitted scene, `prediction.npz`, and the trial history |

Cost in `decision.json`: work units and fit seconds of each fit, the replay seconds, and the total wall time. One CPU thread.

## Cold check

**Files, chosen by rule before any run.** From the opened activity 19 cohort, in archive order of scenes, using its frozen original calls:

| Role | Rule | File |
|---|---|---|
| A ring called YES | The clean ring of the first scene whose clean ring was called YES | `v1938`, scene 188 |
| A missed ring | The clean ring of the first scene whose clean ring was called NO | `v1914`, scene 183 |
| A filled control called NO, with stored noise | The noisy filled copy of the first scene | `v1907`, scene 183 |

All three are in the committed archive `results/multiple_interfaces/2026-12-01_test_the_fine_mesh/inputs.tar.gz`.

**Procedure.** Build a copy of the committed source with `git archive`, extract the three inputs, and run the command once per file there. Nothing else from the working folder is used.

**Compared with the frozen activity 19 evidence, per file:**

- the call and its reasons, against `calls_original.json`;
- every margin and both held-back misfits, to 1e-9;
- the training-row misfit of each endpoint, against its saved `result.json`, to 1e-9;
- the selected map's 64 × 64 array, exactly, against the frozen map of the same hypothesis;
- both settings hashes, against the locked ones.

A fit is deterministic on one thread, so exact parity is expected. Any difference is reported with its size.

**Two checks without a fit.** A CYLINDER observation must return `unsupported_input` and write no fit. The decision step given a missing nested endpoint must return `invalid_fit`, never `cavity_not_supported`.

## What may be claimed

- That the command reproduces the frozen activity 19 calls and maps for these three files from a clean copy.
- Nothing new about how well the rule works. Its record is in activities 16, 18 and 19.

## Run budget

Three cold runs, two fits each, one run per file. The unit tests fit nothing.

## Outputs

Code: `experiments/decide_cavity/`. Evidence: `results/multiple_interfaces/2026-12-01_deliver_the_cavity_decision/` with the three decision files and the parity record. The report is `results.md` here, with the copy-and-paste invocation and a description of the outputs.
