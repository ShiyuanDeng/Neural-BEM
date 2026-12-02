# Revise the cylinder search so a body can end against its neighbour

Written 2 December 2026 by `investigator-claude`, before any run of this activity. Revised the same day on the coordinator's four points, still before any run; the changes are listed at the end.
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

**Step 2: the open rows.** A is the main change; B and C are each tried on their own beside it, and once together. So four variants run on all 128 open rows: `A`, `A+B`, `A+C` and `A+B+C`. The `baseline` runs on a subset, as the check. If step 0 shows A's bodies are not better maps, I stop and rethink before step 2.

## Step 0 result, and the change of course it forces

Run on 2 December 2026, about 05:55 UTC, with no fit. Record: `results/multiple_interfaces/2026-12-02_revise_the_cylinder_search/precheck.json` and `precheck.csv`.

**Change A fails its check, so it is dropped before any fit**, as this plan said it would be.

| Rows that ended "too close" | Rows | A's body is the better map | Mean image error: returned | A's body | April |
|---|---|---|---|---|---|
| Clean | 23 | 7 | 0.363 | 0.376 | 0.338 |
| 5% noise | 15 | 10 | 0.571 | 0.550 | 0.402 |

- In 9 of the 23 clean rows the last step that clears the neighbour is the birth disc itself. The fit moved into its neighbour at once and stayed there.
- So a body taken from before the contact is an unfitted body. **What these scenes need is a fit that can press one body against another and go on fitting.** The solver's fit refuses a step that leaves the box, but it checks the distance between bodies only at the end. Refusing a step that breaks that distance, inside the fit, is a change under `solvers/`. I put it to the coordinator and Codex; it is not made here.

**What still runs in this activity, at experiment level:** B and C, which do not depend on A.

- Variants on all 128 open rows: **`B`, `C` and `B+C`**. The `baseline` subset stays as the check.
- The candidates for the lock are now `B`, `C` and `B+C`. The selection rule, the guard and the go rule are unchanged.
- Fits, as upper bounds: `B` 640, `C` 768, `B+C` 896, baseline check 64. **At most 2,368.**

## A correction, and the prototype P, added before any fit

**I misread the solver in the section above.** The fit does refuse a trial step that brings two bodies closer than the quadrature limit (`validate_scene` in `region_update.py`, through `region_scene.py`). What throws the update away is a second, wider rule applied only to the endpoint: `endpoint_bounds` asks for a hundredth of a wavelength, 0.0075 m, beyond that limit.

- All 38 endpoints thrown away as "too close" on the open rows are valid for the solver. 37 of them sit on the quadrature limit itself: the fit had already pressed one body against the other.
- The coordinator approved the solver change in principle on 2 December 2026 and asked for a prototype first, "without touching solvers/".

**Prototype P, at experiment level: an endpoint pressed to the quadrature limit is not thrown away.** The driver accepts an endpoint whose only fault is that wider margin, and the same held-out rule then judges it. A box contact, an invalid nesting or an intersection still disqualifies. No file under `solvers/` changes.

**Variants on the 128 open rows, final list:** `B`, `C`, `B+C`, `P`, `P+B`, `P+C`, `P+B+C`. One run takes about 9 s, so all seven are cheap. The selection rule, the guard and the go rule are unchanged.

- Fits, as upper bounds: `P` 512, `B` 640, `C` 768, `P+B` 640, `P+C` 768, `B+C` 896, `P+B+C` 896, baseline check 64. **At most 5,184.**
- **P is a prototype.** If a variant with P goes forward, the change is first requested from Codex (`request_solver_clearance.md` in this folder), and the blind test runs on the committed solver, never on the prototype.

## Cases

The 64 open scenes of activity 34, clean and with 5% noise: 128 rows. The saved inputs are used unchanged. **The reserve and every unopened case stay sealed.**

## Measures and rules, fixed here

