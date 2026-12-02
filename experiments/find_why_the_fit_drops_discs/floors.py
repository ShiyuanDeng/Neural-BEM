"""Activity 39, step 2: floors without search, on the 360 rows of activity 38.

(a) Truth-start refit, one fit per row: the true discs, shape and value, go into the fit's own last
    stage (single_view._refine on all 32 receivers, committed settings). Its map is scored.
(b) What the row prefers, forward solves only: the relative residual on all 32 receivers of the true
    discs, of the truth-start endpoint and of the scene the committed fit returned.
(c) The held-out rule on the true discs, forward solves only: the discs are offered one at a time,
    strongest first (contrast times area), with no fit, and the committed gain rule is applied; the same
    for a joint rule over all eight held-out receivers.
It uses the truth, so it is a diagnosis and never a method. Nothing under solvers/ is changed.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/find_why_the_fit_drops_discs/floors.py --workers 6
Rules: docs/iterations/recover_multiple_interfaces/39_find_why_the_fit_drops_separated_discs/plan.md.
"""
import argparse
import csv
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

RUN = SC.ROOT/"results/multiple_interfaces/2026-12-02_find_why_the_fit_drops_discs"
FOLDER = RUN/"floors"


def true_scene(discs, shift, count=None):
    """The first `count` true discs as a scene of the solver, each a circle in the background."""
    from bem_inverse.continuation.geometry import FourierCurve
    from bem_inverse.region_scene import RegionInterface, RegionScene
    regions, materials, interfaces = {"exterior": "background"}, {"background": 1.0}, []
    for i, (centre, radius, eps) in enumerate(discs[:count]):
        name = f"body{i+1}"
        regions[name], materials[name+"-material"] = name+"-material", float(eps+shift)
        interfaces.append(RegionInterface(name+"-wall", FourierCurve.circle(radius, complex(*centre)), name, "exterior"))
    return RegionScene(tuple(interfaces), regions, materials, exterior="exterior")


def gain_rule(errors, previous):
    """The committed rule (each group of four gains more than a tenth and more than 0.02), and a joint one over all eight."""
    gains = [a-b for a, b in zip(previous, errors)]
    return all(g > max(.02, .10*a) for g, a in zip(gains, previous)), sum(g > max(.02, .10*a) for g, a in zip(gains, previous))


