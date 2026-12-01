"""Checks of activity 31 by opus-diagnostic. No fit; the method and scorer code are not changed.

checks   every held-out network map and every selected map is 64 x 64, finite and within 1 to 2.5; failed network runs;
         the interpolation error per row, clean against noisy; how the network's own counts change with the interpolated
         inputs (network alone, held-out against replay); rows where the check's proposal saw no hole but the scorer counts one.
repeat   `check` run a second time into a scratch folder, by pointing the module's run folder there; its calls and selected
         maps must be identical to the committed ones.
Writes run_checks.json. Rules: docs/iterations/recover_multiple_interfaces/31_verify_the_learned_hole/plan.md.
"""
import argparse
import csv
import json
import os
from pathlib import Path

import numpy as np

from experiments.verify_learned_holes import verify as V


def valid(image):
    return bool(image.shape == (64, 64) and np.isfinite(image).all() and image.min() >= 1. and image.max() <= 2.5)


def noise_levels():
    out = {}
    for cohort, where in V.COHORTS.items():
        for case, o in json.loads((where["source"]/"cohort_source.json").read_text())["observations"].items():
            out[f"{cohort}/{case}"] = dict(noise_level=o["noise_level"], object=o["object"], scene=o["scene"])
    return out


def checks():
    bad, counted = [], dict(held_out_maps=0, selected_files=0)
    for path in sorted(V.RUN.glob("maps_held_out/*/*.npz")):
        counted["held_out_maps"] += 1
        with np.load(path, allow_pickle=False) as z:
            if not valid(np.asarray(z["relative_permittivity"], float)):
                bad.append(str(path.relative_to(V.ROOT)))
    for path in sorted(V.RUN.glob("selected/*/*/*.npz")):
        counted["selected_files"] += 1
        with np.load(path, allow_pickle=False) as z:
            if not (valid(np.asarray(z["relative_permittivity"], float)) and valid(np.asarray(z["network_map"], float))):
                bad.append(str(path.relative_to(V.ROOT)))
    launch = json.loads((V.RUN/"launch_held_out.json").read_text())
    failed = [f"{r['cohort']}/{r['case']}" for r in launch if r["returncode"] != 0]
    levels = noise_levels()
    errors = json.loads((V.RUN/"held_out_inputs.json").read_text())["rows"]
    interpolation = {}
    for cohort in V.COHORTS:
        for tag, noisy in (("clean", False), ("noisy", True)):
            values = {k: v["relative_error_of_the_8_interpolated_values"] for k, v in errors.items()
                      if k.startswith(cohort+"/") and (levels[k]["noise_level"] > 0) == noisy}
            worst = max(values, key=values.get)
            interpolation[f"{cohort}/{tag}"] = dict(rows=len(values), median=float(np.median(list(values.values()))), mean=float(np.mean(list(values.values()))),
                                                     largest=values[worst], largest_row=worst, largest_scene=levels[worst]["scene"],
                                                     largest_object=levels[worst]["object"])
    with (V.RUN/"scores/per_observation.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    index = {(r["cohort"], r["arm"], r["method"], r["size"], r["case"]): r for r in rows}
    changes = []
    for (cohort, arm, method, size, case), r in index.items():
        if arm != "replay" or method != "network_alone":
            continue
        other = index[cohort, "held_out", method, size, case]
        for key in ("ring_found", "copy_hole"):
            if r[key] != other[key]:
                changes.append(dict(cohort=cohort, size=size, scene=int(r["scene"]), object=r["object"], noise_level=float(r["noise_level"]),
                                    measure=key, replay=r[key] == "True", held_out=other[key] == "True"))
    unseen = [dict(cohort=c, arm=a, size=s, scene=int(r["scene"]), object=r["object"], noise_level=float(r["noise_level"]),
                   scored=("ring found by the network alone" if r["object"] == "ring" else "copy hole"))
              for (c, a, m, s, case), r in index.items() if m == "checked" and r["reason"] == "the map shows no enclosed hole"
              and ((r["object"] == "copy" and r["copy_hole"] == "True") or (r["object"] == "ring" and index[c, a, "network_alone", s, case]["ring_found"] == "True"))]
    record = load()
    record.update(maps=dict(counted, invalid=bad), failed_network_runs=failed, interpolation_error=interpolation,
                  network_alone_changes_held_out_against_replay=changes,
                  rows_where_the_proposal_saw_no_hole_but_the_scorer_counts_one=unseen)
    save(record)
    print(json.dumps({k: record[k] for k in ("maps", "failed_network_runs")}), "\ninterpolation", json.dumps(interpolation, indent=0))
    print("network-alone changes", changes, "\nunseen by the proposal", unseen)


def repeat(scratch):
    """A second `check` into a scratch run folder that sees the same held-out maps; compare calls and selected maps."""
    scratch.mkdir(parents=True, exist_ok=False)
    os.symlink(V.RUN/"maps_held_out", scratch/"maps_held_out")
    committed = V.RUN
    V.RUN = scratch
    try:
        V.check()
    finally:
        V.RUN = committed
    first, second = json.loads((committed/"calls.json").read_text()), json.loads((scratch/"calls.json").read_text())
    differing_maps = []
    for path in sorted(committed.glob("selected/*/*/*.npz")):
        other = scratch/path.relative_to(committed)
        with np.load(path, allow_pickle=False) as a, np.load(other, allow_pickle=False) as b:
            if any(a[k].tobytes() != b[k].tobytes() for k in ("relative_permittivity", "network_map")):
                differing_maps.append(str(path.relative_to(committed)))
    record = load()
    record["repeat_check"] = dict(calls_identical=first == second, calls_file_bytes_identical=(committed/"calls.json").read_bytes() == (scratch/"calls.json").read_bytes(),
                                  selected_maps_compared=len(list(committed.glob("selected/*/*/*.npz"))), differing_maps=differing_maps)
    save(record)
    print(json.dumps(record["repeat_check"], indent=1))


def load():
    path = V.RUN/"run_checks.json"
    return json.loads(path.read_text()) if path.exists() else dict(schema="learned-hole-run-checks/1", by="opus-diagnostic")


def save(record):
    (V.RUN/"run_checks.json").write_text(json.dumps(record, indent=1)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("checks", "repeat"))
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    checks() if args.part == "checks" else repeat(args.scratch)
