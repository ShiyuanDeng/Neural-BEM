# Profile area and permittivity locally

## Question and scope

Compare the local rise in E2's noise-scaled residual with the saved quadratic prediction for log area and log permittivity. FEW 124 tests a partial A pool with a better passing edge. MIDDLE 163 tests a complete, trusted A pool and a complete, untrusted D pool. Profile A and D independently for MIDDLE 163 to assess family dependence. These are two released synthetic cases and conditional local intervals. The user approved this exception to TG-002, CPU only, with a separate launch decision after reviewing the plan and code.

Reuse the released E2 observations, trace layouts and noise scale. Activity 01 supplies the fixed centres, scores and Hessians for FEW 124 A (start 0070), MIDDLE 163 A (start 0081) and MIDDLE 163 D (start 0109). FEW 124 A's nearest refit of start 0196 is a feasible edge witness, with its own probes. Use the exact saved E2 rival areas and permittivities from starts 0196 and 0186 as off-grid targets for the A profiles. The off-grid checks do not enter the interval brackets. Activity 02 contains neither target layout. See [Activity 01 results](../01_weigh_answers_and_measure_local_spread/results.md#check-d-one-more-outline-term-and-check-c). No truth is used.

## Method and comparisons

Use E2's modal Müller physics, five frequencies and real/imaginary residuals divided by the noise scale. Use modal cutoff and workspace 24/48 and 48/96 in separate optimizations at every target. Recheck the fixed centres at both resolutions. A centre needs a finite score matching the saved score within 1e-6, a valid outline, full scaled Jacobian rank and predicted remaining drop at most 1e-6 at both resolutions. Check each Hessian in its own units for the quadratic prediction. The common grid uses the saved working-resolution SD, with signed offsets 0.5, 1, 1.5, 1.96, 2.5 and 3 SD on each side.

Hold log permittivity by dropping its coordinate. For log area, drop the radius and restore the positive root from the signed Fourier area. Differentiate this map for the reduced Jacobian. Start area trials by scaling nonconstant coefficients about the saved centre, or about the previous point's centre on continuation. This is an experimental B6 coordinate map feeding B7/B8 derivatives and a C9/C11-style damped least-squares loop, outside the default inverse path. Screen each trial for E2 geometry and material limits before a solve. Use at most 60 accepted steps, 20 damping increases per step, strict descent and scaled Jacobian rank above 1e-4. A target converges when the reduced fit predicts at most 1e-6 further drop. Mark near cusps (minimum speed less than 5% of mean speed) and endpoints where every final reduction is refused by feasibility checks as edges.

Keep sides and resolutions separate. Start each from its own centre and warm-start each target from the previous usable point. Flag a possible jump if the normal displacement measured on the previous curve exceeds 30% of its area-equivalent radius, or the change in log permittivity exceeds 0.25. Use those conservative tests as continuity screens. A gap blocks bracketing beyond it. Still record later points and their starting source. Independently bisect the first contiguous crossing of 3.841 in each resolution up to five times. Use the inner point as the midpoint start. A failed midpoint leaves an unresolved side with the last bracket recorded for inspection. Report widths as bounds inferred from both crossing brackets of each resolution only when all four sides and their centres qualify. Suppress widths if a main-grid or bisection point on that profile improves the centre by more than 1e-6. Report the absolute E2 limit separately from the relative rise. For fixed centres and the fixed witness, report the E2 pass requiring the same state to pass at both resolutions. For optimized points, label only the limit at the state's own resolution. Compare only matched observations, families and resolutions for the rise. A/D width differences describe dependence on the shape family. D's saved quadratic width and FEW A's saved quadratic width are comparisons with known trust failures.

Evaluate the edge itself at both resolutions. Probe four targets centred on it at plus/minus 0.5 of FEW A's saved SD for each quantity. Keep these probe results apart from the main continuation, even if they reach an interior point. A lower feasible score is evidence against a global interpretation. Lack of a bracket, an edge, a branch jump, invalid trials, nonconvergence and timeouts each remain visible.

