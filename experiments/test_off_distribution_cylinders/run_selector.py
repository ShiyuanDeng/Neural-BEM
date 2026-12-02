"""Activity 38: the activity 12 selector on the observation files, with the range taken from the file.

The rule is prior_correction._select, unchanged: replay the April network's map and the fit's map
through the release's pixel solver; keep the one with the lower relative residual on all 32 receivers;
a tie goes to the network; a failed replay drops that map. The locked code fixes the range at 1 to 1.5:
it clips the April map to it and refuses a fit map above it. Here the range is the file's. With the wide
bound the April map enters as released (it never exceeds 1.6). With the release's range the result is
the locked selector's, and --reproduce checks that on the 48 saved activity 12 rows.

The replay has this activity's step limit (scenes.GMRES) instead of the release code's 40 x 10 steps; a
replay that still fails is recorded by map. A row whose fit wrote no map gets the network's map, and the
record says so.
    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/run_selector.py [--throwaway] [--groups ...]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import os
from pathlib import Path
from time import perf_counter

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.reconstruct_single_view import prior_correction as PC  # noqa: E402
from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

FINAL = SC.ROOT/"results/multiple_interfaces/2026-12-01_run_final_single_view_comparison"
METHOD, SCHEMA = "selector", "singletx-reconstruction/1"
SHAPE = (64, 64)


def raw_map(path):
    with np.load(path, allow_pickle=False) as z:
        return z["relative_permittivity"]


def select(obs, april, fit):
    """The chosen map and the record of both replays. `april` is the released map; `fit` may be None."""
    bounds = tuple(float(v) for v in obs["dataset_relative_permittivity_range"])
    network = np.clip(PC._map(april, SHAPE, PC.SETTINGS["released_april_interval"], "April"), *bounds)
    if fit is None:
        return network, dict(chosen="april_clipped", stop_reason="no_fit_map", fallback="april_clipped", bounds=list(bounds), replay_failed=[])
    native = PC.NativeTX0(obs)
    SC.limit(native.operator)
    image, detail = PC._select(native, network, PC._map(fit, SHAPE, bounds, "fit"))
    failed = sorted(name for name, entry in detail["endpoints"].items() if "error" in entry)
    return image, dict(detail, bounds=list(bounds), replay_failed=failed, forward_steps=list(native.operator.iterations),
                       forward_limit=SC.GMRES)


def reproduce():
    """The 48 saved activity 12 rows: with the release's range the map must equal the saved selector map."""
    cases = SC.read_json(FINAL/"freeze.json")["cases"]
    count = 0
    for condition in ("evaluation", "evaluation_noise05"):
        for case in cases:
            folder = FINAL/"cases"/condition/case/"method"
            obs = SC.read_observation(FINAL/"inputs"/condition/f"{case}.npz")
            image, detail = select(obs, raw_map(folder/"april/prediction.npz"), raw_map(folder/"bounded_raw/prediction.npz"))
            if not np.array_equal(image, raw_map(folder/"selector/prediction.npz").astype(float)):
                raise SystemExit(f"selector: the saved map of {condition}/{case} is not reproduced ({detail['chosen']}).")
            count += 1
    print(f"selector: {count} saved release rows reproduced exactly")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--groups", nargs="*", default=list(SC.FIT_GROUPS), choices=SC.FIT_GROUPS)
    parser.add_argument("--only", nargs="*", help="scene ids; default every row")
    parser.add_argument("--reproduce", action="store_true", help="rerun the saved activity 12 rows instead, and compare")
    args = parser.parse_args()
    if args.reproduce:
        return reproduce()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    for group in args.groups:
        for path in SC.input_files(run_root, group, args.only):
            folder = SC.map_folder(run_root, METHOD, group, path.stem)
            if folder.exists():
                print(METHOD, group, path.stem, "kept", flush=True)
                continue
            folder.mkdir(parents=True)
            started = perf_counter()
            record = dict(method=METHOD, group=group, case_id=path.stem)
            try:
                obs = SC.read_observation(path)
                # a variant of the control rows holds the control's row, so the network's map is the control's
                april_file = SC.map_file(run_root, "april", SC.truth_group(group), path.stem)
                fit_file = SC.map_file(run_root, "fit", group, path.stem)
                image, detail = select(obs, raw_map(april_file), raw_map(fit_file) if fit_file.exists() else None)
                np.savez_compressed(folder/"map.npz", schema=SCHEMA, case_id=path.stem, method=METHOD, relative_permittivity=image)
                record.update(status="ok", input_sha256=obs["sha256"], april_sha256=SC.file_sha(april_file),
                              fit_sha256=SC.file_sha(fit_file) if fit_file.exists() else None,
                              map_sha256=SC.file_sha(folder/"map.npz"), **detail)
            except Exception as error:
                record.update(status="failed", error=f"{type(error).__name__}: {error}")
            record["seconds"] = perf_counter()-started
            SC.write_json(folder/"record.json", record)
            print(METHOD, group, path.stem, record["status"], record.get("chosen"), round(record["seconds"], 2), flush=True)


if __name__ == "__main__":
    main()
