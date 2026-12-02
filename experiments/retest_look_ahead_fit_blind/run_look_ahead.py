"""Activity 40: the look-ahead fit on the observation files, one fit per row.

It calls activity 39's driver, reconstruct(..., switch="look_ahead"), as that driver's own runner calls
it: the observation, the box and the background of the file, and the material bound of the file's range
field. Nothing under solvers/ and nothing in the driver is changed. The map is written in activity 38's
layout as maps/look_ahead/<group>/<scene>/map.npz, with the run's record beside it.

A row that has an output folder is never run again. A fit that fails writes no map: the row is scored
as the empty map and counted. Each finished row adds a line to look_ahead_state.jsonl; no time stop.

--reproduce runs the 24 check rows of activity 39 (development rows) and compares each map with the
saved look-ahead map of that activity. It must be identical.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/retest_look_ahead_fit_blind/run_look_ahead.py [--throwaway] [--groups ...] [--workers N]
Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import argparse
import io
import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.retest_look_ahead_fit_blind import pipeline as P  # noqa: E402

SC = P.configure()
METHOD, SWITCH, SCHEMA = "look_ahead", "look_ahead", "singletx-reconstruction/1"


def look_ahead(source):
    """One row, as driver.one runs it. `source` is an observation file or its bytes. Returns the record and the map."""
    from bem_inverse import single_view as SV
    from experiments.find_why_the_fit_drops_discs import driver
    from experiments.reconstruct_single_view.run import read_observation
    with np.load(io.BytesIO(source) if isinstance(source, bytes) else source, allow_pickle=False) as archive:
        _, obs, bounds, background, x, y = read_observation(archive)
        material_bounds = tuple(float(v) for v in archive["dataset_relative_permittivity_range"])
    result, scene = driver.reconstruct(obs, bounds_m=bounds, background=background, material_bounds=material_bounds, switch=SWITCH)
    image = np.asarray(SV.rasterize_scene(scene, x, y, background), float)
    pairs = [row["look_ahead"] for row in result["attempts"] if "look_ahead" in row]
    return dict(result, status="ok", fit_status=result["status"], bodies=0 if scene is None else len(scene.interfaces),
                pairs_tried=len(pairs), pairs_kept=sum(p == "kept" for p in pairs)), image


def run(job):
    """One row into one folder: map.npz if the fit finished, and record.json either way."""
    source, folder, group, scene = job
    folder = Path(folder)
    try:
        folder.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        return group, scene, "kept", "an output folder exists", 0.0
    started = perf_counter()
    record = dict(method=METHOD, switch=SWITCH, group=group, case_id=scene)
    try:
        result, image = look_ahead(source)
        if image.shape != (64, 64) or not np.isfinite(image).all():
            raise ValueError("Not a finite 64 x 64 map.")
        np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=scene, method=METHOD, relative_permittivity=image)
        record.update(result, method=METHOD, map_sha256=SC.file_sha(folder/"map.npz"),
                      input_sha256=SC.sha(source) if isinstance(source, bytes) else SC.file_sha(source))
        detail = f"{record['fit_status']} bodies {record['bodies']} work {record['work_units']} pairs {record['pairs_kept']}/{record['pairs_tried']}"
    except Exception as error:
        record.update(status="failed", error=f"{type(error).__name__}: {error}")
        detail = record["error"]
    record["seconds"] = perf_counter()-started
    SC.write_json(folder/"record.json", record)
    return group, scene, record["status"], detail, round(record["seconds"], 1)


def batch(jobs, workers, state, **start):
    """Run the jobs, one line per event in the state file, for a detached run."""
    state.parent.mkdir(parents=True, exist_ok=True)
    done = []
    with state.open("a") as log:
        def note(**event):
            log.write(json.dumps(event)+"\n")
            log.flush()
        note(event="start", pid=os.getpid(), workers=workers, rows=len(jobs), **start)
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for count, row in enumerate(pool.map(run, jobs), 1):
                print(*row, flush=True)
                note(event="row", done=count, of=len(jobs), group=row[0], scene=row[1], status=row[2], detail=row[3], seconds=row[4])
                done.append(row)
        note(event="end", rows=len(jobs))
    return done


def reproduce(workers):
    """Activity 39's 24 check rows: this runner's map must equal that activity's saved look-ahead map."""
    from experiments.find_why_the_fit_drops_discs import driver
    inputs, saved = P.members(P.RUN_38/"inputs.tar.gz"), P.members(P.RUN_39/"changes_maps.tar.gz")
    folder = P.RUN/"tests/look_ahead_runner"
    jobs = [(inputs[f"inputs/{g}/{s}.npz"], str(folder/g/s), g, s) for g, s in driver.CHECK_ROWS]
    done = batch(jobs, workers, P.RUN/"tests/look_ahead_runner_state.jsonl", test="the saved activity 39 look-ahead maps")
    rows = []
    for group, scene in driver.CHECK_ROWS:
        record = SC.read_json(folder/group/scene/"record.json")
        same = record["status"] == "ok" and bool(np.array_equal(
            SC.load_map(folder/group/scene/"map.npz"), P.saved_map(saved[f"changes/look_ahead/{group}/{scene}/prediction.npz"]).astype(float)))
        rows.append(dict(group=group, scene=scene, status=record["status"], identical=same, bodies=record.get("bodies"),
                         pairs_tried=record.get("pairs_tried"), pairs_kept=record.get("pairs_kept"), seconds=record["seconds"]))
    out = dict(schema="look-ahead-runner-test/1", plan=P.PLAN, rows=len(rows), identical=sum(r["identical"] for r in rows),
               fits_run_now=sum(row[2] != "kept" for row in done), rows_with_a_kept_pair=sum(bool(r["pairs_kept"]) for r in rows),
               passed=all(r["identical"] for r in rows), detail=rows)
    SC.write_json(P.RUN/"tests/look_ahead_runner.json", out)
    print(f"look-ahead runner: {out['identical']} of {out['rows']} maps identical to the saved activity 39 maps; "
          f"{out['rows_with_a_kept_pair']} rows kept a pair; {out['fits_run_now']} fits run now")
    if not out["passed"]:
        raise SystemExit("The look-ahead runner does not return the saved activity 39 maps.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*", default=list(SC.GROUPS), choices=list(SC.GROUPS))
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--reproduce", action="store_true", help="run activity 39's 24 check rows instead, and compare with its saved maps")
    args = parser.parse_args()
    if args.reproduce:
        return reproduce(args.workers)
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    jobs = [(str(p), str(SC.map_folder(run_root, METHOD, group, p.stem)), group, p.stem)
            for group in args.groups for p in SC.input_files(run_root, group, args.only)]
    for _, folder, _, _ in jobs:
        Path(folder).parent.mkdir(parents=True, exist_ok=True)
    batch(jobs, args.workers, run_root/"look_ahead_state.jsonl", groups=args.groups)


if __name__ == "__main__":
    main()
