"""Activity 26: seed an air hole from the topological-derivative map of the solid fit, then continue the fit.

For each of the 40 open activity 19 rows, starting from its saved outer-only endpoint:
  map    the first-order change of the squared training misfit for a small air disc at each pixel inside the solid;
  seed   an air circle on the patch around the map's minimum;
  fit    both curves with the core fixed at air, the host refitted alone after seeding and between the two stages;
  call   the pinned activity 16 cavity rule, unchanged. With the core at air its two core tests pass by construction.
The map, the seed, the fit and the call read no truth. `check` and `score` do.
Rules: docs/iterations/recover_multiple_interfaces/26_test_the_seeded_hole/plan.md. Nothing under solvers/ is changed.
"""
import argparse
import csv
import hashlib
import json
import os
import resource
import subprocess
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/"results/multiple_interfaces/2026-12-01_test_the_fine_mesh"
RUN = ROOT/"results/multiple_interfaces/2026-12-01_test_the_seeded_hole"
NODES, BAND = 64, 2                 # as the activity 19 original fit
MOVES, MAX_WORK = 11, 160           # accepted moves per curve stage; work units for the whole continued fit
HOST_MOVES, HOST_WORK = 3, 12       # each host-only refit: it converges in two or three moves; the cap bounds a failed last search
BOUNDS, AIR = (1., 2.5), 1.
FRACTION, MIN_RADIUS = .85, .10     # the patch keeps the map below 0.85 of its minimum; the seed radius is at least 0.10 m
TRAIN = np.flatnonzero(np.arange(32) % 4 != 3)
STEPS = ("host_1", "stage_1", "host_2", "stage_2")
PASS_CLEAN, PASS_NOISY, STOP_MISSES = 8, 7, 3
FROZEN = dict(clean=6, noisy=5, copy_holes=0)      # the two-fit rule of activity 19 on the same rows


def observations():
    """The 40 rows of activity 19 by case: scene, object and noise level."""
    cohort = json.loads((SOURCE/"cohort_source.json").read_text())["observations"]
    return dict(sorted(cohort.items(), key=lambda kv: (kv[1]["scene"], kv[1]["object"], kv[1]["noise_level"])))


def axes(grid_x, grid_y):
    """The two axis vectors of the image grid [y, x]. The files and the archive store full coordinate grids."""
    grid_x, grid_y = np.asarray(grid_x, float), np.asarray(grid_y, float)
    if grid_x.ndim == 1:
        return grid_x, grid_y
    x, y = grid_x[0], grid_y[:, 0]
    if not (np.array_equal(grid_x, np.tile(x, (len(y), 1))) and np.array_equal(grid_y, np.tile(y[:, None], (1, len(x))))):
        raise ValueError("Expected a rectangular grid.")
    return x, y


def load(case):
    """One observation, checked against its released hash, with the saved outer-only endpoint of activity 19."""
    from bem_inverse import RegionScene
    from bem_inverse.single_view import _native_data, _subset
    from experiments.reconstruct_single_view.run import read_observation
    entry = json.loads((SOURCE/"release_manifest.json").read_text())["files"][case]
    data = (SOURCE/"inputs"/f"{case}.npz").read_bytes()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        raise ValueError(f"{case}: the observation does not match its released SHA-256.")
    with np.load(BytesIO(data), allow_pickle=False) as archive:
        _, native, box, background, grid_x, grid_y = read_observation(archive)
    x, y = axes(grid_x, grid_y)
    if background != AIR:
        raise ValueError("Expected background 1.")
    solid = json.loads((SOURCE/"cases/original"/case/"outer_only/result.json").read_text())
    usable = solid["status"] == "completed" or (solid["status"] == "budget_stopped" and solid.get("endpoint_kind") == "last_accepted"
                                                and solid.get("accepted_moves", 0) > 0)       # the rule activity 19 used for its calls
    if not usable or solid["input_sha256"] != entry["sha256"]:
        raise ValueError(f"{case}: the saved outer-only endpoint is not a usable fit of this file.")
    scene = RegionScene.from_record(solid["scene"])
    if [(i.id, i.inside, i.outside) for i in scene.interfaces] != [("outer", "host", "exterior")]:
        raise ValueError(f"{case}: expected one outer curve around the host.")
    return dict(native=native, train=_subset(native, *_native_data(native), TRAIN), box=box, x=x, y=y, solid=scene,
                input_sha256=entry["sha256"])


