"""Checks of activity 28 by opus-diagnostic. No truth is read except the summary's own two-fit counts.

maps     every comparator map, and every selected curve map, is 64 x 64, finite and within 1 to 2.5; failed runs listed;
         BIM's data misfit per setting; the learned model's raw output range; seconds per row.
repeat   five rows per method run a second time, into a scratch folder, must give byte-identical maps.
Rules: docs/iterations/recover_multiple_interfaces/28_compare_cavity_methods/plan.md.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from experiments.compare_cavity_methods.compare import AIR_CORE, BIM_GRID, RUN, SOURCE, label
from experiments.test_seeded_hole import seeded_hole as S

REPEAT_BIM = label(30, .1)          # the setting the scorer chose to stand for BIM


def load(path):
    with np.load(path, allow_pickle=False) as z:
        receipt = json.loads(z["receipts_json"].item()) if "receipts_json" in z.files else {}
        return np.asarray(z["relative_permittivity"]), receipt


def valid(image):
    return bool(image.shape == (64, 64) and np.isfinite(image).all() and image.min() >= 1. and image.max() <= 2.5)


def maps():
    methods = [label(u, c) for u, c in BIM_GRID]+["learned"]
    bad, per_method = [], {}
    for method in methods:
        misfits, seconds, inference, low, high, residual_paths = [], [], [], [], [], []
        for case in S.observations():
            image, receipt = load(RUN/"maps"/method/f"{case}.npz")
            if not valid(image):
                bad.append(f"{method}/{case}")
            seconds.append(receipt["wall_seconds"])
            inference.append(receipt["inference_seconds"])
            if method == "learned":
                low.append(receipt["raw_map_min"])
                high.append(receipt["raw_map_max"])
            else:
                misfits.append(receipt["final_relative_row_residual"])
                residual_paths.append(receipt["relative_row_residual_per_update"])
        entry = dict(maps=len(seconds), mean_wall_seconds=float(np.mean(seconds)), mean_inference_seconds=float(np.mean(inference)))
        if method == "learned":
            entry.update(raw_min=float(min(low)), raw_max=float(max(high)), rows_below_1=int(sum(v < 1. for v in low)),
                         rows_above_2_5=int(sum(v > 2.5 for v in high)), median_raw_min=float(np.median(low)), median_raw_max=float(np.median(high)))
        else:
            first = [p[0] for p in residual_paths]
            entry.update(mean_data_misfit=float(np.mean(misfits)), min_data_misfit=float(min(misfits)), max_data_misfit=float(max(misfits)),
                         mean_first_update_residual=float(np.mean(first)), mean_last_update_residual=float(np.mean([p[-1] for p in residual_paths])),
                         updates=len(residual_paths[0]))
        per_method[method] = entry
    curve = 0
    calls = json.loads((AIR_CORE/"calls.json").read_text())["calls"]
    frozen = json.loads((SOURCE/"calls_original.json").read_text())["calls"]
    for case in S.observations():
        for path in (SOURCE/"cases/original"/case/("outer_plus_nested" if frozen[case]["primary"]["cavity"] else "outer_only")/"prediction.npz",
                     AIR_CORE/"cases"/case/"prediction.npz" if calls[case]["call"]["cavity"] else SOURCE/"cases/original"/case/"outer_only/prediction.npz"):
            curve += 1
            if not valid(load(path)[0]):
                bad.append(str(path.relative_to(S.ROOT)))
    failures = []
    for method in ("bim", "learned"):
        launch = json.loads((RUN/f"launch_{method}.json").read_text())["runs"]
        failures += [f"{r['method']}/{r['case']}: {r['stderr'][-200:]}" for r in launch if r["returncode"] != 0]
    two_fit = json.loads((RUN/"scores/summary.json").read_text())["methods"]["two_fit"]["primary"]
    record = dict(schema="comparator-checks/1", comparator_maps=sum(m["maps"] for m in per_method.values()), selected_curve_maps=curve,
                  invalid_maps=bad, failed_runs=failures,
                  two_fit_counts=[two_fit["clean"]["rings_found"], two_fit["noisy"]["rings_found"], two_fit["clean"]["copy_holes"]+two_fit["noisy"]["copy_holes"]],
                  per_method=per_method)
    out = RUN/"comparator_checks.json"
    previous = json.loads(out.read_text()) if out.exists() else {}
    record.update({k: v for k, v in previous.items() if k == "repeat"})
    out.write_text(json.dumps(record, indent=1)+"\n")
    print(json.dumps({k: v for k, v in record.items() if k != "per_method"}, indent=1))
    for method, entry in per_method.items():
        print(method, {k: round(v, 4) if isinstance(v, float) else v for k, v in entry.items()})


def repeat(scratch):
    rows = list(S.observations())[:5]
    manifest = json.loads((SOURCE/"release_manifest.json").read_text())["files"]
    results = []
    for method, tag, extra in (("bim", REPEAT_BIM, ["--updates", "30", "--cutoff", "0.1"]), ("learned", "learned", [])):
        for case in rows:
            output = scratch/tag/f"{case}.npz"
            output.parent.mkdir(parents=True, exist_ok=True)
            done = subprocess.run([sys.executable, "-B", str(S.ROOT/"experiments/compare_cavity_methods/pixel_methods.py"), "--method", method,
                                   "--input", str(SOURCE/"inputs"/f"{case}.npz"), "--input-sha256", manifest[case]["sha256"], "--output", str(output), *extra],
                                  cwd=S.ROOT, capture_output=True, text=True)
            first, second = load(RUN/"maps"/tag/f"{case}.npz"), load(output) if output.exists() else (None, {})
            same = bool(second[0] is not None and first[0].dtype == second[0].dtype and first[0].tobytes() == second[0].tobytes()
                        and first[1]["map_sha256"] == second[1]["map_sha256"])
            results.append(dict(method=tag, case=case, returncode=done.returncode, byte_identical=same))
    record = json.loads((RUN/"comparator_checks.json").read_text())
    record["repeat"] = dict(rows=rows, runs=results, all_byte_identical=all(r["byte_identical"] for r in results))
    (RUN/"comparator_checks.json").write_text(json.dumps(record, indent=1)+"\n")
    print(json.dumps(record["repeat"], indent=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=("maps", "repeat"))
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    maps() if args.check == "maps" else repeat(args.scratch)
