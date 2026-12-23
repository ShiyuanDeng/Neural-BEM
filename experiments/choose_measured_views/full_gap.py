"""E1 of choose_measurements_actively: the full refitted gap, where the rule's own path goes.

For rows in use S, object 1 (the best state that passes) and the rival, and each candidate view a:
the lowest M found on the measured rows of S plus object 1's noise-free prediction at a, with the
disputed quantity held at the rival's value and everything else free.

What is held (as in ``scores``): in a centre dispute the rival's densest wall is at band 0 (place
kept, size free), an approximation to holding its centre alone that can overstate a gap. Every
retained solution is checked: its centre has not drifted beyond ``DRIFT_M`` and its densest wall is
still that wall. Where only the number of walls differs, nothing is held; a retained solution in
which a wall has lost its contrast no longer has that many walls and is left out, flagged.

The search, per candidate: six distinct starts from a fixed list with a reserve (``starts``), each
fitted with activity 04's settings; the unchanged rival counts as a feasible point; then every
retained end state is scored on every candidate, and each candidate is refitted from the two best
end states of the other candidates. Sharing stays inside one (S, object pair, constraint).
The gap is the lowest M found: an upper bound, found by search. The single-start gap (the refit from
the rival itself) is kept beside it. A candidate with fewer than six valid distinct starts is
incomplete; the number is never lowered.

Three waves: a step's row sets depend on the picks before.
Truth-free, and blind to unmeasured rows: a candidate row holds object 1's prediction, never data.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.full_gap --run-date 2026-12-23 --workers 8
    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.full_gap --run-date 2026-12-23 --workers 8 --masked
"""
import argparse
import hashlib
import json
import traceback
from dataclasses import replace
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from experiments.choose_measured_views import rules as U  # noqa: E402
from experiments.choose_measured_views import scores as S  # noqa: E402
from experiments.choose_measured_views import tree as T  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402

STARTS, SHARED = 6, 2                                  # distinct starts per candidate; refits from the others' end states
RADII = (1.0, 1.25, 0.8, 1.5, 0.67)                    # free walls as discs, and the reserve's held-wall sizes
OTHERS, DENSEST = (1.2, 2.0), (1.2, 1.5, 2.0, 2.5, 3.0)  # start permittivities of the other materials; of the densest
RESERVE_DENSEST = (1.1, 1.35, 1.75, 2.25, 2.75, 3.2)
DRIFT_M = 1e-6                                         # 0.001 mm: the held centre may not move further in a refit
CONTRAST_LOST = 0.01                                   # a wall whose two permittivities are within 1% has lost its contrast
MODULE = "experiments/choose_measured_views/full_gap.py"


def lost_contrast(scene):
    """IDs of walls whose two sides are within ``CONTRAST_LOST`` in relative permittivity."""
    out = []
    for interface in scene.interfaces:
        inside, outside = scene.materials[scene.regions[interface.inside]], scene.materials[scene.regions[interface.outside]]
        if abs(inside-outside) <= CONTRAST_LOST*max(inside, outside):
            out.append(interface.id)
    return out


def scaled(curve, factor):
    """The same outline about the same centre, ``factor`` times the size."""
    from bem_inverse.continuation.geometry import FourierCurve
    coefficients = np.array(curve.coefficients, complex)
    middle = len(coefficients)//2
    centre = coefficients[middle]
    coefficients *= factor
    coefficients[middle] = centre
    return FourierCurve(coefficients)


def holds(scene, rival, held):
    """Why a scene no longer holds the disputed quantity at the rival's value; None if it does."""
    if held is None:                                   # wall-count dispute: the topology is fixed, the contrast is not
        lost = lost_contrast(scene)
        return f"walls without contrast: {lost}" if lost else None
    if J.densest_interface(scene).id != held:
        return f"the densest wall is now {J.densest_interface(scene).id!r}, not {held!r}"
    by_id = {interface.id: interface for interface in scene.interfaces}
    drift = abs(J.centre(by_id[held].curve)-J.centre(J.densest_interface(rival).curve))
    return None if drift <= DRIFT_M else f"the held centre moved {1e3*drift:.2e} mm"