def sensitivity(scene, train, x, y):
    """The map on the pixels inside the solid: d(squared relative training misfit) / d(area of a small air disc).

    A disc of area A at z changes the field at receiver r by (k_air^2 - k_host^2) A u(z) w_r(z) to first order, where u is
    the transmitter's total field in the solid and w_r the total field of a unit line source at receiver r. This is the B7
    shape column of the solver read at an interior point: same forward and reciprocal solves, same sign and units.
    """
    from bem_inverse import make_backend
    from bem_inverse.continuation import forward as F
    from bem_inverse.single_view import EXECUTION
    from gpr_bem_kress.execution import execution
    from gpr_bem_kress.multicomponent import (MultiComponentKressSolveConfig, _inside_closed_polygon, _point_to_segment_distances,
                                              evaluate_multicomponent_interior_total_field)
    if len(scene.interfaces) != 1:
        raise ValueError("The map is defined on the one-curve solid.")
    started = perf_counter()
    context, forward = make_backend("nodal_kress", EXECUTION)
    try:
        prediction = forward(scene, train, contrast=None, resolution=NODES)
    finally:
        context.close()
    state = prediction._handle
    count = state.boundary.num_nodes
    k_out = state.wavenumbers[scene.exterior]
    k_host = state.wavenumbers[scene.interfaces[0].inside]
    k_air = k_out*np.sqrt(AIR/scene.materials[scene.regions[scene.exterior]])
    receivers = train.acquisition.receivers
    with execution(kernels="reference", device="cpu"):
        field, normal = F._operators(state.exterior)[2](state.exterior, receivers, k_out)     # unit line sources at the receivers
        rhs = np.zeros((2*count, len(receivers)), dtype=complex)
        rhs[state.exterior_rows] = np.concatenate((field, normal), axis=1).T
        reciprocal, _ = F._solve(state.matrix, state.factors, rhs)
        gx, gy = np.meshgrid(x, y)                                                            # image [y, x], as rasterize_scene
        points = np.column_stack((gx.ravel(), gy.ravel()))
        vertices = state.boundary.components[0].points
        limit = MultiComponentKressSolveConfig().field_point_clearance(state.exterior)
        distance = np.concatenate([_point_to_segment_distances(points[i:i+256], vertices).min(axis=1) for i in range(0, len(points), 256)])
        domain = _inside_closed_polygon(points, vertices) & (distance > limit)
        if not domain.any():
            raise ValueError("No pixel inside the solid is clear of its boundary.")
        forward_field = evaluate_multicomponent_interior_total_field(
            state.boundary, points[domain], k_host, state.traces[:count].T, state.traces[count:].T, minimum_clearance=limit)
        reciprocal_field = evaluate_multicomponent_interior_total_field(
            state.boundary, points[domain], k_host, reciprocal[:count].T, reciprocal[count:].T, minimum_clearance=limit)
    if forward_field.shape[0] != 1 or reciprocal_field.shape[0] != len(receivers):
        raise ValueError("Expected one transmitter and one reciprocal field per receiver.")
    observed = train.scattered.reshape(-1)
    predicted = prediction.prediction.reshape(-1)
    field_change = (k_air**2-k_host**2)*forward_field*reciprocal_field                         # per unit area, [receiver, pixel]
    slope = 2*np.real((predicted-observed).conj() @ field_change)/np.linalg.norm(observed)**2
    values = np.full(gx.shape, np.nan)
    values[domain.reshape(gx.shape)] = slope
    return dict(values=values, domain=domain.reshape(gx.shape), points=points[domain], field_change=field_change, predicted=predicted,
                training_misfit=float(np.linalg.norm(predicted-observed)/np.linalg.norm(observed)),
                boundary_clearance_m=float(limit), seconds=perf_counter()-started)


