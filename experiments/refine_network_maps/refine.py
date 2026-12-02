"""Activity 36: start the boundary fit from the network's map. A sizing on open rows; nothing under solvers/ changes.

Seed: the network map's half-peak regions become bodies (outline, mean value, enclosed holes at background).
Refinement: one `fit_regions` on 24 receivers, kept by the search loop's held-out rule against the seed, then a refit.
Outputs: R (the refined map, else the network's) and S3 (the best replay of network, saved boundary fit and R).
Rules: docs/iterations/recover_multiple_interfaces/36_refine_network_maps_with_the_boundary_fit/plan.md.
"""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_refine_network_maps"
MNIST = RESULTS/"2026-12-01_test_the_air_core_fit_blind"
NODES, MIN_PIXELS, MAX_BODIES, SEED_BAND, SAMPLES, SHRINK, SHRINK_STEPS, NOTHING = 64, 6, 3, 5, 128, .95, 10, .02
GUARD_GB, RESAMPLES, SEED = 8., 10000, 20261201
TOLERANCE = dict(one_mean=.01, apart_mean=.02, tie=.005)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows_of(data):
    """The open rows of a data set, with every file a run or a score needs."""
    if data == "cylinder":
        from experiments.diagnose_cylinder_misses import diagnose as D
        from experiments.revise_cylinder_search import search as C
        groups, cohort = D.sets()
        old = dict(clean="clean", noisy="noise05")

        def selector(name, c, case):
            if name == "final24":
                return D.FINAL/"cases"/("evaluation" if c == "clean" else "evaluation_noise05")/case/"method/selector/prediction.npz"
            return D.PAIRS/("original16" if name == "dev16" else "fresh24")/old[c]/case/"selector/prediction.npz"
        rows = [dict(data=data, set=name, condition=c, case=case, scene=int(case[1:]), object="scene", input=C.INPUTS[name](c)/f"{case}.npz",
                     network=group["april"](c, case), fit=group["fit"](c, case)/"prediction.npz", selector=selector(name, c, case), clip=(1., 1.5))
                for name, group in groups.items() for c in D.CONDITIONS for case in group["cases"]]
        if set(cohort["final"]["reserve"]) & {r["scene"] for r in rows} or len(rows) != 128:
            raise SystemExit("The cylinder rows are not the 128 open ones.")
        return rows
    source = json.loads((MNIST/"cohort_source.json").read_text())["observations"]          # the 20 open zeros of activity 29
    calls = json.loads((MNIST/"calls_original.json").read_text())["calls"]
    return [dict(data=data, set="a29", condition="clean" if o["noise_level"] == 0 else "noisy", case=case, scene=o["scene"], object=o["object"],
                 input=MNIST/"inputs"/f"{case}.npz", network=MNIST/"maps/learned"/f"{case}.npz",
                 fit=MNIST/"cases/original"/case/calls[case]["primary"]["selected_topology"]/"prediction.npz", selector=None, clip=None)
            for case, o in source.items()]


def load_map(path, clip=None):
    with np.load(path, allow_pickle=False) as z:
        image = np.asarray(z["relative_permittivity"]).astype(float)
    return image if clip is None else np.clip(image, *clip)


def outline(mask, x_axis, y_axis):
    """The boundary of a pixel region as a counter-clockwise closed curve of the seed's order, in metres."""
    from bem_inverse.continuation.geometry import FourierCurve
    from skimage import measure
    contour = max(measure.find_contours(np.pad(mask.astype(float), 1), .5), key=len)-1.       # (row, column) of the unpadded image
    z = np.interp(contour[:, 1], np.arange(len(x_axis)), x_axis)+1j*np.interp(contour[:, 0], np.arange(len(y_axis)), y_axis)
    length = np.concatenate([[0.], np.cumsum(np.abs(np.diff(z)))])                            # the contour's last point repeats its first
    at = np.linspace(0, length[-1], SAMPLES, endpoint=False)
    z = np.interp(at, length, z.real)+1j*np.interp(at, length, z.imag)
    if np.sum(z.real*np.roll(z.imag, -1)-np.roll(z.real, -1)*z.imag) < 0:
        z = z[::-1]
    return FourierCurve.from_samples(z, SEED_BAND)


