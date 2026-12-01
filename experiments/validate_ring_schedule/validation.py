"""The custodian side of activity 18: draw and seal the fresh cohort, freeze the blind outputs, score them.

`build` draws the next five qualifying zeros from index 70, makes each filled copy and the stored noise, and
writes twenty anonymous inputs. `freeze` lists the 120 maps and three call files without reading truth.
`score` runs only after that list is pushed, and stops if any frozen hash has changed.
Rules: docs/iterations/recover_multiple_interfaces/18_validate_the_revised_schedule/plan.md.
"""
import argparse
import csv
import json
import os
import secrets
import shutil
import sys
from pathlib import Path

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for folder in ("replicate_ring_recovery", "diagnose_ring_recovery", "reconstruct_a_released_ring", "score_topology_cases",
               "reconstruct_single_view", "single_view_development_baselines"):
    sys.path.insert(0, str(HERE.parent/folder))
import neutral_inputs as N  # noqa: E402
import released_ring as RR  # noqa: E402
import replication as P  # noqa: E402
import ring_diagnostic as D  # noqa: E402

RUN = ROOT/"results/multiple_interfaces/2026-12-01_validate_the_revised_schedule"
START, SCENES, FIRST_ID, NOISE = 70, 5, 1801, .05
SCHEDULES = ("original", "moves33", "nodes128")
TOPOLOGIES = ("outer_only", "outer_plus_nested")
PROVENANCE = ("activity 18 blind cohort on the native SingleTX-EISP MNIST acquisition: a released scene or a manufactured "
              "filled copy; identity sealed")
OUTCOMES = ("found", "misplaced", "missed", "kept_solid", "false_hole", "failed_selection")


