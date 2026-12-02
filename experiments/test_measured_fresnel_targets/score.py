"""Activity 37: score saved maps against the circles they should show.

Scoring only. It reads ``<maps>/<method>/<case>/map.npz`` and the manifest that names each case's scene
(synthetic) or target (measured). A case with no map, or a failed record, is scored as the background map.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models.measured_rows import write_json
from experiments.test_measured_fresnel_targets import truth as T

KEYS = ("image_error", "image_error_registered", "area_error_strongest", "area_error_whole")


def circles(kind, name):
    if kind == "measured":
        return T.PUBLISHED[name]
    from experiments.test_measured_fresnel_targets.synthetic import SCENES
    return SCENES[name]["bodies"]


def nested_check(record, bodies):
    """Does the fitted scene hold a body inside another? With the true core beside it."""
    inner = [b for b in record.get("bodies", []) if b["nested"]]
    return dict(placed_a_body_inside_another=bool(inner), fitted_inner_bodies=inner,
                true_core=dict(centre_m=list(bodies[1][:2]), radius_m=bodies[1][2], relative_permittivity=bodies[1][3]),
                fit_status=record.get("fit_status"), fitted_bodies=record.get("bodies", []))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maps", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--kind", choices=("synthetic", "measured"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    field = "scene" if args.kind == "synthetic" else "target"
    args.output.mkdir(parents=True, exist_ok=True)
    rows, nested = [], {}
    for name in sorted({row[field] for row in manifest["rows"].values()}):
        T.limits(circles(args.kind, name))
    for method in sorted(p.name for p in args.maps.iterdir() if p.is_dir()):
        for case, entry in manifest["rows"].items():
            folder, bodies = args.maps/method/case, circles(args.kind, entry[field])
            record = json.loads((folder/"record.json").read_text()) if (folder/"record.json").is_file() else {}
            failed = record.get("status") != "ok" or not (folder/"map.npz").is_file()
            if failed:
                image = np.ones((64, 64))
            else:
                if record.get("input_sha256") not in (None, entry["sha256"]):
                    raise SystemExit(f"{method}/{case}: the map was not made from the manifest's row file.")
                with np.load(folder/"map.npz", allow_pickle=False) as archive:
                    image = archive["relative_permittivity"].astype(float)
            score = T.score(image, bodies)
            rows.append(dict(method=method, case=case, **{field: entry[field]}, transmitter=entry["transmitter_label"],
                             failed=failed, **{k: v for k, v in score.items() if not isinstance(v, (list, type(None)))},
                             shift_x_mm=1e3*score["shift_m"][0], shift_y_mm=1e3*score["shift_m"][1],
                             wall_seconds=record.get("wall_seconds")))
            if method.startswith("boundary_fit") and len(bodies) > 1 and bodies[1][2] < bodies[0][2] and np.hypot(
                    bodies[1][0]-bodies[0][0], bodies[1][1]-bodies[0][1]) < bodies[0][2]:
                nested.setdefault(method, {})[case] = nested_check(record, bodies)
    with (args.output/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {}
    for method in sorted({r["method"] for r in rows}):
        mine = [r for r in rows if r["method"] == method]
        groups = {"all": mine, **{name: [r for r in mine if r[field] == name] for name in sorted({r[field] for r in mine})}}
        summary[method] = {name: dict(rows=len(group), failed=sum(r["failed"] for r in group), **{
            key: dict(mean=float(np.mean([r[key] for r in group])), lowest=float(min(r[key] for r in group)),
                      highest=float(max(r[key] for r in group))) for key in KEYS}) for name, group in groups.items()}
    write_json(args.output/"summary.json", dict(kind=args.kind, summary=summary, nested_check=nested))
    for method, groups in summary.items():
        print(method, {name: round(g["image_error"]["mean"], 3) for name, g in groups.items()})
    for method, cases in nested.items():
        print("nested check", method, {case: check["placed_a_body_inside_another"] for case, check in cases.items()})


if __name__ == "__main__":
    main()
