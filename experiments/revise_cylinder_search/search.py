"""Activity 35: the single-view search loop with three switches, written on the solver's own pieces.

With every switch off it is `bem_inverse.single_view.reconstruct_single_view(arm="bounded_raw", budget_endpoint="last_accepted")`.
  P  pressed   an endpoint whose only fault is the endpoint rule's wider pair margin is not thrown away (a prototype);
  B  look_ahead  after a refusal by the held-out rule, one more body is born on the refused scene; both are kept if the
                 pair passes the same rule against the last kept scene;
  C  finer     the kept scene is refitted with shape order 4; kept only if neither held-out group gets worse.
Nothing under solvers/ is changed. Open CYLINDER cases only. Rules:
docs/iterations/recover_multiple_interfaces/35_revise_the_cylinder_search/plan.md.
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

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_revise_the_cylinder_search"
SWITCHES = ("pressed", "look_ahead", "finer")
VARIANTS = {"baseline": (), "P": ("pressed",), "B": ("look_ahead",), "C": ("finer",), "P+B": ("pressed", "look_ahead"),
            "P+C": ("pressed", "finer"), "B+C": ("look_ahead", "finer"), "P+B+C": SWITCHES}
CANDIDATES = ("B", "C", "B+C", "P", "P+B", "P+C", "P+B+C")          # the plan's list; fewer changes first among equals
MAX_BODIES, FINE_BAND = 3, 4
GUARD_GB, RESAMPLES, SEED = 8., 10000, 20261201
TOLERANCE = dict(one_mean=.01, one_row=.05, apart_mean=.02, tie=.005)
INPUTS = dict(dev16=lambda c: RESULTS/"2026-12-01_reconstruct_single_view/inputs"/("development" if c == "clean" else "development_noise05"),
              fresh24=lambda c: RESULTS/"2026-12-01_correct_learned_images_with_boundary_fits/inputs"/("fresh_development" if c == "clean" else "fresh_development_noise05"),
              final24=lambda c: RESULTS/"2026-12-01_run_final_single_view_comparison/inputs"/("evaluation" if c == "clean" else "evaluation_noise05"))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def reconstruct(observation, *, bounds_m, background, material_bounds, pressed=False, look_ahead=False, finer=False):
    """The search loop. Returns the same kind of record as the solver's loop, with the switches it ran under."""
    import bem_inverse.single_view as SV
    bounds = np.asarray(bounds_m, float)
    acq, receivers, data = SV._native_data(observation)
    rows = np.arange(len(data))
    train_rows, select_rows = rows[rows % 4 != 3], rows[rows % 4 == 3]
    train = SV._subset(observation, acq, receivers, data, train_rows)
    selection = SV._subset(observation, acq, receivers, data, select_rows)
    wavelength = 2*np.pi/float(observation.wavenumber)
    radius = min(wavelength/5, min(bounds[1]-bounds[0])/10)
    axes = [np.linspace(low, high, 49) for low, high in zip(*bounds)]
    grid = np.stack(np.meshgrid(*axes), axis=-1).reshape(-1, 2)
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)
    result = dict(arm="bounded_raw", budget_endpoint="last_accepted", switches=dict(pressed=pressed, look_ahead=look_ahead, finer=finer),
                  start="centred_homogeneous_box", background=float(background), training_rows=train_rows.tolist(),
                  selection_rows=select_rows.tolist(), material_bounds=list(material_bounds), attempts=[], finer=None, refit=None,
                  scene=None, work_units=0, status="interface_limit")
    state = dict(scene=None, previous=[1., 1.])

    def refine(scene, rows_, band):
        """`single_view._refine` with the shape order as an argument, and with the pressed-endpoint switch."""
        policy = dict(budget_endpoint="last_accepted", capped_endpoint_offered=False, capped_endpoint_accepted=False, band=band, pressed_endpoint=False)
        try:
            fit = SV.fit_regions(initial=scene, observations=(rows_,), free_materials=SV._materials(scene), update_modes=band,
                                 resolution=SV.NODES, length_unit_m=1., origin_m=0j, bounds_m=bounds, execution=SV.EXECUTION,
                                 max_iterations=16, max_work=160, output=None, material_bounds=material_bounds)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as error:
            return scene, dict(**policy, ok=False, stop_reason="fit_error", detail=str(error), work_units=None, scene=scene.to_record())
        geometry = SV.endpoint_bounds(fit.scene, bounds_m=bounds, wavelength_m=wavelength, resolution=SV.NODES)
        sound = geometry["ok"]
        if pressed and not sound and geometry["reason"] == "insufficient_pair_clearance":      # valid for the solver; only the wider margin fails
            sound = policy["pressed_endpoint"] = True
        if fit.stop_reason == SV.TrialSolveCap.code and sound:
            policy["capped_endpoint_offered"] = bool(SV._improved_accepted_endpoint(fit, rows_))
        ok = sound and (fit.stop_reason == "completed" or policy["capped_endpoint_offered"])
        return fit.scene, dict(**policy, ok=bool(ok), stop_reason=fit.stop_reason, detail=fit.detail, bounds=geometry,
                               work_units=fit.work["work_units"], scene=fit.scene.to_record())

    def attempt(base, note):
        """One birth on `base`, its fit, and the held-out rule against the last kept scene. Returns the candidate and why it stops, if it does."""
        previous = state["previous"]
        row = dict(update=len(result["attempts"])+1, accepted=False, previous_selection_errors=previous, born_on=note)
        result["attempts"].append(row)
        proposed, row["proposal"] = SV._proposal(base, train, forward, context, grid, bounds, wavelength, radius, background,
                                                 "bounded_raw", material_bounds)
        if proposed is None:
            return None, row, row["proposal"]["reason"]
        candidate, row["fit"] = refine(proposed, train, SV.BAND)
        if not row["fit"]["ok"]:
            return None, row, "ineligible_update"
        errors = SV._errors(candidate, selection, forward)
        row.update(selection_errors=errors, gains=[a-b for a, b in zip(previous, errors)], required_gains=[max(.02, .10*a) for a in previous])
        if not all(g > limit for g, limit in zip(row["gains"], row["required_gains"])):
            return candidate, row, "insufficient_receiver_gain"
        return candidate, row, None

    def keep(candidate, *rows_):
        for row in rows_:
            row["accepted"] = True
            row["fit"]["capped_endpoint_accepted"] = row["fit"]["capped_endpoint_offered"]
        state.update(scene=candidate, previous=rows_[-1]["selection_errors"])

    try:
        bodies = 0
        while bodies < MAX_BODIES:
            candidate, row, stop = attempt(state["scene"], "the last kept scene")
            if stop is None:
                keep(candidate, row)
                bodies += 1
                continue
            if look_ahead and stop == "insufficient_receiver_gain" and bodies+2 <= MAX_BODIES:
                second, ahead, stop_ahead = attempt(candidate, "the refused scene, looking one body ahead")
                row["look_ahead"] = "kept" if stop_ahead is None else stop_ahead
                if stop_ahead is None:
                    keep(second, row, ahead)
                    bodies += 2
                    continue
            result["status"] = stop
            break
        scene, band = state["scene"], SV.BAND
        if scene is not None and finer:
            fine, record = refine(scene, train, FINE_BAND)
            if record["ok"]:
                record["selection_errors"] = SV._errors(fine, selection, forward)
                record["kept"] = all(e <= p for e, p in zip(record["selection_errors"], state["previous"]))
            else:
                record["kept"] = False
            result["finer"] = record
            if record["kept"]:
                scene, band = fine, FINE_BAND
        if scene is not None:
            refined, result["refit"] = refine(scene, observation, band)
            if result["refit"]["ok"]:
                result["refit"]["capped_endpoint_accepted"] = result["refit"]["capped_endpoint_offered"]
                scene = refined
            result["scene"] = scene.to_record()
    finally:
        context.close()
    fits = [row["fit"] for row in result["attempts"] if "fit" in row]+[f for f in (result["finer"], result["refit"]) if f is not None]
    result["work_units"] = sum(f["work_units"] or 0 for f in fits)
    result["fits"] = len(fits)
    return result


