"""Activity 28: every method on the 40 open activity 19 rows, scored with the same hole and copy rules.

Curve methods (ours): the free two-fit rule of activity 19, frozen, and the air-core fit of activity 27. Each makes a call.
Pixel methods (comparators): Born iterative at several settings, and the released October network. A pixel map makes no
call, so its map is read directly: a ring is found when the map shows the hole, a copy has a hole when the map shows one.
Rules: docs/iterations/recover_multiple_interfaces/28_compare_cavity_methods/plan.md.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

ROOT, SOURCE = S.ROOT, S.SOURCE
RUN = ROOT/"results/multiple_interfaces/2026-12-01_compare_cavity_methods"
AIR_CORE = ROOT/"results/multiple_interfaces/2026-12-01_test_the_air_core_fit"
BIM_GRID = tuple((updates, cutoff) for cutoff in (.2, .1, .05, .02) for updates in (10, 30))     # activity 07 froze 10 updates, cutoff 0.05
READINGS = ("truth_level", "own_half_peak")
SIZES = ("any", "ring_sized")


def label(updates, cutoff):
    return f"bim_u{updates}_c{cutoff:g}"


def launch(job):
    method, tag, case, extra = job
    output = RUN/"maps"/tag/f"{case}.npz"
    if output.exists():
        return dict(method=tag, case=case, returncode=None, note="exists; not rerun")
    entry = json.loads((SOURCE/"release_manifest.json").read_text())["files"][case]
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    done = subprocess.run([sys.executable, "-B", str(ROOT/"experiments/compare_cavity_methods/pixel_methods.py"), "--method", method, "--input",
                           str(SOURCE/"inputs"/f"{case}.npz"), "--input-sha256", entry["sha256"], "--output", str(output), *extra],
                          cwd=ROOT, capture_output=True, text=True)
    return dict(method=tag, case=case, returncode=done.returncode, started_utc=started,
                finished_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), stderr=done.stderr[-1200:])


def run(method, workers):
    """One map per row and setting, once each. A failure is recorded and kept."""
    if method == "bim":
        jobs = [("bim", label(u, c), case, ["--updates", str(u), "--cutoff", str(c)]) for u, c in BIM_GRID for case in S.observations()]
    else:
        jobs = [("learned", "learned", case, []) for case in S.observations()]
    with ThreadPoolExecutor(workers) as pool:
        records = list(pool.map(launch, jobs))
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN/f"launch_{method}.json").write_text(json.dumps(dict(source_commit=S.commit(), runs=records), indent=1)+"\n")
    print(f"{method}: {len(records)} runs, {sum(r['returncode'] == 0 for r in records)} returned 0, "
          f"{sum(r['returncode'] not in (0, None) for r in records)} nonzero")


def ring_sized(hole):
    import released_ring as RR
    return bool(hole.sum() >= RR.MIN_HOLE_PIXELS and ndimage.distance_transform_edt(hole).max() >= RR.MIN_DISC_RADIUS)


def read_map(image, is_ring, truth, grid_x, grid_y):
    """What a map shows, under both readings: for a ring whether the true hole is seen, for a copy which holes it has."""
    import released_ring as RR
    import ring_diagnostic as D
    import topology as T
    if is_ring:
        scored = RR.score_map(image, truth["truth"], grid_x, grid_y)
        out = {r: dict(shows_hole=bool(scored[r]["hole_seen"]), hole_iou=scored[r]["hole_iou"], other_holes=len(scored[r]["false_holes"]))
               for r in READINGS}
    else:
        scored = D.score_control(image, truth["control"], truth["air"], truth["hole"], truth["strong"])
        peak = float(truth["control"].max()-1.)
        masks = dict(truth_level=RR.wall(image, peak), own_half_peak=RR.wall(image) if image.max() > 1. else image > 1.)
        out = {}
        for r in READINGS:
            holes = T.holes(masks[r])
            out[r] = dict(holes=len(holes), ring_sized_holes=sum(ring_sized(h) for h in holes), largest_hole_pixels=max((int(h.sum()) for h in holes), default=0))
    return dict(contrast_error=scored["contrast_error"], **out)


def score():
    """One table for all methods on the same rows, and the per-method counts under each reading."""
    rows_in = S.observations()
    truths, grid_x, grid_y = S.truth_of(sorted({r["scene"] for r in rows_in.values()}))
    with (SOURCE/"scores/per_observation.csv").open() as handle:
        frozen = {r["case"]: r for r in csv.DictReader(handle) if r["arm"] == "original"}
    air = json.loads((AIR_CORE/"calls.json").read_text())["calls"]
    pixel = [label(u, c) for u, c in BIM_GRID]+["learned"]
    table, missing = [], []

    def image_of(path):
        with np.load(path, allow_pickle=False) as z:
            receipt = json.loads(z["receipts_json"].item()) if "receipts_json" in z.files else {}
            return np.asarray(z["relative_permittivity"], float), receipt

    for case, o in rows_in.items():
        is_ring, truth = o["object"] == "ring", truths[o["scene"]]
        base = dict(case=case, scene=o["scene"], object=o["object"], noise_level=o["noise_level"])
        outer = SOURCE/"cases/original"/case/"outer_only/prediction.npz"
        curve = dict(two_fit=(frozen[case]["call"] == "True", SOURCE/"cases/original"/case/"outer_plus_nested/prediction.npz"),
                     air_core=(bool(air[case]["call"]["cavity"]), AIR_CORE/"cases"/case/"prediction.npz"))
        for method, (call, nested) in curve.items():                 # a curve method selects the nested map on "cavity", else the solid map
            image, _ = image_of(nested if call else outer)
            seen = read_map(image, is_ring, truth, grid_x, grid_y)
            for r in READINGS:
                shows = seen[r]["shows_hole"] if is_ring else seen[r]["holes"] > 0
                table.append(dict(**base, method=method, kind="curve", reading=r, size="any", makes_call=True, call=call,
                                  ring_found=bool(is_ring and call and shows), copy_hole=bool((not is_ring) and (call or shows)),
                                  hole_iou=seen[r].get("hole_iou"), contrast_error=seen["contrast_error"]))
        for method in pixel:
            path = RUN/"maps"/method/f"{case}.npz"
            if not path.exists():
                missing.append((method, case))
                continue
            image, receipt = image_of(path)
            seen = read_map(image, is_ring, truth, grid_x, grid_y)
            for r in READINGS:
                for size in SIZES:
                    hole = (seen[r]["holes"] if size == "any" else seen[r]["ring_sized_holes"]) > 0 if not is_ring else None
                    table.append(dict(**base, method=method, kind="pixel", reading=r, size=size, makes_call=False, call=None,
                                      ring_found=bool(is_ring and seen[r]["shows_hole"]), copy_hole=bool(hole) if not is_ring else False,
                                      hole_iou=seen[r].get("hole_iou"), largest_copy_hole_pixels=seen[r].get("largest_hole_pixels"),
                                      contrast_error=seen["contrast_error"], data_misfit=receipt.get("final_relative_row_residual"),
                                      seconds=receipt.get("wall_seconds")))
    (RUN/"scores").mkdir(parents=True, exist_ok=True)
    with (RUN/"scores/per_observation.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in table for k in r)))
        writer.writeheader()
        writer.writerows(table)

    def counts(method, reading, size):
        mine = [r for r in table if r["method"] == method and r["reading"] == reading and r["size"] == size]
        out = {}
        for tag, noisy in (("clean", False), ("noisy", True)):
            part = [r for r in mine if (r["noise_level"] > 0) == noisy]
            rings = {r["scene"]: r["ring_found"] for r in part if r["object"] == "ring"}
            holes = {r["scene"]: r["copy_hole"] for r in part if r["object"] == "copy"}
            out[tag] = dict(rings_found=sum(rings.values()), copy_holes=sum(holes.values()),
                            scenes_succeeding=sum(rings[s] and not holes[s] for s in rings), rings=len(rings), copies=len(holes))
        out["scenes_succeeding_of_20"] = out["clean"]["scenes_succeeding"]+out["noisy"]["scenes_succeeding"]
        errors = [r["contrast_error"] for r in mine]
        out["mean_contrast_error"] = float(np.mean(errors)) if errors else None
        return out

    summary = dict(schema="cavity-method-comparison/1", missing=missing, methods={})
    for method in ("two_fit", "air_core", *pixel):
        variants = {f"{r}/{s}": counts(method, r, s) for r in READINGS for s in (SIZES if method in pixel else ("any",))}
        variants = {k: v for k, v in variants.items() if v["clean"]["rings"]}
        if not variants:
            continue
        primary = variants["truth_level/any"]
        best = max(variants, key=lambda k: variants[k]["scenes_succeeding_of_20"])
        summary["methods"][method] = dict(primary=primary, most_favourable_reading=best, most_favourable=variants[best], all=variants)
    check = summary["methods"]["two_fit"]["primary"]
    if (check["clean"]["rings_found"], check["noisy"]["rings_found"], check["clean"]["copy_holes"]+check["noisy"]["copy_holes"]) != (6, 5, 0):
        raise SystemExit("The frozen two-fit counts are not 6, 5 and 0 under this scorer.")
    bims = {m: v for m, v in summary["methods"].items() if m.startswith("bim_")}
    if bims:                                    # the BIM setting with the best showing on these rows, under its own most favourable reading
        def misfit(m):
            return float(np.mean([r["data_misfit"] for r in table if r["method"] == m and r["data_misfit"] is not None]))
        summary["best_bim"] = max(bims, key=lambda m: (bims[m]["most_favourable"]["scenes_succeeding_of_20"], -misfit(m)))
        summary["bim_mean_data_misfit"] = {m: misfit(m) for m in bims}
    ours = {m: summary["methods"][m]["primary"]["scenes_succeeding_of_20"] for m in ("two_fit", "air_core") if m in summary["methods"]}
    rivals = {m: summary["methods"][m]["most_favourable"]["scenes_succeeding_of_20"]
              for m in ([summary.get("best_bim")] if bims else [])+(["learned"] if "learned" in summary["methods"] else [])}
    summary["comparison"] = dict(rule="a version of ours beats a comparator when it has more scenes succeeding of 20 than the comparator has "
                                      "under the comparator's most favourable reading; a scene succeeds when its ring is found and its copy has no hole",
                                 ours=ours, comparators=rivals, beats_all={m: bool(rivals) and all(v > c for c in rivals.values()) for m, v in ours.items()})
    (RUN/"scores/summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    for method, s in summary["methods"].items():
        p, b = s["primary"], s["most_favourable"]
        print(f"{method:16s} rings {p['clean']['rings_found']}/{p['noisy']['rings_found']} copy holes {p['clean']['copy_holes']}+{p['noisy']['copy_holes']} "
              f"scenes {p['scenes_succeeding_of_20']}/20 | most favourable ({s['most_favourable_reading']}): {b['scenes_succeeding_of_20']}/20 "
              f"| contrast error {p['mean_contrast_error']:.2f}")
    print(json.dumps(summary["comparison"], indent=1), "best BIM:", summary.get("best_bim"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "score"))
    parser.add_argument("--method", choices=("bim", "learned"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.command == "run":
        run(args.method, args.workers)
    else:
        score()