def one(job):
    group, sid = job
    from bem_inverse import single_view as SV
    from bem_inverse.region_scene import RegionScene
    from experiments.reconstruct_single_view.run import read_observation
    out = FOLDER/group/sid
    if (out/"record.json").exists():
        return group, sid, "kept", 0.0
    out.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    shift = SC.GROUPS[group][0]
    scene_info = next(s for s in SC.read_json(SC.RUN/"truth_scoring_only/scenes.json")["scenes"] if SC.scene_id(s["geometry"]) == sid)
    discs = sorted(zip(scene_info["centres_m"], scene_info["radii_m"], scene_info["relative_permittivity"]),
                   key=lambda d: -(d[2]+shift-1.)*d[1]**2)                     # strongest first: contrast times area
    with np.load(SC.RUN/"inputs"/group/f"{sid}.npz", allow_pickle=False) as archive:
        _, obs, bounds, background, x, y = read_observation(archive)
    acq, receivers, data = SV._native_data(obs)
    rows = np.arange(len(data))
    selection = SV._subset(obs, acq, receivers, data, rows[rows % 4 == 3])
    wavelength = 2*np.pi/float(obs.wavenumber)
    record = dict(group=group, scene=sid, discs=len(discs), status="ok")
    context, forward = SV.make_backend("nodal_kress", SV.EXECUTION)

    def residual(scene):
        if scene is None:
            return 1.0
        predicted = forward(scene, obs, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
        return float(np.linalg.norm(predicted-data)/np.linalg.norm(data))

    def joint(scene):
        observed = selection.scattered.reshape(-1)
        predicted = forward(scene, selection, contrast=None, resolution=SV.NODES).prediction.reshape(-1)
        return float(np.linalg.norm(predicted-observed)/np.linalg.norm(observed))

    try:
        truth = true_scene(discs, shift)
        geometry = SV.endpoint_bounds(truth, bounds_m=np.asarray(bounds, float), wavelength_m=wavelength, resolution=SV.NODES)
        record["true_scene_passes_the_endpoint_rule"] = bool(geometry["ok"])
        record["true_scene_endpoint_reason"] = geometry.get("reason")
        returned = SC.read_json(SC.map_folder(SC.RUN, "fit", group, sid)/"result.json")["scene"]
        record["residual_returned"] = residual(None if returned is None else RegionScene.from_record(returned))
        record["residual_truth"] = residual(truth)
        # (c) the held-out rule on the true discs, one at a time, no fit
        previous, previous_joint, steps = [1., 1.], 1., []
        for count in range(1, len(discs)+1):
            partial = true_scene(discs, shift, count)
            errors, together = SV._errors(partial, selection, forward), joint(partial)
            passes, groups = gain_rule(errors, previous)
            joint_passes = previous_joint-together > max(.02, .10*previous_joint)
            steps.append(dict(discs=count, held_out_errors=errors, groups_passing=groups, committed_rule_keeps=bool(passes),
                              joint_error=together, joint_rule_keeps=bool(joint_passes)))
            previous, previous_joint = errors, together
        record["true_discs_one_at_a_time"] = steps
        record["committed_rule_keeps_every_true_disc"] = all(s["committed_rule_keeps"] for s in steps)
        record["committed_rule_keeps_the_first_true_disc"] = steps[0]["committed_rule_keeps"]
        record["joint_rule_keeps_every_true_disc"] = all(s["joint_rule_keeps"] for s in steps)
        record["joint_rule_keeps_the_first_true_disc"] = steps[0]["joint_rule_keeps"]
        # (a) the fit's last stage from the true discs
        scene, fit = SV._refine(truth, obs, np.asarray(bounds, float), wavelength, out/"trajectory", "last_accepted", SC.WIDE)
        kept = scene if fit["ok"] else truth                          # as the committed loop: a refit that is not eligible is not taken
        image = np.asarray(SV.rasterize_scene(kept, x, y, background), float)
        np.savez_compressed(out/"prediction.npz", relative_permittivity=image, case_id=sid)
        record.update(refit_ok=bool(fit["ok"]), refit_stop=fit["stop_reason"], refit_work=fit["work_units"],
                      refit_bounds_reason=(fit.get("bounds") or {}).get("reason"), residual_truth_start_endpoint=residual(kept),
                      endpoint_materials=[float(kept.materials[kept.regions[i.inside]]) for i in kept.interfaces],
                      true_materials=[float(d[2]+shift) for d in discs])
    except Exception as error:
        record.update(status="failed", error=f"{type(error).__name__}: {error}")
    finally:
        context.close()
    record["seconds"] = perf_counter()-started
    SC.write_json(out/"record.json", record)
    return group, sid, record["status"], round(record["seconds"], 1)


def table():
    """floors/per_row.csv: the floor's scores beside the committed fit's and the April network's."""
    from experiments.test_off_distribution_cylinders.score import score_map
    with (RUN/"causes/per_row.csv").open() as handle:
        causes = {(r["group"], r["scene"]): r for r in csv.DictReader(handle)}
    noise = {SC.scene_id(s["geometry"]): {g: v["noise_over_clean_row"] for g, v in s["groups"].items()}
             for s in SC.read_json(SC.RUN/"truth_scoring_only/scenes.json")["scenes"]}
    rows = []
    for (group, sid), cause in causes.items():
        record = SC.read_json(FOLDER/group/sid/"record.json")
        row = dict(group=group, scene=sid, discs=int(cause["discs"]), status=record["status"], fit_image_error=float(cause["image_error"]),
                   april_image_error=float(cause["april_image_error"]), loss=cause["loss"] == "True", main_cause=cause["main_cause"],
                   how_ended=cause["how_ended"], noise_share=noise[sid][group])
        row.update({k: record.get(k) for k in ("true_scene_passes_the_endpoint_rule", "refit_ok", "refit_stop", "refit_work", "residual_truth",
                                               "residual_truth_start_endpoint", "residual_returned", "committed_rule_keeps_every_true_disc",
                                               "committed_rule_keeps_the_first_true_disc", "joint_rule_keeps_every_true_disc",
                                               "joint_rule_keeps_the_first_true_disc")})
        if (FOLDER/group/sid/"prediction.npz").exists():
            with np.load(SC.RUN/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
                truth = z["relative_permittivity"].astype(float)
            row["floor_image_error"] = score_map(SC.load_map(FOLDER/group/sid/"prediction.npz"), truth)["image_error"]
            row["search_fails"] = bool(row["residual_returned"]-row["residual_truth_start_endpoint"] > row["noise_share"])
        rows.append(row)
    with (FOLDER/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--groups", nargs="*", default=list(SC.GROUPS))
    parser.add_argument("--table", action="store_true", help="only write per_row.csv from the saved records")
    args = parser.parse_args()
    if not args.table:
        jobs = [(g, p.stem) for g in args.groups for p in SC.input_files(SC.RUN, g, args.only)]
        FOLDER.mkdir(parents=True, exist_ok=True)
        with (RUN/"floors_state.jsonl").open("a") as log, ProcessPoolExecutor(max_workers=args.workers) as pool:
            log.write(json.dumps(dict(event="start", pid=os.getpid(), rows=len(jobs), workers=args.workers))+"\n")
            log.flush()
            for count, done in enumerate(pool.map(one, jobs), 1):
                print(*done, flush=True)
                log.write(json.dumps(dict(event="row", done=count, of=len(jobs), row=done))+"\n")
                log.flush()
            log.write(json.dumps(dict(event="end", rows=len(jobs)))+"\n")
    if args.table or not args.only:
        table()


if __name__ == "__main__":
    main()
