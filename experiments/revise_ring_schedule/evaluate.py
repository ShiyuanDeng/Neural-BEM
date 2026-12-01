"""Calls, scores and validity checks for every arm of the schedule revision, on the open observations.

For each observation and arm: the held-back misfit of both endpoints from the boundary solver, the pinned
activity 16 cavity call, the outcome against the open truth, my pixel replay and a refinement check.
Rules: docs/iterations/recover_multiple_interfaces/17_revise_the_ring_schedule/plan.md.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from bem_inverse import RegionScene, make_backend  # noqa: E402
from bem_inverse.region_scene import adapt_periodic_curve  # noqa: E402
from bem_inverse.single_view import EXECUTION, _native_data, _subset  # noqa: E402
from experiments.diagnose_ring_recovery.replay_frozen_endpoints import dimensions  # noqa: E402
from experiments.reconstruct_single_view.run import read_observation  # noqa: E402
from experiments.replicate_ring_recovery.cavity_call import make_call  # noqa: E402
from experiments.revise_ring_schedule.run_arm import RUN, fit_folder, observations  # noqa: E402
from experiments.revise_ring_schedule.schedule_fit import schedule  # noqa: E402
from gpr_bem_kress.multicomponent import MultiComponentAssemblyConfig, _component_pair_clearance, _required_pair_clearance  # noqa: E402

HERE = Path(__file__).resolve().parent
for folder in ("replicate_ring_recovery", "diagnose_ring_recovery", "reconstruct_a_released_ring", "score_topology_cases",
               "reconstruct_single_view", "single_view_development_baselines"):
    sys.path.insert(0, str(HERE.parent/folder))
import released_ring as RR  # noqa: E402
import replication as P  # noqa: E402
import ring_diagnostic as D  # noqa: E402

HELD = np.arange(3, 32, 4)


def clearance(scene, nodes):
    """Separation of the two curves against the solver's requirement at a node count; None for one curve.

    The numbers come from each curve's own nodes, so they exist even when the pair is too close.
    Whether the scene is valid at this node count is the solver's own check, scene.nodes."""
    if len(scene.interfaces) == 1:
        return None
    parts = tuple(i.curve.nodes(nodes, component_id=i.id) for i in scene.interfaces)
    for part in parts:
        adapt_periodic_curve(part)
    distance, intersects, nested = _component_pair_clearance(*parts)
    required = _required_pair_clearance(*parts, MultiComponentAssemblyConfig())
    try:
        scene.nodes(nodes)
        valid, why = True, None
    except ValueError as error:
        valid, why = False, str(error)
    return dict(nodes_per_interface=nodes, distance_m=float(distance), required_m=float(required), slack_m=float(distance-required),
                intersects=bool(intersects), nested=bool(nested), scene_valid=valid, reason=why)


def held_back(scene, native, nodes):
    """Relative misfit of the boundary solver's forward on the eight held-back receivers."""
    held = _subset(native, *_native_data(native), HELD)
    context, forward = make_backend("nodal_kress", EXECUTION)
    try:
        field = forward(scene, held, contrast=None, resolution=nodes).prediction
    finally:
        context.close()
    return float(np.linalg.norm(field-held.scattered)/np.linalg.norm(held.scattered))