## Limits and outputs

There are at most 156 task slots, including six centre checks, 72 grid points, up to 60 bisections, eight rival checks and ten edge tasks. At most two CPU workers. Each target has a 120 s soft timeout and a 130 s hard timeout. The theoretical per-target ceiling is 6,915 factorisations and 305 reciprocal batches with five frequencies and the reused full Jacobian. Record working and fine counts, RHS counts, failed calls, and reasons. Persist evaluation work while the worker runs. A hard kill records durable counts and flags that work inside an interrupted call may be unknown. Preserve all attempt records. Resume completed tasks by matching inputs, solver/experiment code and settings. An interrupted task can restart once on resume and its earlier attempt remains in the totals. Normal numerical failures and timeouts are terminal records for this run.

Only after launch approval, write the manifest, task records and compact summary under `results/shape_uncertainty/2026-12-27_profile_area_and_permittivity/`. Summaries give signed targets, status, rise, quadratic comparison and brackets. Detailed records preserve warm starts, solutions, work and problems. The shell commands from the repository root are below.

```sh
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m unittest experiments.profile_area_and_permittivity.test_profile
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=solvers:. /home/drdeng/miniconda3/envs/EMNerf/bin/python -B -m experiments.profile_area_and_permittivity.run --launch --workers 2
```

The first command uses fabricated residuals and geometry only. This step stops after those tests for review.

## Finish the nearest incomplete profile within the original count

27 December, after the [pause at 148 tasks](interruption.md). The two
resolutions in the method need up to 288 slots if every target is run.
The original 156-slot limit still leaves eight available. I chose the
only remaining side that can finish an entire two-resolution quantity
within eight slots. The MIDDLE 163 A upper permittivity side at the
fine resolution needs three grid points and at most five bisections.
This scheduling choice came after the pause. All thresholds, data,
initial values and stopping rules stay fixed.

Run one worker for that side only. The script checks the frozen manifest,
reuses every finished task by its original name and refuses any other new
target. It omits secondary rival probes from this partial summary.
The 148-task summary and all earlier probes stay on disk. No extra
budget is assumed.

```bash
export CUDA_VISIBLE_DEVICES="" PYTHONPATH=solvers:. OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1
python_exe=/home/drdeng/miniconda3/envs/EMNerf/bin/python
nice -n 10 "$python_exe" -B - <<'PY'
import fcntl, json, os, time
from experiments.profile_area_and_permittivity import run as p

root = p.RESULTS
with (root / "launch.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert all(os.environ.get(k) == v for k, v in p.ENV.items())
    assert p.read(root / "manifest.json") == json.loads(json.dumps(p.manifest()))
    case, family, centre, _, _ = p.saved_inputs()[1]
    assert (case, family) == ("middle163", "A")
    original = p.task
    before = p.all_work()
    assert before["attempts"] == 148
    started = time.strftime("%FT%TZ", time.gmtime())
    allowed = {"middle163-A-fine-permittivity-up-" + suffix
               for suffix in ("grid4", "grid5", "grid6", "bisect1", "bisect2",
                              "bisect3", "bisect4", "bisect5")}

    def bounded(name, spec, fd, stop):
        path = root / "tasks" / name
        if path.exists():
            assert p.read(path / "attempt-1" / "receipt.json")["status"] != "interrupted before result"
        else:
            assert name in allowed and len(list((root / "tasks").iterdir())) < 156
            print("Next planned target", name, flush=True)
        return original(name, spec, fd, stop)

    p.task = bounded
    result = p.run_family(case, family, centre, None, None, lock.fileno(), p.Event())
    p.atomic_json(root / "main_profiles_at_cap.json", dict(
        started=started, finished=time.strftime("%FT%TZ", time.gmtime()),
        profiles=[result], work=p.all_work(), previous_work=before,
        scope="MIDDLE 163 A main profiles only. Work totals include all cases so far."))
    print("Saved attempts", p.all_work()["attempts"])
PY
```