def build(sealed):
    if ROOT in sealed.resolve().parents or sealed.exists() or (RUN/"release_manifest.json").exists():
        raise SystemExit("The cohort file must be new and outside the checkout, and no release may exist yet.")
    from classical_geometry import NativeOperator, mom
    archive = RR.load_archive()
    data, labels, shared = archive["data"], np.asarray(archive["params"]["label"]), N.acquisition(archive)
    sources = np.asarray(data["xy_t"], float)
    operator = NativeOperator(shared, sources)
    chosen, passed_over = P.next_rings(data["epsilon_gt"], labels, start=START, count=SCENES)
    if len(chosen) != SCENES:
        raise SystemExit(f"Only {len(chosen)} scenes pass the tests. Nothing is released.")
    scenes, fields = {}, {}
    for index in chosen:
        truth = np.asarray(data["epsilon_gt"][index], float)
        block = (data["E_s_real"][index]+1j*data["E_s_imag"][index]).astype(complex)
        control, hole, strong, value = D.fill_hole(truth)
        field = operator.predict(control-1.)[1]
        dense = mom.simulate(control, x_grid=operator.x, y_grid=operator.y, tx_xy=sources, rx_xy=shared["receivers_m"],
                             frequency_ghz=float(shared["frequency_hz"])/1e9).E_scattered
        checks = dict(truth_replay_against_release=D.relative(operator.predict(truth-1.)[1], block), copy_dense_solve=D.relative(field, dense))
        if not (checks["truth_replay_against_release"] <= 1e-4 and checks["copy_dense_solve"] <= 1e-5):
            raise ValueError(f"A forward check failed: {checks}")
        found = RR.ring(truth)
        scenes[str(index)] = dict(air_pixels=found["hole_pixels"], level_hole_pixels=int(hole.sum()), wall_pixels=int(strong.sum()),
                                  peak=found["peak"], fill_value=value, checks=checks, sensitivity_to_filling=D.misfits(field, block),
                                  copy_scattered_real=field.real.tolist(), copy_scattered_imag=field.imag.tolist())
        fields[index] = dict(ring=block, copy=field)
    order = [(index, kind, level) for index in chosen for kind in ("ring", "copy") for level in (0., NOISE)]
    secrets.SystemRandom().shuffle(order)
    observations, rows = {}, {}
    for number, (index, kind, level) in enumerate(order, FIRST_ID):
        block = fields[index][kind]
        row, noise = block[:, N.TRANSMITTER], dict(kind="none", level=0.0, note="clean field, unchanged")
        if level > 0:
            row, noise = N.noisy(block, number, level)
        observations[f"v{number}"] = dict(scene=int(index), object=kind, noise_level=level, noise=noise)
        rows[f"v{number}"] = row
    source = dict(schema="singletx-ring-validation-cohort/1", salt=secrets.token_hex(16), archive_sha256=RR.ARCHIVE_SHA256,
                  rule=dict(start=START, scenes=SCENES, label=RR.LABEL, min_hole_pixels=RR.MIN_HOLE_PIXELS, min_disc_radius_pixels=RR.MIN_DISC_RADIUS),
                  chosen=chosen, zeros_passed_over=passed_over, scenes=scenes, observations=observations)
    sealed.parent.mkdir(parents=True, exist_ok=True)
    sealed.write_text(json.dumps(source)+"\n")
    digest = D.sha_file(sealed)
    folder = RUN/"inputs"
    folder.mkdir(parents=True, exist_ok=False)
    files = {}
    for case, row in rows.items():
        np.savez(folder/f"{case}.npz", schema=N.INPUT_SCHEMA, case_id=case, dataset=PROVENANCE, release_sha256=digest,
                 transmitter_index=N.TRANSMITTER, scattered=row, time_convention="exp(-i w t)",
                 incident_convention="incident field = incident_strength * (i/4) * H0^(1)(wavenumber_per_m * distance)",
                 grid_axis_order="relative_permittivity[row, column] is at (grid_x_m[column], grid_y_m[row]); "
                                 "grid_x_m ascends, grid_y_m descends",
                 noise=json.dumps(observations[case]["noise"]), **shared)
        files[case] = dict(file=str((folder/f"{case}.npz").relative_to(ROOT)), sha256=D.sha_file(folder/f"{case}.npz"),
                           noise_level=observations[case]["noise_level"])
    manifest = dict(schema=N.INPUT_SCHEMA, kind="blind cohort: released scenes and manufactured filled copies, shuffled; identities sealed",
                    cohort_source_sha256=digest, native_relative_permittivity_range=[float(v) for v in shared["dataset_relative_permittivity_range"]],
                    fit_receivers=D.FIT.tolist(), held_back_receivers=D.HELD.tolist(), schedules=list(SCHEDULES), topologies=list(TOPOLOGIES),
                    layout="cases/<schedule>/<ID>/<topology>/prediction.npz", files=files)
    (RUN/"release_manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    worst = {k: max(s["checks"][k] for s in scenes.values()) for k in ("truth_replay_against_release", "copy_dense_solve")}
    print(f"{len(files)} inputs written\nmanifest sha256 {D.sha_file(RUN/'release_manifest.json')}\nworst checks {worst}")


def frozen_files():
    """Every file the freeze pins, with its current hash (None if missing)."""
    names = ["release_manifest.json", "method_lock.json", "endpoint_freeze.json", "method_receipts.json"]+[f"calls_{s}.json" for s in SCHEDULES]
    release = json.loads((RUN/"release_manifest.json").read_text())
    names += [f"cases/{s}/{case}/{t}/prediction.npz" for s in SCHEDULES for case in release["files"] for t in TOPOLOGIES]
    return {name: (D.sha_file(RUN/name) if (RUN/name).is_file() else None) for name in names}


def freeze():
    release = json.loads((RUN/"release_manifest.json").read_text())
    if any(D.sha_file(ROOT/f["file"]) != f["sha256"] for f in release["files"].values()):
        raise ValueError("A released input has changed.")
    receipts = json.loads((RUN/"method_receipts.json").read_text())
    files, problems = frozen_files(), []
    for key, entry in receipts["maps"].items():
        schedule, case, topology = key.split("/")
        if files.get(f"cases/{schedule}/{case}/{topology}/prediction.npz") != entry["map_sha256"]:
            problems.append(f"{key}: map hash differs from the receipts")
    for schedule, digest in receipts["calls_sha256"].items():
        if files[f"calls_{schedule}.json"] != digest:
            problems.append(f"calls_{schedule}.json differs from the receipts")
    if receipts["method_lock_sha256"] != files["method_lock.json"] or receipts["release_manifest_sha256"] != files["release_manifest.json"]:
        problems.append("the receipts name another lock or manifest")
    calls = {s: {case: c["primary"]["cavity"] for case, c in json.loads((RUN/f"calls_{s}.json").read_text())["calls"].items()} for s in SCHEDULES}
    record = dict(schema="ring-validation-freeze/1", cohort_source_sha256=release["cohort_source_sha256"], truth_read=False,
                  maps=sum(k.endswith(".npz") for k in files), missing=[k for k, v in files.items() if v is None], problems=problems,
                  yes_calls={s: sum(c.values()) for s, c in calls.items()}, files=files)
    (RUN/"freeze.json").write_text(json.dumps(record, indent=1)+"\n")
    print(f"frozen {record['maps']} map entries, {len(record['missing'])} missing, {len(problems)} problems; YES calls {record['yes_calls']}"
          f"\nfreeze sha256 {D.sha_file(RUN/'freeze.json')}")


def verdict(clean_original, clean_revised, false_original, false_revised):
    """The plan's eight-row table: false holes first, then clean scenes succeeding. Exactly one verdict."""
    better, worse, mixed = "the revision is better on this cohort", "the revision is worse on this cohort", "mixed: no verdict"
    if false_revised > false_original:
        return worse
    if false_revised == false_original == 0:
        return better if clean_revised > clean_original else worse if clean_revised < clean_original else "a tie: the longer schedule is not shown to help"
    if false_revised == false_original:
        return "a tie, with false holes in both" if clean_revised == clean_original else mixed
    return better if false_revised == 0 and clean_revised >= clean_original else mixed


def require_pushed(freeze_sha):
    path = str((RUN/"freeze.json").relative_to(ROOT))
    if (D.sha_file(RUN/"freeze.json") != freeze_sha or RR.git("ls-files", "--error-unmatch", path).returncode
            or RR.git("status", "--porcelain", "--", path).stdout.strip()):
        raise PermissionError("freeze.json is not the expected file, committed unchanged.")
    commit = RR.git("log", "-1", "--format=%H", "--", path).stdout.strip()
    RR.git("fetch", "--quiet", "origin", "organised")
    if RR.git("merge-base", "--is-ancestor", commit, "origin/organised").returncode:
        raise PermissionError("The freeze commit is not pushed.")
    return commit


def judge(call, ends, is_ring, truth, control, air, hole, strong, x, y):
    """Outcome of one call: the selected map against the truth, or an explicit failed selection."""
    chosen = ends["outer_plus_nested" if call else "outer_only"]
    if chosen is None:
        return dict(outcome="failed_selection")
    scored = RR.score_map(chosen, truth, x, y) if is_ring else D.score_control(chosen, control, air, hole, strong)
    level = scored["truth_level"]
    return dict(outcome=P.outcome(is_ring, call, bool(level.get("hole_seen")) if is_ring else False, bool(level["false_holes"]) if not is_ring else False),
                contrast_error=scored["contrast_error"], hole_iou=level.get("hole_iou"),
                air_or_filled=scored.get("mean_permittivity_in_true_hole", scored.get("mean_permittivity_in_filled_region")),
                wall=scored["mean_permittivity_in_true_wall"])


def score(freeze_sha, sealed):
    commit = require_pushed(freeze_sha)
    record = json.loads((RUN/"freeze.json").read_text())
    release = json.loads((RUN/"release_manifest.json").read_text())
    if record["problems"]:
        raise SystemExit(f"The freeze lists problems; nothing is unsealed: {record['problems']}")
    if frozen_files() != record["files"] or any(D.sha_file(ROOT/f["file"]) != f["sha256"] for f in release["files"].values()):
        raise SystemExit("A frozen file or a released input has changed since the freeze. Scoring stops.")
    target = RUN/"cohort_source.json"
    if not target.exists():
        shutil.copyfile(sealed, target)
    if D.sha_file(target) != record["cohort_source_sha256"]:
        raise ValueError("The cohort file is not the sealed one.")
    from classical_geometry import NativeOperator
    source = json.loads(target.read_text())
    archive = RR.load_archive()
    data = archive["data"]
    x, y = np.asarray(data["x_dom"], float), np.asarray(data["y_dom"], float)
    operator = NativeOperator(N.acquisition(archive), np.asarray(data["xy_t"], float))
    receipts = json.loads((RUN/"method_receipts.json").read_text())["maps"]
    rows = []
    for schedule in SCHEDULES:
        calls = json.loads((RUN/f"calls_{schedule}.json").read_text())["calls"]
        for case, observation in source["observations"].items():
            index, is_ring = observation["scene"], observation["object"] == "ring"
            truth = np.asarray(data["epsilon_gt"][index], float)
            control, hole, strong, _ = D.fill_hole(truth)
            air = RR.ring(truth)["hole"]
            with np.load(RUN/"inputs"/f"{case}.npz", allow_pickle=False) as z:
                given = z["scattered"]
            ends, replay = {}, {}
            for topology in TOPOLOGIES:
                ends[topology] = None                            # an unusable or missing endpoint stays a failure
                if receipts[f"{schedule}/{case}/{topology}"]["usable"]:
                    with np.load(RUN/"cases"/schedule/case/topology/"prediction.npz", allow_pickle=False) as z:
                        ends[topology] = np.asarray(z["relative_permittivity"], float)
                    replay[topology] = D.relative(operator.predict(ends[topology]-1.)[1][D.HELD, 0], given[D.HELD])
            c = calls[case]
            primary = c["primary"]
            row = dict(schedule=schedule, case=case, scene=index, object=observation["object"], noise_level=observation["noise_level"],
                       call=primary["cavity"], reason=primary["reason"], core=primary["core"], host=primary["host"],
                       inner_radius_m=primary["inner_equal_area_radius_m"], outer_held=primary["outer_held"], nested_held=primary["nested_held"],
                       gain=primary["gain"], gap_m=(c.get("clearance_at_64") or {}).get("distance_m"),
                       required_at_64_m=(c.get("clearance_at_64") or {}).get("required_m"),
                       required_at_fit_nodes_m=(c.get("clearance_at_fit_nodes") or {}).get("required_m"),
                       pixel_replay_outer=replay.get("outer_only"), pixel_replay_nested=replay.get("outer_plus_nested"),
                       **judge(primary["cavity"], ends, is_ring, truth, control, air, hole, strong, x, y))
            for topology in TOPOLOGIES:
                r = receipts[f"{schedule}/{case}/{topology}"]
                row.update({f"{topology}_{k}": r[k] for k in ("usable", "stop_reason", "accepted_moves", "work_units", "fit_seconds", "geometry_refusals", "stage_reasons")})
                other = judge(topology == "outer_plus_nested", ends, is_ring, truth, control, air, hole, strong, x, y)
                row[f"contrast_error_{topology}"] = other.get("contrast_error")
                if topology == "outer_plus_nested":
                    row["nested_map_hole_iou"] = other.get("hole_iou")
            if "at_fit_resolution" in c:                           # the secondary reading of the 128-node endpoints
                second = judge(c["at_fit_resolution"]["cavity"], ends, is_ring, truth, control, air, hole, strong, x, y)
                row.update(call_at_fit_resolution=c["at_fit_resolution"]["cavity"], reason_at_fit_resolution=c["at_fit_resolution"]["reason"],
                           outcome_at_fit_resolution=second["outcome"], hole_iou_at_fit_resolution=second.get("hole_iou"),
                           outer_held_at_256=c["held_back_at_256_nodes"]["outer_only"], nested_held_at_256=c["held_back_at_256_nodes"]["outer_plus_nested"])
            rows.append(row)

    def tally(schedule, key):
        result = {}
        for level in (0., NOISE):
            group = [r for r in rows if r["schedule"] == schedule and r["noise_level"] == level]
            scenes = {}
            for index in source["chosen"]:
                pair = {r["object"]: r[key] for r in group if r["scene"] == index}
                scenes[str(index)] = dict(ring=pair["ring"], copy=pair["copy"], success=pair["ring"] == "found" and pair["copy"] == "kept_solid")
            result[str(level)] = dict(scenes_succeeding=sum(s["success"] for s in scenes.values()), scenes=scenes,
                                      **{name: sum(r[key] == name for r in group) for name in OUTCOMES})
        return result

    summary = dict(schema="ring-validation-scores/1", freeze_sha256=freeze_sha, freeze_commit=commit, chosen=source["chosen"],
                   zeros_passed_over=source["zeros_passed_over"],
                   scene_facts={k: {f: v for f, v in s.items() if not f.startswith("copy_scattered")} for k, s in source["scenes"].items()},
                   primary={s: tally(s, "outcome") for s in ("original", "moves33")},
                   secondary_nodes128=dict(clearance_at_64=tally("nodes128", "outcome"), clearance_at_fit_resolution=tally("nodes128", "outcome_at_fit_resolution")))
    clean = {s: summary["primary"][s]["0.0"]["scenes_succeeding"] for s in ("original", "moves33")}
    false = {s: sum(summary["primary"][s][level]["false_hole"] for level in ("0.0", str(NOISE))) for s in ("original", "moves33")}
    summary["primary_counts"] = dict(clean_scenes_succeeding=clean, false_holes_both_conditions=false)
    summary["primary_verdict"] = verdict(clean["original"], clean["moves33"], false["original"], false["moves33"])
    summary["bar_met"] = {s: clean[s] >= 4 and false[s] == 0 for s in clean}
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print("chosen", source["chosen"], "passed over", source["zeros_passed_over"])
    print("PRIMARY", summary["primary_verdict"], "| clean scenes", clean, "| false holes", false, "| bar met", summary["bar_met"])
    for s in ("original", "moves33"):
        for level, t in summary["primary"][s].items():
            print(" ", s, level, t["scenes_succeeding"], {k: (v["ring"], v["copy"]) for k, v in t["scenes"].items()})
    for name, t in summary["secondary_nodes128"].items():
        for level, v in t.items():
            print("  nodes128", name, level, v["scenes_succeeding"], {k: (w["ring"], w["copy"]) for k, w in v["scenes"].items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build").add_argument("--sealed", type=Path, required=True)
    commands.add_parser("freeze")
    two = commands.add_parser("score")
    two.add_argument("--freeze-sha256", required=True)
    two.add_argument("--sealed", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "build":
        build(args.sealed)
    elif args.command == "freeze":
        freeze()
    else:
        score(args.freeze_sha256, args.sealed)
