"""Activity 02 of assess_shape_tracking_ideas: fit several measured rows of FoamDielInt at once.

One fit is ``fit_regions`` on k single-transmitter rows of one frequency, started from the scene that
activity 37's single-view fit saved for the first of those rows, or from a start built from that scene
by a fixed rule. Every other setting is the one that fit's own last refit used; the work limit is its
160 units for each row fitted. It reads row files and saved scenes and nothing else: no truth, no
scoring code. Scores and reading rules are in report.py.
Plan: docs/iterations/assess_shape_tracking_ideas/02_join_views_of_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --list
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --replays
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --all --workers 4
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.run --run-date 2026-12-20 --arm eight --view 1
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
# Arm -> (offsets of the fitted views from the first, in steps of 45 degrees; the start built from the
# first view's saved scene). The first four are the plan's; the last two were added by the coordinator
# on 20 December 2026 after the throwaways, before any fit of the run.
ARMS = dict(one=((0,), "saved"), two=((0, 2), "saved"), four=((0, 2, 4, 6), "saved"),
            eight=(tuple(range(8)), "saved"), densest=(tuple(range(8)), "densest"),
            rod_in_host=(tuple(range(8)), "rod_in_host"))
STARTS = ("saved", "densest", "rod_in_host")
WORK_PER_ROW, ITERATIONS = 160, 16                    # the limits of activity 37's own refit of one row
TIE = 1e-6                                            # permittivities this close count as equal
HOST_RADIUS_FACTOR, HOST_PERMITTIVITY = 2., 1.5       # the rod_in_host rule; see ``rod_in_host``
MODULES = ("experiments/join_measured_views/run.py", "experiments/test_measured_fresnel_targets/fresnel_rows.py",
           "solvers/bem_inverse/region_fit.py", "solvers/bem_inverse/region_update.py",
           "solvers/bem_inverse/region_scene.py", "solvers/bem_inverse/inclusion_geometry.py",
           "solvers/bem_inverse/single_view.py", "solvers/bem_inverse/c9_lm.py")


def case(view):
    return f"{TARGET}_tx{view:02d}"


def views(arm, first):
    """The views fitted together, the start's own view first: the solver's band-1 warm-up fits the first row alone."""
    return [(first-1+offset) % VIEWS+1 for offset in ARMS[arm][0]]


def slots():
    """Every fit of the plan, in its order."""
    return [(arm, first) for arm in ARMS for first in range(1, VIEWS+1)]


def name(arm, first):
    return f"{arm}_tx{first:02d}"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def saved_scene(view):
    """The scene activity 37 scored for one view, and the hash of the receipt it is read from."""
    from bem_inverse.region_scene import RegionScene
    path = SAVED/"maps/boundary_fit"/case(view)/"receipts/inference.json"
    return RegionScene.from_record(json.loads(path.read_text())["scene"]), sha256(path)


def area_radius(curve):
    from bem_inverse.continuation.geometry import signed_area
    return float(np.sqrt(signed_area(curve.coefficients)/np.pi))


def centre(curve):
    """The curve's mode-0 coefficient, as activity 37's records give a body's centre."""
    return complex(curve.coefficients[len(curve.coefficients)//2])


def densest_interface(scene):
    """The densest body: highest fitted permittivity; among those within ``TIE`` of it, the largest area. Truth-free."""
    value = {i.id: scene.materials[scene.regions[i.inside]] for i in scene.interfaces}
    top = max(value.values())
    return max((i for i in scene.interfaces if value[i.id] >= top-TIE), key=lambda i: area_radius(i.curve))


def densest(scene):
    """The scene's densest body alone."""
    from bem_inverse.region_scene import RegionScene
    body = densest_interface(scene)
    if body.outside != scene.exterior:
        raise ValueError("The densest body is nested; this start is for separate bodies.")
    kept = (scene.regions[scene.exterior], scene.regions[body.inside])
    return RegionScene((body,), {scene.exterior: kept[0], body.inside: kept[1]},
                       {key: scene.materials[key] for key in kept}, scene.exterior)


def rod_in_host(scene):
    """The densest body inside a host disc. A diagnostic start, chosen after seeing the target's class.

    The host is a disc on the densest body's centre, of ``HOST_RADIUS_FACTOR`` times its area radius, with
    start permittivity ``HOST_PERMITTIVITY``. No published value enters: the factor is a round number, and
    1.5 is a round value inside the 1.36 to 1.71 that the saved single-view fits gave their weak bodies.
    """
    from bem_inverse.continuation.geometry import FourierCurve
    from bem_inverse.region_scene import RegionInterface, RegionScene
    lone = densest(scene)
    rod = lone.interfaces[0]
    host = FourierCurve.circle(HOST_RADIUS_FACTOR*area_radius(rod.curve), centre(rod.curve))
    return RegionScene((RegionInterface(rod.id, rod.curve, rod.inside, "host"),
                        RegionInterface("host-wall", host, "host", scene.exterior)),
                       {scene.exterior: lone.regions[scene.exterior], "host": "host-material",
                        rod.inside: lone.regions[rod.inside]},
                       {**lone.materials, "host-material": HOST_PERMITTIVITY}, scene.exterior)


def start_scene(view, kind):
    scene, receipt = saved_scene(view)
    if kind not in STARTS:
        raise ValueError(f"Unknown start {kind!r}; choose from {STARTS}.")
    return dict(saved=lambda s: s, densest=densest, rod_in_host=rod_in_host)[kind](scene), receipt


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


def last_admissible(count, admissible):
    """Index of the last accepted state that passes the geometry limits, walking back from the end; None if none."""
    return next((index for index in reversed(range(count)) if admissible(index)), None)


def choose(start_misfit, state_misfit, stop_reason, steps_back):
    """Which scene a joint fit returns. Truth-free; written before any fit of the run.

    A fit that completed, or ran into its work limit, offers its last accepted state that stays inside
    the geometry limits of activity 37 (``endpoint_bounds``). That state is taken when it explains the
    fitted rows better than the start does. Otherwise the start is kept.
    ``steps_back`` counts the later accepted states that the geometry limits refused; None if all were.
    """
    from bem_inverse.errors import TrialSolveCap
    if stop_reason not in ("completed", TrialSolveCap.code):
        return "start", f"fit stopped: {stop_reason}"
    if steps_back is None:
        return "start", "no accepted state inside the geometry limits"
    if not state_misfit < start_misfit:
        return "start", "fitted rows not explained better than by the start"
    how = "completed" if stop_reason == "completed" else "work limit"
    return ("endpoint", how) if steps_back == 0 else ("earlier", f"{how}; the last {steps_back} accepted states leave the geometry limits")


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
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    fitted, kind = views(arm, first), ARMS[arm][1]
    record = dict(method="joined_boundary_fit", arm=arm, first_view=first, views=fitted, start_kind=kind,
                  cases=[case(view) for view in fitted], overrides=portable(overrides))
    try:
        from bem_inverse import single_view as SV
        from bem_inverse.inclusion_geometry import endpoint_bounds
        from bem_inverse.physics import make_backend
        from bem_inverse.region_scene import RegionScene
        start, receipt = start_scene(first, kind)
        rows, catalog = observations(fitted)
        all_rows, everything = observations(range(1, VIEWS+1))
        record.update(provenance(), start=dict(view=first, receipt_sha256=receipt, scene=start.to_record()),
                      input_sha256=[row["sha256"] for row in rows],
                      settings=portable(dict(settings(len(catalog)), **overrides)))
        result = fit(start, catalog, output/"receipts", **overrides)
        wavelength = 2*np.pi/float(catalog[0].wavenumber)
        checked = {}

        def limits(index):
            scene = RegionScene.from_record(result.accepted[index]["scene"])
            checked[index] = endpoint_bounds(scene, bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)
            return checked[index]["ok"]

        last = len(result.accepted)-1
        index = last_admissible(len(result.accepted), limits)
        context, forward = make_backend("nodal_kress", SV.EXECUTION)
        try:
            before = residuals(start, everything, forward)
            offered = None if index is None else RegionScene.from_record(result.accepted[index]["scene"])
            after = None if offered is None else residuals(offered, everything, forward)
        finally:
            context.close()
        kept, why = choose(misfit(before, fitted), np.inf if after is None else misfit(after, fitted),
                           result.stop_reason, None if index is None else last-index)
        scene = start if kept == "start" else offered
        row = all_rows[0]
        x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
        image = SV.rasterize_scene(scene, x, y, 1.0)
        np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=name(arm, first),
                            method=record["method"], relative_permittivity=image)
        state = None if index is None else result.accepted[index]
        record.update(status="ok", stop_reason=result.stop_reason, detail=result.detail, stages=portable(result.stages),
                      accepted_states=len(result.accepted), work_units=result.work["work_units"],
                      geometry_of_last_state=portable(checked[last]),
                      offered_state=None if state is None else dict(index=index, stage=state["stage"], iteration=state["iteration"],
                                                                    loss=state["loss"], states_refused_after=last-index),
                      kept=kept, kept_reason=why, scene=scene.to_record(), fit_scene=result.scene.to_record(),
                      bodies=bodies(scene), relative_misfit_by_view=dict(start=before, offered=after),
                      fitted_misfit=dict(start=misfit(before, fitted), offered=None if after is None else misfit(after, fitted)),
                      map_sha256=sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started,
                  peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return name(arm, first), record["status"], record.get("stop_reason"), record.get("kept"), round(record["wall_seconds"], 1)


def replay(job):
    """Base check: this driver's one-row fit, from where activity 37's last refit started, must end where it ended."""
    from bem_inverse.region_scene import RegionScene
    view, output = job[0], Path(job[1])
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    folder = SAVED/"maps/boundary_fit"/case(view)/"receipts/all_rows"
    saved = json.loads((folder/"result.json").read_text())
    start = RegionScene.from_record(json.loads((folder/"configuration.json").read_text())["initial"])
    _, catalog = observations([view])
    result = fit(start, catalog, output/"receipts")
    same = dict(scene=portable(result.scene.to_record()) == saved["scene"], stop_reason=result.stop_reason == saved["stop_reason"],
                work_units=result.work["work_units"] == saved["work"]["work_units"],
                losses=[row["loss"] for row in result.accepted] == [row["loss"] for row in saved["accepted"]])
    record = dict(method="replay_of_activity_37_refit", view=view, case=case(view), **provenance(),
                  settings=portable(settings(1)),
                  saved=dict(stop_reason=saved["stop_reason"], work_units=saved["work"]["work_units"],
                             accepted_states=len(saved["accepted"]), result_sha256=sha256(folder/"result.json")),
                  replayed=dict(stop_reason=result.stop_reason, work_units=result.work["work_units"],
                                accepted_states=len(result.accepted)),
                  same=same, exact=all(same.values()), wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return f"replay_tx{view:02d}", "exact" if record["exact"] else f"DIFFERS {same}", round(record["wall_seconds"], 1)


def replays_exact(folder):
    """True when all eight replay records exist and are exact."""
    records = [folder/"replay"/f"replay_tx{view:02d}"/"record.json" for view in range(1, VIEWS+1)]
    return all(path.is_file() and json.loads(path.read_text())["exact"] for path in records)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print the plan's fits in order and stop")
    parser.add_argument("--run-date", help="the run folder's date, so that a run crossing midnight keeps one folder")
    parser.add_argument("--arm", choices=tuple(ARMS))
    parser.add_argument("--view", type=int, choices=range(1, VIEWS+1), help="the first view: its saved scene gives the start")
    parser.add_argument("--replays", action="store_true", help="the base check on all eight views; exits 1 unless all are exact")
    parser.add_argument("--all", action="store_true", help="every fit of the plan that has no record yet; needs exact replays")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true", help="write under the throwaway folder")
    args = parser.parse_args()
    if args.list:
        for arm, first in slots():
            print(name(arm, first), "start", ARMS[arm][1], "views", *views(arm, first))
        return
    if not args.run_date:
        parser.error("--run-date is required for a fit")
    folder = OUT/f"{args.run_date}_join_measured_views{'_throwaway' if args.throwaway else ''}"
    if args.replays:
        jobs = [(view, str(folder/"replay"/f"replay_tx{view:02d}")) for view in range(1, VIEWS+1)
                if not (folder/"replay"/f"replay_tx{view:02d}").exists()]
        (folder/"replay").mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for done in pool.map(replay, jobs):
                print(*done, flush=True)
        raise SystemExit(0 if replays_exact(folder) else 1)
    if args.all:
        if not replays_exact(folder):
            raise SystemExit("The base check has not passed in this run folder: run --replays first.")
        jobs = []
        for arm, first in slots():
            target = folder/arm/name(arm, first)
            if (target/"record.json").is_file():
                continue
            if target.exists():
                print(name(arm, first), "has a folder and no record: left alone", flush=True)
                continue
            jobs.append((arm, first, str(target)))
    elif args.arm and args.view:
        jobs = [(args.arm, args.view, str(folder/args.arm/name(args.arm, args.view)))]
    else:
        parser.error("choose --list, --replays, --all, or --arm with --view")
    for job in jobs:
        Path(job[2]).parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