def shrunk(curve, factor):
    from bem_inverse.continuation.geometry import FourierCurve
    coefficients = np.array(curve.coefficients)
    coefficients[np.arange(len(coefficients)) != curve.band] *= factor                       # every mode but the centre
    return FourierCurve(coefficients)


def build(bodies, background):
    from bem_inverse.region_scene import RegionInterface, RegionScene
    interfaces, regions, materials = [], {"exterior": "background"}, {"background": float(background)}
    for i, body in enumerate(bodies, 1):
        name = f"body{i}"
        regions[name], materials[name+"-material"] = name+"-material", body["value"]
        interfaces.append(RegionInterface(name+"-wall", body["curve"], name, "exterior"))
        for j, hole in enumerate(body["holes"], 1):                                          # an enclosed background region, held at background
            regions[f"{name}-hole{j}"], materials["air"] = "air", float(background)
            interfaces.append(RegionInterface(f"{name}-hole{j}-wall", hole, f"{name}-hole{j}", name))
    return RegionScene(tuple(interfaces), regions, materials, exterior="exterior")


def seed(image, x_axis, y_axis, background, material_bounds, sound):
    """The scene read off a map, made valid for the solver. Returns it with a record, or None with the reason."""
    contrast = image-background
    peak = float(contrast.max())
    if peak <= NOTHING:
        return None, dict(reason="the map shows nothing")
    labels, count = ndimage.label(contrast >= .5*peak)
    sizes = np.asarray(ndimage.sum(np.ones(labels.shape), labels, range(1, count+1)))
    bodies = []
    for k in [i+1 for i in np.argsort(-sizes) if sizes[i] >= MIN_PIXELS][:MAX_BODIES]:
        region = labels == k
        enclosed, holes = ndimage.label(ndimage.binary_fill_holes(region) & ~region)
        bodies.append(dict(curve=outline(region, x_axis, y_axis), pixels=int(region.sum()),
                           value=float(np.clip(image[region].mean(), *material_bounds)),
                           holes=[outline(enclosed == j, x_axis, y_axis) for j in range(1, holes+1) if (enclosed == j).sum() >= MIN_PIXELS]))
    record = dict(regions=int(count), bodies_read=len(bodies), dropped=0, shrink_steps=0)
    while bodies:
        trial = [dict(b) for b in bodies]
        for step in range(SHRINK_STEPS+1):
            try:
                scene = build(trial, background)
                if sound(scene):
                    record.update(bodies=len(trial), holes=sum(len(b["holes"]) for b in trial), shrink_steps=step,
                                  values=[b["value"] for b in trial])
                    return scene, record
            except ValueError:
                pass
            trial = [dict(b, curve=shrunk(b["curve"], SHRINK), holes=[shrunk(h, SHRINK) for h in b["holes"]]) for b in trial]
        bodies = bodies[:-1]                                                                  # the smallest body goes
        record["dropped"] += 1
    return None, dict(record, reason="no body could be made valid")


