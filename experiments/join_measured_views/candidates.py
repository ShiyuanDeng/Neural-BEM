"""Activity 04 of assess_shape_tracking_ideas: hosted and lone starts on fewer views, and six candidate
start topologies on the three measured targets.

Part A, on FoamDielInt: the hosted start fitted to one, two and four views, and the lone body to two.
Part B, on FoamDielInt, FoamDielExt and FoamTwinDiel: six start topologies, each built by a fixed rule
from ONE saved single-view scene of activity 37 and fitted to all views of the target at once.
The fit call, the work limit (160 units per row fitted), the endpoint rule and the records are those of
activity 02's driver, ``run.py``, generalised over the target. It reads row files and saved scenes and
nothing else: no truth, no scoring code. The choice by misfit and the scores are in the report script.
Plan: docs/iterations/assess_shape_tracking_ideas/04_test_hosted_and_lone_starts_on_fewer_views_and_other_targets/plan.md.

    PYTHONPATH=solvers:. python -m experiments.join_measured_views.candidates --list
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.candidates --run-date 2026-12-20 --replays
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.candidates --run-date 2026-12-20 --all --workers 4
    PYTHONPATH=solvers:. python -m experiments.join_measured_views.candidates --run-date 2026-12-20 --part part_b \
        --target FoamTwinDiel --candidate hosted_two --view 15
"""
import argparse
import json
import os
import resource
import traceback
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets.run_fit import bodies  # noqa: E402

TARGETS = {target: R.TARGETS[target]["views"] for target in ("FoamDielInt", "FoamDielExt", "FoamTwinDiel")}
# Part A, on FoamDielInt: arm -> (offsets of the fitted views from the first, in steps of 45 degrees; the start).
PART_A = dict(host_1view=((0,), "hosted"), host_2views=((0, 2), "hosted"), host_4views=((0, 2, 4, 6), "hosted"),
              lone_2views=((0, 2), "lone"))
# Part B: candidate -> the number of bodies its rule needs in the saved single-view scene.
CANDIDATES = dict(own=1, lone=1, hosted=1, two=2, hosted_two=2, two_hosted=2)
# On FoamDielInt three candidates are activity 02's eight-row arms; those fits are reused, not repeated.
ACTIVITY_02 = J.OUT/"2026-12-20_join_measured_views"
REUSED = dict(own="eight", lone="densest", hosted="rod_in_host")
# The base check: one multi-body and one single-body view of each new target.
REPLAYS = (("FoamDielExt", 1), ("FoamDielExt", 3), ("FoamTwinDiel", 4), ("FoamTwinDiel", 2))
MODULE = "experiments/join_measured_views/candidates.py"


def case(target, view):
    return f"{target}_tx{view:02d}"


def views(target, first, offsets=None):
    """The fitted views, the start's own view first. Part B: every view of the target, in cyclic order."""
    count = TARGETS[target]
    return [(first-1+offset) % count+1 for offset in (range(count) if offsets is None else offsets)]


@lru_cache(maxsize=None)
def saved_scene(target, view):
    """The scene activity 37 scored for one view (None where it found no body), and its receipt's hash."""
    from bem_inverse.region_scene import RegionScene
    path = J.SAVED/"maps/boundary_fit"/case(target, view)/"receipts/inference.json"
    record = json.loads(path.read_text())["scene"]
    return (None if record is None else RegionScene.from_record(record)), J.sha256(path)


@lru_cache(maxsize=None)
def _rows(target, view):
    row = R.read_row(J.SAVED/"inputs"/f"{case(target, view)}.npz")
    return row, R.observation(row)


def observations(target, numbers):
    pairs = [_rows(target, view) for view in numbers]
    return [row for row, _ in pairs], tuple(observation for _, observation in pairs)


def ranked(scene):
    """The scene's bodies from densest down: activity 02's rule, applied again to those that remain."""
    left, out = list(scene.interfaces), []
    while left:
        top = max(scene.materials[scene.regions[i.inside]] for i in left)
        best = max((i for i in left if scene.materials[scene.regions[i.inside]] >= top-J.TIE),
                   key=lambda i: J.area_radius(i.curve))
        out.append(best)
        left.remove(best)
    return out