def patch_circle(values, domain, x, y):
    """The map's minimum and the equal-area circle of the 4-connected patch around it that stays below FRACTION of it."""
    masked = np.where(domain, values, np.inf)
    i, j = (int(v) for v in np.unravel_index(np.argmin(masked), masked.shape))
    low = float(masked[i, j])
    if not low < 0:
        return dict(minimum_pixel=[i, j], minimum=low, patch_pixels=0, centre_m=None, radius_m=None)
    wanted = domain & (values <= FRACTION*low)
    patch = np.zeros_like(wanted)
    stack = [(i, j)]
    while stack:
        a, b = stack.pop()
        if 0 <= a < wanted.shape[0] and 0 <= b < wanted.shape[1] and wanted[a, b] and not patch[a, b]:
            patch[a, b] = True
            stack += [(a+1, b), (a-1, b), (a, b+1), (a, b-1)]
    rows, columns = np.nonzero(patch)
    area = patch.sum()*abs((x[1]-x[0])*(y[1]-y[0]))
    return dict(minimum_pixel=[i, j], minimum=low, patch_pixels=int(patch.sum()), patch_area_m2=float(area),
                centre_m=[float(x[columns].mean()), float(y[rows].mean())], radius_m=float(max(np.sqrt(area/np.pi), MIN_RADIUS)),
                patch_radius_m=float(np.sqrt(area/np.pi)))


def with_hole(solid, centre, radius):
    """The solid with an air circle inside: the nested scene layout of activity 19, core at air."""
    from bem_inverse import FourierCurve, RegionInterface, RegionScene
    walls = (*solid.interfaces, RegionInterface("inner", FourierCurve.circle(radius, complex(*centre)), "core", "host"))
    return RegionScene(walls, {**solid.regions, "core": "core"}, {**solid.materials, "core": AIR}, exterior=solid.exterior)


def valid(solid, centre, radius):
    """Whether the solver accepts this hole at the fit's node count: inside, not touching, far enough for its quadrature."""
    try:
        with_hole(solid, centre, radius).nodes(NODES)
        return True
    except ValueError:
        return False


def place(solid, found, domain, x, y):
    """Fix the seed circle. Keep the patch circle if the solver accepts it; else the minimum radius; else the nearest valid pixel."""
    if found["centre_m"] is None:
        return dict(rule="none", reason="the map has no negative value", centre_m=None, radius_m=None)
    centre = found["centre_m"]
    if valid(solid, centre, found["radius_m"]):
        return dict(rule="patch_circle", centre_m=centre, radius_m=found["radius_m"])
    if valid(solid, centre, MIN_RADIUS):
        return dict(rule="minimum_radius", centre_m=centre, radius_m=MIN_RADIUS)
    rows, columns = np.nonzero(domain)
    order = np.argsort(np.hypot(x[columns]-centre[0], y[rows]-centre[1]), kind="stable")
    for index in order:
        moved = [float(x[columns[index]]), float(y[rows[index]])]
        if valid(solid, moved, MIN_RADIUS):
            return dict(rule="moved_centre", centre_m=moved, radius_m=MIN_RADIUS)
    return dict(rule="none", reason="no pixel takes a 0.10 m circle", centre_m=None, radius_m=None)


