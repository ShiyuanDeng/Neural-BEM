"""The custodian side of activity 19: draw and seal the cohort, freeze the blind outputs, score the paired comparison.

Rules: docs/iterations/recover_multiple_interfaces/19_test_the_fine_mesh/plan.md.
"""
import argparse
import csv
import json
import shutil
from math import comb
from pathlib import Path

import numpy as np

from experiments.test_fine_mesh.fine_mesh import ARMS, DECISION, RUN
from experiments.validate_ring_schedule import validation as V

ROOT = Path(__file__).resolve().parents[2]
PRIOR = (3, 10, 13, 25, 28, 55, 69, 71, 101, 126, 136, 148, 157)      # earlier cohorts and their passed-over zeros
LEVELS = (0., V.NOISE)


def configure():
    V.RUN, V.SCHEDULES, V.START, V.SCENES, V.FIRST_ID = RUN, ARMS, 158, 10, 1901
    V.PROVENANCE = ("activity 19 blind cohort on the native SingleTX-EISP MNIST acquisition: a released scene or a manufactured "
                    "filled copy; identity sealed")


def build(sealed):
    archive = V.RR.load_archive()
    chosen, _ = V.P.next_rings(archive["data"]["epsilon_gt"], np.asarray(archive["params"]["label"]), start=V.START, count=V.SCENES)
    del archive
    if len(chosen) != V.SCENES or min(chosen) <= max(PRIOR) or set(chosen) & set(PRIOR):
        raise SystemExit("The cohort is not ten fresh scenes disjoint from the earlier cohorts. Nothing is released.")
    V.build(sealed)                                               # the same rule again; it writes the sealed file, the inputs and the manifest
    manifest = json.loads((RUN/"release_manifest.json").read_text())
    manifest.update(disjoint_from_prior_cohorts=True, prior_cohort_indices_excluded=list(PRIOR), first_index_scanned=V.START)
    (RUN/"release_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print("disjoint from the earlier cohorts: checked\nmanifest sha256", V.D.sha_file(RUN/"release_manifest.json"))


def freeze():
    """The activity 18 freeze, with the YES counts taken from the call that decides for each arm."""
    V.freeze()
    record = json.loads((RUN/"freeze.json").read_text())
    calls = {arm: json.loads((RUN/f"calls_{arm}.json").read_text())["calls"] for arm in ARMS}
    record["yes_calls_with_clearance_at_64"] = record.pop("yes_calls")
    record["yes_calls_deciding"] = {arm: sum(c[DECISION[arm]]["cavity"] for c in calls[arm].values()) for arm in ARMS}
    record["deciding_call"] = DECISION
    (RUN/"freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    print("deciding YES calls", record["yes_calls_deciding"], "\nfreeze sha256", V.D.sha_file(RUN/"freeze.json"))


def sign_test(gains, losses):
    """Two-sided exact sign test on the discordant scenes."""
    n, k = gains+losses, min(gains, losses)
    return 1. if n == 0 else min(1., 2*sum(comb(n, i) for i in range(k+1))/2**n)


def verdict(clean, noisy, spurious):
    """The plan's seven rows, tried in order."""
    if spurious["nodes128"] > spurious["original"]:
        return 1, "not supported: the fine mesh draws holes that are not there; keep the original"
    if spurious["nodes128"] > 0:
        return 2, "the zero-spurious-hole target is not met; no improvement is claimed; keep the original"
    if clean["gains"] < clean["losses"]:
        return 3, "the fine mesh is worse on this cohort; keep the original"
    if clean["gains"] == clean["losses"]:
        return 4, "a tie; keep the original, which costs less"
    if noisy["gains"] < noisy["losses"]:
        return 5, "mixed: the noisy rows do not confirm it; keep the original"
    if clean["exact_two_sided_p"] > .05:
        return 6, "an observed improvement on these ten scenes; not evidence for a wider advantage"
    return 7, "an improvement on these ten scenes, with exact paired evidence against equal success of the two arms on this pairing"


def score(freeze_sha, sealed):
    commit = V.require_pushed(freeze_sha)
    record = json.loads((RUN/"freeze.json").read_text())
    release = json.loads((RUN/"release_manifest.json").read_text())
    if record["problems"]:
        raise SystemExit(f"The freeze lists problems; nothing is unsealed: {record['problems']}")
    if V.frozen_files() != record["files"] or any(V.D.sha_file(ROOT/f["file"]) != f["sha256"] for f in release["files"].values()):
        raise SystemExit("A frozen file or a released input has changed since the freeze. Scoring stops.")
    target = RUN/"cohort_source.json"
    if not target.exists():
        shutil.copyfile(sealed, target)
    if V.D.sha_file(target) != record["cohort_source_sha256"]:
        raise ValueError("The cohort file is not the sealed one.")
    from classical_geometry import NativeOperator
    source = json.loads(target.read_text())
    archive = V.RR.load_archive()
    data = archive["data"]
    x, y = np.asarray(data["x_dom"], float), np.asarray(data["y_dom"], float)
    operator = NativeOperator(V.N.acquisition(archive), np.asarray(data["xy_t"], float))
    receipts = json.loads((RUN/"method_receipts.json").read_text())
    rows = []
    for arm in ARMS:
        calls = json.loads((RUN/f"calls_{arm}.json").read_text())["calls"]
        for case, observation in source["observations"].items():
            index, is_ring = observation["scene"], observation["object"] == "ring"
            truth = np.asarray(data["epsilon_gt"][index], float)
            control, hole, strong, _ = V.D.fill_hole(truth)
            air = V.RR.ring(truth)["hole"]
            with np.load(RUN/"inputs"/f"{case}.npz", allow_pickle=False) as z:
                given = z["scattered"]
            ends, replay = {}, {}
            for topology in V.TOPOLOGIES:
                ends[topology] = None                            # an unusable or missing endpoint stays a failure
                if receipts["maps"][f"{arm}/{case}/{topology}"]["usable"]:
                    with np.load(RUN/"cases"/arm/case/topology/"prediction.npz", allow_pickle=False) as z:
                        ends[topology] = np.asarray(z["relative_permittivity"], float)
                    replay[topology] = V.D.relative(operator.predict(ends[topology]-1.)[1][V.D.HELD, 0], given[V.D.HELD])
            c = calls[case]
            decided = c[DECISION[arm]]
            args = (ends, is_ring, truth, control, air, hole, strong, x, y)
            row = dict(arm=arm, case=case, scene=index, object=observation["object"], noise_level=observation["noise_level"],
                       call=decided["cavity"], reason=decided["reason"], core=decided["core"], host=decided["host"],
                       inner_radius_m=decided["inner_equal_area_radius_m"], outer_held=decided["outer_held"], nested_held=decided["nested_held"],
                       gain=decided["gain"], gap_m=(c.get("clearance_at_64") or {}).get("distance_m"),
                       required_at_64_m=(c.get("clearance_at_64") or {}).get("required_m"),
                       required_at_fit_nodes_m=(c.get("clearance_at_fit_nodes") or {}).get("required_m"),
                       pixel_replay_outer=replay.get("outer_only"), pixel_replay_nested=replay.get("outer_plus_nested"), **V.judge(decided["cavity"], *args))
            for topology in V.TOPOLOGIES:
                r = receipts["maps"][f"{arm}/{case}/{topology}"]
                row.update({f"{topology}_{k}": r[k] for k in ("usable", "stop_reason", "accepted_moves", "work_units", "fit_seconds", "geometry_refusals", "stage_reasons")})
                other = V.judge(topology == "outer_plus_nested", *args)
                row[f"contrast_error_{topology}"] = other.get("contrast_error")
                if topology == "outer_plus_nested":
                    row["nested_map_hole_iou"] = other.get("hole_iou")
            if arm == "nodes128":                                 # context only: the same endpoints with clearance at 64 nodes
                row.update(call_with_clearance_at_64=c["primary"]["cavity"], outcome_with_clearance_at_64=V.judge(c["primary"]["cavity"], *args)["outcome"],
                           outer_held_at_256=c["held_back_at_256_nodes"]["outer_only"], nested_held_at_256=c["held_back_at_256_nodes"]["outer_plus_nested"])
            rows.append(row)
    scenes, paired = {}, {}
    for level in LEVELS:
        success = {arm: {} for arm in ARMS}
        for arm in ARMS:
            for index in source["chosen"]:
                pair = {r["object"]: r["outcome"] for r in rows if r["arm"] == arm and r["noise_level"] == level and r["scene"] == index}
                success[arm][index] = dict(ring=pair["ring"], copy=pair["copy"], success=pair["ring"] == "found" and pair["copy"] == "kept_solid")
        scenes[str(level)] = {arm: {str(k): v for k, v in success[arm].items()} for arm in ARMS}
        groups = dict(gains=[i for i in source["chosen"] if success["nodes128"][i]["success"] and not success["original"][i]["success"]],
                      losses=[i for i in source["chosen"] if success["original"][i]["success"] and not success["nodes128"][i]["success"]],
                      both=[i for i in source["chosen"] if success["original"][i]["success"] and success["nodes128"][i]["success"]],
                      neither=[i for i in source["chosen"] if not success["original"][i]["success"] and not success["nodes128"][i]["success"]])
        paired[str(level)] = dict(scenes=groups, gains=len(groups["gains"]), losses=len(groups["losses"]),
                                  succeeding={arm: sum(v["success"] for v in success[arm].values()) for arm in ARMS},
                                  exact_two_sided_p=sign_test(len(groups["gains"]), len(groups["losses"])),
                                  outcomes={arm: {name: sum(r["outcome"] == name for r in rows if r["arm"] == arm and r["noise_level"] == level)
                                                  for name in V.OUTCOMES} for arm in ARMS},
                                  mean_contrast_error={arm: dict(selected=float(np.mean([r["contrast_error"] for r in rows if r["arm"] == arm and r["noise_level"] == level and r["outcome"] != "failed_selection"])),
                                                                 always_outer=float(np.mean([r["contrast_error_outer_only"] for r in rows if r["arm"] == arm and r["noise_level"] == level and r["contrast_error_outer_only"] is not None])))
                                                       for arm in ARMS})
    spurious = {arm: sum(r["outcome"] == "false_hole" for r in rows if r["arm"] == arm) for arm in ARMS}
    number, text = verdict(paired["0.0"], paired[str(V.NOISE)], spurious)
    costs = {}
    for arm in ARMS:
        fits = [v for k, v in receipts["maps"].items() if k.startswith(arm+"/")]
        training = [json.loads((RUN/"cases"/k/"result.json").read_text()).get("training_replay", {}).get("wall_seconds", 0.) for k in receipts["maps"] if k.startswith(arm+"/")]
        costs[arm] = dict(fits=len(fits), usable=sum(bool(f["usable"]) for f in fits), work_units=sum(f["work_units"] or 0 for f in fits),
                          fit_seconds=sum(f["fit_seconds"] or 0. for f in fits), fits_at_work_cap=sum(f["stop_reason"] == "TRIAL_SOLVE_CAP" for f in fits),
                          fits_at_move_limit_in_a_stage=sum("maximum_iterations" in (f["stage_reasons"] or []) for f in fits),
                          training_replay_seconds=float(sum(training)), call_stage=receipts["call_stage"][arm])
    costs["fit_time_ratio_fine_to_original"] = costs["nodes128"]["fit_seconds"]/costs["original"]["fit_seconds"]
    summary = dict(schema="fine-mesh-scores/1", freeze_sha256=freeze_sha, freeze_commit=commit, chosen=source["chosen"], zeros_passed_over=source["zeros_passed_over"],
                   scene_facts={k: {f: v for f, v in s.items() if not f.startswith("copy_scattered")} for k, s in source["scenes"].items()},
                   scenes=scenes, paired=paired, spurious_holes_both_conditions=spurious, verdict_row=number, verdict=text, costs=costs)
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print("chosen", source["chosen"], "passed over", source["zeros_passed_over"])
    print(f"VERDICT row {number}: {text}")
    for level, p in paired.items():
        print(" ", level, "succeeding", p["succeeding"], "gains", p["scenes"]["gains"], "losses", p["scenes"]["losses"], "exact p", round(p["exact_two_sided_p"], 4))
    print("  spurious holes", spurious, "| fit seconds", {a: round(costs[a]["fit_seconds"], 1) for a in ARMS}, "ratio", round(costs["fit_time_ratio_fine_to_original"], 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build").add_argument("--sealed", type=Path, required=True)
    commands.add_parser("freeze")
    two = commands.add_parser("score")
    two.add_argument("--freeze-sha256", required=True)
    two.add_argument("--sealed", type=Path, required=True)
    args = parser.parse_args()
    configure()
    if args.command == "build":
        build(args.sealed)
    elif args.command == "freeze":
        freeze()
    else:
        score(args.freeze_sha256, args.sealed)