def _separate(scene, chosen):
    """The chosen bodies as they are saved, each in the exterior, in the saved order."""
    from bem_inverse.region_scene import RegionScene
    if any(body.outside != scene.exterior for body in chosen):
        raise ValueError("A chosen body is nested; these rules are for separate bodies.")
    kept = tuple(body for body in scene.interfaces if any(body is other for other in chosen))
    regions = {scene.exterior: scene.regions[scene.exterior], **{body.inside: scene.regions[body.inside] for body in kept}}
    return RegionScene(kept, regions, {key: scene.materials[key] for key in regions.values()}, scene.exterior)


def _hosted(scene, inside, outside=()):
    """``inside`` in a host disc by activity 02's rule; the ``outside`` bodies stay in the exterior."""
    from bem_inverse.continuation.geometry import FourierCurve
    from bem_inverse.region_scene import RegionInterface, RegionScene
    if any(body.outside != scene.exterior for body in (inside, *outside)):
        raise ValueError("A chosen body is nested; these rules are for separate bodies.")
    host = FourierCurve.circle(J.HOST_RADIUS_FACTOR*J.area_radius(inside.curve), J.centre(inside.curve))
    walls = (RegionInterface(inside.id, inside.curve, inside.inside, "host"),
             RegionInterface("host-wall", host, "host", scene.exterior), *outside)
    regions = {scene.exterior: scene.regions[scene.exterior], "host": "host-material",
               **{body.inside: scene.regions[body.inside] for body in (inside, *outside)}}
    materials = {key: scene.materials[key] for key in regions.values() if key != "host-material"}
    return RegionScene(walls, regions, {**materials, "host-material": J.HOST_PERMITTIVITY}, scene.exterior)


def build(scene, candidate):
    """One candidate's start from one saved single-view scene. None where the scene has too few bodies."""
    if scene is None or len(scene.interfaces) < CANDIDATES[candidate]:
        return None
    order = ranked(scene)
    if candidate == "own":
        return scene
    if candidate == "lone":
        return J.densest(scene)
    if candidate == "hosted":
        return J.rod_in_host(scene)
    if candidate == "two":
        return _separate(scene, order[:2])
    if candidate == "hosted_two":
        return _hosted(scene, order[0], (order[1],))
    if candidate == "two_hosted":
        return _hosted(scene, order[1], (order[0],))
    raise ValueError(f"Unknown candidate {candidate!r}.")


def refusal(scene, catalog):
    """Why the solver would refuse this start before any solve; None if it takes it. Mirrors ``fit_regions``."""
    from bem_inverse.region_fit import _domain_box
    from bem_inverse.region_update import normalize_material_bounds, normalize_selection, prepare_storage, validate_scene
    options = J.settings(len(catalog))
    try:
        domain = _domain_box(options["bounds_m"], options["origin_m"], options["length_unit_m"])
        free, materials, bands = normalize_selection(scene, None, J.materials(scene), options["update_modes"])
        normalize_material_bounds(options["material_bounds"], scene, materials)
        validate_scene(prepare_storage(scene, free, bands), resolution=options["resolution"], observations=catalog,
                       domain_box=domain)
    except ValueError as error:
        return str(error)
    return None


def slot_name(name, view):
    return f"{name}_tx{view:02d}"


def folder_of(slot):
    """A slot's folder under the run folder."""
    return Path(slot["part"])/slot["target"]/slot["name"]/slot_name(slot["name"], slot["view"])


def _start(slot):
    scene, receipt = saved_scene(slot["target"], slot["view"])
    return build(scene, slot["start"]), receipt


