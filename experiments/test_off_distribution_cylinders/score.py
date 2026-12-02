"""Activity 38: score every locked map against the truth, once. Truth is read only here and in check_format.py.

Per row and method: the image error (primary), the area error at the truth level (secondary), and the
absolute error norm with the truth's contrast norm beside it (a diagnostic: the image error divides by
the second, which grows with the permittivity). A missing or invalid map is scored as the empty map and
counted. Two reference lines are scored like methods: the empty map, and the truth cut off at 1.6, the
April network's ceiling.

    PYTHONPATH=solvers:.:experiments/reconstruct_single_view python experiments/test_off_distribution_cylinders/score.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import csv
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402
from experiments.test_off_distribution_cylinders.lock_outputs import GROUPS_OF, require_lock  # noqa: E402

APRIL_CEILING = 1.6
VARIANT = {"control_locked": "locked", "control_twin": "twin"}
COLUMNS = ("group", "variant", "scene", "discs", "smallest_gap_m", "weakest_drawn_permittivity", "method", "failed", "numerical_failure",
           "image_error", "area_error", "area_missing", "area_excess", "area_error_every_cylinder", "absolute_error_norm",
           "truth_contrast_norm", "map_max", "fit_status", "bodies", "work_units", "seconds", "chosen", "replay_failed")


def score_map(image, truth):
    """Image error, area error at the truth level, and the two norms behind the image error."""
    from experiments.rescore_blind_tests.rescore import area, image_error, supports
    readings = supports(image, truth, cylinders=True)
    true, found = readings["truth_level"]
    parts = area(found, true)
    every = area(readings["every_cylinder"][1], readings["every_cylinder"][0])     # each disc counts, down to half the weakest one's contrast
    return dict(image_error=image_error(image, truth), area_error=parts["area_error"], area_missing=parts["missing"],
                area_excess=parts["excess"], area_error_every_cylinder=every["area_error"],
                absolute_error_norm=float(np.linalg.norm(image-truth)),
                truth_contrast_norm=float(np.linalg.norm(truth-1.)), map_max=float(image.max()))


def valid(path):
    """The map of a file, or None if it is missing or not a finite 64 x 64 array."""
    if not path.exists():
        return None
    try:
        image = SC.load_map(path)
    except Exception:
        return None
    return image if image.shape == (64, 64) and np.isfinite(image).all() else None


def details(run_root, method, group, scene):
    """What a method's own record says about the row; never a score."""
    folder = SC.map_folder(run_root, method, group, scene)
    if method == "fit" and (folder/"result.json").exists():
        record = SC.read_json(folder/"result.json")
        placed = record.get("scene")
        return dict(fit_status=record.get("status"), bodies=len(placed["interfaces"]) if placed else 0,
                    work_units=record.get("work_units"), seconds=record.get("wall_seconds"))
    if method != "fit" and (folder/"record.json").exists():
        record = SC.read_json(folder/"record.json")
        failed = record.get("replay_failed") or []
        # numerical failure: BIM's forward solve, or the selector's replay of the fit's map, did not converge within the limit
        return dict(seconds=record.get("seconds"), chosen=record.get("chosen"), replay_failed=" ".join(failed),
                    numerical_failure=bool(record.get("numerical_failure")) or "bem" in failed)
    return {}


def facts(scene):
    """What the draw says about a geometry, for the report's splits: its count, closest pair and weakest disc."""
    return dict(discs=scene["discs"], smallest_gap_m=scene["smallest_gap_m"], weakest_drawn_permittivity=min(scene["relative_permittivity"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    require_lock(run_root)
    out = run_root/"scores/per_row.csv"
    if out.exists() and not args.throwaway:
        raise SystemExit("scores/per_row.csv exists: the main run is scored once.")
    scenes = {SC.scene_id(s["geometry"]): s for s in SC.read_json(run_root/"truth_scoring_only/scenes.json")["scenes"]}
    truths = {}
    for group in SC.GROUPS:
        for sid in scenes:
            with np.load(run_root/"truth_scoring_only"/group/f"{sid}.npz", allow_pickle=False) as z:
                truths[group, sid] = z["relative_permittivity"].astype(float)
    rows = []
    for method, groups in GROUPS_OF.items():
        for group in groups:
            base = SC.truth_group(group)
            for sid, scene in scenes.items():
                truth, image = truths[base, sid], valid(SC.map_file(run_root, method, group, sid))
                rows.append(dict(group=base, variant=VARIANT.get(group, "main"), scene=sid, method=method, **facts(scene),
                                 failed=image is None, **score_map(np.ones_like(truth) if image is None else image, truth),
                                 **{"numerical_failure": False, **details(run_root, method, group, sid)}))
    for (group, sid), truth in truths.items():                    # the two reference lines
        for method, image in (("empty", np.ones_like(truth)), ("april_ceiling", np.minimum(truth, APRIL_CEILING))):
            rows.append(dict(group=group, variant="reference", scene=sid, method=method, failed=False, numerical_failure=False,
                             **facts(scenes[sid]), **score_map(image, truth)))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    failed = sum(r["failed"] for r in rows)
    print(f"{len(rows)} scored rows in {out}; {failed} scored as the empty map")


if __name__ == "__main__":
    main()
