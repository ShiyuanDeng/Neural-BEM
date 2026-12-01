"""Activity 24: fit the two curves of the nested model with the materials known, on the ten open activity 19 rings.

Arm `fixed` (A): core at air and host at the scene's true wall value, both fixed; only the two curves move.
Arm `started` (B): the same two values as the start, both materials free in [1, 2.5] as in activity 19.
Everything else is the activity 19 original nested fit: the same caller, schedule, receivers, move limits, work cap
and centred start circles. The baseline is the frozen activity 19 free nested fit, read and not rerun.
A diagnostic of the optimiser on open scenes: truth only sets the materials. It is not a method.
Rules: docs/iterations/recover_multiple_interfaces/24_fit_curves_with_known_materials/plan.md.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/"results/multiple_interfaces/2026-12-01_test_the_fine_mesh"
RUN = ROOT/"results/multiple_interfaces/2026-12-01_fit_curves_with_known_materials"
ARMS = ("fixed", "started")
AIR, NODES, TIE, CEILING = 1., 64, .01, 1.15
sys.path.insert(0, str(ROOT/"experiments/reconstruct_a_released_ring"))


def rings():
    """The twenty ring observations of activity 19, by case: scene and noise level. Filled copies are left out."""
    cohort = json.loads((SOURCE/"cohort_source.json").read_text())["observations"]
    chosen = {case: o for case, o in cohort.items() if o["object"] == "ring"}
    return dict(sorted(chosen.items(), key=lambda kv: (kv[1]["scene"], kv[1]["noise_level"])))


def materials():
    """The wall value of each scene, once, from the truth: the mean permittivity over the scorer's wall pixels."""
    import released_ring as RR
    data = RR.load_archive()["data"]
    scenes = sorted({o["scene"] for o in rings().values()})
    walls = {}
    for index in scenes:
        truth = np.asarray(data["epsilon_gt"][index], float)
        strong = RR.wall(truth)
        walls[str(index)] = dict(host=float(truth[strong].mean()), peak=float(truth.max()), wall_pixels=int(strong.sum()))
    record = dict(schema="known-materials/1", core=AIR,
                  host_definition="mean relative permittivity of the true map over its wall pixels, those at or above half the peak "
                                  "contrast (released_ring.wall, the activity 19 scorer's wall mask; its truth_mean_permittivity_in_wall)",
                  scenes=walls)
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/"materials.json").write_text(json.dumps(record, indent=1)+"\n")
    for index, w in walls.items():
        print(f"scene {index}: host {w['host']:.4f} (peak {w['peak']:.3f}, {w['wall_pixels']} wall pixels)")


def one(arm, case, output):
    """One nested fit through the pinned activity 15 caller, with the start materials set and, for `fixed`, none free."""
    from bem_inverse import fit_regions
    from experiments.diagnose_ring_recovery import fit_hypothesis as FH
    scene_index = rings()[case]["scene"]
    host = json.loads((RUN/"materials.json").read_text())["scenes"][str(scene_index)]["host"]
    pinned = FH.initial_scene

    def initial(hypothesis, box, background, interval):           # the same centred circles; only the two start values change
        scene = pinned(hypothesis, box, background, interval)
        return replace(scene, materials={**scene.materials, "host": host, "core": AIR})

    used = {}

    def fit(**settings):
        if arm == "fixed":
            settings["free_materials"] = ()
        used["free_materials"] = list(settings["free_materials"])
        return fit_regions(**settings)

    FH.initial_scene, FH.fit_regions = initial, fit
    entry = json.loads((SOURCE/"release_manifest.json").read_text())["files"][case]
    try:
        FH.run(SOURCE/"inputs"/f"{case}.npz", entry["sha256"], "nested", output)
    finally:
        receipt = json.loads((output/"result.json").read_text())
        receipt["activity24"] = dict(arm=arm, scene=scene_index, start_host=host, start_core=AIR, free_materials_used=used.get("free_materials"),
                                     note="settings and settings_sha256 above are the pinned caller's request. For arm fixed the wrapper "
                                          "passed free_materials=() to fit_regions; trajectory/configuration.json records what the fit used.")
        if arm == "fixed":
            receipt["endpoint_at_material_bound"] = {}
        (output/"result.json").write_text(json.dumps(receipt, indent=1)+"\n")


def launch(job):
    arm, case = job
    output = RUN/"cases"/arm/case
    if output.exists():
        return dict(arm=arm, case=case, returncode=None, note="exists; not rerun")
    output.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH="solvers:.", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", BLIS_NUM_THREADS="1")
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run([sys.executable, "-B", "-m", "experiments.fit_curves_with_known_materials.known_materials", "one",
                           "--arm", arm, "--case", case, "--output", str(output)], cwd=ROOT, env=env, capture_output=True, text=True)
    return dict(arm=arm, case=case, returncode=done.returncode, started_utc=started,
                finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), stderr=done.stderr[-1500:])