@lru_cache(maxsize=None)
def slots():
    """Every slot of the plan in run order: a fit, a pointer to a fit with the same start, or a refused start."""
    out = []
    for arm, (offsets, start) in PART_A.items():
        for view in range(1, TARGETS["FoamDielInt"]+1):
            slot = dict(part="part_a", target="FoamDielInt", name=arm, view=view, start=start,
                        views=views("FoamDielInt", view, offsets))
            scene, _ = _start(slot)
            reason = refusal(scene, observations("FoamDielInt", slot["views"])[1])
            out.append(dict(slot, kind="fit" if reason is None else "no_valid_start", reason=reason))
    for target, count in TARGETS.items():
        seen = {}                                               # view -> [(start record, where its fit is)]
        for candidate, needs in CANDIDATES.items():
            for view in range(1, count+1):
                saved, _ = saved_scene(target, view)
                if saved is None or len(saved.interfaces) < needs:
                    continue
                slot = dict(part="part_b", target=target, name=candidate, view=view, start=candidate, views=views(target, view))
                try:
                    record = build(saved, candidate).to_record()
                except ValueError as error:
                    out.append(dict(slot, kind="no_valid_start", reason=str(error)))
                    continue
                same = next((where for other, where in seen.setdefault(view, []) if other == record), None)
                if target == "FoamDielInt" and candidate in REUSED:    # its own arm of activity 02, whatever else matches
                    arm = REUSED[candidate]
                    same = str(Path(ACTIVITY_02.name)/arm/J.name(arm, view))
                    reused = json.loads((J.OUT/same/"record.json").read_text())
                    if reused["start"]["scene"] != record or reused["views"] != slot["views"]:
                        raise ValueError(f"Activity 02's {same} does not have this start and these views.")
                    changed = [path for path, digest in reused["source_sha256"].items() if J.sha256(J.ROOT/path) != digest]
                    if changed:                                 # the fit call must be the one that made the reused fit
                        raise ValueError(f"Since activity 02's {same} was fitted, these modules changed: {changed}.")
                    seen[view].append((record, same))
                if same is not None:
                    # A string names a fit of activity 02; a tuple names the earlier candidate of this run.
                    out.append(dict(slot, kind="pointer", points_to=same if isinstance(same, str) else None,
                                    same_as=None if isinstance(same, str) else same[1]))
                    continue
                reason = refusal(build(saved, candidate), observations(target, slot["views"])[1])
                out.append(dict(slot, kind="fit" if reason is None else "no_valid_start", reason=reason))
                if reason is None:
                    seen[view].append((record, ("run", candidate)))
    return tuple(out)


def resolved(run_name):
    """The slots, with every pointer to a fit of this run named by its folder under results/multiple_interfaces."""
    out = []
    for slot in slots():
        slot = dict(slot)
        if slot["kind"] == "pointer" and slot["points_to"] is None:
            slot["points_to"] = str(Path(run_name)/folder_of(dict(slot, name=slot["same_as"])))
        out.append(slot)
    return out


def counts(listed):
    table = {}
    for slot in listed:
        row = table.setdefault((slot["part"], slot["target"], slot["name"]), dict(fit=0, pointer=0, no_valid_start=0))
        row[slot["kind"]] += 1
    return table


def provenance():
    out = J.provenance()
    out["source_sha256"][MODULE] = J.sha256(J.ROOT/MODULE)
    return out


