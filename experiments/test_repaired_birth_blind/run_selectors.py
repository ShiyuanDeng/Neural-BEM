"""Activity 44: the activity 12 selector, once on each fit's map. Replays only; no fit.

The rule is activity 38's run_selector.select, unchanged: replay the April network's map and a fit's map
through the release's pixel solver; keep the one with the lower relative residual on all 32 receivers;
a tie goes to the network; a failed replay drops that map; the range is the file's. Here it runs twice
per row with the same April map: against the committed fit's map (method "selector") and against the
repaired fit's map (method "selector_repaired"). A row whose fit wrote no map gets the network's map.

--reproduce: on activity 38's 360 rows, with its saved fit and April maps, the result must equal its
saved selector maps. --development: the selector on activity 43's 360 saved maps of the repaired change,
scored on those open rows, to write down what to expect. It decides nothing.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_repaired_birth_blind/run_selectors.py [--set discs|ellipses] [--throwaway] [--groups ...]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse
import csv
import os
import tarfile
import tempfile
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_repaired_birth_blind import pipeline as P  # noqa: E402

SC = P.configure()
from experiments.test_off_distribution_cylinders import run_selector as RS  # noqa: E402

SCHEMA = RS.SCHEMA
SAVED_43 = "changes/exact_or_born+look_ahead_no_top/development"   # inside activity 43's changes_maps.tar.gz


def select_row(path, april_file, fit_file, folder, method, group):
    """One selection into one folder, as activity 38's runner writes it."""
    folder.mkdir(parents=True)
    started = perf_counter()
    record = dict(method=method, group=group, case_id=path.stem)
    try:
        obs = SC.read_observation(path)
        image, detail = RS.select(obs, RS.raw_map(april_file), RS.raw_map(fit_file) if fit_file.exists() else None)
        np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=path.stem, method=method, relative_permittivity=image)
        record.update(status="ok", input_sha256=obs["sha256"], april_sha256=SC.file_sha(april_file),
                      fit_sha256=SC.file_sha(fit_file) if fit_file.exists() else None,
                      map_sha256=SC.file_sha(folder/"map.npz"), **detail)
    except Exception as error:
        record.update(status="failed", error=f"{type(error).__name__}: {error}")
    record["seconds"] = perf_counter()-started
    SC.write_json(folder/"record.json", record)
    return record


def extracted(archive, into):
    with tarfile.open(archive) as tar:
        tar.extractall(into)
    return Path(into)


def reproduce():
    """Activity 38's 360 rows: with its saved fit and April maps the map must equal its saved selector map."""
    rows = []
    with tempfile.TemporaryDirectory() as scratch:
        inputs, maps = extracted(P.RUN_38/"inputs.tar.gz", scratch)/"inputs", extracted(P.RUN_38/"maps.tar.gz", scratch)/"maps"
        for group in SC.GROUPS:
            for path in sorted((inputs/group).glob("g*.npz")):
                obs = SC.read_observation(path)
                image, detail = RS.select(obs, RS.raw_map(maps/"april"/group/path.stem/"map.npz"), RS.raw_map(maps/"fit"/group/path.stem/"prediction.npz"))
                same = bool(np.array_equal(image, RS.raw_map(maps/"selector"/group/path.stem/"map.npz").astype(float)))
                rows.append(dict(group=group, scene=path.stem, identical=same, chosen=detail["chosen"]))
    out = dict(schema="selector-runner-test/1", plan=P.PLAN, rows=len(rows), identical=sum(r["identical"] for r in rows),
               passed=len(rows) == 360 and all(r["identical"] for r in rows), different=[r for r in rows if not r["identical"]])
    SC.write_json(P.RUN/"tests/selector_runner.json", out)
    print(f"selector: {out['identical']} of {out['rows']} saved activity 38 selector maps reproduced exactly")
    if not out["passed"]:
        raise SystemExit("The selector does not return the saved activity 38 maps.")


