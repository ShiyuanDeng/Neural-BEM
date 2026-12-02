"""Activity 33: rescore the saved blind maps of activities 12, 16, 18, 19, 29 and 32 on image error and area error.

Scoring only. It reads saved maps and the truth of scenes that are already unsealed: no fit, no network run, no
forward solve. Hole counts and cavity calls are copied from each activity's saved scores, as diagnostics.
Rules: docs/iterations/recover_multiple_interfaces/33_rescore_the_blind_tests_by_image_and_area_error/plan.md.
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

ROOT = Path(__file__).resolve().parents[2]
for folder in ("reconstruct_a_released_ring", "diagnose_ring_recovery"):
    sys.path.insert(0, str(ROOT/"experiments"/folder))
import released_ring as RR  # noqa: E402
import ring_diagnostic as D  # noqa: E402
import topology as T  # noqa: E402

RESULTS = ROOT/"results/multiple_interfaces"
RUN = RESULTS/"2026-12-02_rescore_the_blind_tests"
RESAMPLES, SEED = 10000, 20261201              # the paired interval of activity 12
LIMIT = 1e-9                                   # a saved contrast error must be reproduced to this
SMALL = 10                                     # a cohort with fewer scenes carries numbers only
READINGS = ("truth_level", "own_half_peak")
TOPOLOGIES = ("outer_only", "outer_plus_nested")
FOLDERS = dict(a12="2026-12-01_run_final_single_view_comparison", a16="2026-12-01_replicate_ring_recovery",
               a18="2026-12-01_validate_the_revised_schedule", a19="2026-12-01_test_the_fine_mesh",
               a29="2026-12-01_test_the_air_core_fit_blind", a32_zeros="2026-12-01_test_the_checked_network_blind",
               a32_transfer="2026-12-01_test_the_checked_network_transfer")
LABELS = dict(a12="activity 12, CYLINDER", a16="activity 16, zeros", a18="activity 18, zeros", a19="activity 19, zeros",
              a29="activity 29, zeros", a32_zeros="activity 32, zeros", a32_transfer="activity 32, sixes and nines")
SCHEDULES = dict(a18=dict(original="primary", moves33="primary", nodes128="primary"),          # schedule -> its deciding call
                 a19=dict(original="primary", nodes128="at_fit_resolution"))
PAIRS = dict(                                   # (first, second): the difference is second minus first, positive favours the first
    a16=[("two_fit", "solid")],
    a18=[("two_fit_original", "solid_original"), ("two_fit_moves33", "solid_moves33"), ("two_fit_nodes128", "solid_nodes128"),
         ("two_fit_moves33", "two_fit_original"), ("two_fit_nodes128", "two_fit_original")],
    a19=[("two_fit_original", "solid_original"), ("two_fit_nodes128", "solid_nodes128"), ("two_fit_nodes128", "two_fit_original")],
    a29=[("two_fit", "learned"), ("air_core", "learned"), ("two_fit", "bim"), ("air_core", "bim"), ("air_core", "two_fit"), ("learned", "bim")],
    a32_zeros=[("checked_held_out", "network"), ("checked_held_out", "network_interpolated"), ("checked_replay", "network"),
               ("network_interpolated", "network"), ("two_fit", "network")],
    a32_transfer=[("checked_held_out", "network"), ("checked_held_out", "network_interpolated"), ("network_interpolated", "network")])
POST_HOC = ("post hoc recovery reading: set after the scenes were unsealed. Contrast error was a secondary number in the plans of "
            "activities 16, 18, 19 and 29; no verdict rested on it")
LOCKED = ("locked primary for the selector against each control, clean and noisy apart (activity 12). The all-rows line and any other "
          "pair are exploratory")
ADDED = dict(a12=[("bounded_raw", "april"), ("bounded_raw", "october"), ("bounded_raw", "bim")])   # not in the plan: see added()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text())


def read_csv(path):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle))


def load_map(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z["relative_permittivity"]).astype(float)


def image_error(image, truth):
    """The norm of the map minus the truth, over the norm of the truth minus the background."""
    return float(np.linalg.norm(image-truth)/np.linalg.norm(truth-1.))


def area(found, true):
    """Missing plus excess support area over the true support area, in pixels."""
    size = int(true.sum())
    missing, excess = int((true & ~found).sum())/size, int((found & ~true).sum())/size
    return dict(area_error=missing+excess, missing=missing, excess=excess)


def supports(image, truth, cylinders=False):
    """The true and the map support under each reading of the plan."""
    true = RR.wall(truth)
    out = dict(truth_level=(true, RR.wall(image, float(truth.max()-1.))),
               own_half_peak=(true, RR.wall(image) if image.max() > 1. else np.zeros_like(true)))
    if cylinders:                               # every cylinder counts, down to half the weakest one's contrast
        material = truth > 1.
        out["every_cylinder"] = (material, image-1. >= .5*float((truth[material]-1.).min()))
    return out


def score_map(image, truth, cylinders=False):
    row = dict(image_error=image_error(image, truth))
    for reading, (true, found) in supports(image, truth, cylinders).items():
        row.update({f"{key}_{reading}": value for key, value in area(found, true).items()})
    return row


def limits(target, cylinders=False):
    """Check 4: a target against itself scores 0, and the background map scores 1."""
    same, empty = score_map(target, target, cylinders), score_map(np.ones_like(target), target, cylinders)
    if any(same.values()) or abs(empty["image_error"]-1.) > 1e-12 or any(v != 1. for k, v in empty.items() if k.startswith("area_error")):
        raise SystemExit("The metric fails its limits on a truth.")
    return 1


class Cohort:
    """The rows of one cohort: one per observation and arm."""

    def __init__(self, key, cylinders=False):
        self.key, self.run, self.cylinders, self.rows, self.hashes_checked = key, RESULTS/FOLDERS[key], cylinders, [], 0

    def add(self, base, arm, kind, path, truth, expected, usable=True, **diagnostics):
        """Score one map. A missing or unusable map is scored as the background map; a wrong hash stops the run."""
        failed = not usable or not Path(path).is_file()
        digest = None if failed else sha(path)
        if not failed:
            if digest != expected:
                raise SystemExit(f"{path}: the map is not the frozen one. Scoring stops.")
            self.hashes_checked += 1
        image = np.ones_like(truth) if failed else load_map(path)
        if image.shape != truth.shape or not np.isfinite(image).all():
            raise SystemExit(f"{path}: not a finite map on the truth's grid.")
        self.rows.append(dict(cohort=self.key, **base, arm=arm, kind=kind, failed=failed, map_sha256=digest,
                              **score_map(image, truth, self.cylinders), **diagnostics))


def flag(text):
    return None if text in (None, "") else text == "True"


def mnist_cohorts(checks):
    """Activities 16 to 32: rings and filled copies of MNIST scenes."""
    archive = RR.load_archive()                              # hash-checked; numpy arrays only
    truths, labels = archive["data"]["epsilon_gt"], np.asarray(archive["params"]["label"])
    del archive
    cohorts = {}
    for key in ("a16", "a18", "a19", "a29", "a32_zeros", "a32_transfer"):
        cohort = cohorts[key] = Cohort(key)
        run, freeze = cohort.run, read_json(cohort.run/"freeze.json")
        if sha(run/"cohort_source.json") != freeze["cohort_source_sha256"]:
            raise SystemExit(f"{key}: the cohort file is not the frozen one.")
        source = read_json(run/"cohort_source.json")
        saved = read_csv(run/"scores/per_observation.csv")
        truth_of = {}
        for scene in sorted({o["scene"] for o in source["observations"].values()}):
            truth = np.asarray(truths[scene], float)
            control = D.fill_hole(truth)[0]
            if T.holes(RR.wall(control)):
                raise SystemExit(f"{key} scene {scene}: the filled copy has a hole at the truth level.")
            truth_of[scene] = dict(ring=truth, copy=control)
            checks["truths_within_metric_limits"][key] = checks["truths_within_metric_limits"].get(key, 0)+limits(truth)+limits(control)
        checks["copies_without_a_hole_at_truth_level"][key] = len(truth_of)

        def fit(schedule, case, topology):
            name = f"cases/{schedule}/{case}/{topology}/prediction.npz" if key != "a16" else f"cases/{case}/{topology}/prediction.npz"
            return run/name, frozen_fit[name]

        def signed(call, solid, nested):
            """The map a signed call names, with the hash it signed."""
            if call["selection_status"] != "selected":
                return solid[0], None, False
            path, expected = nested if call["selected_topology"] == "outer_plus_nested" else solid
            if expected != call["selected_map_sha256"]:
                raise SystemExit(f"{key}: a signed call names another map than the frozen one.")
            return path, expected, True

        if key == "a16":
            frozen_fit = {e["file"]: e["sha256"] for e in freeze["entries"]}
            if sha(run/"cavity_calls.json") != freeze["cavity_calls_sha256"]:
                raise SystemExit("a16: the calls file is not the frozen one.")
            calls = dict(original={c: dict(primary=v) for c, v in read_json(run/"cavity_calls.json")["calls"].items()})
            schedules, usable = dict(original="primary"), {(e["case"], e["topology"]): e["valid"] for e in freeze["entries"]}
            diagnostics = {("original", r["case"]): r for r in saved}
        elif key in ("a18", "a19", "a29", "a32_zeros"):
            frozen_fit = {k: v for k, v in freeze["files"].items() if k.endswith(".npz")}
            schedules = SCHEDULES.get(key, dict(original="primary"))
            for schedule in schedules:
                if sha(run/f"calls_{schedule}.json") != freeze["files"][f"calls_{schedule}.json"]:
                    raise SystemExit(f"{key}: calls_{schedule}.json is not the frozen one.")
            calls = {s: read_json(run/f"calls_{s}.json")["calls"] for s in schedules}
            receipts = read_json(run/"method_receipts.json")["maps"]
            usable = {(s, c, t): receipts[f"{s}/{c}/{t}"]["usable"] for s in schedules for c in source["observations"] for t in TOPOLOGIES}
            column = dict(a18="schedule", a19="arm").get(key)
            diagnostics = {(r[column], r["case"]): r for r in saved} if column else {}
        if key == "a29":
            if sha(run/"calls_air_core.json") != freeze["calls_air_core_sha256"]:
                raise SystemExit("a29: calls_air_core.json is not the frozen one.")
            air_calls, primary = read_json(run/"calls_air_core.json")["calls"], read_json(run/"method_lock.json")["primary_reading"]
            diagnostics = {(r["method"], r["case"]): r for r in saved if f"{r['reading']}/{r['size']}" == primary[r["method"]]}
        if key.startswith("a32"):
            if sha(run/"verifier/calls.json") != freeze["verifier"]["calls"]:
                raise SystemExit(f"{key}: the verifier's calls are not the frozen ones.")
            checked = read_json(run/"verifier/calls.json")["calls"]
            diagnostics = {(r["method"], r["case"]): r for r in saved if r["reading"] == "primary"}

        def seen(method, case):
            r = diagnostics.get((method, case), {})
            return dict(call=flag(r.get("call")), ring_found=flag(r.get("ring_found")), copy_hole=flag(r.get("copy_hole")))

        for case, o in source["observations"].items():
            truth = truth_of[o["scene"]][o["object"]]
            base = dict(case=case, scene=o["scene"], digit=int(labels[o["scene"]]), object=o["object"], noise_level=o["noise_level"])
            if key != "a32_transfer":                                   # the fits: the rule's selection and its two component maps
                for schedule, deciding in schedules.items():
                    tag = "" if len(schedules) == 1 else f"_{schedule}"
                    ok = (lambda t: usable[(case, t)]) if key == "a16" else (lambda t: usable[(schedule, case, t)])
                    solid, nested = fit(schedule, case, "outer_only"), fit(schedule, case, "outer_plus_nested")
                    call = calls[schedule][case][deciding]
                    path, expected, selected = signed(call, solid, nested)
                    if key in ("a16", "a18", "a19"):
                        r = diagnostics[(schedule, case)]
                        shown = dict(call=flag(r["call"]), ring_found=r["outcome"] == "found" if o["object"] == "ring" else None,
                                     copy_hole=r["outcome"] == "false_hole" if o["object"] == "copy" else None)
                        if shown["call"] != bool(call["cavity"]):
                            raise SystemExit(f"{key} {schedule} {case}: the saved call is not the deciding call.")
                    else:
                        shown = seen("two_fit", case)
                    cohort.add(base, f"two_fit{tag}", "method", path, truth, expected,
                               usable=selected and ok(call["selected_topology"]), **shown)
                    cohort.add(base, f"solid{tag}", "component", *solid[:1], truth, solid[1], usable=ok("outer_only"))
                    cohort.add(base, f"nested{tag}", "component", *nested[:1], truth, nested[1], usable=ok("outer_plus_nested"))
            if key == "a29":
                others = freeze["other_methods"]
                air = (run/"air_core/cases"/case/"prediction.npz", others[f"air_core/{case}"]["prediction.npz"])
                path, expected, selected = signed(air_calls[case]["primary"], fit("original", case, "outer_only"), air)
                cohort.add(base, "air_core", "method", path, truth, expected, usable=selected, **seen("air_core", case))
                cohort.add(base, "air_core_nested", "component", air[0], truth, air[1])
                for method in ("bim", "learned"):
                    cohort.add(base, method, "method", run/"maps"/method/f"{case}.npz", truth, others[f"{method}/{case}"], **seen(method, case))
            if key.startswith("a32"):
                net = freeze["network"][case]
                cohort.add(base, "network", "method", run/"maps/learned"/f"{case}.npz", truth, net["measured_inputs"], **seen("network", case))
                cohort.add(base, "network_interpolated", "method", run/"verifier/maps_held_out/fresh"/f"{case}.npz", truth,
                           net["held_out_inputs_map"], **seen("network_interpolated", case))
                for arm in ("held_out",)+(("replay",) if key == "a32_zeros" else ()):
                    check = checked.get(f"{arm}/fresh/{case}")
                    failed = check is None or bool(check.get("failed"))        # a failed check may lack its hole count: read nothing from it
                    decision = "check failed" if failed else "none proposed" if not check["holes"] else "kept" if check["cavity"] else "filled"
                    cohort.add(base, f"checked_{arm}", "method", run/"verifier/selected"/arm/"fresh"/f"{case}.npz", truth,
                               freeze["verifier"].get(f"{arm}/{case}"), usable=not failed, decision=decision, **seen(f"checked_{arm}", case))
    return cohorts


def cylinder_cohort(checks):
    """Activity 12: the 24 final CYLINDER cases, clean and with 5% noise. The reserve is never read."""
    from experiments.run_final_single_view_comparison import freeze_and_score as F
    import neutral_inputs as N
    cohort = Cohort("a12", cylinders=True)
    record, source = read_json(cohort.run/"freeze.json"), read_json(cohort.run/"cohort.json")
    cases = record["cases"]
    if source["final_sha256"] != record["cohort_sha256"] or [N.case_id(i) for i in source["final"]["evaluation"]] != cases:
        raise SystemExit("a12: the frozen cases are not the final cohort.")
    index_of = {N.case_id(i): i for i in source["final"]["evaluation"]}
    data = N.load_archive()["data"]                           # hash-checked; truth is read for the 24 final cases only
    truths = {case: np.asarray(data["epsilon_gt"][index_of[case]], float) for case in cases}
    del data
    checks["truths_within_metric_limits"]["a12"] = sum(limits(t, True) for t in truths.values())
    entries = {(e["condition"], e["case"], e["arm"]): e for e in record["entries"]}
    saved = {(r["condition"], r["case"], r["arm"]): r for r in read_csv(cohort.run/"scores/per_case.csv")}
    for condition, level in zip(F.CONDITIONS, (0., .05)):
        for case in cases:
            base = dict(case=case, scene=index_of[case], object="case", noise_level=level)
            for arm in F.ARMS:
                e, r = entries[condition, case, arm], saved[condition, case, arm]
                cohort.add(base, arm, "method", cohort.run/e["file"], truths[case], e.get("sha256"), usable=e["valid"],
                           true_components=int(r["true_components"]), predicted_components=int(r["predicted_components"]))
    checks["cylinder_reserve_read"] = False
    cohort.order, cohort.saved = [index_of[c] for c in cases], saved
    return cohort, F


def cells_of(key):
    if key == "a12":
        return dict(clean=("case", False), noisy=("case", True)), dict(case=("clean", "noisy"))
    return ({f"{kind}_{tag}": (kind, noisy) for kind in ("ring", "copy") for tag, noisy in (("clean", False), ("noisy", True))},
            dict(ring=("ring_clean", "ring_noisy"), copy=("copy_clean", "copy_noisy")))


def metrics_of(key):
    return ["image_error"]+[f"area_error_{r}" for r in READINGS+(("every_cylinder",) if key == "a12" else ())]


def tables(cohort, scenes, keep=None):
    """value[arm][cell][metric]: one number per scene, in the order of `scenes`. The cell `all_rows` is each scene's mean over its rows."""
    cells, _ = cells_of(cohort.key)
    extra = [f"{part}_truth_level" for part in ("missing", "excess")]
    value, position = {}, {s: i for i, s in enumerate(scenes)}
    for row in cohort.rows:
        if keep is not None and not keep(row):
            continue
        cell = next(c for c, (kind, noisy) in cells.items() if kind == row["object"] and noisy == (row["noise_level"] > 0))
        for metric in metrics_of(cohort.key)+extra:
            slot = value.setdefault(row["arm"], {}).setdefault(cell, {}).setdefault(metric, np.full(len(scenes), np.nan))
            slot[position[row["scene"]]] = row[metric]
    for arm, by_cell in value.items():
        by_cell["all_rows"] = {metric: np.mean([by_cell[c][metric] for c in cells], axis=0) for metric in next(iter(by_cell.values()))}
    if any(np.isnan(v).any() for by_cell in value.values() for by_metric in by_cell.values() for v in by_metric.values()):
        raise SystemExit(f"{cohort.key}: a scene lacks a row.")
    return value