def rows_of():
    from experiments.diagnose_cylinder_misses import diagnose as D
    groups, cohort = D.sets()
    out = [(name, condition, case) for name, group in groups.items() for condition in D.CONDITIONS for case in group["cases"]]
    if set(cohort["final"]["reserve"]) & {int(case[1:]) for _, _, case in out} or len(out) != 128:
        raise SystemExit("The rows are not the 128 open ones.")
    return out, groups


def one(job):
    """One run: read the saved input, run the loop, draw and save the map. A failure is kept."""
    variant, name, condition, case = job
    folder = RUN/"runs"/variant/name/condition/case
    if (folder/"result.json").is_file():
        return dict(job=job, note="exists; not rerun")
    from bem_inverse import RegionScene
    from bem_inverse.single_view import rasterize_scene
    from experiments.diagnose_cylinder_misses import diagnose as D
    from experiments.reconstruct_single_view import run as R
    started = time.perf_counter()
    saved = D.read_json(D.sets()[0][name]["fit"](condition, case)/"result.json")
    content = (INPUTS[name](condition)/f"{case}.npz").read_bytes()
    receipt = dict(variant=variant, set=name, condition=condition, case_id=case, input_sha256=sha(content),
                   source_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip())
    image = None
    try:
        if receipt["input_sha256"] != saved["input_sha256"]:
            raise ValueError("The input is not the file the saved fit used.")
        with np.load(BytesIO(content), allow_pickle=False) as archive:
            case_id, obs, bounds, background, x_grid, y_grid = R.read_observation(archive)
            material_bounds = R.validate_material_bounds(archive[R.RANGE_FIELD], background)
        if case_id != case or list(material_bounds) != saved["material_bounds"]:
            raise ValueError("The case or its material bounds differ from the saved fit's.")
        receipt.update(reconstruct(obs, bounds_m=bounds, background=background, material_bounds=material_bounds,
                                   **{switch: switch in VARIANTS[variant] for switch in SWITCHES}))
        scene = None if receipt["scene"] is None else RegionScene.from_record(receipt["scene"])
        image = np.asarray(rasterize_scene(scene, x_grid, y_grid, background), float)
    except Exception as error:                                   # kept, and scored as the background map
        receipt.update(status="failed", error=f"{type(error).__name__}: {error}", scene=None)
    receipt["wall_seconds"] = time.perf_counter()-started
    folder.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(folder/"prediction.npz", relative_permittivity=np.ones((64, 64)) if image is None else image, case_id=case)
    (folder/"result.json").write_text(json.dumps(receipt, indent=1)+"\n")
    return dict(job=job, status=receipt["status"], seconds=receipt["wall_seconds"])