def endpoint(folder, native, nodes):
    """One fitted endpoint as the pinned call code expects it, with validity numbers."""
    try:
        result = json.loads((folder/"result.json").read_text())
        usable = result.get("status") == "completed" or (result.get("status") == "budget_stopped" and result.get("endpoint_kind") == "last_accepted"
                                                         and result.get("accepted_moves", 0) > 0)
        scene = RegionScene.from_record(result["scene"])
    except Exception as error:                     # a missing or failed fit stays an explicit failure
        return dict(usable=False, reason=f"{type(error).__name__}: {error}")
    at_fit, at_64 = clearance(scene, nodes), clearance(scene, 64)
    order = [(i.id, i.inside, i.outside) for i in scene.interfaces]

    def enclosed(pair):
        return bool(order == [("outer", "host", "exterior"), ("inner", "core", "host")] and pair and pair["scene_valid"]
                    and pair["nested"] and not pair["intersects"] and pair["slack_m"] > 0)
    record = dict(usable=bool(usable), reason=None if usable else f"{result.get('status')}, {result.get('stop_reason')}",
                  materials=dict(scene.materials), interfaces=[{k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in c.items()
                                                                if k != "fourier_modes"} for c in dimensions(scene)],
                  clearance=at_64, clearance_at_fit_nodes=at_fit, valid_enclosure=enclosed(at_64),
                  valid_enclosure_at_fit_nodes=enclosed(at_fit), fit_nodes=nodes, map=str(folder/"prediction.npz"),
                  map_sha256=hashlib.sha256((folder/"prediction.npz").read_bytes()).hexdigest(), scene=scene,
                  status=result.get("status"), stop_reason=result.get("stop_reason"), accepted_moves=result.get("accepted_moves"),
                  work_units=(result.get("fit_work") or {}).get("work_units"), geometry_refusals=result.get("geometry_refusals"),
                  stage_reasons=[s["reason"] for s in result.get("stages", [])], fit_seconds=(result.get("fit_work") or {}).get("seconds"),
                  settings_sha256=result.get("settings_sha256"))
    if usable:
        record["held_back_relative_residual"] = held_back(scene, native, nodes)
    return record


def evaluate(arm, noise_level, truths, operator, x, y):
    nodes, rows = schedule(arm)["nodes"], []
    for name, o in observations(noise_level).items():
        with np.load(o["input"], allow_pickle=False) as archive:
            _, native, _, _, _, _ = read_observation(archive)
            given = archive["scattered"]
        ends = {t: endpoint(fit_folder(arm, name, t, o), native, 64 if fit_folder(arm, name, t, o) == o["baseline"]/t else nodes)
                for t in ("outer_only", "outer_plus_nested")}
        call = make_call(ends["outer_only"], ends["outer_plus_nested"])        # primary: clearance at 64 nodes, as in activity 16
        nested = ends["outer_plus_nested"]
        secondary = make_call(ends["outer_only"], dict(nested, clearance=nested.get("clearance_at_fit_nodes"),
                                                       valid_enclosure=nested.get("valid_enclosure_at_fit_nodes", False)))
        truth, block, control, hole, strong, air, control_field = truths[o["scene"]]
        is_ring = o["object"] == "ring"
        chosen = ends[call["selected_topology"]]
        row = dict(arm=arm, observation=name, scene=o["scene"], object=o["object"], noise_level=noise_level, call=call["cavity"],
                   reason=call["reason"], core=call["core"], host=call["host"], inner_radius_m=call["inner_equal_area_radius_m"],
                   outer_held=call["outer_held"], nested_held=call["nested_held"], gain=call["gain"],
                   clearance_slack_at_64=(call["clearance"] or {}).get("slack_m"),
                   clearance_slack_at_fit_nodes=(nested.get("clearance_at_fit_nodes") or {}).get("slack_m"),
                   call_at_fit_resolution=secondary["cavity"])
        for t, e in ends.items():
            row.update({f"{t}_{k}": e.get(k) for k in ("status", "stop_reason", "accepted_moves", "work_units", "geometry_refusals",
                                                       "stage_reasons", "fit_seconds", "settings_sha256")})
        for t, e in ends.items():                # my pixel replay of each endpoint's map, on the held-back receivers
            if e.get("usable"):
                with np.load(e["map"], allow_pickle=False) as z:
                    row[f"{t}_pixel_replay_held_back"] = D.relative(operator.predict(np.asarray(z["relative_permittivity"], float)-1.)[1][HELD, 0],
                                                                    given[HELD])
        other = ends[secondary["selected_topology"]]        # secondary: the outcome if clearance were tested at the fitted resolution
        if not other.get("usable"):
            row.update(outcome_at_fit_resolution="failed_selection")
        else:
            with np.load(other["map"], allow_pickle=False) as z:
                image = np.asarray(z["relative_permittivity"], float)
            level = (RR.score_map(image, truth, x, y) if is_ring else D.score_control(image, control, air, hole, strong))["truth_level"]
            row.update(outcome_at_fit_resolution=P.outcome(is_ring, secondary["cavity"], bool(level.get("hole_seen")) if is_ring else False,
                                                           bool(level["false_holes"]) if not is_ring else False),
                       hole_iou_at_fit_resolution=level.get("hole_iou"))
        if not chosen.get("usable"):
            row.update(outcome="failed_selection")
        else:
            with np.load(chosen["map"], allow_pickle=False) as z:
                image = np.asarray(z["relative_permittivity"], float)
            scored = RR.score_map(image, truth, x, y) if is_ring else D.score_control(image, control, air, hole, strong)
            level = scored["truth_level"]
            row.update(outcome=P.outcome(is_ring, call["cavity"], bool(level.get("hole_seen")) if is_ring else False,
                                         bool(level["false_holes"]) if not is_ring else False),
                       contrast_error=scored["contrast_error"], hole_iou=level.get("hole_iou"),
                       air_or_filled=scored.get("mean_permittivity_in_true_hole", scored.get("mean_permittivity_in_filled_region")),
                       wall=scored["mean_permittivity_in_true_wall"],
                       boundary_held_back=chosen["held_back_relative_residual"],
                       boundary_held_back_at_double_nodes=held_back(chosen["scene"], native, 2*chosen["fit_nodes"]))
        rows.append(row)
    return rows