def compare(value, first, second, metrics, kinds, resamples, read=True):
    """One pair: per metric and cell, the mean of second minus first with its paired interval, and the plan's reading."""
    out = {}
    for metric in metrics:
        by_cell = {}
        for cell in value[first]:
            difference = value[second][cell][metric]-value[first][cell][metric]
            low, high = np.quantile(difference[resamples].mean(axis=1), [.025, .975])
            by_cell[cell] = dict(mean_first=float(value[first][cell][metric].mean()), mean_second=float(value[second][cell][metric].mean()),
                                 mean_difference=float(difference.mean()), interval_95=[float(low), float(high)],
                                 first_better=int((difference > 0).sum()), second_better=int((difference < 0).sum()), ties=int((difference == 0).sum()))
        reading = {}
        for kind, pair in kinds.items():
            lows, highs = [by_cell[c]["interval_95"][0] for c in pair], [by_cell[c]["interval_95"][1] for c in pair]
            reading[kind] = ("numbers only" if not read else f"{first} ahead" if min(lows) > 0 else f"{second} ahead" if max(highs) < 0 else "not shown")
        out[metric] = dict(cells=by_cell, reading=reading)
    return out


def summarise(cohort, pairs, scenes=None, keep=None, read=True):
    cells, kinds = cells_of(cohort.key)
    scenes = scenes or sorted({r["scene"] for r in cohort.rows if keep is None or keep(r)})
    value = tables(cohort, scenes, keep)
    resamples = np.random.default_rng(SEED).integers(len(scenes), size=(RESAMPLES, len(scenes)))
    read = read and len(scenes) >= SMALL
    arms = {arm: {cell: {metric: dict(mean=float(v.mean()), median=float(np.median(v))) for metric, v in by_metric.items()}
                  for cell, by_metric in by_cell.items()} for arm, by_cell in value.items()}
    diagnostics = {}
    for row in cohort.rows:
        if (keep is None or keep(row)) and row["kind"] == "method":
            cell = next(c for c, (kind, noisy) in cells.items() if kind == row["object"] and noisy == (row["noise_level"] > 0))
            d = diagnostics.setdefault(row["arm"], {}).setdefault(cell, dict(rows=0, failed=0, cavity_calls=0, rings_found=0, copy_holes=0))
            d["rows"] += 1
            d["failed"] += int(row["failed"])
            for name, column in (("cavity_calls", "call"), ("rings_found", "ring_found"), ("copy_holes", "copy_hole")):
                d[name] += int(bool(row.get(column)))
    return dict(scenes=len(scenes), reading_allowed=read, arms=arms, diagnostics=diagnostics,
                pairs={f"{a} | {b}": compare(value, a, b, metrics_of(cohort.key), kinds, resamples, read) for a, b in pairs})