def workers():
    """The memory guard: free memory over 8 GB per run, and never more than the idle cores."""
    with open("/proc/meminfo") as handle:
        free = next(int(line.split()[1]) for line in handle if line.startswith("MemAvailable"))/2**20
    idle = max(1, int(os.cpu_count()-os.getloadavg()[0]))
    return max(1, min(int(free//GUARD_GB), idle)), free, idle


def run(variants, subset):
    jobs_all, _ = rows_of()
    count, free, idle = workers()
    for variant in variants:
        jobs = [(variant, *j) for j in jobs_all if subset is None or (j[0], j[1]) == tuple(subset)]
        started = time.time()
        with ProcessPoolExecutor(count) as pool:
            records = list(pool.map(one, jobs))
        state = dict(variant=variant, runs=len(records), workers=count, free_memory_gb=free, idle_cores=idle, seconds=time.time()-started,
                     statuses={s: sum(r.get("status") == s for r in records) for s in sorted({str(r.get("status")) for r in records})})
        with (RUN/"state.jsonl").open("a") as handle:
            handle.write(json.dumps(state)+"\n")
        print("VARIANT DONE", json.dumps(state), flush=True)
    print("BATCH DONE", flush=True)


def score():
    """Every variant on the open rows: errors, the three truth-defined groups, the guard, the paired interval against April, the choice."""
    from scipy import ndimage
    from experiments.diagnose_cylinder_misses import diagnose as D
    import neutral_inputs as N
    jobs, groups = rows_of()
    with (D.RUN/"per_row.csv").open() as handle:
        old = {(r["set"], r["condition"], r["case"]): r for r in csv.DictReader(handle)}
    data = N.load_archive()["data"]                              # truth of the 64 open scenes only
    truths = {case: np.asarray(data["epsilon_gt"][int(case[1:])], float) for _, _, case in jobs}
    del data

    def group_of(case):
        found = D.cylinders(truths[case])
        if len(found) == 1:
            return "one cylinder"
        grown = [ndimage.binary_dilation(c["mask"], structure=np.ones((3, 3), bool)) for c in found]
        touching = any((grown[i] & found[j]["mask"]).any() for i in range(len(found)) for j in range(len(found)) if i != j)
        return "several, some touching" if touching else "several, none touching"

    kind = {case: group_of(case) for case in truths}
    table, checks = [], dict(baseline_rows=0, baseline_worst_map_difference=0., baseline_status_differences=[])
    present = [v for v in VARIANTS if (RUN/"runs"/v).is_dir()]
    for variant in present:
        for name, condition, case in jobs:
            folder = RUN/"runs"/variant/name/condition/case
            if not (folder/"result.json").is_file():
                continue
            record, image = D.read_json(folder/"result.json"), D.load_map(folder/"prediction.npz")
            saved = old[name, condition, case]
            mine = D.scores(image, truths[case])
            if variant == "baseline":                              # check 1: with every switch off the saved fit is reproduced
                checks["baseline_rows"] += 1
                checks["baseline_worst_map_difference"] = max(checks["baseline_worst_map_difference"],
                                                              float(np.abs(image-D.load_map(groups[name]["fit"](condition, case)/"prediction.npz")).max()))
                if record["status"] != saved["status"]:
                    checks["baseline_status_differences"].append([name, condition, case, record["status"], saved["status"]])
            table.append(dict(variant=variant, set=name, condition=condition, case=case, group=kind[case], status=record["status"],
                              bodies=0 if record.get("scene") is None else len(record["scene"]["interfaces"]), true_cylinders=int(saved["true_cylinders"]),
                              fits=record.get("fits"), work_units=record.get("work_units"), seconds=record.get("wall_seconds"),
                              pressed_endpoints=sum(bool(a.get("fit", {}).get("pressed_endpoint")) for a in record.get("attempts", [])),
                              looked_ahead=sum("look_ahead" in a for a in record.get("attempts", [])),
                              kept_by_look_ahead=sum(a.get("look_ahead") == "kept" for a in record.get("attempts", [])),
                              finer_kept=bool((record.get("finer") or {}).get("kept")), image_error=mine["image_error"], area_error=mine["area_error"],
                              saved_image_error=float(saved["image_error"]), saved_area_error=float(saved["area_error"]),
                              april_image_error=float(saved["april_image_error"]), april_area_error=float(saved["april_area_error"])))
    with (RUN/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)
    scenes = sorted(truths)
    resamples = np.random.default_rng(SEED).integers(len(scenes), size=(RESAMPLES, len(scenes)))
    mean = lambda values: float(np.mean(values)) if len(values) else None  # noqa: E731
    summary = dict(schema="cylinder-search-scores/1", tolerances=TOLERANCE, variants={})
    for variant in present:
        if variant == "baseline":
            continue
        mine = [r for r in table if r["variant"] == variant]
        if len(mine) != len(jobs):
            summary["variants"][variant] = dict(complete=False, rows=len(mine))
            continue
        block = dict(complete=True, rows=len(mine), failed=sum(r["status"] == "failed" for r in mine), fits=sum(r["fits"] or 0 for r in mine),
                     mean_image_error=mean([r["image_error"] for r in mine]), mean_area_error=mean([r["area_error"] for r in mine]),
                     saved_mean_image_error=mean([r["saved_image_error"] for r in mine]), april_mean_image_error=mean([r["april_image_error"] for r in mine]),
                     april_mean_area_error=mean([r["april_area_error"] for r in mine]), saved_mean_area_error=mean([r["saved_area_error"] for r in mine]),
                     pressed_endpoints=sum(r["pressed_endpoints"] for r in mine), kept_by_look_ahead=sum(r["kept_by_look_ahead"] for r in mine),
                     finer_kept=sum(r["finer_kept"] for r in mine), groups={}, against_april={})
        for group in ("one cylinder", "several, none touching", "several, some touching"):
            part = [r for r in mine if r["group"] == group]
            block["groups"][group] = dict(rows=len(part), mean_image_error=mean([r["image_error"] for r in part]), saved=mean([r["saved_image_error"] for r in part]),
                                          april=mean([r["april_image_error"] for r in part]), mean_area_error=mean([r["area_error"] for r in part]),
                                          april_area=mean([r["april_area_error"] for r in part]), saved_area=mean([r["saved_area_error"] for r in part]),
                                          better_than_saved=sum(r["image_error"] < r["saved_image_error"]-1e-12 for r in part),
                                          worse_than_saved=sum(r["image_error"] > r["saved_image_error"]+1e-12 for r in part),
                                          largest_rise=max(r["image_error"]-r["saved_image_error"] for r in part))
        one_, apart = block["groups"]["one cylinder"], block["groups"]["several, none touching"]
        block["guard"] = dict(one_cylinder_mean_rise=one_["mean_image_error"]-one_["saved"], one_cylinder_largest_rise=one_["largest_rise"],
                              several_apart_mean_rise=apart["mean_image_error"]-apart["saved"])
        block["guard"]["passes"] = bool(block["guard"]["one_cylinder_mean_rise"] <= TOLERANCE["one_mean"] and block["guard"]["one_cylinder_largest_rise"] <= TOLERANCE["one_row"]
                                        and block["guard"]["several_apart_mean_rise"] <= TOLERANCE["apart_mean"])
        for condition in D.CONDITIONS:                             # April minus the variant: positive favours the variant
            by = {r["case"]: r for r in mine if r["condition"] == condition}
            for metric in ("image_error", "area_error"):
                difference = np.array([by[c][f"april_{metric}"]-by[c][metric] for c in scenes])
                low, high = np.quantile(difference[resamples].mean(axis=1), [.025, .975])
                block["against_april"].setdefault(condition, {})[metric] = dict(
                    variant_mean=mean([by[c][metric] for c in scenes]), april_mean=mean([by[c][f"april_{metric}"] for c in scenes]),
                    mean_difference=float(difference.mean()), interval_95=[float(low), float(high)],
                    variant_better=int((difference > 0).sum()), april_better=int((difference < 0).sum()))
        block["go"] = bool(all(block["against_april"][c]["image_error"]["interval_95"][0] > 0 for c in D.CONDITIONS))
        summary["variants"][variant] = block
    passing = [v for v in CANDIDATES if summary["variants"].get(v, {}).get("complete") and summary["variants"][v]["guard"]["passes"]]
    if passing:                                                    # the lowest mean; within the tie tolerance the one with fewer changes
        best = min(summary["variants"][v]["mean_image_error"] for v in passing)
        near = [v for v in passing if summary["variants"][v]["mean_image_error"] <= best+TOLERANCE["tie"]]
        chosen = min(near, key=lambda v: (len(VARIANTS[v]), CANDIDATES.index(v)))
        summary["choice"] = dict(variant=chosen, among=passing, within_tie_tolerance=near, go=summary["variants"][chosen]["go"])
    else:
        summary["choice"] = dict(variant=None, among=[], go=False)
    summary["checks"] = checks
    (RUN/"scores.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps(checks), "\nchoice:", json.dumps(summary["choice"]))
    for variant, b in summary["variants"].items():
        if not b["complete"]:
            print(f"{variant}: incomplete, {b['rows']} rows")
            continue
        g = b["groups"]
        print(f"{variant:6s} mean {b['mean_image_error']:.3f} (saved {b['saved_mean_image_error']:.3f}, April {b['april_mean_image_error']:.3f}) area {b['mean_area_error']:.3f} | "
              + " | ".join(f"{k.split(',')[-1].strip()[:13]}: {g[k]['mean_image_error']:.3f} (saved {g[k]['saved']:.3f}, April {g[k]['april']:.3f})" for k in g)
              + f" | guard {b['guard']['passes']} | pressed {b['pressed_endpoints']} ahead {b['kept_by_look_ahead']} finer {b['finer_kept']} | fits {b['fits']} failed {b['failed']}")
        for condition in D.CONDITIONS:
            a = b["against_april"][condition]["image_error"]
            print(f"        {condition}: April minus variant {a['mean_difference']:+.3f} [{a['interval_95'][0]:+.3f}, {a['interval_95'][1]:+.3f}]  better {a['variant_better']}/{a['april_better']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    go = commands.add_parser("run")
    go.add_argument("--variant", nargs="+", required=True, choices=list(VARIANTS))
    go.add_argument("--subset", nargs=2, metavar=("SET", "CONDITION"), help="only these rows, e.g. dev16 clean")
    commands.add_parser("score")
    args = parser.parse_args()
    if args.command == "run":
        run(args.variant, args.subset)
    else:
        score()