- **Each variant is judged on its mean image error over all 128 open rows**, clean and noisy together. Area error at the truth level is reported beside it. Both as in activity 33.
- **At most one variant goes forward**: of `A`, `A+B`, `A+C` and `A+B+C`, the one with the lowest mean image error over the 128 rows among those that pass the guard. If two are within 0.005, the one with fewer changes goes forward. **It is then locked for activity 36**: its code and settings are hashed and not touched again.
- **The guard, on two truth-defined groups**, each against the saved fits of the same rows:
  - the 40 one-cylinder rows: the mean image error may not rise by more than 0.01, and no row by more than 0.05;
  - the 28 rows with several cylinders, none touching: the mean image error may not rise by more than 0.02.
- **The touching group is reported on its own**: 60 rows, against the saved fits and against the April network.
- **Go to a blind test only if** the chosen variant's mean image error is below the April network's on the clean open rows and on the noisy ones, with the 95% paired interval over the 64 scenes clear of zero in both. The interval is that of activity 12: 10,000 resamples, seed 20261201.
- **If no variant passes**, I report that and propose the next change or a stop. I do not tune thresholds on these rows.
- **If the touching group stays behind the April network**, the report says so plainly. The likely next step would then be a scene model in which two regions can share an edge. That is a change under `solvers/`, and it goes to the coordinator and Codex first.

These rows are development. **A pass here is not evidence of an advantage**; it only earns the blind test.

## Checks

1. With every switch off, the driver reproduces the saved status and map on the 16 clean development rows. Limit 1e-9 on the map.
2. One fit setting: the driver's settings differ from the saved ones only by the switches, and that is recorded per run.
3. Every run records its input hash, source commit, switches, attempts and held-out errors, as the saved runs do.
4. A failed run is kept and scored as the background map.

## Budget

- Step 0: no fit.
- **Fits per run:** today's loop makes up to three body fits and one refit on all receivers: four. B adds at most one body fit. C adds one finer fit and repeats the refit: two.
- **Fits per variant, 128 runs each, as upper bounds:** `A` 512; `A+B` 640; `A+C` 768; `A+B+C` 896. The baseline check: 16 runs, 64 fits. **At most 2,880 fits in all.** Each fit keeps its saved work cap of 160.
- **Workers follow the memory guard, not a fixed count.** One run is timed first and its peak memory read. The number of workers is the free memory divided by that peak, with 8 GB taken as the peak if the reading is lower, and never more than the idle cores. The batch is launched detached, with a state file and no time stop.
- The coordinator lifted the fit limit on 2 December 2026. Fits used so far: 704.

## Commands and outputs

```bash
cd /home/drdeng/Neural_SDF_BEM_AD_organised
PY=/home/drdeng/miniconda3/envs/EMNerf/bin/python
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 $PY -m experiments.revise_cylinder_search.precheck          # step 0
PYTHONPATH=solvers:. OMP_NUM_THREADS=1 $PY -m experiments.revise_cylinder_search.search run --variant A      # workers from the memory guard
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
| Approval of this activity as proposed; each variant judged on all 128 rows; a guard on the one-cylinder and the several-apart groups; fits counted per variant; workers set by the memory guard; at most one variant, locked for activity 36; the touching group reported plainly | The coordinator, 2 December 2026, before any run |
| The three changes; the saved-file check first; the tolerances of the guard; the go rule; the four variants | Me, fixed here |

## For activity 36, noted now

The coordinator asked that the blind test report the three truth-defined groups (one cylinder, several apart, several touching) beside the all-scene primary, since the mix of scenes drives the mean.

## Changes after the coordinator's points, before any run

1. The judging measure is stated as the mean over all 128 rows. The guard now also covers the several-apart group, with a tolerance of 0.02.
2. Fits are counted per variant, and workers follow the memory guard.
3. The candidates are named: `A`, `A+B`, `A+C`, `A+B+C`. At most one goes forward and is then locked.
4. A line says what happens if the touching group stays behind the network.