def check_effect(cohort):
    """Activity 32: what the check changed. Where it keeps a hole or finds none, the map must be the baseline's, unchanged."""
    by = {(r["case"], r["arm"]): r for r in cohort.rows}
    out = {}
    for arm, baseline in (("checked_held_out", "network_interpolated"), ("checked_replay", "network")):
        mine = [r for r in cohort.rows if r["arm"] == arm]
        if not mine:
            continue
        groups, surprises = {}, []
        for r in mine:
            b = by[r["case"], baseline]
            g = groups.setdefault(f"{r['object']}_{'noisy' if r['noise_level'] > 0 else 'clean'}",
                                  dict(rows=0, unevaluable=0, decisions={}, changed=0, change={m: [] for m in metrics_of(cohort.key)}))
            g["rows"] += 1
            g["decisions"][r["decision"]] = g["decisions"].get(r["decision"], 0)+1
            if r["failed"] or b["failed"]:                    # a background score stands in for a missing map: whether it changed cannot be said
                g["unevaluable"] += 1
                continue
            changed = r["map_sha256"] != b["map_sha256"] and not np.array_equal(load_map_of(cohort, r), load_map_of(cohort, b))
            if changed != (r["decision"] == "filled"):       # the map changed without a fill, or a fill left it unchanged
                surprises.append(dict(case=r["case"], decision=r["decision"], changed=bool(changed)))
            if changed:
                g["changed"] += 1
                for metric in g["change"]:
                    g["change"][metric].append(r[metric]-b[metric])
        for g in groups.values():                               # the change is checked minus baseline: negative is an improvement
            g["change"] = {m: dict(mean=float(np.mean(v)) if v else None, improved=int(sum(x < 0 for x in v)), worsened=int(sum(x > 0 for x in v)),
                                   unchanged=int(sum(x == 0 for x in v)), sum_over_rows=float(np.sum(v))) for m, v in g["change"].items()}
        out[f"{arm} against {baseline}"] = dict(cells=groups, maps_changed_without_a_fill_or_fills_without_a_change=surprises)
    return out