def reconstruct(observation, image, *, bounds_m, background, material_bounds, order, x_axis, y_axis):
    """Seed from `image`, refine, and keep by the held-out rule. Returns the record and the kept scene (None if nothing is kept)."""
    import bem_inverse.single_view as SV
    bounds = np.asarray(bounds_m, float)
    acq, receivers, data = SV._native_data(observation)
    rows = np.arange(len(data))
    train = SV._subset(observation, acq, receivers, data, rows[rows % 4 != 3])
    selection = SV._subset(observation, acq, receivers, data, rows[rows % 4 == 3])
    wavelength = 2*np.pi/float(observation.wavenumber)
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)
    result = dict(order=order, seed=None, fit=None, refit=None, kept=False, status="no_seed", fits=0, work_units=0)

    def sound(scene):
        scene.nodes(NODES)                                                                    # raises if two interfaces are too close or cross
        return SV.endpoint_bounds(scene, bounds_m=bounds, wavelength_m=wavelength, resolution=NODES)["box_slack_m"] > 0

    def fit(scene, rows_):
        free = tuple(key for key in scene.materials if key.endswith("-material"))
        result["fits"] += 1
        try:
            done = SV.fit_regions(initial=scene, observations=(rows_,), free_materials=free, update_modes=order, resolution=NODES,
                                  length_unit_m=1., origin_m=0j, bounds_m=bounds, execution=SV.EXECUTION, max_iterations=16, max_work=160,
                                  output=None, material_bounds=material_bounds)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
            return scene, dict(ok=False, stop_reason="fit_error", detail=str(error), work_units=None)
        geometry = SV.endpoint_bounds(done.scene, bounds_m=bounds, wavelength_m=wavelength, resolution=NODES)
        offered = bool(done.stop_reason == SV.TrialSolveCap.code and geometry["ok"] and SV._improved_accepted_endpoint(done, rows_))
        result["work_units"] += done.work["work_units"]
        return done.scene, dict(ok=bool(geometry["ok"] and (done.stop_reason == "completed" or offered)), stop_reason=done.stop_reason,
                                detail=done.detail, bounds=geometry, work_units=done.work["work_units"], capped_endpoint_offered=offered)

    kept = None
    try:
        start, result["seed"] = seed(image, x_axis, y_axis, background, material_bounds, sound)
        if start is None:
            return result, None, None
        result["seed"]["scene"] = start.to_record()
        try:
            before = SV._errors(start, selection, forward)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
            result.update(status="seed_not_solvable", detail=str(error))
            return result, None, start
        result["seed"]["selection_errors"] = before
        refined, result["fit"] = fit(start, train)
        if not result["fit"]["ok"]:
            result["status"] = "ineligible_refinement"
            return result, None, start
        after = SV._errors(refined, selection, forward)
        result["fit"].update(selection_errors=after, gains=[a-b for a, b in zip(before, after)], required_gains=[max(.02, .10*a) for a in before])
        if not all(g > limit for g, limit in zip(result["fit"]["gains"], result["fit"]["required_gains"])):
            result["status"] = "insufficient_receiver_gain"
            return result, None, start
        kept = refined
        again, result["refit"] = fit(refined, observation)
        if result["refit"]["ok"]:
            kept = again
        result.update(kept=True, status="kept", scene=kept.to_record())
        return result, kept, start
    finally:
        context.close()