def summarise(rows):
    scenes = {}
    for scene in sorted({r["scene"] for r in rows}):
        pair = {r["object"]: r["outcome"] for r in rows if r["scene"] == scene}
        scenes[str(scene)] = dict(ring=pair.get("ring"), copy=pair.get("copy"), success=pair.get("ring") == "found" and pair.get("copy") == "kept_solid")
    secondary = {}
    for scene in sorted({r["scene"] for r in rows}):
        pair = {r["object"]: r["outcome_at_fit_resolution"] for r in rows if r["scene"] == scene}
        secondary[str(scene)] = dict(ring=pair.get("ring"), copy=pair.get("copy"), success=pair.get("ring") == "found" and pair.get("copy") == "kept_solid")
    return dict(scenes=scenes, scenes_succeeding=sum(s["success"] for s in scenes.values()),
                secondary_at_fit_resolution=dict(scenes=secondary, scenes_succeeding=sum(s["success"] for s in secondary.values()),
                                                 false_holes=sum(r["outcome_at_fit_resolution"] == "false_hole" for r in rows)),
                false_holes=sum(r["outcome"] == "false_hole" for r in rows), failed_selections=sum(r["outcome"] == "failed_selection" for r in rows),
                calls_that_differ_at_fit_resolution=[r["observation"] for r in rows if r["call"] != r["call_at_fit_resolution"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arms", nargs="+", required=True)
    parser.add_argument("--noise-level", type=float, default=0.)
    args = parser.parse_args()
    from classical_geometry import NativeOperator
    import neutral_inputs as N
    archive = RR.load_archive()
    data = archive["data"]
    x, y = np.asarray(data["x_dom"], float), np.asarray(data["y_dom"], float)
    operator = NativeOperator(N.acquisition(archive), np.asarray(data["xy_t"], float))
    truths = {}
    for scene in (3, 10, 13, 28, 55, 69):
        truth = np.asarray(data["epsilon_gt"][scene], float)
        control, hole, strong, _ = D.fill_hole(truth)
        truths[scene] = (truth, None, control, hole, strong, RR.ring(truth)["hole"], None)
    del archive
    tag = f"noise{round(100*args.noise_level):02d}"
    (RUN/"scores").mkdir(parents=True, exist_ok=True)
    summary = {}
    for arm in args.arms:
        rows = evaluate(arm, args.noise_level, truths, operator, x, y)
        summary[arm] = dict(schedule=schedule(arm), **summarise(rows))
        with (RUN/"scores"/f"{arm}_{tag}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
        print(arm, tag, "scenes succeeding", summary[arm]["scenes_succeeding"], "false holes", summary[arm]["false_holes"],
              {k: (v["ring"], v["copy"]) for k, v in summary[arm]["scenes"].items()})
    path = RUN/"scores"/f"summary_{tag}.json"
    merged = json.loads(path.read_text()) if path.exists() else {}
    merged.update(summary)
    path.write_text(json.dumps(merged, indent=1)+"\n")