def maps():
    """Step 1 and 2 for all 40 rows: the map and the seed. No truth is read."""
    (RUN/"maps").mkdir(parents=True, exist_ok=True)
    seeds = {}
    for case, row in observations().items():
        given = load(case)
        result = sensitivity(given["solid"], given["train"], given["x"], given["y"])
        found = patch_circle(result["values"], result["domain"], given["x"], given["y"])
        seed = place(given["solid"], found, result["domain"], given["x"], given["y"])
        np.savez_compressed(RUN/"maps"/f"{case}.npz", values=result["values"], domain=result["domain"], x=given["x"], y=given["y"])
        disc = np.pi*MIN_RADIUS**2
        seeds[case] = dict(scene=row["scene"], object=row["object"], noise_level=row["noise_level"], input_sha256=given["input_sha256"],
                           solid_host=given["solid"].materials["host"], solid_training_misfit=result["training_misfit"],
                           map_pixels=int(result["domain"].sum()), boundary_clearance_m=result["boundary_clearance_m"],
                           predicted_misfit_squared_change_for_minimum_disc=found["minimum"]*disc if found["minimum"] < np.inf else None,
                           map_seconds=result["seconds"], **{k: v for k, v in found.items() if k not in ("centre_m", "radius_m")},
                           patch_centre_m=found["centre_m"], seed=seed, map_sha256=hashlib.sha256((RUN/"maps"/f"{case}.npz").read_bytes()).hexdigest())
        print(case, row["scene"], row["object"], row["noise_level"], "minimum", f"{found['minimum']:.3f}", "pixels", found["patch_pixels"], seed["rule"],
              seed["centre_m"], seed["radius_m"])
    (RUN/"seeds.json").write_text(json.dumps(dict(schema="seeded-hole-seeds/1", fraction=FRACTION, minimum_radius_m=MIN_RADIUS, nodes=NODES,
                                                  source_commit=commit(), rows=seeds), indent=1)+"\n")


def commit():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def truth_of(scenes):
    """Truth, its filled copy and their masks, for the open scenes. Used by `check` and `score` only."""
    for folder in ("diagnose_ring_recovery", "reconstruct_a_released_ring", "score_topology_cases", "reconstruct_single_view",
                   "single_view_development_baselines", "replicate_ring_recovery"):
        sys.path.insert(0, str(ROOT/"experiments"/folder))
    import released_ring as RR
    import ring_diagnostic as D
    data = RR.load_archive()["data"]
    grid_x, grid_y = np.asarray(data["x_dom"], float), np.asarray(data["y_dom"], float)       # full grids, as the scorer wants them
    truths = {}
    for scene in scenes:
        truth = np.asarray(data["epsilon_gt"][scene], float)
        control, hole, strong, _ = D.fill_hole(truth)
        truths[scene] = dict(truth=truth, control=control, hole=hole, strong=strong, air=RR.ring(truth)["hole"])
    return truths, grid_x, grid_y


def check():
    """The stop rule, before any fit: on the clean rings, is the map's minimum inside the true air region?"""
    seeds = json.loads((RUN/"seeds.json").read_text())["rows"]
    truths, grid_x, grid_y = truth_of(sorted({s["scene"] for s in seeds.values()}))
    x, y = axes(grid_x, grid_y)
    rows = {}
    for case, s in seeds.items():
        with np.load(RUN/"maps"/f"{case}.npz", allow_pickle=False) as z:
            if not (np.array_equal(z["x"], x) and np.array_equal(z["y"], y)):
                raise SystemExit(f"{case}: the map's grid is not the truth's grid.")
        i, j = s["minimum_pixel"]
        air = truths[s["scene"]]["air"]
        row = dict(scene=s["scene"], object=s["object"], noise_level=s["noise_level"], minimum=s["minimum"], minimum_in_true_air=bool(air[i, j]))
        if s["seed"]["centre_m"] is not None:
            a, b = int(np.argmin(abs(y-s["seed"]["centre_m"][1]))), int(np.argmin(abs(x-s["seed"]["centre_m"][0])))
            row.update(seed_rule=s["seed"]["rule"], seed_centre_in_true_air=bool(air[a, b]), seed_radius_m=s["seed"]["radius_m"])
        rows[case] = row
    clean = [r for r in rows.values() if r["object"] == "ring" and r["noise_level"] == 0.]
    noisy = [r for r in rows.values() if r["object"] == "ring" and r["noise_level"] > 0.]
    misses = sum(not r["minimum_in_true_air"] for r in clean)
    record = dict(schema="seeded-hole-map-check/1", rule=f"stop before any fit if the minimum misses the true air region on {STOP_MISSES} or more "
                  "of the 10 clean rings", clean_rings=len(clean), clean_misses=misses, noisy_misses=sum(not r["minimum_in_true_air"] for r in noisy),
                  proceed=bool(len(clean) == 10 and misses < STOP_MISSES), seeds_sha256=hashlib.sha256((RUN/"seeds.json").read_bytes()).hexdigest(),
                  rows=rows)
    (RUN/"map_check.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"clean rings with the map's minimum in the true air region: {len(clean)-misses} of {len(clean)}; noisy: {len(noisy)-record['noisy_misses']} "
          f"of {len(noisy)}; proceed: {record['proceed']}")


