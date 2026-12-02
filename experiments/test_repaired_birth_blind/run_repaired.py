"""Activity 44: the repaired fit on the observation files, one fit per row.

The repaired change of activity 43: the birth rule exact_or_born (repair.py) with the acceptance
look_ahead_no_top, through activity 42's driver. repair.install() registers the rule; then
driver.reconstruct is called as activity 42's driver.one calls it: the observation, the box and the
background of the file, and the material bound of the file's range field. Nothing under solvers/ and no
file of activity 42 or 43 is changed. driver.one and driver.main are never called here: after install()
they write into activity 43's run folder.

The map is written in activity 38's layout as maps/repaired/<group>/<scene>/map.npz, with the run's
record beside it. A row that has an output folder is never run again. A fit that fails writes no map:
the row is scored as the empty map and counted. Each finished row adds a line to repaired_state.jsonl;
no time stop.

--reproduce runs 56 rows that activity 43 ran and compares each map with activity 43's saved map. Every one
must be identical. The rows: the 24 check rows of activity 42's driver; every other development row on
which activity 43's change differs from activity 42's (26), and the first-Born first births among the
rest (4), so that the one choice repair.py adds is exercised; and the two rows of activity 40's weak disc.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/run_repaired.py [--set discs|ellipses] [--throwaway] [--groups ...] [--workers N]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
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

from experiments.test_repaired_birth_blind import pipeline as P  # noqa: E402

SC = P.configure()
from experiments.repair_the_weak_disc_birth import repair as REPAIR  # noqa: E402

REPAIR.install()                                 # registers exact_or_born with activity 42's births
from experiments.start_bodies_inside_dense_discs import driver as D  # noqa: E402

METHOD, BIRTH, ACCEPT, SCHEMA = "repaired", REPAIR.RULE, REPAIR.ACCEPT, "singletx-reconstruction/1"
SAVED_43 = f"changes/{REPAIR.CHANGE}"                             # inside activity 43's changes_maps.tar.gz: development/ and check/
# Development rows outside the 24 check rows on which the repair's own choice shows: the 26 on which activity 43's
# change differs from activity 42's, and the 4 whose first body is born by the first-Born disc with the same map.
EXTRA_ROWS = [(g, s) for g, scenes in (
    ("control", "g008 g014 g015 g029 g037 g038 g041 g045 g047 g051 g056 g064 g069"), ("eps_plus_0.5", "g031 g063"),
    ("eps_plus_1.0", "g030 g038 g059 g070"), ("eps_plus_2.0", "g015 g049 g071"),
    ("noise_30", "g008 g014 g015 g029 g034 g037 g040 g047")) for s in scenes.split()]
WEAK_DISC_ROWS = [("control", "g015"), ("noise_30", "g015")]      # on activity 40's rows: the disc at 1.006 the repair was made for


def repaired(source):
    """One row, as activity 42's driver.one runs it. `source` is an observation file or its bytes. Returns the record and the map."""
    from bem_inverse import single_view as SV
    from experiments.reconstruct_single_view.run import read_observation
    with np.load(io.BytesIO(source) if isinstance(source, bytes) else source, allow_pickle=False) as archive:
        _, obs, bounds, background, x, y = read_observation(archive)
        material_bounds = tuple(float(v) for v in archive["dataset_relative_permittivity_range"])
    bounds, background = np.asarray(bounds, float), float(background)
    result, scene = D.reconstruct(obs, bounds_m=bounds, background=background, material_bounds=material_bounds, birth=BIRTH, accept=ACCEPT)
    image = np.asarray(SV.rasterize_scene(scene, x, y, background), float)
    took = [row["proposal"].get("took") for row in result["attempts"]]
    pairs = [row["look_ahead"] for row in result["attempts"] if "look_ahead" in row]
    return dict(result, status="ok", fit_status=result["status"], bodies=0 if scene is None else len(scene.interfaces),
                births_by_the_exact_scan=took.count("exact_sizes"), births_by_the_first_born_disc=took.count("bounded_disc"),
                pairs_tried=len(pairs), pairs_kept=sum(p == "kept" for p in pairs),
                pairs_refused_at_the_top=sum(p == "pair_at_the_top_of_the_bound" for p in pairs)), image