def starts(rival, held):
    """The fixed list of starts with its reserve, in order: distinct scenes that hold the disputed quantity."""
    from bem_inverse.continuation.geometry import FourierCurve
    densest = J.densest_interface(rival)
    dense = rival.regions[densest.inside]
    others = [key for key in J.materials(rival) if key != dense]
    free = [i for i in rival.interfaces if i.id != held]
    out = [("rival", rival)]
    if free:
        for factor in RADII:
            walls = tuple(i if i.id == held else
                          replace(i, curve=FourierCurve.circle(factor*J.area_radius(i.curve), J.centre(i.curve)))
                          for i in rival.interfaces)
            out.append((f"discs_x{factor:g}", replace(rival, interfaces=walls)))
    if others:
        out.extend((f"others_{value:g}", replace(rival, materials={**rival.materials, **dict.fromkeys(others, value)}))
                   for value in OTHERS)
    out.extend((f"densest_{value:g}", replace(rival, materials={**rival.materials, dense: value})) for value in DENSEST)
    # The reserve: sizes of the held wall about its own centre, then more permittivities of the densest body.
    if held is not None:
        for factor in RADII[1:]:
            walls = tuple(replace(i, curve=scaled(i.curve, factor)) if i.id == held else i for i in rival.interfaces)
            out.append((f"held_size_x{factor:g}", replace(rival, interfaces=walls)))
    out.extend((f"densest_{value:g}", replace(rival, materials={**rival.materials, dense: value})) for value in RESERVE_DENSEST)
    seen, kept = [], []
    for name, scene in out:
        record = scene.to_record()
        if record not in seen and not lost_contrast(scene) and holds(scene, rival, held) is None:
            seen.append(record)
            kept.append((name, scene))
    return kept


def refused(scene, catalog, modes):
    """Why the solver would refuse this start before any solve; None if it takes it. Mirrors ``fit_regions``."""
    from bem_inverse.region_fit import _domain_box
    from bem_inverse.region_update import normalize_material_bounds, normalize_selection, prepare_storage, validate_scene
    options = J.settings(len(catalog))
    try:
        domain = _domain_box(options["bounds_m"], options["origin_m"], options["length_unit_m"])
        free, materials, bands = normalize_selection(scene, None, J.materials(scene), modes)
        normalize_material_bounds(options["material_bounds"], scene, materials)
        validate_scene(prepare_storage(scene, free, bands), resolution=options["resolution"], observations=catalog,
                       domain_box=domain)
    except ValueError as error:
        return str(error)
    return None if S.crossing_free(scene) else "a wall crosses itself or another wall"


def held_fit(scene, catalog, modes, keeps):
    """Activity 04's fit call with the given bands. Returns the last accepted scene that ``keeps`` allows, and the work."""
    from bem_inverse.region_fit import fit_regions
    from bem_inverse.region_scene import RegionScene
    options = dict(J.settings(len(catalog)), update_modes=modes)
    started = perf_counter()
    result = fit_regions(initial=scene, observations=catalog, free_materials=J.materials(scene), output=None, **options)
    end, dropped = None, []
    for row in reversed(result.accepted):
        candidate = RegionScene.from_record(row["scene"])
        why = keeps(candidate)
        if why is None:
            end = candidate
            break
        dropped.append(why)
    work = result.work
    return end, dict(stop_reason=result.stop_reason, stages=[[stage["stage"], stage["reason"]] for stage in result.stages],
                     accepted_states=len(result.accepted), states_dropped=dropped[:3], states_dropped_count=len(dropped),
                     work_units=work["work_units"], solves=sum(work["solves"].values()),
                     reciprocal_batches=sum(work["reciprocal_batches"].values()), seconds=perf_counter()-started)