def run(job):
    """One slot: a fit with its record, map and receipts; or the record of a pointer or of a refused start."""
    slot, output, overrides = dict(job[0]), Path(job[1]), dict(job[2] if len(job) > 2 else {})
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    target, fitted = slot["target"], slot["views"]
    label = slot_name(slot["name"], slot["view"])
    record = dict(method="joined_boundary_fit", part=slot["part"], target=target, name=slot["name"], first_view=slot["view"],
                  views=fitted, start_kind=slot["start"], cases=[case(target, view) for view in fitted], kind=slot["kind"],
                  overrides=J.portable(overrides))
    try:
        from bem_inverse import single_view as SV
        from bem_inverse.inclusion_geometry import endpoint_bounds
        from bem_inverse.physics import make_backend
        from bem_inverse.region_scene import RegionScene
        record.update(provenance())
        if slot["kind"] == "pointer":
            record.update(status="pointer", points_to=slot["points_to"])
            if not (J.OUT/slot["points_to"]).is_dir() and Path(slot["points_to"]).parts[0] == ACTIVITY_02.name:
                raise FileNotFoundError(f"Activity 02's fit {slot['points_to']} is missing.")
        elif slot["kind"] == "no_valid_start":
            record.update(status="no_valid_start", reason=slot["reason"])
        else:
            start, receipt = _start(slot)
            rows, catalog = observations(target, fitted)
            all_rows, everything = observations(target, range(1, TARGETS[target]+1))
            record.update(start=dict(view=slot["view"], receipt_sha256=receipt, scene=start.to_record()),
                          input_sha256=[row["sha256"] for row in rows],
                          settings=J.portable(dict(J.settings(len(catalog)), **overrides)))
            try:
                result = J.fit(start, catalog, output/"receipts", **overrides)
            except ValueError as error:                         # the solver refuses the start after all
                result = None
                record.update(status="no_valid_start", reason=str(error), kind="no_valid_start")
            if result is not None:
                wavelength = 2*np.pi/float(catalog[0].wavenumber)
                checked = {}

                def limits(index):
                    scene = RegionScene.from_record(result.accepted[index]["scene"])
                    checked[index] = endpoint_bounds(scene, bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)
                    return checked[index]["ok"]

                last = len(result.accepted)-1
                index = J.last_admissible(len(result.accepted), limits)
                context, forward = make_backend("nodal_kress", SV.EXECUTION)
                try:
                    before = J.residuals(start, everything, forward)
                    offered = None if index is None else RegionScene.from_record(result.accepted[index]["scene"])
                    after = None if offered is None else J.residuals(offered, everything, forward)
                finally:
                    context.close()
                kept, why = J.choose(J.misfit(before, fitted), np.inf if after is None else J.misfit(after, fitted),
                                     result.stop_reason, None if index is None else last-index)
                scene = start if kept == "start" else offered
                x, y = np.meshgrid(all_rows[0]["grid_x_m"], all_rows[0]["grid_y_m"], indexing="xy")
                np.savez_compressed(output/"map.npz", schema="fresnel-reconstruction/1", case_id=f"{target}_{label}",
                                    method=record["method"], relative_permittivity=SV.rasterize_scene(scene, x, y, 1.0))
                state = None if index is None else result.accepted[index]
                returned = endpoint_bounds(scene, bounds_m=R.BOX_M, wavelength_m=wavelength, resolution=SV.NODES)
                record.update(status="ok", stop_reason=result.stop_reason, detail=result.detail, stages=J.portable(result.stages),
                              geometry_of_returned_scene=J.portable(returned),
                              accepted_states=len(result.accepted), work_units=result.work["work_units"],
                              geometry_of_last_state=J.portable(checked[last]),
                              offered_state=None if state is None else dict(index=index, stage=state["stage"], iteration=state["iteration"],
                                                                            loss=state["loss"], states_refused_after=last-index),
                              kept=kept, kept_reason=why, scene=scene.to_record(), fit_scene=result.scene.to_record(),
                              bodies=bodies(scene), relative_misfit_by_view=dict(start=before, offered=after),
                              fitted_misfit=dict(start=J.misfit(before, fitted), offered=None if after is None else J.misfit(after, fitted)),
                              map_sha256=J.sha256(output/"map.npz"))
    except Exception:
        record.update(status="failed", error=traceback.format_exc())
    record.update(wall_seconds=perf_counter()-started,
                  peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return (slot["part"], target, label, record["status"], record.get("stop_reason"), record.get("kept"),
            round(record["wall_seconds"], 1))


def replay(job):
    """Base check: the one-row fit from where activity 37's last refit of this view started must end where it ended."""
    from bem_inverse.region_scene import RegionScene
    target, view, output = job[0], job[1], Path(job[2])
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    folder = J.SAVED/"maps/boundary_fit"/case(target, view)/"receipts/all_rows"
    saved = json.loads((folder/"result.json").read_text())
    start = RegionScene.from_record(json.loads((folder/"configuration.json").read_text())["initial"])
    result = J.fit(start, observations(target, [view])[1], output/"receipts")
    same = dict(scene=J.portable(result.scene.to_record()) == saved["scene"], stop_reason=result.stop_reason == saved["stop_reason"],
                work_units=result.work["work_units"] == saved["work"]["work_units"],
                losses=[row["loss"] for row in result.accepted] == [row["loss"] for row in saved["accepted"]])
    record = dict(method="replay_of_activity_37_refit", target=target, view=view, case=case(target, view), **provenance(),
                  settings=J.portable(J.settings(1)),
                  saved=dict(stop_reason=saved["stop_reason"], work_units=saved["work"]["work_units"],
                             accepted_states=len(saved["accepted"]), result_sha256=J.sha256(folder/"result.json")),
                  replayed=dict(stop_reason=result.stop_reason, work_units=result.work["work_units"],
                                accepted_states=len(result.accepted)),
                  same=same, exact=all(same.values()), wall_seconds=perf_counter()-started)
    (output/"record.json").write_text(json.dumps(record, indent=2, allow_nan=False)+"\n")
    return f"replay_{case(target, view)}", "exact" if record["exact"] else f"DIFFERS {same}", round(record["wall_seconds"], 1)


def replays_exact(folder):
    """True when the four replay records exist and are exact."""
    records = [folder/"replay"/f"replay_{case(target, view)}"/"record.json" for target, view in REPLAYS]
    return all(path.is_file() and json.loads(path.read_text())["exact"] for path in records)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true", help="print every slot in run order, then the counts, and stop")
    parser.add_argument("--run-date", help="the run folder's date, so that a run crossing midnight keeps one folder")
    parser.add_argument("--replays", action="store_true", help="the base check on four views; exits 1 unless all are exact")
    parser.add_argument("--all", action="store_true", help="every slot that has no record yet; needs exact replays")
    parser.add_argument("--part", choices=("part_a", "part_b"))
    parser.add_argument("--target", choices=tuple(TARGETS))
    parser.add_argument("--candidate", help="a Part B candidate or a Part A arm")
    parser.add_argument("--view", type=int, help="the first view: its saved scene gives the start")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true", help="write under the throwaway folder")
    args = parser.parse_args()
    run_name = f"{args.run_date}_test_start_topologies{'_throwaway' if args.throwaway else ''}"
    if args.list:
        for slot in resolved(run_name if args.run_date else "<run>"):
            print(slot["part"], slot["target"], slot_name(slot["name"], slot["view"]), slot["kind"],
                  slot.get("points_to") or slot.get("reason") or f"{len(slot['views'])} rows")
        table = counts(slots())
        print("\npart target name: fits, pointers, no valid start")
        for (part, target, name_), row in table.items():
            print(f"{part} {target} {name_}: {row['fit']}, {row['pointer']}, {row['no_valid_start']}")
        for part, target in dict.fromkeys(key[:2] for key in table):
            rows = [row for key, row in table.items() if key[:2] == (part, target)]
            print(f"{part} {target} total: {sum(r['fit'] for r in rows)}, {sum(r['pointer'] for r in rows)}, "
                  f"{sum(r['no_valid_start'] for r in rows)}")
        print(f"all: {sum(r['fit'] for r in table.values())} fits, {sum(r['pointer'] for r in table.values())} pointers, "
              f"{sum(r['no_valid_start'] for r in table.values())} with no valid start; {len(REPLAYS)} replays")
        return
    if not args.run_date:
        parser.error("--run-date is required for a fit")
    folder = J.OUT/run_name
    if args.replays:
        jobs = [(target, view, str(folder/"replay"/f"replay_{case(target, view)}")) for target, view in REPLAYS
                if not (folder/"replay"/f"replay_{case(target, view)}").exists()]
        (folder/"replay").mkdir(parents=True, exist_ok=True)
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for done in pool.map(replay, jobs):
                print(*done, flush=True)
        raise SystemExit(0 if replays_exact(folder) else 1)
    listed = resolved(run_name)
    if args.all:
        if not replays_exact(folder):
            raise SystemExit("The base check has not passed in this run folder: run --replays first.")
        chosen = listed
    elif args.part and args.target and args.candidate and args.view:
        chosen = [slot for slot in listed if (slot["part"], slot["target"], slot["name"], slot["view"]) ==
                  (args.part, args.target, args.candidate, args.view)]
        if not chosen:
            parser.error("no such slot; see --list")
    else:
        parser.error("choose --list, --replays, --all, or --part with --target, --candidate and --view")
    jobs = []
    for slot in chosen:
        target = folder/folder_of(slot)
        if (target/"record.json").is_file():
            continue
        if target.exists():
            print(slot["part"], slot["target"], slot_name(slot["name"], slot["view"]), "has a folder and no record: left alone", flush=True)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        jobs.append((slot, str(target)))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for done in pool.map(run, jobs):
            print(*done, flush=True)


if __name__ == "__main__":
    main()