def run(job):
    """One row into one folder: map.npz if the fit finished, and record.json either way."""
    source, folder, group, scene = job
    folder = Path(folder)
    try:
        folder.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        return group, scene, "kept", "an output folder exists", 0.0
    started = perf_counter()
    record = dict(method=METHOD, birth=BIRTH, accept=ACCEPT, group=group, case_id=scene)
    try:
        result, image = repaired(source)
        if image.shape != (64, 64) or not np.isfinite(image).all():
            raise ValueError("Not a finite 64 x 64 map.")
        np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=scene, method=METHOD, relative_permittivity=image)
        record.update(result, method=METHOD, map_sha256=SC.file_sha(folder/"map.npz"),
                      input_sha256=SC.sha(source) if isinstance(source, bytes) else SC.file_sha(source))
        detail = (f"{record['fit_status']} bodies {record['bodies']} work {record['work_units']} pairs {record['pairs_kept']}/{record['pairs_tried']}"
                  f" births exact {record['births_by_the_exact_scan']} first-Born {record['births_by_the_first_born_disc']}")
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
    """56 rows that activity 43 ran: this runner's map must equal activity 43's saved map on every one."""
    saved = P.members(P.RUN_43/"changes_maps.tar.gz")
    folder = P.RUN/"tests/repaired_runner"
    parts = [("the 24 check rows of activity 42's driver", "development", P.RUN_38, folder, D.CHECK_ROWS),
             ("development rows where the repair's own choice shows", "development", P.RUN_38, folder, EXTRA_ROWS),
             ("the weak disc of activity 40's rows", "check", P.RUN_40, folder/"activity_40_rows", WEAK_DISC_ROWS)]
    jobs, keys = [], []
    for part, which, run, out, rows in parts:
        inputs = P.members(run/"inputs.tar.gz")
        jobs += [(inputs[f"inputs/{g}/{s}.npz"], str(out/g/s), g, s) for g, s in rows]
        keys += [(part, which, out, g, s) for g, s in rows]
    if len({(which, g, s) for _, which, _, g, s in keys}) != len(keys) == 56:
        raise SystemExit("The reproduction's rows are not 56 different rows.")
    done = batch(jobs, workers, P.RUN/"tests/repaired_runner_state.jsonl", test="the saved activity 43 maps")
    rows = []
    for part, which, out, group, scene in keys:
        record = SC.read_json(out/group/scene/"record.json")
        same = record["status"] == "ok" and bool(np.array_equal(
            SC.load_map(out/group/scene/"map.npz"), P.saved_map(saved[f"{SAVED_43}/{which}/{group}/{scene}/prediction.npz"]).astype(float)))
        attempts = record.get("attempts") or [{}]
        rows.append(dict(part=part, rows_of=which, group=group, scene=scene, status=record["status"], identical=same, bodies=record.get("bodies"),
                         pairs_kept=record.get("pairs_kept"), births_by_the_first_born_disc=record.get("births_by_the_first_born_disc"),
                         first_body_by_the_first_born_disc=attempts[0].get("proposal", {}).get("took") == "bounded_disc", seconds=record["seconds"]))
    out = dict(schema="repaired-runner-test/2", plan=P.PLAN, rows=len(rows), identical=sum(r["identical"] for r in rows),
               by_part={part: dict(rows=sum(r["part"] == part for r in rows), identical=sum(r["identical"] for r in rows if r["part"] == part)) for part, *_ in parts},
               fits_run_now=sum(row[2] != "kept" for row in done), rows_with_a_kept_pair=sum(bool(r["pairs_kept"]) for r in rows),
               rows_with_a_first_born_birth=sum(bool(r["births_by_the_first_born_disc"]) for r in rows),
               rows_whose_first_body_is_first_born=sum(r["first_body_by_the_first_born_disc"] for r in rows),
               passed=len(rows) == 56 and all(r["identical"] for r in rows), detail=rows)
    SC.write_json(P.RUN/"tests/repaired_runner.json", out)
    print(f"repaired runner: {out['identical']} of {out['rows']} maps identical to the saved activity 43 maps", out["by_part"],
          f"| first body by the first-Born disc on {out['rows_whose_first_body_is_first_born']} rows; {out['rows_with_a_kept_pair']} rows kept a pair; {out['fits_run_now']} fits run now")
    if not out["passed"]:
        raise SystemExit("The repaired runner does not return the saved activity 43 maps.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", choices=P.SETS, default="discs")
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*", default=list(SC.GROUPS), choices=list(SC.GROUPS))
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--reproduce", action="store_true", help="run 56 rows that activity 43 ran instead, and compare with its saved maps")
    args = parser.parse_args()
    if args.reproduce:
        return reproduce(args.workers)
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    jobs = [(str(p), str(SC.map_folder(run_root, METHOD, group, p.stem)), group, p.stem)
            for group in args.groups for p in SC.input_files(run_root, group, args.only)]
    for _, folder, _, _ in jobs:
        Path(folder).parent.mkdir(parents=True, exist_ok=True)
    batch(jobs, args.workers, run_root/"repaired_state.jsonl", groups=args.groups, set=args.set)


if __name__ == "__main__":
    main()