def search(job):
    """All candidates of one (rows in use, rival). A failure is recorded, not raised."""
    members, rival_name, folder, seed = job[0], job[1], Path(job[2]), job[3]
    name = U.search_name(members, rival_name)
    started = perf_counter()
    out = dict(name=name, rows=sorted(members), rival=rival_name, mask_seed=seed)
    try:
        S.no_truth()
        S.open_rows(members, seed)
        from bem_inverse.region_scene import RegionScene
        scores = "scores_masked.json" if seed is not None else "scores.json"
        scored = json.loads((folder/scores).read_text())["sets"][U.key(members)]
        if scored["rival"] != rival_name:
            raise ValueError(f"{rival_name} is not the rival of rows {members}.")
        states, _ = S.pool(members, S.load_fits(folder))
        best, rival, e = states[scored["object_1"]], states[rival_name], scored["e"]
        held = S.held_wall(rival, scored["dispute"])
        order = T.ordered(int(rival_name[-2:]), members)            # the rival's own first view first
        rows = {view: S.measured(view) for view in order}
        candidates = [view for view in range(1, T.VIEWS+1) if view not in members]
        where = {view: S.geometry(view) for view in candidates}
        target = {view: S.predict(best, where[view]) for view in candidates}                  # object 1 at each candidate
        synthetic = {view: replace(where[view], scattered=target[view].reshape(where[view].acquisition.data_shape))
                     for view in candidates}
        count = 2*len(next(iter(target.values())))
        ends, fits, refusals = [], [], []

        def keeps(scene):
            if not S.crossing_free(scene):
                return "a wall crosses itself or another wall"
            return holds(scene, rival, held)

        def misfits(scene, resolution=S.NODES, goal=target):
            old = [S.relative(scene, rows[view], resolution) for view in order]
            new = {view: float(np.linalg.norm(S.predict(scene, where[view], resolution)-goal[view])/np.linalg.norm(goal[view]))
                   for view in candidates}
            return {view: count*(sum(np.square(old))+new[view]**2)/e**2 for view in candidates}

        def refit(view, label, scene, round_):
            catalog = tuple(rows[row] for row in order)+(synthetic[view],)
            modes = S.modes_for(scene, held)
            reason = refused(scene, catalog, modes)
            if reason is not None:
                refusals.append(dict(candidate=view, start=label, round=round_, reason=reason))
                return False
            end, work = held_fit(scene, catalog, modes, keeps)
            fits.append(dict(candidate=view, start=label, round=round_, ended=end is not None, **work))
            if end is not None:
                ends.append(dict(candidate=view, start=label, round=round_, scene=end.to_record(), M=misfits(end)))
            return True

        # The unchanged rival is a feasible point of every candidate: the search can never return worse.
        ends.append(dict(candidate=None, start="rival_unfitted", round=0, scene=rival.to_record(), M=misfits(rival)))
        listed = starts(rival, held)
        launched = {}
        for view in candidates:
            launched[view] = 0
            for label, scene in listed:
                if launched[view] == STARTS:
                    break
                launched[view] += refit(view, label, scene, 0)
        complete = [view for view in candidates if launched[view] == STARTS]
        first_round = [end for end in ends if end["candidate"] is not None]
        for view in complete:
            foreign, seen = [], []
            for end in sorted((end for end in first_round if end["candidate"] != view), key=lambda end: end["M"][view]):
                if end["scene"] not in seen:
                    seen.append(end["scene"])
                    foreign.append(end)
            for end in foreign[:SHARED]:
                refit(view, f"shared_from_{end['candidate']}_{end['start']}", RegionScene.from_record(end["scene"]), 1)
        gap, single, winner, fine = {}, {}, {}, {}
        fine_target = {view: S.predict(best, where[view], S.FINE) for view in complete}
        for view in complete:
            low = min(ends, key=lambda end: end["M"][view])
            gap[str(view)] = low["M"][view]
            winner[str(view)] = dict(candidate=low["candidate"], start=low["start"], round=low["round"], scene=low["scene"])
            own = [end for end in ends if end["candidate"] == view and end["start"] == "rival" and end["round"] == 0]
            single[str(view)] = own[0]["M"][view] if own else None
            fine[str(view)] = misfits(RegionScene.from_record(low["scene"]), S.FINE, {**target, **fine_target})[view]
        out.update(status="ok" if len(complete) == len(candidates) else "incomplete", object_1=scored["object_1"], e=e,
                   dispute=scored["dispute"], held_wall=held, row_order=order, starts_listed=[label for label, _ in listed],
                   starts_launched={str(view): launched[view] for view in candidates},
                   incomplete_candidates=[view for view in candidates if view not in complete],
                   gap=gap, gap_fine=fine, single_start_gap=single, winner=winner, fits=fits, refusals=refusals,
                   ends=[dict(candidate=end["candidate"], start=end["start"], round=end["round"],
                              M={str(view): value for view, value in end["M"].items()}) for end in ends],
                   totals=dict(fits=len(fits), work_units=sum(fit["work_units"] for fit in fits),
                               solves=sum(fit["solves"] for fit in fits),
                               reciprocal_batches=sum(fit["reciprocal_batches"] for fit in fits),
                               fit_seconds=sum(fit["seconds"] for fit in fits)))
    except Exception:
        out.update(status="failed", error=traceback.format_exc())
    out["seconds"] = perf_counter()-started
    target_file = folder/("full_gap_masked" if seed is not None else "full_gap")/f"{name}.json"
    target_file.parent.mkdir(parents=True, exist_ok=True)
    target_file.write_text(json.dumps(out, allow_nan=False)+"\n")
    return name, out["status"], round(out["seconds"], 1)