@contextmanager
def one_stage(part):
    """Let fit_regions run one of its two scheduled stages: 0 is the band-1 warm-up, 1 the band-2 stage."""
    from bem_inverse import region_fit as RF
    original = RF._RegionFit

    class OneStage(original):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if [label for label, _, _ in self.schedule] != ["warmup_real", "full_real"]:
                raise RuntimeError("Expected the band-1 warm-up and the band-2 stage.")
            self.schedule = [self.schedule[part]]
    RF._RegionFit = OneStage
    try:
        yield
    finally:
        RF._RegionFit = original


def step(name, scene, train, box, budget, folder):
    """One step of the continued fit through fit_regions: the host alone, or both curves with no material free."""
    from bem_inverse import fit_regions
    from bem_inverse.errors import TrialSolveCap
    from bem_inverse.io import read
    from bem_inverse.single_view import EXECUTION
    host = name.startswith("host")
    settings = dict(update_modes=BAND, resolution=NODES, material_bounds=BOUNDS, free_materials=("host",) if host else (),
                    free_interfaces=() if host else ("outer", "inner"), max_work=min(budget, HOST_WORK) if host else budget,
                    max_iterations=HOST_MOVES if host else MOVES, max_seconds=None, length_unit_m=1., origin_m=0j, bounds_m=box)
    record = dict(step=name, settings=settings, start=scene.to_record(), budget=budget)
    try:
        if host:
            fit = fit_regions(initial=scene, observations=(train,), execution=EXECUTION, output=folder, **settings)
        else:
            with one_stage(int(name[-1])-1):
                fit = fit_regions(initial=scene, observations=(train,), execution=EXECUTION, output=folder, **settings)
    except Exception:
        record.update(stop_reason="fit_exception", error=traceback.format_exc())
        saved = read(folder/"accepted.json") if (folder/"accepted.json").is_file() else []
        moves = [row for row in saved if row["status"] == "accepted"]
        if moves:                                                    # fit_regions saves each accepted scene before rebuilding its tangent
            from bem_inverse import RegionScene
            scene = RegionScene.from_record(moves[-1]["scene"])
        record.update(accepted_moves=len(moves), work_units=moves[-1]["work"]["work_units"] if moves else 0, scene=scene.to_record())
        return scene, record, "failed"
    moves = [row for row in fit.accepted if row["status"] == "accepted"]
    record.update(stop_reason=fit.stop_reason, detail=fit.detail, stages=fit.stages, accepted_moves=len(moves), work_units=fit.work["work_units"],
                  seconds=fit.work["seconds"], geometry_refusals=sum(r["status"] == "rejected" and r["residual_status"] == "not_evaluated"
                                                                     for r in fit.trials),
                  loss_start=fit.accepted[0]["loss"] if fit.accepted else None, loss_end=fit.accepted[-1]["loss"] if fit.accepted else None,
                  scene=fit.scene.to_record())
    return fit.scene, record, "completed" if fit.stop_reason == "completed" else "budget_stopped" if fit.stop_reason == TrialSolveCap.code else "failed"