def fit_all(workers):
    jobs = [(arm, case) for arm in ARMS for case in rings()]
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch, jobs))
    (RUN/"launch.json").write_text(json.dumps(records, indent=1)+"\n")
    print(f"{len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def compare(value, baseline):
    """Training misfit of an arm against the baseline: lower, tie or higher, with the tie band fixed in the plan."""
    if value is None or baseline is None:
        return "failed"
    return "lower" if value <= baseline-TIE else "higher" if value >= baseline+TIE else "tie"


def score():
    import released_ring as RR
    from bem_inverse import RegionScene
    from experiments.reconstruct_single_view.run import read_observation
    from experiments.revise_ring_schedule.evaluate import held_back
    data = RR.load_archive()["data"]
    x, y = np.asarray(data["x_dom"], float), np.asarray(data["y_dom"], float)
    walls = json.loads((RUN/"materials.json").read_text())["scenes"]
    calls = json.loads((SOURCE/"calls_original.json").read_text())["calls"]
    with (SOURCE/"scores/per_observation.csv").open() as handle:
        frozen = {r["case"]: r for r in csv.DictReader(handle) if r["arm"] == "original"}
    rows = []
    for case, observation in rings().items():
        index = observation["scene"]
        truth = np.asarray(data["epsilon_gt"][index], float)
        with np.load(SOURCE/"inputs"/f"{case}.npz", allow_pickle=False) as archive:
            _, native, _, _, _, _ = read_observation(archive)
        folders = dict(baseline=SOURCE/"cases/original"/case/"outer_plus_nested", fixed=RUN/"cases/fixed"/case, started=RUN/"cases/started"/case)
        row = dict(case=case, scene=index, noise_level=observation["noise_level"], true_wall=walls[str(index)]["host"],
                   outer_only_held=calls[case]["primary"]["outer_held"])
        for arm, folder in folders.items():
            try:
                result = json.loads((folder/"result.json").read_text())
                usable = result.get("status") == "completed" or (result.get("status") == "budget_stopped" and result.get("accepted_moves", 0) > 0)
                scene = RegionScene.from_record(result["scene"])
                with np.load(folder/"prediction.npz", allow_pickle=False) as z:
                    image = np.asarray(z["relative_permittivity"], float)
            except Exception as error:                  # a failed fit stays a failure in the table
                row[f"{arm}_failure"] = f"{type(error).__name__}: {error}"
                continue
            scored = RR.score_map(image, truth, x, y)
            level = scored["truth_level"]
            held = held_back(scene, native, NODES)
            row.update({f"{arm}_usable": usable, f"{arm}_status": result.get("status"), f"{arm}_stop_reason": result.get("stop_reason"),
                        f"{arm}_train": result["training_replay"]["relative_residual"], f"{arm}_held": held,
                        f"{arm}_gain": row["outer_only_held"]-held, f"{arm}_hole_iou": level["hole_iou"], f"{arm}_hole_seen": bool(level["hole_seen"]),
                        f"{arm}_false_holes": len(level["false_holes"]) if isinstance(level["false_holes"], list) else level["false_holes"],
                        f"{arm}_contrast_error": scored["contrast_error"], f"{arm}_host": scene.materials["host"], f"{arm}_core": scene.materials["core"],
                        f"{arm}_moves": result.get("accepted_moves"), f"{arm}_geometry_refusals": result.get("geometry_refusals"),
                        f"{arm}_work_units": (result.get("fit_work") or {}).get("work_units"), f"{arm}_fit_seconds": (result.get("fit_work") or {}).get("seconds"),
                        f"{arm}_stage_reasons": "|".join(s["reason"] for s in result.get("stages", []))})
        base = frozen[case]                             # the baseline replays must reproduce activity 19's frozen numbers
        row["baseline_reproduced"] = bool(abs(row["baseline_held"]-float(base["nested_held"])) <= 1e-9
                                          and abs(row["baseline_hole_iou"]-float(base["nested_map_hole_iou"])) <= 1e-12
                                          and abs(row["baseline_contrast_error"]-float(base["contrast_error_outer_plus_nested"])) <= 1e-12)
        for arm in ("fixed", "started"):
            row[f"{arm}_train_vs_baseline"] = compare(row.get(f"{arm}_train"), row.get("baseline_train"))
            row[f"{arm}_held_vs_baseline"] = compare(row.get(f"{arm}_held"), row.get("baseline_held"))
        row["started_train_vs_fixed"] = compare(row.get("started_train"), row.get("fixed_train"))
        rows.append(row)
        print(f"{case} s{index} n{observation['noise_level']:<4} train base {row['baseline_train']:.3f} A {row.get('fixed_train', float('nan')):.3f} "
              f"B {row.get('started_train', float('nan')):.3f} | held {row['baseline_held']:.3f} {row.get('fixed_held', float('nan')):.3f} "
              f"{row.get('started_held', float('nan')):.3f} | iou {row['baseline_hole_iou']:.2f} {row.get('fixed_hole_iou', float('nan')):.2f} "
              f"{row.get('started_hole_iou', float('nan')):.2f} | B core {row.get('started_core', float('nan')):.3f} host {row.get('started_host', float('nan')):.3f}")
    with (RUN/"per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(schema="known-materials-scores/1", tie_band=TIE, all_baselines_reproduced=all(r["baseline_reproduced"] for r in rows))
    for level in (0., .05):
        group = [r for r in rows if r["noise_level"] == level]
        table = {}
        for arm in ("fixed", "started"):
            table[arm] = dict(train_vs_baseline={k: sum(r[f"{arm}_train_vs_baseline"] == k for r in group) for k in ("lower", "tie", "higher", "failed")},
                              held_vs_baseline={k: sum(r[f"{arm}_held_vs_baseline"] == k for r in group) for k in ("lower", "tie", "higher", "failed")},
                              holes_seen=sum(bool(r.get(f"{arm}_hole_seen")) for r in group),
                              lower_train_and_hole_seen=sum(r[f"{arm}_train_vs_baseline"] == "lower" and bool(r.get(f"{arm}_hole_seen")) for r in group),
                              hole_seen_and_higher_train=sum(r[f"{arm}_train_vs_baseline"] == "higher" and bool(r.get(f"{arm}_hole_seen")) for r in group),
                              mean_train=float(np.mean([r[f"{arm}_train"] for r in group if f"{arm}_train" in r])),
                              mean_held=float(np.mean([r[f"{arm}_held"] for r in group if f"{arm}_held" in r])),
                              mean_hole_iou=float(np.mean([r[f"{arm}_hole_iou"] for r in group if f"{arm}_hole_iou" in r])),
                              mean_contrast_error=float(np.mean([r[f"{arm}_contrast_error"] for r in group if f"{arm}_contrast_error" in r])))
        table["baseline"] = dict(holes_seen=sum(r["baseline_hole_seen"] for r in group), mean_train=float(np.mean([r["baseline_train"] for r in group])),
                                 mean_held=float(np.mean([r["baseline_held"] for r in group])),
                                 mean_hole_iou=float(np.mean([r["baseline_hole_iou"] for r in group])),
                                 mean_contrast_error=float(np.mean([r["baseline_contrast_error"] for r in group])),
                                 cores_at_or_below_ceiling=sum(r["baseline_core"] <= CEILING for r in group))
        table["started"]["cores_at_or_below_ceiling"] = sum(r.get("started_core", 9.) <= CEILING for r in group)
        table["started"]["train_vs_fixed"] = {k: sum(r["started_train_vs_fixed"] == k for r in group) for k in ("lower", "tie", "higher", "failed")}
        summary[str(level)] = table
    (RUN/"summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps(summary, indent=1))


def stalls():
    """Added after the run, no solves: from each saved move history, how each fit ended and how much its last three
    accepted moves still lowered the training misfit. Tells a fit that had stopped improving from one cut short."""
    rows = []
    for case, observation in rings().items():
        folders = dict(baseline=SOURCE/"cases/original"/case/"outer_plus_nested", fixed=RUN/"cases/fixed"/case, started=RUN/"cases/started"/case)
        for arm, folder in folders.items():
            history = json.loads((folder/"trajectory/accepted.json").read_text())
            moves = [history[0]]+[m for m in history if m["status"] == "accepted"]
            path = [m["relative_residuals"][0] for m in moves]
            early = moves[min(3, len(moves)-1)]["scene"]["materials"]          # the materials after three accepted warm-up moves
            stages = [s["reason"] for s in json.loads((folder/"result.json").read_text()).get("stages", [])]
            rows.append(dict(case=case, scene=observation["scene"], noise_level=observation["noise_level"], arm=arm, accepted_moves=len(path)-1,
                             stage_reasons="|".join(stages), start_train=path[0], final_train=path[-1],
                             drop_over_last_three_moves=path[-4]-path[-1] if len(path) >= 4 else None,
                             final_stage_without_decrease=bool(stages and stages[-1] == "no_decreasing_step"),
                             host_after_three_moves=early["host"], core_after_three_moves=early["core"]))
    with (RUN/"stall_check.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        if r["arm"] == "baseline":
            drop = r["drop_over_last_three_moves"]
            print(f"s{r['scene']} n{r['noise_level']:<4} free fit: {r['stage_reasons']:<38s} final {r['final_train']:.4f} "
                  f"last-three drop {'-' if drop is None else f'{drop:.4f}'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("materials")
    single = commands.add_parser("one")
    single.add_argument("--arm", required=True, choices=ARMS)
    single.add_argument("--case", required=True)
    single.add_argument("--output", required=True, type=Path)
    commands.add_parser("fit").add_argument("--workers", type=int, default=4)
    commands.add_parser("score")
    commands.add_parser("stalls")
    args = parser.parse_args()
    if args.command == "materials":
        materials()
    elif args.command == "one":
        one(args.arm, args.case, args.output)
    elif args.command == "fit":
        fit_all(args.workers)
    elif args.command == "score":
        score()
    else:
        stalls()