def load(folder, masked=False):
    """Every recorded search by name: ok, incomplete or failed."""
    out = {}
    for path in sorted((Path(folder)/("full_gap_masked" if masked else "full_gap")).glob("*.json")):
        record = json.loads(path.read_text())
        out[record["name"]] = record
    return out


def needed(step, sets, full):
    """The (rows in use, rival) searches that step ``step`` (1, 2 or 3) of the full-gap rule needs."""
    out = []
    for first in range(1, T.VIEWS+1):
        before = U.path("full", first, sets, full, added=step-1)
        if len(before) < step-1 or (before and before[-1]["pick"] is None):
            continue                                              # the path ended at an incomplete step
        members = [first]+[row["pick"] for row in before]
        scored = sets[U.key(members)]
        if scored["object_1"] is not None and scored["rival"] is not None:
            item = (sorted(members), scored["rival"])
            if item not in out:
                out.append(item)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--masked", action="store_true", help="rerun with every unopened row's values replaced")
    parser.add_argument("--list", action="store_true", help="print what each wave needs so far, and stop")
    args = parser.parse_args()
    S.no_truth()
    folder = T.run_folder(args.run_date, args.throwaway)
    seed = 20261223 if args.masked else None
    sets = json.loads((folder/("scores_masked.json" if args.masked else "scores.json")).read_text())["sets"]
    for step in range(1, U.ADDED+1):
        full = load(folder, args.masked)
        try:
            wanted = needed(step, sets, full)
        except KeyError as error:
            raise SystemExit(f"wave {step}: an earlier wave is not complete: {error}")
        missing = [(members, rival) for members, rival in wanted if U.search_name(members, rival) not in full]
        print(f"wave {step}: {len(wanted)} searches, {len(missing)} to run", flush=True)
        if args.list:
            for members, rival in wanted:
                print("  ", U.key(members), rival, "to run" if (members, rival) in missing else full[U.search_name(members, rival)]["status"])
            if missing:
                return
            continue
        if missing and (folder/"stop").exists():
            raise SystemExit("stop file: no new search started")
        tasks = {U.search_name(members, rival): (members, rival, str(folder), seed) for members, rival in missing}
        run_tasks(search, tasks, args.workers, on_done=lambda name, done: print(*done, flush=True), log=lambda text: print(text, flush=True))
    if args.list:
        return
    full = load(folder, args.masked)
    keys = ("status", "rows", "rival", "object_1", "e", "dispute", "held_wall", "row_order", "starts_listed", "starts_launched",
            "incomplete_candidates", "gap", "gap_fine", "single_start_gap", "totals", "refusals", "seconds", "error")
    summary = folder/("full_gap_masked_summary.json" if args.masked else "full_gap_summary.json")
    summary.write_text(json.dumps(dict(
        run=folder.name, module_sha256=hashlib.sha256((T.ROOT/MODULE).read_bytes()).hexdigest(), mask_seed=seed,
        settings=dict(starts=STARTS, shared=SHARED, radii=RADII, others=OTHERS, densest=DENSEST, reserve_densest=RESERVE_DENSEST,
                      drift_m=DRIFT_M, contrast_lost=CONTRAST_LOST),
        searches={name: {key: record.get(key) for key in keys} for name, record in full.items()}), allow_nan=False)+"\n")
    print(f"{len(full)} searches recorded; wrote {folder.name}/{summary.name}")


if __name__ == "__main__":
    main()
