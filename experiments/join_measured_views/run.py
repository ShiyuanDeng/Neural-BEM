"""Activity 02 of assess_shape_tracking_ideas: fit several measured rows of FoamDielInt at once.

One fit is ``fit_regions`` on k single-transmitter rows of one frequency, started from the scene that
activity 37's single-view fit saved for the first of those rows. Every other setting is the one that
fit's own last refit used; the work limit is its 160 units for each row fitted. It reads row files and
saved scenes and nothing else: no truth, no scoring code. Scores and reading rules are in report.py.
Plan: docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --list
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --arm eight --view 1 --throwaway
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --replay 1 --throwaway
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --all --workers 8
"""
import argparse
import hashlib
import json
import os
import resource
import subprocess
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets.run_fit import bodies  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SAVED = ROOT/"results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets"   # activity 37, read only
OUT = ROOT/"results/multiple_interfaces"
TARGET, VIEWS = "FoamDielInt", 8
# Offsets from the first view, in steps of 45 degrees. The first view's saved scene is the start.
ARMS = dict(one=(0,), two=(0, 2), four=(0, 2, 4, 6), eight=tuple(range(8)))
# "saved" is the plan's start. "densest" keeps the saved scene's densest body alone: found on the first
# eight-row throwaway, where the saved scene's separate bodies ran into each other and the fit stopped.
STARTS = ("saved", "densest")
WORK_PER_ROW, ITERATIONS = 160, 16                    # the limits of activity 37's own refit of one row
MODULES = ("experiments/join_measured_views/run.py", "experiments/test_measured_fresnel_targets/fresnel_rows.py",
           "solvers/bem_inverse/region_fit.py", "solvers/bem_inverse/region_update.py",
           "solvers/bem_inverse/region_scene.py", "solvers/bem_inverse/inclusion_geometry.py",
           "solvers/bem_inverse/single_view.py", "solvers/bem_inverse/c9_lm.py")


def case(view):
    return f"{TARGET}_tx{view:02d}"


def views(arm, first):
    """The views fitted together, the start's own view first: the solver warms up on the first row."""
    return [(first-1+offset) % VIEWS+1 for offset in ARMS[arm]]


def slots():
    """Every fit of the plan, in its order."""
    return [(arm, first) for arm in ARMS for first in range(1, VIEWS+1)]


def name(arm, first, start="saved"):
    return f"{arm}_tx{first:02d}" if start == "saved" else f"{arm}_{start}_tx{first:02d}"


def group(arm, start="saved"):
    return arm if start == "saved" else f"{arm}_{start}"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def saved_scene(view):
    """The scene activity 37 scored for one view, and the hash of the receipt it is read from."""
    from bem_inverse.region_scene import RegionScene
    path = SAVED/"maps/boundary_fit"/case(view)/"receipts/inference.json"
    return RegionScene.from_record(json.loads(path.read_text())["scene"]), sha256(path)


def densest(scene):
    """The scene's densest body alone: highest fitted permittivity, then largest area. Truth-free."""
    from bem_inverse.continuation.geometry import signed_area
    from bem_inverse.region_scene import RegionScene
    body = max(scene.interfaces, key=lambda i: (scene.materials[scene.regions[i.inside]], signed_area(i.curve.coefficients)))
    if body.outside != scene.exterior:
        raise ValueError("The densest body is nested; this start is for separate bodies.")
    kept = (scene.regions[scene.exterior], scene.regions[body.inside])
    return RegionScene((body,), {scene.exterior: kept[0], body.inside: kept[1]},
                       {key: scene.materials[key] for key in kept}, scene.exterior)


def start_scene(view, kind):
    scene, receipt = saved_scene(view)
    if kind not in STARTS:
        raise ValueError(f"Unknown start {kind!r}; choose from {STARTS}.")
    return (scene if kind == "saved" else densest(scene)), receipt


def observations(numbers):
    rows = [R.read_row(SAVED/"inputs"/f"{case(view)}.npz") for view in numbers]
    return rows, tuple(R.observation(row) for row in rows)