def one(case, output):
    """Steps 3 for one row: seed the saved solid, then host, band-1 curves, host, band-2 curves, within one work budget."""
    from bem_inverse.io import digest, portable, write
    from bem_inverse.single_view import rasterize_scene
    from experiments.diagnose_ring_recovery.fit_hypothesis import training_replay
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    seeds = json.loads((RUN/"seeds.json").read_text())
    seed = seeds["rows"][case]["seed"]
    receipt = dict(hypothesis="seeded_hole", case_id=case, solver="nodal_kress", geometry_update="slider", status="failed", seed=seed,
                   seeds_sha256=hashlib.sha256((RUN/"seeds.json").read_bytes()).hexdigest(), cpu_threads=1, source_commit=commit(),
                   max_work=MAX_WORK, max_total_accepted_curve_moves=2*MOVES, steps=[])
    try:
        if seed["centre_m"] is None:
            raise ValueError("This row has no seed and gets no fit.")
        given = load(case)
        receipt.update(input_sha256=given["input_sha256"], training_rows=TRAIN.tolist())
        scene = with_hole(given["solid"], seed["centre_m"], seed["radius_m"])
        receipt["initial_scene"] = scene.to_record()
        recipe = dict(initial=scene.to_record(), training_rows=TRAIN.tolist(), steps=STEPS, nodes=NODES, band=BAND, moves=MOVES, max_work=MAX_WORK,
                      host_moves=HOST_MOVES, host_work=HOST_WORK, bounds=BOUNDS, core=AIR, cpu_threads=1)
        receipt["settings_sha256"] = hashlib.sha256(json.dumps(portable(recipe), sort_keys=True).encode()).hexdigest()
        status, used = "completed", 0
        for name in STEPS:
            if MAX_WORK-used < 1:
                receipt["steps"].append(dict(step=name, stop_reason="not_run", detail="the work budget was spent"))
                status = "budget_stopped"
                continue
            scene, record, state = step(name, scene, given["train"], given["box"], MAX_WORK-used, output/name)
            receipt["steps"].append(record)
            used += record["work_units"]
            if state == "failed" or (state == "budget_stopped" and name.startswith("stage")):
                status = state                     # a host refit that ends at its own small cap is not a stop
                break
        curve_moves = sum(s.get("accepted_moves", 0) for s in receipt["steps"] if s["step"].startswith("stage"))
        receipt.update(status=status, stop_reason=receipt["steps"][-1]["stop_reason"], scene=scene.to_record(), accepted_moves=curve_moves,
                       endpoint_kind="last_accepted" if curve_moves else "returned_start",
                       host_moves=sum(s.get("accepted_moves", 0) for s in receipt["steps"] if s["step"].startswith("host")),
                       geometry_refusals=sum(s.get("geometry_refusals", 0) for s in receipt["steps"]),
                       stages=[dict(stage=s["step"], reason=(s.get("stages") or [{}])[-1].get("reason", s["stop_reason"])) for s in receipt["steps"]],
                       fit_work=dict(work_units=used, seconds=sum(s.get("seconds", 0.) for s in receipt["steps"])))
        image = rasterize_scene(scene, given["x"], given["y"], AIR)
        metadata = dict(input_sha256=given["input_sha256"], stop_reason=receipt["stop_reason"], settings_sha256=receipt["settings_sha256"],
                        endpoint_kind=receipt["endpoint_kind"], work=used, cpu_threads=1, gpu=False,
                        peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
                        notes="Continued-fit ledger only. The saved outer-only fit and the map are counted in the report.")
        temporary = output/"prediction.tmp.npz"
        np.savez_compressed(temporary, schema="singletx-reconstruction/1", method="fit_regions_seeded_hole", method_commit=receipt["source_commit"],
                            case_id=case, relative_permittivity=image, wall_seconds=perf_counter()-started, receipts_json=json.dumps(metadata, allow_nan=False))
        temporary.replace(output/"prediction.npz")
        receipt["prediction_sha256"] = digest(output/"prediction.npz")
        receipt["training_replay"] = training_replay(scene, given["train"])
    except Exception:
        receipt.update(status="failed", error=traceback.format_exc())
        raise
    finally:
        receipt["elapsed_seconds"] = perf_counter()-started
        write(output/"result.json", receipt)
    return receipt


