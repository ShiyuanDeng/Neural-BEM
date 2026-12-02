"""Activity 41: area error at the truth level for saved maps whose report has none, with checks.

Scoring only: no fit, no network run, no forward solve. The metric is ``area()`` and ``supports()`` of
experiments/rescore_blind_tests/rescore.py, unchanged. Three checks come first:

1. Activity 38's committed-fit maps give its saved area errors exactly (same code path as its scorer).
2. Activity 39's saved image errors are reproduced for look-ahead and for the floor (judge.json).
3. Activity 37's "area error, rod" (``strongest``) equals the truth-level reading on its saved, clipped maps.

Then activity 39's switch maps and truth-start floors are scored on area error. Its rows are development rows.
Plan: docs/iterations/recover_multiple_interfaces/41_visualise_the_latest_results_by_area_error/plan.md.

    PYTHONPATH=solvers:. python -B -m experiments.visualise_latest_results.score_area
"""
import csv
import json
from pathlib import Path

import numpy as np

from experiments.rescore_blind_tests.rescore import area, image_error, supports

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT/"results/multiple_interfaces"
A37, A38, A39 = (RES/"2026-12-02_test_measured_fresnel_targets", RES/"2026-12-02_test_off_distribution_cylinders",
                 RES/"2026-12-02_find_why_the_fit_drops_discs")
OUT = RES/"2026-12-02_visualise_the_latest_results"
GROUPS = ("control", "eps_plus_0.5", "eps_plus_1.0", "eps_plus_2.0", "noise_30")
SWITCHES = ("look_ahead", "joint_gain", "second_site", "more_work")
RESAMPLES, SEED = 10000, 20261202          # activity 39's resampling of the 72 geometries


def load(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z["relative_permittivity"], float)


def truth_level(image, truth):
    """Area error at the truth level, as rescore.py: (true support, map support) -> missing plus excess."""
    true, found = supports(image, truth)["truth_level"]
    return area(found, true)


def read_csv(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def truths():
    scenes = json.loads((A38/"truth_scoring_only/scenes.json").read_text())["scenes"]
    ids = [f"g{s['geometry']:03d}" for s in scenes]
    return {(g, sid): load(A38/"truth_scoring_only"/g/f"{sid}.npz") for g in GROUPS for sid in ids}, ids


def score(path, truth):
    """A missing map is the empty map, and is counted."""
    image = load(path) if path.is_file() else np.ones_like(truth)
    return dict(missing_map=not path.is_file(), image_error=image_error(image, truth), **truth_level(image, truth))


def check_38(truth):
    saved = {(r["group"], r["scene"]): r for r in read_csv(A38/"scores/per_row.csv") if r["method"] == "fit" and r["variant"] == "main"}
    worst = 0.
    for (group, sid), row in saved.items():
        mine = score(A38/"maps/fit"/group/sid/"prediction.npz", truth[group, sid])
        worst = max(worst, abs(mine["area_error"]-float(row["area_error"])), abs(mine["image_error"]-float(row["image_error"])))
    return dict(rows=len(saved), largest_difference=worst, passed=worst == 0.)


def check_37():
    from experiments.test_measured_fresnel_targets import truth as T
    worst, rows = 0., 0
    for row in read_csv(A37/"scores/per_row.csv"):
        path = A37/"maps"/row["method"]/row["case"]/"map.npz"
        bodies = T.PUBLISHED[row["target"]]
        image = np.ones((64, 64)) if row["failed"] == "True" or not path.is_file() else T.clip(load(path))
        mine = truth_level(image, T.raster(bodies))["area_error"]
        worst, rows = max(worst, abs(mine-float(row["area_error_strongest"]))), rows+1
    return dict(rows=rows, largest_difference=worst, passed=worst < 1e-12)


def interval(diff, index):
    """Mean of the 72 x 5 differences, with the 95% interval of resampled geometries (each with its five rows)."""
    means = diff[index].mean(axis=(1, 2))
    return dict(mean=float(diff.mean()), low=float(np.quantile(means, .025)), high=float(np.quantile(means, .975)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    truth, ids = truths()
    checks = dict(activity38_fit_area_reproduced=check_38(truth), activity37_rod_area_is_truth_level=check_37())
    rows, discs = [], {r["scene"]: int(r["discs"]) for r in read_csv(A38/"scores/per_row.csv") if r["method"] == "fit"}
    sources = {"floor": A39/"floors", **{s: A39/"changes"/s for s in SWITCHES}, "committed": A38/"maps/fit"}
    for arm, folder in sources.items():
        for group in GROUPS:
            for sid in ids:
                rows.append(dict(arm=arm, group=group, scene=sid, discs=discs[sid],
                                 **score(folder/group/sid/"prediction.npz", truth[group, sid])))
    judge = json.loads((A39/"judge.json").read_text())
    mean = {a: float(np.mean([r["image_error"] for r in rows if r["arm"] == a])) for a in sources}
    checks["activity39_image_error_reproduced"] = dict(
        look_ahead=[mean["look_ahead"], judge["switches"]["look_ahead"]["mean_image_error"]],
        floor=[mean["floor"], judge["reference"]["floor"]], committed=[mean["committed"], judge["reference"]["committed"]],
        passed=all(abs(mean[k]-v) < 1e-12 for k, v in (("look_ahead", judge["switches"]["look_ahead"]["mean_image_error"]),
                                                     ("floor", judge["reference"]["floor"]), ("committed", judge["reference"]["committed"]))))
    checks["missing_maps"] = sum(r["missing_map"] for r in rows)
    if not all(c["passed"] for c in checks.values() if isinstance(c, dict)):
        raise SystemExit(f"A check failed; nothing written. {checks}")
    with (OUT/"area_activity39_per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    grid = {a: np.array([[next(r["area_error"] for r in rows if r["arm"] == a and r["group"] == g and r["scene"] == s)
                          for g in GROUPS] for s in ids]) for a in sources}             # (72 geometries, 5 groups)
    index = np.random.default_rng(SEED).integers(0, len(ids), (RESAMPLES, len(ids)))
    one = np.array([discs[s] == 1 for s in ids])
    summary = dict(
        schema="area-activity39/1", label="computed for activity 41's page; development rows; descriptive, outside activity 39's rules",
        metric="area error at the truth level: rescore.py area() and supports(), unchanged", checks=checks,
        mean={a: dict(all=float(v.mean()), **{g: float(v[:, i].mean()) for i, g in enumerate(GROUPS)},
                      **{f"discs_{n}": float(v[np.array([discs[s] == n for s in ids])].mean()) for n in (1, 2, 3)})
              for a, v in grid.items()},
        committed_minus_switch={s: dict(**interval(grid["committed"]-grid[s], index), better=int(((grid["committed"]-grid[s]) > 0).sum()),
                                        worse=int(((grid["committed"]-grid[s]) < 0).sum()), same=int(((grid["committed"]-grid[s]) == 0).sum()),
                                        one_disc_change=float((grid[s]-grid["committed"])[one].mean()))
                                for s in SWITCHES},
        resampling=dict(resamples=RESAMPLES, seed=SEED, unit="geometry, with its five rows"))
    (OUT/"area_activity39_summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    print(json.dumps(checks, indent=1))
    for a in sources:
        print(f"{a:12s}", " ".join(f"{summary['mean'][a][k]:.3f}" for k in ("all", *GROUPS)))
    print({s: {k: round(v, 3) if isinstance(v, float) else v for k, v in d.items()} for s, d in summary["committed_minus_switch"].items()})


if __name__ == "__main__":
    main()