def materials(scene):
    """Every material but the background is fitted, as in the single-view fit."""
    return tuple(key for key in scene.materials if key != scene.regions[scene.exterior])


def settings(count):
    """The arguments of activity 37's refit of one row (``single_view._refine``); work scales with the rows."""
    from bem_inverse import single_view as SV
    return dict(update_modes=SV.BAND, resolution=SV.NODES, length_unit_m=1., origin_m=0j, bounds_m=R.BOX_M,
                execution=SV.EXECUTION, max_iterations=ITERATIONS, max_work=WORK_PER_ROW*count,
                material_bounds=R.RANGE)


def residuals(scene, catalog, forward):
    """Relative misfit of a scene on each row: norm of predicted minus measured over norm of measured."""
    from bem_inverse import single_view as SV
    out = []
    for observation in catalog:
        measured = observation.scattered.reshape(-1)
        predicted = forward(scene, observation, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
        out.append(float(np.linalg.norm(predicted-measured)/np.linalg.norm(measured)))
    return out


def misfit(values, fitted):
    """Mean squared relative misfit over the fitted rows: the fit's own loss up to a factor."""
    return float(np.mean(np.square([values[view-1] for view in fitted])))


def choose(start_misfit, end_misfit, geometry_ok, stop_reason):
    """Which scene a joint fit returns. Truth-free; the single-view refit's rule, read on the fitted rows.

    The fit's last accepted scene is taken when it stays inside the geometry limits, the fit completed
    or ran into its work limit, and the fitted rows are explained better than by the start. Otherwise
    the start is kept.
    """
    from bem_inverse.errors import TrialSolveCap
    if not geometry_ok:
        return "start", "endpoint outside the geometry limits"
    if stop_reason not in ("completed", TrialSolveCap.code):
        return "start", f"fit stopped: {stop_reason}"
    if not end_misfit < start_misfit:
        return "start", "fitted rows not explained better than by the start"
    return "endpoint", "completed" if stop_reason == "completed" else "work limit, misfit lowered"


def fit(start, catalog, folder, **overrides):
    from bem_inverse.region_fit import fit_regions
    return fit_regions(initial=start, observations=catalog, free_materials=materials(start), output=folder,
                       **dict(settings(len(catalog)), **overrides))


def portable(value):
    if isinstance(value, dict):
        return {key: portable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [portable(item) for item in value]
    if isinstance(value, np.ndarray):
        return portable(value.tolist())
    if isinstance(value, complex):
        return [value.real, value.imag]
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    return value if isinstance(value, (str, int, float, bool, type(None))) else str(value)


def provenance():
    return dict(source_sha256={path: sha256(ROOT/path) for path in MODULES},
                source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())


def run(job):
    """One joint fit: record, map and the solver's receipts in ``output``. A failure is recorded, not raised."""
    arm, first, output, overrides = job[0], job[1], Path(job[2]), dict(job[3] if len(job) > 3 else {})
    kind = job[4] if len(job) > 4 else "saved"
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    fitted = views(arm, first)
    record = dict(method="joined_boundary_fit", arm=arm, first_view=first, views=fitted, start_kind=kind,
                  cases=[case(view) for view in fitted], overrides=portable(overrides))
    try:
        from bem_inverse import single_view as SV
        from bem_inverse.inclusion_geometry import endpoint_bounds
        from bem_inverse.physics import make_backend
        start, receipt = start_scene(first, kind)
        rows, catalog = observations(fitted)
        all_rows, everything = observations(range(1, VIEWS+1))
        record.update(provenance(), start=dict(view=first, receipt_sha256=receipt, scene=start.to_record()),
                      input_sha256=[row["sha256"] for row in rows],
                      settings=portable(dict(settings(len(catalog)), **overrides)))
        result = fit(start, catalog, output/"receipts", **overrides)
        wavelength = 2*np.pi/float(catalog[0].wavenumber)
        geometry = endpoint_bounds(result.scene, bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)
        context, forward = make_backend("nodal_kress", SV.EXECUTION)
        try:
            before = residuals(start, everything, forward)
            after = residuals(result.scene, everything, forward) if geometry["ok"] else None
        finally:
            context.close()
        kept, why = choose(misfit(before, fitted), np.inf if after is None else misfit(after, fitted),
                           geometry["ok"], result.stop_reason)
        scene = result.scene if kept == "endpoint" else start
        row = all_rows[0]
        x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
        image = SV.rasterize_scene(scene, x, y, 1.0)
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=name(arm, first, kind),
                            method=record["method"], relative_permittivity=image)
        record.update(status="ok", stop_reason=result.stop_reason, detail=result.detail, stages=portable(result.stages),
                      accepted_states=len(result.accepted), work_units=result.work["work_units"], geometry=portable(geometry),
                      kept=kept, kept_reason=why, scene=scene.to_record(), fit_scene=result.scene.to_record(),
                      bodies=bodies(scene), relative_misfit_by_view=dict(start=before, fit=after),
                      fitted_misfit=dict(start=misfit(before, fitted), fit=None if after is None else misfit(after, fitted)),
                      map_sha256=sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started,
                  peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return name(arm, first, kind), record["status"], record.get("stop_reason"), record.get("kept"), round(record["wall_seconds"], 1)


def replay(view, output):
    """Base check: this driver's one-row fit, from where activity 37's last refit started, must end where it ended."""
    from bem_inverse.region_scene import RegionScene
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    folder = SAVED/"maps/boundary_fit"/case(view)/"receipts/all_rows"
    saved = json.loads((folder/"result.json").read_text())
    start = RegionScene.from_record(json.loads((folder/"configuration.json").read_text())["initial"])
    _, catalog = observations([view])
    result = fit(start, catalog, output/"receipts")
    record = dict(method="replay_of_activity_37_refit", view=view, case=case(view), **provenance(),
                  settings=portable(settings(1)), saved=dict(stop_reason=saved["stop_reason"], work_units=saved["work"]["work_units"],
                                                           accepted_states=len(saved["accepted"])),
                  replayed=dict(stop_reason=result.stop_reason, work_units=result.work["work_units"],
                                accepted_states=len(result.accepted)),
                  same_scene=portable(result.scene.to_record()) == saved["scene"],
                  same_losses=[row["loss"] for row in result.accepted] == [row["loss"] for row in saved["accepted"]],
                  wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print the plan's fits in order and stop")
    parser.add_argument("--run-date", help="the run folder's date, so that a run crossing midnight keeps one folder")
    parser.add_argument("--arm", choices=tuple(ARMS))
    parser.add_argument("--view", type=int, choices=range(1, VIEWS+1), help="the first view: its saved scene is the start")
    parser.add_argument("--replay", type=int, choices=range(1, VIEWS+1), help="base check on one view")
    parser.add_argument("--all", action="store_true", help="every fit of the plan that has no record yet")
    parser.add_argument("--start", choices=STARTS, default="saved", help="the start scene; the plan's is 'saved'")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true", help="write under the throwaway folder")
    args = parser.parse_args()
    if args.list:
        for arm, first in slots():
            print(name(arm, first), "views", *views(arm, first))
        return
    if not args.run_date:
        parser.error("--run-date is required for a fit")
    folder = OUT/f"{args.run_date}_join_measured_views{'_throwaway' if args.throwaway else ''}"
    if args.replay:
        record = replay(args.replay, folder/"replay"/f"replay_tx{args.replay:02d}")
        print({key: record[key] for key in ("case", "saved", "replayed", "same_scene", "same_losses", "wall_seconds")})
        return
    if args.all:
        jobs = []
        for arm, first in slots():
            target = folder/group(arm, args.start)/name(arm, first, args.start)
            if (target/"record.json").is_file():
                continue
            if target.exists():
                print(name(arm, first, args.start), "has a folder and no record: left alone", flush=True)
                continue
            jobs.append((arm, first, str(target), {}, args.start))
    elif args.arm and args.view:
        jobs = [(args.arm, args.view, str(folder/group(args.arm, args.start)/name(args.arm, args.view, args.start)),
                 {}, args.start)]
    else:
        parser.error("choose --list, --replay, --all, or --arm with --view")
    for job in jobs:
        Path(job[2]).parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
