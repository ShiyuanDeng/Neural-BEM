"""Activity 34: why the boundary fit misses some cylinder scenes. Open cases only; saved fits only.

No fit, no network run, no forward solve. It reads the saved `bounded_raw` records and maps of the 64 open CYLINDER
scenes, the April network's saved maps on the same rows, and the truth of those scenes. A refused body is drawn
from its saved scene with the solver's own `rasterize_scene`.
Rules: docs/iterations/recover_multiple_interfaces/34_diagnose_the_cylinder_misses/plan.md.
"""
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

from experiments.rescore_blind_tests.rescore import area, image_error, load_map, supports  # noqa: E402  (also puts the helper folders on the path)

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_diagnose_the_cylinder_misses"
FINAL = RESULTS/"2026-12-01_run_final_single_view_comparison"
PAIRS = RESULTS/"2026-12-01_correct_learned_images_with_boundary_fits"
BOUNDED = RESULTS/"2026-12-01_bound_material_and_inclusion_updates"
BASELINES = RESULTS/"2026-12-01_single_view_development_baselines"
LIMIT, LARGE, AT_BOUND, BOUNDS, MAX_BODIES = 1e-9, .10, .005, (1., 1.5), 3
CONDITIONS = ("clean", "noisy")
REFUSALS = ("insufficient_receiver_gain", "ineligible_update")
CAUSES = ("stopping, nothing returned", "stopping, too few bodies", "count", "contrast bounds", "start", "local minimum or shape")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text())