def one(job):
    """One run: the network's map of a row, refined at one shape order; R and S3 are saved. A failure is kept and returns the network's map."""
    order, row = job
    folder = RUN/"runs"/row["data"]/f"order{order}"/row["set"]/row["condition"]/row["case"]
    if (folder/"result.json").is_file():
        return dict(note="exists; not rerun")
    from bem_inverse.single_view import rasterize_scene
    from experiments.reconstruct_single_view import prior_correction as physics
    from experiments.reconstruct_single_view import run as R
    started = time.perf_counter()
    content = Path(row["input"]).read_bytes()
    network = load_map(row["network"], row["clip"])
    receipt = dict(data=row["data"], set=row["set"], condition=row["condition"], case_id=row["case"], order=order, input_sha256=sha(content),
                   network_map_sha256=sha(Path(row["network"]).read_bytes()), boundary_map_sha256=sha(Path(row["fit"]).read_bytes()),
                   source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
    refined = seed_map = None
    try:
        with np.load(BytesIO(content), allow_pickle=False) as archive:
            case_id, obs, bounds, background, x_grid, y_grid = R.read_observation(archive)
            material_bounds = R.validate_material_bounds(archive[R.RANGE_FIELD], background)
            native = physics.NativeTX0(dict(archive))
        if case_id != row["case"]:
            raise ValueError("The input is for another case.")
        x_axis, y_axis = (x_grid, y_grid) if np.ndim(x_grid) == 1 else (np.asarray(x_grid)[0], np.asarray(y_grid)[:, 0])
        record, kept, start = reconstruct(obs, network, bounds_m=bounds, background=background, material_bounds=material_bounds, order=order,
                                          x_axis=np.asarray(x_axis, float), y_axis=np.asarray(y_axis, float))
        receipt.update(record, material_bounds=list(material_bounds))
        if start is not None:
            seed_map = np.asarray(rasterize_scene(start, x_grid, y_grid, background), float)
            half = (network-background) >= .5*(network-background).max()
            receipt["seed"]["overlap_with_network_half_peak"] = float(((seed_map != background) & half).sum()/max(1, ((seed_map != background) | half).sum()))
        if kept is not None:
            refined = np.asarray(rasterize_scene(kept, x_grid, y_grid, background), float)
        candidates = dict(network=network, boundary_fit=load_map(row["fit"]))                 # the replay of the activity 12 selector, all rows
        if refined is not None:
            candidates["refined"] = refined
        receipt["replay"] = {name: native.replay(image).errors["all"] for name, image in candidates.items()}
        two = min(("network", "boundary_fit"), key=lambda name: receipt["replay"][name])
        three = min(candidates, key=lambda name: receipt["replay"][name])
        receipt.update(selector_of_two=two, selector_of_three=three)
        maps = dict(r=network if refined is None else refined, s2=candidates[two], s3=candidates[three])
    except Exception as error:                                   # kept; every output is the network's map
        receipt.update(status="failed", error=f"{type(error).__name__}: {error}", kept=False)
        maps = dict(r=network, s2=network, s3=network)
    receipt["wall_seconds"] = time.perf_counter()-started
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder/"maps.npz", network=network, seed=network if seed_map is None else seed_map, **maps)
    (folder/"result.json").write_text(json.dumps(receipt, indent=1)+"\n")
    return dict(status=receipt["status"])