def development():
    """The selector on activity 43's saved maps of the repaired change, on activity 38's open rows. Decides nothing.

    It writes the scored rows of every method on those rows in activity 38's format, with the repaired fit
    and its selector added, and reads them with read.py's own code."""
    from experiments.test_repaired_birth_blind import read as RD
    from experiments.test_off_distribution_cylinders import score as SCORE
    acq = SC.acquisition()
    drawn = {SC.scene_id(s["geometry"]): s for s in SC.read_json(P.RUN_38/"truth_scoring_only/scenes.json")["scenes"]}
    repaired = P.members(P.RUN_43/"changes_maps.tar.gz")
    with (P.RUN_38/"scores/per_row.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if r["variant"] != "locked"]
    new, chosen = [], {}
    folder = P.RUN/"tests/development_selector"
    with tempfile.TemporaryDirectory() as scratch:
        inputs, maps = extracted(P.RUN_38/"inputs.tar.gz", scratch)/"inputs", extracted(P.RUN_38/"maps.tar.gz", scratch)/"maps"
        for group, (shift, _) in SC.GROUPS.items():
            for sid, scene in drawn.items():
                truth = SC.truth_map(scene, shift, acq)
                fit = P.saved_map(repaired[f"{SAVED_43}/{group}/{sid}/prediction.npz"]).astype(float)
                obs = SC.read_observation(inputs/group/f"{sid}.npz")
                image, detail = RS.select(obs, RS.raw_map(maps/"april"/group/sid/"map.npz"), fit)
                (folder/group/sid).mkdir(parents=True, exist_ok=True)
                np.savez_compressed(folder/group/sid/"map.npz", schema=SCHEMA, case_id=sid, method="selector_repaired", relative_permittivity=image)
                chosen[group] = chosen.get(group, 0)+(detail["chosen"] != "april_clipped")
                failed = detail.get("replay_failed") or []
                for method, picture, extra in (("repaired", fit, {}),
                                               ("selector_repaired", image, dict(chosen=detail["chosen"], replay_failed=" ".join(failed)))):
                    new.append(dict(group=group, variant="main", scene=sid, method=method, failed=False, numerical_failure="bem" in failed and method != "repaired",
                                    **SCORE.facts(scene), **SCORE.score_map(picture, truth), **extra))
    with (P.RUN/"tests/development_per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=SCORE.COLUMNS)
        writer.writeheader()
        writer.writerows([*rows, *new])
    check = SC.read_json(P.RUN_38/"format_check.json")
    twin = {name: block["twin"]["paired_difference"] for name, block in check["networks"].items()}
    out = RD.readings(RD.read_rows(P.RUN/"tests/development_per_row.csv"), bool(check["passed"]), twin)
    out = dict(schema="development-replay/1", plan=P.PLAN,
               note="activity 38's open rows with activity 43's saved maps of the repaired change: development rows, deciding nothing",
               selector_kept_the_fit_map={g: int(n) for g, n in chosen.items()}, **out)
    SC.write_json(P.RUN/"tests/development_reading.json", out)
    RD.show(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", choices=P.SETS, default="discs")
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*", default=list(SC.GROUPS), choices=list(SC.GROUPS))
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--reproduce", action="store_true", help="rerun activity 38's saved rows instead, and compare")
    parser.add_argument("--development", action="store_true", help="the selector on activity 43's saved maps of the repaired change")
    args = parser.parse_args()
    if args.reproduce:
        return reproduce()
    if args.development:
        return development()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    for group in args.groups:
        for path in SC.input_files(run_root, group, args.only):
            april_file = SC.map_file(run_root, "april", group, path.stem)
            for fit, method in P.FITS.items():
                folder = SC.map_folder(run_root, method, group, path.stem)
                if folder.exists():
                    print(method, group, path.stem, "kept", flush=True)
                    continue
                record = select_row(path, april_file, SC.map_file(run_root, fit, group, path.stem), folder, method, group)
                print(method, group, path.stem, record["status"], record.get("chosen"), round(record["seconds"], 2), flush=True)


if __name__ == "__main__":
    main()