def read_csv(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def sets():
    """Per set: the cases, and for a condition and case the fit folder, the April map and the saved score of the fit."""
    cohort = read_json(FINAL/"cohort.json")
    dev = [f"c{i:04d}" for i in cohort["original"]["development"]]
    final = read_json(FINAL/"freeze.json")["cases"]
    fresh = sorted(p.name for p in (PAIRS/"constituents/bem/clean").iterdir() if p.is_dir())
    saved = dict(dev16={(r["condition"], r["case"]): r for r in read_csv(PAIRS/"scores/original16/per_case.csv") if r["arm"] == "bem"},
                 fresh24={(r["condition"], r["case"]): r for r in read_csv(PAIRS/"scores/fresh24/per_case.csv") if r["arm"] == "bem"},
                 final24={(r["condition"], r["case"]): r for r in read_csv(FINAL/"scores/per_case.csv") if r["arm"] == "bounded_raw"})
    old = dict(clean="clean", noisy="noise05")
    return dict(
        dev16=dict(cases=dev, fit=lambda c, case: BOUNDED/("development_v3" if c == "clean" else "development_noise05_v3")/case/"bounded_raw",
                   april=lambda c, case: BASELINES/"april"/("development" if c == "clean" else "development_noise05")/f"{case}.npz",
                   saved=lambda c, case: saved["dev16"].get((old[c], case))),
        fresh24=dict(cases=fresh, fit=lambda c, case: PAIRS/"constituents/bem"/old[c]/case/"bounded_raw",
                     april=lambda c, case: PAIRS/"constituents/april/fresh"/old[c]/f"{case}.npz",
                     saved=lambda c, case: saved["fresh24"].get((old[c], case))),
        final24=dict(cases=final, fit=lambda c, case: FINAL/"cases"/("evaluation" if c == "clean" else "evaluation_noise05")/case/"method/bounded_raw",
                     april=lambda c, case: FINAL/"cases"/("evaluation" if c == "clean" else "evaluation_noise05")/case/"method/april/prediction.npz",
                     saved=lambda c, case: saved["final24"].get(("evaluation" if c == "clean" else "evaluation_noise05", case)))), cohort


def cylinders(truth):
    """The true cylinders: connected regions of one material value above the background."""
    found = []
    for value in np.unique(truth[truth > 1.]):
        labels, count = ndimage.label(truth == value)
        found += [dict(value=float(value), mask=labels == k+1) for k in range(count)]
    return found


def bodies(image, background=1.):
    """The bodies of a fitted map: connected regions of one value other than the background."""
    found = []
    for value in np.unique(image[image != background]):
        labels, count = ndimage.label(image == value)
        for k in range(count):
            mask = labels == k+1
            if mask.sum() >= 2:                                   # a single edge pixel is not a body
                found.append(dict(value=float(value), mask=mask, centre=tuple(int(round(v)) for v in ndimage.center_of_mass(mask))))
    return found


def scores(image, truth):
    true, found = supports(image, truth)["truth_level"]
    return dict(image_error=image_error(image, truth), **{k: v for k, v in area(found, true).items()})


def causes(record, image, truth):
    """Every cause of the plan's table that applies, in the table's order."""
    true, mine, out = cylinders(truth), bodies(image), []
    interfaces = 0 if record["scene"] is None else len(record["scene"]["interfaces"])
    refused = record["status"] in REFUSALS
    if record["scene"] is None:
        out.append(CAUSES[0])
    elif interfaces < len(true) and refused:
        out.append(CAUSES[1])
    if len(true) > MAX_BODIES or interfaces > len(true) or (interfaces == MAX_BODIES and interfaces < len(true)):
        out.append(CAUSES[2])
    if (any(min(abs(b["value"]-BOUNDS[0]), abs(b["value"]-BOUNDS[1])) <= AT_BOUND for b in mine)
            or any(not BOUNDS[0] <= c["value"] <= BOUNDS[1] for c in true)):
        out.append(CAUSES[3])
    if any(truth[b["centre"]] <= 1. for b in mine):
        out.append(CAUSES[4])
    return (out or [CAUSES[5]]), len(true), interfaces


def main():
    from bem_inverse import RegionScene
    from bem_inverse.single_view import rasterize_scene
    from experiments.reconstruct_single_view.run import read_observation
    import neutral_inputs as N
    groups, cohort = sets()
    sealed = set(cohort["final"]["reserve"])
    index = {case: int(case[1:]) for g in groups.values() for case in g["cases"]}
    if sealed & set(index.values()) or len(index) != 64:
        raise SystemExit("The open cases are not 64 scenes outside the reserve.")
    data = N.load_archive()["data"]                                # hash-checked; truth is read for the 64 open scenes only
    truths = {case: np.asarray(data["epsilon_gt"][i], float) for case, i in index.items()}
    del data
    one = groups["final24"]["cases"][0]
    with np.load(FINAL/"inputs/evaluation"/f"{one}.npz", allow_pickle=False) as z:
        _, _, _, background, grid_x, grid_y = read_observation(z)

    def draw(scene):
        return np.asarray(rasterize_scene(RegionScene.from_record(scene), grid_x, grid_y, background), float)

    rows, checks = [], dict(settings_sha256={}, saved_scores_compared=0, saved_score_worst_difference=0., saved_scores_of_another_file=[],
                            kept_scenes_redrawn=0, redraw_worst_difference=0., cases_read=len(index), reserve_read=False)
    refused_maps = {}
    for name, group in groups.items():
        for condition in CONDITIONS:
            for case in group["cases"]:
                folder, truth = group["fit"](condition, case), truths[case]
                record, image = read_json(folder/"result.json"), load_map(folder/"prediction.npz")
                checks["settings_sha256"][record["settings_sha256"]] = checks["settings_sha256"].get(record["settings_sha256"], 0)+1
                if record["case_id"] != case:
                    raise SystemExit(f"{folder}: the record is for another case.")
                mine, april = scores(image, truth), scores(load_map(group["april"](condition, case)), truth)
                saved = group["saved"](condition, case)
                if saved and saved.get("prediction_sha256") == sha(folder/"prediction.npz"):       # check 1
                    checks["saved_scores_compared"] += 1
                    checks["saved_score_worst_difference"] = max(checks["saved_score_worst_difference"], abs(float(saved["contrast_error"])-mine["image_error"]))
                else:
                    checks["saved_scores_of_another_file"].append(f"{name}/{condition}/{case}")
                if record["scene"] is not None:                                                    # check 3
                    checks["kept_scenes_redrawn"] += 1
                    checks["redraw_worst_difference"] = max(checks["redraw_worst_difference"], float(np.abs(draw(record["scene"])-image).max()))
                why, objects, kept = causes(record, image, truth)
                gap = mine["image_error"]-april["image_error"]
                row = dict(set=name, condition=condition, case=case, status=record["status"], attempts=len(record["attempts"]),
                           bodies_kept=kept, true_cylinders=objects, true_values=" ".join(f"{c['value']:.3f}" for c in cylinders(truth)),
                           fitted_values=" ".join(f"{b['value']:.3f}" for b in bodies(image)), work_units=record["work_units"],
                           image_error=mine["image_error"], area_error=mine["area_error"], april_image_error=april["image_error"],
                           april_area_error=april["area_error"], gap_to_april=gap, miss=gap > 0, large_miss=gap > LARGE,
                           main_cause=why[0] if gap > 0 else "", other_causes="; ".join(why[1:]) if gap > 0 else "", facts="; ".join(why))
                last = record["attempts"][-1]
                if not last["accepted"]:                             # the attempt that ended the run
                    row.update(last_attempt=last["update"], last_previous_errors=" ".join(f"{v:.3f}" for v in last["previous_selection_errors"]),
                               last_errors=" ".join(f"{v:.3f}" for v in last.get("selection_errors", [])),
                               last_fit_ok=last.get("fit", {}).get("ok"), last_fit_stop=last.get("fit", {}).get("stop_reason"),
                               last_bounds_reason=(last.get("fit", {}).get("bounds") or {}).get("reason"), proposal_reason=last["proposal"].get("reason"))
                    scene = last.get("fit", {}).get("scene")
                    if scene is not None:                            # the map the refused body would have given
                        refused = draw(scene)
                        refused_maps[name, condition, case] = refused
                        other = scores(refused, truth)
                        row.update(refused_image_error=other["image_error"], refused_area_error=other["area_error"],
                                   refused_better_than_returned=other["image_error"] < mine["image_error"],
                                   refused_better_than_april=other["image_error"] < april["image_error"])
                rows.append(row)
    if (len(checks["settings_sha256"]) != 1 or checks["saved_score_worst_difference"] > LIMIT or checks["redraw_worst_difference"] > LIMIT):
        print(json.dumps(checks, indent=1))
        raise SystemExit("A check failed; no table is written.")

    def mean(values):
        values = list(values)
        return float(np.mean(values)) if values else None

    summary = dict(schema="cylinder-miss-diagnosis/1", plan="docs/iterations/recover_multiple_interfaces/34_diagnose_the_cylinder_misses/plan.md",
                   definitions=dict(miss="fit image error above the April network's on the row", large_miss=f"above it by more than {LARGE}"), sets={})
    for name in (*groups, "all"):
        for condition in CONDITIONS:
            part = [r for r in rows if (name == "all" or r["set"] == name) and r["condition"] == condition]
            block = dict(rows=len(part), fit_mean=mean(r["image_error"] for r in part), fit_median=float(np.median([r["image_error"] for r in part])),
                         april_mean=mean(r["april_image_error"] for r in part), april_median=float(np.median([r["april_image_error"] for r in part])),
                         fit_area_mean=mean(r["area_error"] for r in part), april_area_mean=mean(r["april_area_error"] for r in part),
                         fit_better_rows=sum(not r["miss"] for r in part), misses=sum(r["miss"] for r in part), large_misses=sum(r["large_miss"] for r in part),
                         status={s: sum(r["status"] == s for r in part) for s in sorted({r["status"] for r in part})},
                         background_maps=sum(r["bodies_kept"] == 0 for r in part), causes={})
            for cause in CAUSES:                                     # the size of a cause: the mean with its rows set to the April network's error
                mine = [r for r in part if r["main_cause"] == cause]
                block["causes"][cause] = dict(misses=len(mine), large_misses=sum(r["large_miss"] for r in mine), cases=[r["case"] for r in mine if r["large_miss"]],
                                              mean_if_these_rows_scored_as_april=mean(r["april_image_error"] if r["main_cause"] == cause else r["image_error"] for r in part))
            ended = [r for r in part if r.get("refused_image_error") is not None]
            block["refused_bodies"] = dict(rows=len(ended), better_than_returned=sum(r["refused_better_than_returned"] for r in ended),
                                           better_than_april=sum(r["refused_better_than_april"] for r in ended),
                                           mean_if_every_refused_body_were_kept=mean(r.get("refused_image_error") if r.get("refused_image_error") is not None else r["image_error"] for r in part),
                                           mean_if_kept_only_when_nothing_was_returned=mean(r["refused_image_error"] if r["bodies_kept"] == 0 and r.get("refused_image_error") is not None
                                                                                            else r["image_error"] for r in part))
            summary["sets"].setdefault(name, {})[condition] = block
    # added after the first run, outside the plan: the same means split by the number of true cylinders, and by how a stopping miss ended
    summary["by_true_cylinders"] = {}
    for condition in CONDITIONS:
        for count in sorted({r["true_cylinders"] for r in rows}):
            part = [r for r in rows if r["condition"] == condition and r["true_cylinders"] == count]
            found = [r for r in part if r["bodies_kept"] == count]
            summary["by_true_cylinders"].setdefault(condition, {})[str(count)] = dict(
                rows=len(part), fit_mean=mean(r["image_error"] for r in part), april_mean=mean(r["april_image_error"] for r in part),
                fit_area_mean=mean(r["area_error"] for r in part), april_area_mean=mean(r["april_area_error"] for r in part),
                misses=sum(r["miss"] for r in part), large_misses=sum(r["large_miss"] for r in part), rows_with_every_cylinder_found=len(found),
                fit_mean_when_all_found=mean(r["image_error"] for r in found), april_mean_when_all_found=mean(r["april_image_error"] for r in found))
    summary["how_stopping_misses_ended"] = {}
    for r in rows:
        if r["miss"] and r["main_cause"].startswith("stopping"):
            how = ("the next body came too close to another" if r.get("last_bounds_reason") == "insufficient_pair_clearance" else
                   "the next body did not lower the held-out error enough" if r["status"] == "insufficient_receiver_gain" else f"other: {r['status']}")
            block = summary["how_stopping_misses_ended"].setdefault(r["condition"], {}).setdefault(how, dict(misses=0, large_misses=0, at_the_work_cap=0))
            block["misses"] += 1
            block["large_misses"] += int(r["large_miss"])
            block["at_the_work_cap"] += int(r.get("last_fit_stop") == "TRIAL_SOLVE_CAP")
    RUN.mkdir(parents=True, exist_ok=True)
    with (RUN/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    (RUN/"summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    (RUN/"checks.json").write_text(json.dumps(checks, indent=1)+"\n")
    np.savez_compressed(RUN/"refused_maps.npz", **{"/".join(k): v for k, v in refused_maps.items()})
    print(json.dumps({k: v for k, v in checks.items() if k != "saved_scores_of_another_file"}, indent=1), "another file:", len(checks["saved_scores_of_another_file"]))
    for name, by in summary["sets"].items():
        for condition, b in by.items():
            print(f"\n{name} {condition}: rows {b['rows']} fit mean {b['fit_mean']:.3f} median {b['fit_median']:.3f} | April mean {b['april_mean']:.3f} median {b['april_median']:.3f} "
                  f"| misses {b['misses']} large {b['large_misses']} background maps {b['background_maps']} | {b['status']}")
            for cause, c in b["causes"].items():
                if c["misses"]:
                    print(f"   {cause:28s} misses {c['misses']:2d} large {c['large_misses']:2d} -> mean {c['mean_if_these_rows_scored_as_april']:.3f}  {c['cases']}")
            r = b["refused_bodies"]
            print(f"   refused bodies drawn: {r['rows']}; better than returned {r['better_than_returned']}; better than April {r['better_than_april']}; "
                  f"mean if all kept {r['mean_if_every_refused_body_were_kept']:.3f}; if kept only when nothing was returned {r['mean_if_kept_only_when_nothing_was_returned']:.3f}")


if __name__ == "__main__":
    sys.exit(main())
