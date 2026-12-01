"""Activity 27: the nested fit with the core held at air, from the activity 19 centred circles.

The same four steps as activity 26 (host alone, band-1 curves, host alone, band-2 curves, one budget of 160 work units),
started from the centred circles of activity 19 instead of a seed on the fitted solid. The cavity call is the pinned
activity 16 rule, unchanged: with the core at air its two core tests pass by construction, so the held-back gain and the
0.10 m radius decide. The fit and the call read no truth. `score` does.
Rules: docs/iterations/recover_multiple_interfaces/27_test_the_air_core_fit/plan.md. Nothing under solvers/ is changed.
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
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

ROOT, SOURCE = S.ROOT, S.SOURCE
RUN = ROOT/"results/multiple_interfaces/2026-12-01_test_the_air_core_fit"
FROZEN = dict(clean=6, noisy=5, copy_holes=0)      # the free two-fit rule of activity 19 on the same rows


def start(box):
    """The activity 19 nested start, core at air: centred circles of 0.50 and 0.25 m, host 1.75."""
    from experiments.diagnose_ring_recovery.fit_hypothesis import initial_scene
    scene = initial_scene("nested", box, S.AIR, S.BOUNDS)
    return replace(scene, materials={**scene.materials, "core": S.AIR})


def one(case, output):
    """One row: host, band-1 curves, host, band-2 curves from the centred circles, within one work budget."""
    from bem_inverse.io import digest, portable, write
    from bem_inverse.single_view import rasterize_scene
    from experiments.diagnose_ring_recovery.fit_hypothesis import training_replay
    output.mkdir(parents=True, exist_ok=False)
    started = perf_counter()
    receipt = dict(hypothesis="air_core", case_id=case, solver="nodal_kress", geometry_update="slider", status="failed", cpu_threads=1,
                   source_commit=S.commit(), max_work=S.MAX_WORK, max_total_accepted_curve_moves=2*S.MOVES, steps=[])
    try:
        given = S.load(case)
        receipt.update(input_sha256=given["input_sha256"], training_rows=S.TRAIN.tolist())
        scene = start(given["box"])
        receipt["initial_scene"] = scene.to_record()
        recipe = dict(initial=scene.to_record(), training_rows=S.TRAIN.tolist(), steps=S.STEPS, nodes=S.NODES, band=S.BAND, moves=S.MOVES,
                      max_work=S.MAX_WORK, host_moves=S.HOST_MOVES, host_work=S.HOST_WORK, bounds=S.BOUNDS, core=S.AIR, cpu_threads=1)
        receipt["settings_sha256"] = hashlib.sha256(json.dumps(portable(recipe), sort_keys=True).encode()).hexdigest()
        status, used = "completed", 0
        for name in S.STEPS:
            if S.MAX_WORK-used < 1:
                receipt["steps"].append(dict(step=name, stop_reason="not_run", detail="the work budget was spent"))
                status = "budget_stopped"
                continue
            scene, record, state = S.step(name, scene, given["train"], given["box"], S.MAX_WORK-used, output/name)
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
        image = rasterize_scene(scene, given["x"], given["y"], S.AIR)
        metadata = dict(input_sha256=given["input_sha256"], stop_reason=receipt["stop_reason"], settings_sha256=receipt["settings_sha256"],
                        endpoint_kind=receipt["endpoint_kind"], work=used, cpu_threads=1, gpu=False,
                        peak_memory_gib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/2**20,
                        notes="The air-core fit's ledger only. The saved outer-only fit is counted in the report.")
        temporary = output/"prediction.tmp.npz"
        np.savez_compressed(temporary, schema="singletx-reconstruction/1", method="fit_regions_air_core", method_commit=receipt["source_commit"],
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
    done = subprocess.run([sys.executable, "-B", "-m", "experiments.test_air_core_fit.air_core_fit", "one", "--case", case, "--output", str(output)],
                          cwd=ROOT, env=env, capture_output=True, text=True)
    return dict(case=case, returncode=done.returncode, started_utc=started, finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                stderr=done.stderr[-1500:])


def fit_all(workers):
    """One fit per row, once each."""
    jobs = list(S.observations())
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch, jobs))
    (RUN/"launch.json").write_text(json.dumps(dict(source_commit=S.commit(), fits=records), indent=1)+"\n")
    print(f"{len(records)} fits, {sum(r['returncode'] == 0 for r in records)} returned 0, {sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def calls():
    """The pinned cavity rule on the saved outer-only endpoint and the air-core endpoint. No truth is read."""
    from experiments.replicate_ring_recovery.cavity_call import make_call
    from experiments.revise_ring_schedule.evaluate import endpoint
    frozen = json.loads((SOURCE/"calls_original.json").read_text())["calls"]
    record = {}
    for case in S.observations():
        native = S.load(case)["native"]
        outer = endpoint(SOURCE/"cases/original"/case/"outer_only", native, S.NODES)
        if not outer["usable"] or abs(outer["held_back_relative_residual"]-frozen[case]["primary"]["outer_held"]) > 1e-9:
            raise SystemExit(f"{case}: the saved outer-only endpoint does not reproduce its frozen held-back misfit.")
        nested = endpoint(RUN/"cases"/case, native, S.NODES)
        call = make_call(outer, nested)
        record[case] = dict(call=S.plain(call), nested=S.plain({k: v for k, v in nested.items() if k != "scene"}),
                            outer_only_map=str((SOURCE/"cases/original"/case/"outer_only/prediction.npz").relative_to(ROOT)),
                            frozen_two_fit_call=frozen[case]["primary"]["cavity"])
        print(case, call["signed_call"], call["reason"])
    (RUN/"calls.json").write_text(json.dumps(dict(schema="air-core-calls/1", rule="experiments/replicate_ring_recovery/cavity_call.py, unchanged; "
                                                  "core fixed at 1, so its two core tests pass by construction", source_commit=S.commit(), calls=record),
                                             indent=1)+"\n")


def outcome(image, is_ring, call, truth, grid_x, grid_y):
    """The activity 19 scorer for one selected map: the outcome and the numbers reported with it."""
    import released_ring as RR
    import replication as P
    import ring_diagnostic as D
    scored = RR.score_map(image, truth["truth"], grid_x, grid_y) if is_ring else D.score_control(image, truth["control"], truth["air"], truth["hole"],
                                                                                                truth["strong"])
    level = scored["truth_level"]
    return dict(outcome=P.outcome(is_ring, call, bool(level.get("hole_seen")) if is_ring else False, bool(level["false_holes"]) if not is_ring else False),
                contrast_error=scored["contrast_error"], hole_iou=level.get("hole_iou"), map_shows_hole=bool(level.get("hole_seen") if is_ring
                                                                                                               else level["false_holes"]))


def score():
    """Outcomes against the open truth with the activity 19 scorer, beside the frozen two-fit outcomes on the same rows."""
    record = json.loads((RUN/"calls.json").read_text())["calls"]
    rows_in = S.observations()
    truths, grid_x, grid_y = S.truth_of(sorted({r["scene"] for r in rows_in.values()}))
    with (SOURCE/"scores/per_observation.csv").open() as handle:
        frozen = {r["case"]: r for r in csv.DictReader(handle) if r["arm"] == "original"}
    rows = []
    for case, o in rows_in.items():
        call, nested, is_ring = record[case]["call"], record[case]["nested"], o["object"] == "ring"
        with np.load(RUN/"cases"/case/"prediction.npz" if call["cavity"] else ROOT/record[case]["outer_only_map"], allow_pickle=False) as z:
            image = np.asarray(z["relative_permittivity"], float)
        row = dict(case=case, scene=o["scene"], object=o["object"], noise_level=o["noise_level"], call=call["cavity"], reason=call["reason"],
                   **outcome(image, is_ring, call["cavity"], truths[o["scene"]], grid_x, grid_y),
                   frozen_two_fit_outcome=frozen[case]["outcome"], frozen_two_fit_call=frozen[case]["call"], frozen_two_fit_reason=frozen[case]["reason"],
                   host=call["host"], core=call["core"], inner_radius_m=call["inner_equal_area_radius_m"], outer_held=call["outer_held"],
                   nested_held=call["nested_held"], gain=call["gain"], clearance_slack_m=(call["clearance"] or {}).get("slack_m"),
                   frozen_two_fit_host=frozen[case]["host"], frozen_two_fit_core=frozen[case]["core"], frozen_two_fit_nested_held=frozen[case]["nested_held"],
                   status=nested.get("status"), stop_reason=nested.get("stop_reason"), accepted_moves=nested.get("accepted_moves"),
                   work_units=nested.get("work_units"), geometry_refusals=nested.get("geometry_refusals"), fit_seconds=nested.get("fit_seconds"),
                   stage_reasons=nested.get("stage_reasons"), frozen_two_fit_nested_work=frozen[case]["outer_plus_nested_work_units"],
                   frozen_two_fit_nested_seconds=frozen[case]["outer_plus_nested_fit_seconds"],
                   frozen_two_fit_nested_refusals=frozen[case]["outer_plus_nested_geometry_refusals"])
        if nested.get("usable"):                      # for the report only: what the air-core map itself shows, whatever the call
            with np.load(RUN/"cases"/case/"prediction.npz", allow_pickle=False) as z:
                own = outcome(np.asarray(z["relative_permittivity"], float), is_ring, True, truths[o["scene"]], grid_x, grid_y)
            row.update(air_core_map_hole_iou=own["hole_iou"], air_core_map_shows_hole=own["map_shows_hole"])
        rows.append(row)
    (RUN/"scores").mkdir(exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

    def found(noisy, key):
        return sum(r[key] == "found" for r in rows if r["object"] == "ring" and (r["noise_level"] > 0) == noisy)
    copies = [r for r in rows if r["object"] == "copy"]
    summary = dict(schema="air-core-score/1",
                   air_core=dict(clean=found(False, "outcome"), noisy=found(True, "outcome"), copy_holes=sum(r["outcome"] != "kept_solid" for r in copies)),
                   frozen_two_fit=dict(clean=found(False, "frozen_two_fit_outcome"), noisy=found(True, "frozen_two_fit_outcome"),
                                       copy_holes=sum(r["frozen_two_fit_outcome"] != "kept_solid" for r in copies)),
                   reading_rule="better on these rows: more rings found than the frozen two-fit rule in both conditions, and no hole in any copy row",
                   ring_rows=sum(r["object"] == "ring" for r in rows), copy_rows=len(copies))
    if summary["frozen_two_fit"] != FROZEN:
        raise SystemExit(f"The frozen two-fit counts read {summary['frozen_two_fit']}, not {FROZEN}.")
    a = summary["air_core"]
    summary["better_on_these_rows"] = bool(a["clean"] > FROZEN["clean"] and a["noisy"] > FROZEN["noisy"] and a["copy_holes"] == 0)
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fit", "one", "call", "score"))
    parser.add_argument("--case")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.command == "one":
        raise SystemExit(int(one(args.case, args.output)["status"] == "failed"))
    {"fit": lambda: fit_all(args.workers), "call": calls, "score": score}[args.command]()