def workers():
    with open("/proc/meminfo") as handle:
        free = next(int(line.split()[1]) for line in handle if line.startswith("MemAvailable"))/2**20
    return max(1, min(int(free//GUARD_GB), int(os.cpu_count()-os.getloadavg()[0]))), free


def run(data, orders, limit=None):
    count, free = workers()
    for order in orders:
        jobs = [(order, row) for row in rows_of(data)][:limit]
        started = time.time()
        with ProcessPoolExecutor(count) as pool:
            records = list(pool.map(one, jobs))
        state = dict(data=data, order=order, runs=len(records), workers=count, free_memory_gb=free, seconds=time.time()-started,
                     statuses={s: sum(str(r.get("status")) == s for r in records) for s in sorted({str(r.get("status")) for r in records})})
        RUN.mkdir(parents=True, exist_ok=True)
        with (RUN/"state.jsonl").open("a") as handle:
            handle.write(json.dumps(state)+"\n")
        print("ORDER DONE", json.dumps(state), flush=True)
    print("BATCH DONE", flush=True)


def score():
    """Both data sets: every arm's errors, the groups, the guard, the paired intervals and the go rule of the plan."""
    from experiments.diagnose_cylinder_misses import diagnose as D
    from experiments.rescore_blind_tests import rescore as S
    import neutral_inputs as N
    import ring_diagnostic as RD
    table, summary = [], dict(schema="refined-network-map-scores/1", tolerances=TOLERANCE, data={})
    for data in ("cylinder", "mnist"):
        rows = rows_of(data)
        present = [o for o in (4, 2) if all((RUN/"runs"/data/f"order{o}"/r["set"]/r["condition"]/r["case"]/"result.json").is_file() for r in rows)]
        if not present:
            continue
        if data == "cylinder":
            archive = N.load_archive()["data"]                     # truth of the 64 open scenes only
            truth_of = {r["case"]: np.asarray(archive["epsilon_gt"][r["scene"]], float) for r in rows}
            with (RESULTS/"2026-12-02_revise_the_cylinder_search/per_row.csv").open() as handle:
                group = {r["case"]: r["group"] for r in csv.DictReader(handle)}
        else:
            archive = S.RR.load_archive()["data"]                  # the 20 open zeros of activity 29 only
            truth_of = {}
            for r in rows:
                truth = np.asarray(archive["epsilon_gt"][r["scene"]], float)
                truth_of[r["case"]] = truth if r["object"] == "ring" else RD.fill_hole(truth)[0]
            group = {r["case"]: r["object"] for r in rows}
        del archive
        check = dict(rows=0, selector_of_two_is_the_saved_selector=0)
        for order in present:
            for r in rows:
                folder = RUN/"runs"/data/f"order{order}"/r["set"]/r["condition"]/r["case"]
                record, truth = json.loads((folder/"result.json").read_text()), truth_of[r["case"]]
                with np.load(folder/"maps.npz") as z:
                    maps = {k: z[k] for k in z.files}
                arms = dict(network=maps["network"], boundary_fit=load_map(r["fit"]), seed=maps["seed"], R=maps["r"], S2=maps["s2"], S3=maps["s3"])
                if r["selector"] is not None:
                    arms["selector"] = load_map(r["selector"])
                    if order == present[0] and r["set"] == "final24":             # check 1: my replay chooses the saved selector's map
                        check["rows"] += 1
                        check["selector_of_two_is_the_saved_selector"] += int(np.array_equal(arms["S2"], arms["selector"]))
                else:
                    arms["selector"] = maps["s2"]                  # MNIST: the selector's rule on the saved two-fit map and the network's
                base = dict(data=data, order=order, set=r["set"], condition=r["condition"], case=r["case"], scene=r["scene"], group=group[r["case"]],
                            status=record["status"], kept=bool(record.get("kept")), chosen=record.get("selector_of_three"),
                            seed_bodies=(record.get("seed") or {}).get("bodies"), seed_overlap=(record.get("seed") or {}).get("overlap_with_network_half_peak"),
                            fits=record.get("fits"), seconds=record.get("wall_seconds"))
                for arm, image in arms.items():
                    scored = D.scores(image, truth)
                    base[f"{arm}_image_error"], base[f"{arm}_area_error"] = scored["image_error"], scored["area_error"]
                table.append(base)
        scenes = sorted({r["scene"] for r in rows})
        resamples = np.random.default_rng(SEED).integers(len(scenes), size=(RESAMPLES, len(scenes)))
        block = dict(rows=len(rows), check_1=check, orders={})

        def paired(part, first, second, metric="image_error"):
            """`second` minus `first` over the scenes of `part`: positive favours `first`."""
            by = {r["scene"]: r for r in part}
            if set(by) != set(scenes):
                return None
            difference = np.array([by[s][f"{second}_{metric}"]-by[s][f"{first}_{metric}"] for s in scenes])
            low, high = np.quantile(difference[resamples].mean(axis=1), [.025, .975])
            return dict(mean_difference=float(difference.mean()), interval_95=[float(low), float(high)],
                        first_better=int((difference > 0).sum()), second_better=int((difference < 0).sum()), ties=int((difference == 0).sum()))

        for order in present:
            mine = [r for r in table if r["data"] == data and r["order"] == order]
            mean = lambda part, key: float(np.mean([r[key] for r in part])) if part else None  # noqa: E731
            arms = ("network", "selector", "boundary_fit", "seed", "R", "S3")
            entry = dict(statuses={s: sum(r["status"] == s for r in mine) for s in sorted({r["status"] for r in mine})}, kept=sum(r["kept"] for r in mine),
                         fits=sum(r["fits"] or 0 for r in mine), chosen={c: sum(r["chosen"] == c for r in mine) for c in ("network", "boundary_fit", "refined")},
                         mean_image_error={a: mean(mine, f"{a}_image_error") for a in arms}, mean_area_error={a: mean(mine, f"{a}_area_error") for a in arms},
                         groups={g: dict(rows=len(part), **{a: mean(part, f"{a}_image_error") for a in arms}, kept=sum(r["kept"] for r in part),
                                         R_area=mean(part, "R_area_error"), S3_area=mean(part, "S3_area_error"), network_area=mean(part, "network_area_error"),
                                         selector_area=mean(part, "selector_area_error"))
                                 for g in sorted({r["group"] for r in mine}) for part in [[r for r in mine if r["group"] == g]]}, pairs={})
            cells = [(c, None) for c in ("clean", "noisy")] if data == "cylinder" else [(c, o) for o in ("ring", "copy") for c in ("clean", "noisy")]
            for condition, kind in cells:
                part = [r for r in mine if r["condition"] == condition and (kind is None or r["group"] == kind)]
                entry["pairs"][condition if kind is None else f"{kind}_{condition}"] = {
                    f"{first} | {second}": paired(part, first, second) for first, second in (("S3", "selector"), ("S3", "network"), ("R", "network"), ("R", "selector"))}
            if data == "cylinder":
                g = entry["groups"]
                rises = dict(one_cylinder=g["one cylinder"]["S3"]-g["one cylinder"]["selector"],
                             several_apart=g["several, none touching"]["S3"]-g["several, none touching"]["selector"])
                entry["guard"] = dict(**rises, passes=bool(rises["one_cylinder"] <= TOLERANCE["one_mean"] and rises["several_apart"] <= TOLERANCE["apart_mean"]))
                entry["go"] = bool(entry["guard"]["passes"] and all(entry["pairs"][c]["S3 | selector"]["interval_95"][0] > 0 for c in ("clean", "noisy")))
            else:
                entry["go"] = bool(all(entry["pairs"][f"ring_{c}"]["S3 | network"]["interval_95"][0] > 0 for c in ("clean", "noisy")))
            block["orders"][str(order)] = entry
        means = {o: block["orders"][str(o)]["mean_image_error"]["S3"] for o in present}
        chosen = 2 if 2 in means and means[2] <= min(means.values())+TOLERANCE["tie"] else min(means, key=means.get)
        block["choice"] = dict(order=chosen, complete=len(present) == 2, go=block["orders"][str(chosen)]["go"])
        summary["data"][data] = block
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in table for k in r)))
        writer.writeheader()
        writer.writerows(table)
    (RUN/"scores.json").write_text(json.dumps(summary, indent=1)+"\n")
    for data, block in summary["data"].items():
        print(f"\n{data}: {block['rows']} rows; check 1 {block['check_1']}; choice {block['choice']}")
        for order, e in block["orders"].items():
            print(f"  order {order}: kept {e['kept']} statuses {e['statuses']} chosen {e['chosen']} fits {e['fits']}" + (f" guard {e['guard']}" if "guard" in e else ""))
            print("    image:", {a: round(v, 3) for a, v in e["mean_image_error"].items()}, "\n    area: ", {a: round(v, 3) for a, v in e["mean_area_error"].items()})
            for g, v in e["groups"].items():
                print(f"    {g:24s} rows {v['rows']:3d} kept {v['kept']:3d} | " + " ".join(f"{a} {v[a]:.3f}" for a in ("network", "selector", "boundary_fit", "seed", "R", "S3")))
            for cell, pairs in e["pairs"].items():
                print(f"    {cell}: " + " ; ".join(f"{k}: {p['mean_difference']:+.3f} [{p['interval_95'][0]:+.3f}, {p['interval_95'][1]:+.3f}]" for k, p in pairs.items() if p))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    go = commands.add_parser("run")
    go.add_argument("--data", required=True, choices=("cylinder", "mnist"))
    go.add_argument("--order", nargs="+", type=int, required=True, choices=(4, 2))
    go.add_argument("--limit", type=int, help="only the first rows, to time one run")
    commands.add_parser("score")
    args = parser.parse_args()
    if args.command == "run":
        run(args.data, args.order, args.limit)
    else:
        score()