def launch(case):
    output = RUN/"cases"/case
    if output.exists():
        return dict(case=case, returncode=None, note="exists; not rerun")
    output.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH="solvers:.", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run([sys.executable, "-B", "-m", "experiments.test_seeded_hole.seeded_hole", "one", "--case", case, "--output", str(output)],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    return dict(case=case, returncode=done.returncode, started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                stderr=done.stderr[-1500:])


def fit_all(workers):
    """Step 3 for every seeded row, once each. It refuses to start unless the map check said proceed on these seeds."""
    gate = json.loads((RUN/"map_check.json").read_text())
    if not gate["proceed"] or gate["seeds_sha256"] != hashlib.sha256((RUN/"seeds.json").read_bytes()).hexdigest():
        raise SystemExit("The stop rule fired, or the seeds changed after the map check. No fit is run.")
    seeds = json.loads((RUN/"seeds.json").read_text())["rows"]
    jobs = [case for case in observations() if seeds[case]["seed"]["centre_m"] is not None]
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch, jobs))
    (RUN/"launch.json").write_text(json.dumps(dict(source_commit=commit(), not_seeded=[c for c in observations() if c not in jobs], fits=records), indent=1)+"\n")
    print(f"{len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, {sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def plain(value):
    """JSON values only: scenes and arrays are dropped or converted."""
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items() if k != "scene"}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, np.generic):
        return value.item()
    return value


def calls():
    """Step 4: the pinned cavity rule on the saved outer-only endpoint and the continued-fit endpoint. No truth is read."""
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint
    seeds = json.loads((RUN/"seeds.json").read_text())["rows"]
    frozen = json.loads((SOURCE/"calls_original.json").read_text())["calls"]
    record = {}
    for case in observations():
        native = load(case)["native"]
        outer = endpoint(SOURCE/"cases/original"/case/"outer_only", native, NODES)
        old = frozen[case]["primary"]["outer_held"]
        if not outer["usable"] or abs(outer["held_back_relative_residual"]-old) > 1e-9:
            raise SystemExit(f"{case}: the saved outer-only endpoint does not reproduce its frozen held-back misfit.")
        if seeds[case]["seed"]["centre_m"] is None:
            nested = dict(usable=False, reason="no seed: "+seeds[case]["seed"]["reason"])
        else:
            nested = endpoint(RUN/"cases"/case, native, NODES)
        call = make_call(outer, nested)
        record[case] = dict(call=plain(call), nested=plain({k: v for k, v in nested.items() if k != "scene"}),
                            outer_only_map=str((SOURCE/"cases/original"/case/"outer_only/prediction.npz").relative_to(ROOT)),
                            frozen_two_fit_call=frozen[case]["primary"]["cavity"])
        print(case, call["signed_call"], call["reason"])
    (RUN/"calls.json").write_text(json.dumps(dict(schema="seeded-hole-calls/1", rule="experiments/replicate_ring_recovery/cavity_call.py, unchanged; "
                                                  "core fixed at 1, so its two core tests pass by construction", source_commit=commit(), calls=record),
                                             indent=1)+"\n")


