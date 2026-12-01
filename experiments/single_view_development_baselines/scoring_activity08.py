"""Pair the native activity 08 endpoints against published development controls."""
import argparse
import json

import numpy as np

from classical_io import CASES, CONDITIONS, write_json
from scoring_freezes import ARM_SETS
from scoring_pairs import SCORES, MAIN, summarize, table, interval

def clipping_comparison(out):
    pairs = []
    summaries = {}
    indices = np.random.default_rng(20261201).integers(len(CASES),size=(10000,len(CASES)))
    for method in ("april","october"):
        original = json.loads((SCORES/(method+".json")).read_bytes())["rows"]
        clipped = json.loads((out/(method+"_clipped.json")).read_bytes())["rows"]
        original = {(r["condition"],r["case"]):r for r in original}
        converted = {(r["condition"],r["case"]):r for r in clipped}
        for condition in CONDITIONS:
            rows = []
            for case in CASES:
                a,b = original[condition,case],converted[condition,case]
                assert a["prediction_sha256"] == b["prediction_sha256"]
                assert a["input_sha256"] == b["input_sha256"]
                assert a["wall_seconds"] == b["source_wall_seconds"]
                row = dict(method=method,case=case,condition=condition,source_seconds=a["wall_seconds"],
                           clip_seconds=b["postprocess_seconds"],total_seconds=b["wall_seconds"],
                           below_lower_pixels=b["below_lower_pixels"],above_upper_pixels=b["above_upper_pixels"],
                           original_npz_sha256=a["prediction_sha256"],clipped_f64le_sha256=b["scored_f64le_map_sha256"])
                row.update({k:a[k]-b[k] for k in MAIN[:3]})
                rows.append(row)
            pairs.extend(rows)
            means = {}
            for k in MAIN[:3]:
                values = np.array([r[k] for r in rows])
                means[k] = dict(mean=float(values.mean()),paired_95=interval(values,indices))
            times = [r["clip_seconds"] for r in rows]
            summaries.setdefault(condition,{})[method] = dict(n=len(rows),changed_maps=sum(
                (r["above_upper_pixels"]+r["below_lower_pixels"])>0 for r in rows),
                below_lower_pixels=sum(r["below_lower_pixels"] for r in rows),
                above_upper_pixels=sum(r["above_upper_pixels"] for r in rows),
                mean_clip_seconds=float(np.mean(times)),median_clip_seconds=float(np.median(times)),
                original_minus_clipped=means)
    table(out/"clipping_per_case.csv",pairs)
    write_json(out/"clipping_summary.json",summaries)


def all_comparisons(out):
    v3 = [f"v3_{arm}" for arm in ARM_SETS["v3"]]
    controls = ("classical","april","april_clipped","october","october_clipped")
    pairs = [(m,m+"_clipped") for m in ("april","october")]
    pairs.extend((control,method) for control in (*controls,"v2_raw") for method in v3)
    pairs.extend([(v3[0],v3[1]), (v3[1],v3[2]), (v3[0],v3[2])])
    paths = [SCORES/(name+".json") for name in ("v2","classical","april","october")]
    paths.extend(out/(name+".json") for name in ("april_clipped","october_clipped","v3"))
    summarize(paths,pairs,out/"paired")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clipping-only",action="store_true")
    args = parser.parse_args()
    folder = SCORES/"activity08"
    if args.clipping_only:
        clipping_comparison(folder)
    else:
        all_comparisons(folder)