PATHS = {}


def load_map_of(cohort, row):
    return load_map(PATHS[cohort.key, row["case"], row["arm"]])


def reproduce(cohorts, checks):
    """Check 1: every contrast error an earlier scorer saved is reproduced from the same map."""
    worst = {}

    def note(key, mine, theirs):
        if theirs in (None, ""):
            raise SystemExit(f"{key}: a saved contrast error is missing.")
        worst[key] = max(worst.get(key, 0.), abs(mine-float(theirs)))
        checks["contrast_errors_compared"][key] = checks["contrast_errors_compared"].get(key, 0)+1

    for key, cohort in cohorts.items():
        if key == "a12":
            for r in cohort.rows:
                condition = "evaluation_noise05" if r["noise_level"] > 0 else "evaluation"
                note(key, r["image_error"], cohort.saved[condition, r["case"], r["arm"]]["contrast_error"])
            continue
        if key.startswith("a32"):
            continue                                            # activity 32 saved no contrast error
        saved = read_csv(cohort.run/"scores/per_observation.csv")
        by = {(r["case"], r["arm"]): r["image_error"] for r in cohort.rows}
        for s in saved:
            if key == "a16":
                for arm, column in (("two_fit", "contrast_error_selected"), ("solid", "contrast_error_always_outer"), ("nested", "contrast_error_nested")):
                    note(key, by[s["case"], arm], s[column])
            elif key in ("a18", "a19"):
                schedule = s["schedule" if key == "a18" else "arm"]
                for arm, column in (("two_fit", "contrast_error"), ("solid", "contrast_error_outer_only"), ("nested", "contrast_error_outer_plus_nested")):
                    note(key, by[s["case"], f"{arm}_{schedule}"], s[column])
            elif s["reading"] == "truth_level" and s["size"] == "any":
                note(key, by[s["case"], s["method"]], s["contrast_error"])
    checks["contrast_error_worst_difference"] = worst
    if max(worst.values()) > LIMIT:
        raise SystemExit(f"A saved contrast error is not reproduced: {worst}")


