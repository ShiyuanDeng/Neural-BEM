"""Activity 37: is the release's frame ours? Run after the export and before any network map is made or scored.

The released networks draw their maps in the release's frame and are scored against our truth image. This
check ties the two together, per target, from the release's own files:
  (a) truth: the release's ``epsilon_gt``, placed by its ``x_dom`` and ``y_dom``, against our truth image.
      It passes if the pixels that differ are at most 5% of the truth's pixels above background.
  (b) transmitters: the direction of each ``xy_t[i]`` against our transmitter of label i+1.
      It passes if every direction agrees within 1 degree (our layout rule may add 0.5 degrees). Radii are reported.
The export's comparison of the rows themselves is copied beside them.
A target that fails gets no network map in the scored folder; its network rows are reported as not scored.
The release files hold measured rows, so this runs only after the coordinator's go. It reads no map and no score.
Rules: docs/iterations/recover_multiple_interfaces/37_test_the_fit_on_measured_fresnel_targets/plan.md.
"""
import argparse
import json
import pickle
from pathlib import Path

import numpy as np

from experiments.compare_measured_circular_models.measured_rows import write_json
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as T
from experiments.test_measured_fresnel_targets.export_rows import RELEASE, RELEASE_ROWS, sha

PIXEL_LIMIT, ANGLE_LIMIT_DEG, GRID_TOLERANCE_M = .05, 1., 1e-6


def placed(values, x_dom, y_dom):
    """The release image on our grid, each pixel placed by its own coordinates. None if the grids differ."""
    grid_x, grid_y = R.grid_axes()
    column = np.abs(np.asarray(x_dom, float)[..., None]-grid_x).argmin(axis=-1)
    row = np.abs(np.asarray(y_dom, float)[..., None]-grid_y).argmin(axis=-1)
    off = max(float(np.abs(grid_x[column]-x_dom).max()), float(np.abs(grid_y[row]-y_dom).max()))
    image = np.full((R.GRID, R.GRID), np.nan)
    image[row, column] = np.asarray(values, float)
    return (None if off > GRID_TOLERANCE_M or np.isnan(image).any() else image), off


def check_target(target, inputs):
    name, digest = RELEASE_ROWS[target]
    if sha(RELEASE/name) != digest:
        raise SystemExit(f"{RELEASE/name}: not the pinned release file.")
    with (RELEASE/name).open("rb") as handle:        # a pickle; opened only after its hash is checked
        data = pickle.load(handle)["data"]
    ours = T.raster(T.PUBLISHED[target])
    theirs, off = placed(np.asarray(data["epsilon_gt"], float)[0], data["x_dom"], data["y_dom"])
    truth = dict(grid_mismatch_m=off, body_pixels=int((ours > 1.).sum()))
    if theirs is None:
        truth.update(passes=False, note="the release grid is not our grid")
    else:
        differing = int((np.abs(theirs-ours) > 1e-6).sum())
        mirrored = {label: int((np.abs(image-ours) > 1e-6).sum()) for label, image in (
            ("mirrored_in_x", theirs[:, ::-1]), ("mirrored_in_y", theirs[::-1]), ("turned_180", theirs[::-1, ::-1]))}
        truth.update(differing_pixels=differing, differing_if=mirrored, release_levels=sorted(set(np.round(theirs, 4).ravel().tolist())),
                     passes=bool(differing <= PIXEL_LIMIT*truth["body_pixels"]))
    release_sources = np.asarray(data["xy_t"], float)
    views = R.TARGETS[target]["views"]
    transmitters = dict(release_count=int(len(release_sources)), ours_count=views, per_label={})
    if len(release_sources) == views:
        for label in range(1, views+1):
            mine = R.read_row(inputs/f"{target}_tx{label:02d}.npz")["sources_m"][0]
            other = release_sources[label-1]
            angle = float((np.degrees(np.arctan2(other[1], other[0])-np.arctan2(mine[1], mine[0]))+180) % 360-180)
            transmitters["per_label"][str(label)] = dict(angle_difference_deg=angle, radius_difference_m=float(np.hypot(*other)-np.hypot(*mine)))
        transmitters["largest_angle_difference_deg"] = max(abs(v["angle_difference_deg"]) for v in transmitters["per_label"].values())
        transmitters["passes"] = bool(transmitters["largest_angle_difference_deg"] <= ANGLE_LIMIT_DEG)
    else:
        transmitters["passes"] = False
    return dict(truth=truth, transmitters=transmitters, frame_ok=bool(truth["passes"] and transmitters["passes"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True, help="the exported rows, with manifest.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads((args.inputs/"manifest.json").read_text())
    out = dict(limits=dict(differing_pixel_fraction=PIXEL_LIMIT, angle_deg=ANGLE_LIMIT_DEG), targets={})
    for target in R.TARGETS:
        result = check_target(target, args.inputs)
        rows = manifest["release_rows"][target]
        result["rows"] = dict(best_convention=rows.get("best_convention"), misfit=rows.get("misfit"), same_data=rows.get("same_data"))
        out["targets"][target] = result
    out["network_targets"] = [target for target, result in out["targets"].items() if result["frame_ok"]]
    out["not_scored"] = [target for target, result in out["targets"].items() if not result["frame_ok"]]
    write_json(args.output, out)
    print(json.dumps({target: (r["frame_ok"], r["truth"].get("differing_pixels"), r["transmitters"].get("largest_angle_difference_deg"),
                               r["rows"]["best_convention"], r["rows"]["same_data"]) for target, r in out["targets"].items()}))
    print("run_networks.py --targets", *out["network_targets"])


if __name__ == "__main__":
    main()