def score():
    """Outcomes against the open truth with the activity 19 scorer, beside the frozen two-fit outcomes on the same rows."""
    record = json.loads((RUN/"calls.json").read_text())["calls"]
    rows_in = observations()
    truths, grid_x, grid_y = truth_of(sorted({r["scene"] for r in rows_in.values()}))
    import released_ring as RR
    import replication as P
    import ring_diagnostic as D
    with (SOURCE/"scores/per_observation.csv").open() as handle:
        frozen = {r["case"]: r for r in csv.DictReader(handle) if r["arm"] == "original"}
    seeds = json.loads((RUN/"seeds.json").read_text())["rows"]
    rows = []
    for case, o in rows_in.items():
        call, nested, t = record[case]["call"], record[case]["nested"], truths[o["scene"]]
        is_ring = o["object"] == "ring"
        path = RUN/"cases"/case/"prediction.npz" if call["cavity"] else ROOT/record[case]["outer_only_map"]
        with np.load(path, allow_pickle=False) as z:
            image = np.asarray(z["relative_permittivity"], float)
        scored = RR.score_map(image, t["truth"], grid_x, grid_y) if is_ring else D.score_control(image, t["control"], t["air"], t["hole"], t["strong"])
        level = scored["truth_level"]
        row = dict(case=case, scene=o["scene"], object=o["object"], noise_level=o["noise_level"], call=call["cavity"], reason=call["reason"],
                   outcome=P.outcome(is_ring, call["cavity"], bool(level.get("hole_seen")) if is_ring else False,
                                     bool(level["false_holes"]) if not is_ring else False),
                   frozen_two_fit_outcome=frozen[case]["outcome"], frozen_two_fit_call=frozen[case]["call"],
                   host=call["host"], core=call["core"], inner_radius_m=call["inner_equal_area_radius_m"], outer_held=call["outer_held"],
                   nested_held=call["nested_held"], gain=call["gain"], clearance_slack_m=(call["clearance"] or {}).get("slack_m"),
                   contrast_error=scored["contrast_error"], hole_iou=level.get("hole_iou"), seed_rule=seeds[case]["seed"]["rule"],
                   seed_radius_m=seeds[case]["seed"]["radius_m"], map_minimum=seeds[case]["minimum"], status=nested.get("status"),
                   stop_reason=nested.get("stop_reason"), accepted_moves=nested.get("accepted_moves"), work_units=nested.get("work_units"),
                   geometry_refusals=nested.get("geometry_refusals"), fit_seconds=nested.get("fit_seconds"), stage_reasons=nested.get("stage_reasons"),
                   frozen_two_fit_nested_work=frozen[case]["outer_plus_nested_work_units"], frozen_two_fit_nested_seconds=frozen[case]["outer_plus_nested_fit_seconds"])
        if call["cavity"] is False and nested.get("usable"):                 # for the report only: what the continued fit's own map shows
            with np.load(RUN/"cases"/case/"prediction.npz", allow_pickle=False) as z:
                own = np.asarray(z["relative_permittivity"], float)
            seen = RR.score_map(own, t["truth"], grid_x, grid_y)["truth_level"] if is_ring else {}
            row.update(continued_map_hole_iou=seen.get("hole_iou"))
        rows.append(row)
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

    def found(noisy, key):
        return sum(r[key] == "found" for r in rows if r["object"] == "ring" and (r["noise_level"] > 0) == noisy)
    copies = [r for r in rows if r["object"] == "copy"]
    summary = dict(schema="seeded-hole-score/1",
                   seeded=dict(clean=found(False, "outcome"), noisy=found(True, "outcome"), copy_holes=sum(r["outcome"] != "kept_solid" for r in copies)),
                   frozen_two_fit=dict(clean=found(False, "frozen_two_fit_outcome"), noisy=found(True, "frozen_two_fit_outcome"),
                                       copy_holes=sum(r["frozen_two_fit_outcome"] != "kept_solid" for r in copies)),
                   pass_rule=f"at least {PASS_CLEAN} of 10 clean and {PASS_NOISY} of 10 noisy rings found, and no hole in any of the 20 copy rows",
                   ring_rows=sum(r["object"] == "ring" for r in rows), copy_rows=len(copies))
    if summary["frozen_two_fit"] != FROZEN:
        raise SystemExit(f"The frozen two-fit counts read {summary['frozen_two_fit']}, not {FROZEN}.")
    s = summary["seeded"]
    summary["passes"] = bool(s["clean"] >= PASS_CLEAN and s["noisy"] >= PASS_NOISY and s["copy_holes"] == 0)
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("map", "check", "fit", "one", "call", "score"))
    parser.add_argument("--case")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.command == "one":
        raise SystemExit(int(one(args.case, args.output)["status"] == "failed"))
    {"map": maps, "check": check, "fit": lambda: fit_all(args.workers), "call": calls, "score": score}[args.command]()