def main():
    checks = dict(contrast_errors_compared={}, copies_without_a_hole_at_truth_level={}, truths_within_metric_limits={})
    cylinders, F = cylinder_cohort(checks)
    cohorts = dict(a12=cylinders, **mnist_cohorts(checks))
    for cohort in cohorts.values():                              # where each scored map is, for the check on what the check changed
        for row in cohort.rows:
            if not row["failed"] and cohort.key.startswith("a32"):
                sub = {"network": "maps/learned", "network_interpolated": "verifier/maps_held_out/fresh",
                       "checked_held_out": "verifier/selected/held_out/fresh", "checked_replay": "verifier/selected/replay/fresh"}.get(row["arm"])
                if sub:
                    PATHS[cohort.key, row["case"], row["arm"]] = cohort.run/sub/f"{row['case']}.npz"
    reproduce(cohorts, checks)

    summary = dict(schema="blind-rescore/1", plan="docs/iterations/recover_multiple_interfaces/33_rescore_the_blind_tests_by_image_and_area_error/plan.md",
                   resamples=RESAMPLES, seed=SEED, interval="95% percentile over paired scene resamples",
                   difference="second arm minus first arm; positive favours the first", cohorts={})
    for key, cohort in cohorts.items():
        pairs = [("finalist", arm) for arm in F.CONTROLS] if key == "a12" else PAIRS[key]
        block = summarise(cohort, pairs, scenes=getattr(cohort, "order", None))
        block.update(label=LABELS[key], status={m: POST_HOC for m in metrics_of(key)}, maps_scored=len(cohort.rows),
                     maps_with_hash_checked=cohort.hashes_checked, failed_maps=[(r["case"], r["arm"]) for r in cohort.rows if r["failed"]])
        if key == "a12":
            block["status"]["image_error"] = LOCKED
            # check 2: the interval code reproduces the saved intervals of activity 12
            old, worst = read_json(cohort.run/"scores/summary.json")["conditions"], 0.
            for cell, condition in (("clean", "evaluation"), ("noisy", "evaluation_noise05")):
                for arm in F.CONTROLS:
                    then, now = old[condition]["finalist_minus_controls"][arm], block["pairs"][f"finalist | {arm}"]["image_error"]["cells"][cell]
                    worst = max(worst, abs(then["mean_difference"]-now["mean_difference"]), *(abs(a-b) for a, b in zip(then["interval_95"], now["interval_95"])))
            checks["activity_12_intervals_worst_difference"] = worst
            if worst > 1e-12:
                raise SystemExit(f"The saved intervals of activity 12 are not reproduced: {worst}")
        if key.startswith("a32"):
            block["check_effect"] = check_effect(cohort)
        if key == "a32_transfer":
            block["by_digit_numbers_only"] = {str(d): summarise(cohort, pairs, keep=lambda r, d=d: r["digit"] == d, read=False) for d in (6, 9)}
        summary["cohorts"][key] = block
    checks.update(maps_scored=sum(len(c.rows) for c in cohorts.values()), maps_with_hash_checked=sum(c.hashes_checked for c in cohorts.values()),
                  failed_maps=sum(r["failed"] for c in cohorts.values() for r in c.rows))

    RUN.mkdir(parents=True, exist_ok=True)
    rows = [r for c in cohorts.values() for r in c.rows]
    with (RUN/"per_row.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)
    (RUN/"summary.json").write_text(json.dumps(summary, indent=1)+"\n")
    (RUN/"checks.json").write_text(json.dumps(checks, indent=1)+"\n")
    print(json.dumps(checks, indent=1))
    for key, block in summary["cohorts"].items():
        print(f"\n{block['label']}: {block['scenes']} scenes")
        for arm, by_cell in block["arms"].items():
            a = by_cell["all_rows"]
            print(f"  {arm:24s} image {a['image_error']['mean']:.3f}  area {a['area_error_truth_level']['mean']:.3f}  own half peak {a['area_error_own_half_peak']['mean']:.3f}")
        for name, pair in block["pairs"].items():
            for metric in ("image_error", "area_error_truth_level"):
                c = pair[metric]["cells"]["all_rows"]
                print(f"    {name:44s} {metric:24s} {c['mean_difference']:+.4f} [{c['interval_95'][0]:+.4f}, {c['interval_95'][1]:+.4f}]  {pair[metric]['reading']}")


def added():
    """Pairs added after the first look at the planned tables, so outside the plan: numbers only, no reading.

    Activity 12: the boundary fit alone against each released network and BIM. The plan compared only the selector with the others.
    """
    checks = dict(truths_within_metric_limits={})
    cylinders, _ = cylinder_cohort(checks)
    block = summarise(cylinders, ADDED["a12"], scenes=cylinders.order, read=False)
    record = dict(schema="blind-rescore-added/1", status="added after the first look at the planned tables; numbers only, no reading",
                  resamples=RESAMPLES, seed=SEED, difference="second arm minus first arm; positive favours the first",
                  cohorts=dict(a12=dict(label=LABELS["a12"], scenes=block["scenes"], pairs=block["pairs"])))
    (RUN/"added_after_first_look.json").write_text(json.dumps(record, indent=1)+"\n")
    for name, pair in block["pairs"].items():
        for metric in metrics_of("a12"):
            print(f"{name:28s} {metric:26s}", " | ".join(f"{cell}: {c['mean_difference']:+.4f} [{c['interval_95'][0]:+.4f}, {c['interval_95'][1]:+.4f}] "
                                                         f"{c['first_better']}/{c['second_better']}/{c['ties']}" for cell, c in pair[metric]["cells"].items()))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", default="planned", choices=("planned", "added"))
    {"planned": main, "added": added}[parser.parse_args().command]()
