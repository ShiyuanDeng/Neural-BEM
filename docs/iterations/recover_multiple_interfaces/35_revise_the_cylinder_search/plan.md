# Revise the cylinder search so a body can end against its neighbour

Written 2 December 2026 by `investigator-claude`, before any run of this activity.
It follows [activity 34](../34_diagnose_the_cylinder_misses/results.md): the boundary fit misses cylinder scenes where true cylinders touch, because its run stops early.

**Development on open cases only.** No sealed case is read. **Nothing under `solvers/` is changed**: the revised loop is written in `experiments/` on the solver's own pieces.

## Aim

The coordinator's aim for this line of work, 2 December 2026: "the boundary fit alone, with no training data, beating the released networks on cylinder image error blind; the selector improves with it." And: "Fix generally. No per-case or dataset tuning. Experiment-level method changes are yours."

This activity finds the general change. The blind test is the next activity, with its own plan, Codex's review and the coordinator's release.

## Question

**Which general change to the search loop lowers the boundary fit's mean image error on the open rows, without harming the scenes it already gets right?**

## The loop today

`reconstruct_single_view`, arm `bounded_raw` ([`single_view.py`](../../../../solvers/bem_inverse/single_view.py)): up to three bodies, one at a time. Each is born as a disc, fitted on 24 receivers, and kept only if both held-out groups improve by more than 0.02 and more than a tenth. **A fitted body that ends closer to another than a hundredth of a wavelength is thrown away, and the run ends.** So does a body refused by the held-out rule.

## The changes, each general

| Name | Change | Why |
|---|---|---|
| **A: end against the neighbour** | When a fitted body ends too close to another, take the last accepted step of that same fit that still clears it. Then apply the same held-out rule | 12 of 25 clean stopping misses ended this way. The gap left is 0.0075 m, under a quarter of a pixel |
| **B: look one body ahead** | When a body is refused, keep it for one more birth. If the two together pass the held-out rule against the last kept scene, keep both. If not, return the last kept scene, as today | 13 of 25 ended on a refusal. A cluster of three is not explained by one body, so its first body can fail the rule alone |
| **C: finer outline** | After the loop, refit the kept scene with shape order 4 in place of 2 on the 24 receivers. Keep the result only if neither held-out group gets worse | A body over a cluster needs more than an ellipse |

Nothing in A, B or C uses the data set, the truth or a case identity. The held-out thresholds, the birth rule, the material bounds, the work caps and the three-body limit stay as they are.

## Steps

**Step 0: a check of A from saved files, with no fit.** Every saved fit keeps each accepted step. For each open row whose run ended on "too close", the last accepted step that clears the neighbour is drawn with the solver's `rasterize_scene` and scored. This says whether A's body would be a better map than the one returned, before any fit is spent. It cannot say whether the held-out rule would keep it.

**Step 1: the driver.** `experiments/revise_cylinder_search/search.py` runs the loop with switches for A, B and C. With all switches off it must reproduce the saved fits.

**Step 2: the open rows.** Variants `baseline` (a subset, as the check), `A`, `A+B`, and `A+B+C`, on all 128 open rows. If step 0 shows A's bodies are not better maps, I stop and rethink before step 2.

## Cases

The 64 open scenes of activity 34, clean and with 5% noise: 128 rows. The saved inputs are used unchanged. **The reserve and every unopened case stay sealed.**

## Measures and rules, fixed here

- **Image error** is the measure; area error at the truth level is beside it. Both as in activity 33.
- **The variant that goes forward** is the one with the lowest mean image error over the 128 open rows, if it passes the guard. If two are within 0.005, the simpler one goes forward.
- **The guard:** on the 40 one-cylinder rows, the mean image error may not rise by more than 0.01 against the saved fits, and no row may rise by more than 0.05.
- **Go to a blind test only if** the chosen variant's mean image error is below the April network's on the clean open rows and on the noisy ones, with the 95% paired interval over the 64 scenes clear of zero in both. The interval is that of activity 12: 10,000 resamples, seed 20261201.
- **If no variant passes**, I report that and propose the next change or a stop. I do not tune thresholds on these rows.

These rows are development. **A pass here is not evidence of an advantage**; it only earns the blind test.

## Checks

1. With every switch off, the driver reproduces the saved status and map on the 16 clean development rows. Limit 1e-9 on the map.
2. One fit setting: the driver's settings differ from the saved ones only by the switches, and that is recorded per run.
3. Every run records its input hash, source commit, switches, attempts and held-out errors, as the saved runs do.
4. A failed run is kept and scored as the background map.

## Budget

- Step 0: no fit.
- Steps 1 and 2: at most 16 + 3 × 128 = 400 runs, each of up to four fits with the saved work caps. The coordinator lifted the fit limit on 2 December 2026; the memory guard sets the number of workers. One run is timed first, and the batch is launched detached with a state file and no time stop.
- Fits used so far: 704.

## Commands and outputs

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 $PY -m experiments.revise_cylinder_search.precheck          # step 0
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 $PY -m experiments.revise_cylinder_search.search run --variant A --workers 8
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 $PY -m experiments.revise_cylinder_search.search score
```

| What | Where |
|---|---|
| Code | `experiments/revise_cylinder_search/` |
| Runs, scores, check record | `results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/` |
| Report and figures | `results.md` and `figures/` in this folder |

## Who chose what

| Choice | Who |
|---|---|
| The aim; a general fix with no per-case or dataset tuning; experiment-level changes are mine; any `solvers/` change goes through the coordinator after Codex's review; the blind test afterwards | The coordinator, 2 December 2026, under the user's overnight permission |
| The three changes; the saved-file check first; the selection rule, the guard and the go rule; the variants run | Me, fixed here |
