"""Summarize same-case development pairs, preserving their signed differences."""
import csv
import json
from pathlib import Path

import numpy as np

from classical_io import CASES, CONDITIONS, NEW, OLD, file_sha, write_json
from scoring_freezes import ARMS, V2

METRICS = ("contrast_error","field_measured","field_unseen15","field_tx0_clean","wall_seconds",
           "release_rrmse","release_psnr","release_ssim","support_iou")
MAIN = ("contrast_error","field_measured","field_unseen15","wall_seconds")
SCORES = NEW/"scores"


def interval(values, indices):
    return np.quantile(values[indices].mean(axis=1), [0.025,0.975]).tolist()


def table(path, rows):
    with path.open("x",newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize(score_paths, pairs, out_dir):
    hashes, cohort, index = {}, [], {}
    for path in score_paths:
        hashes[str(path.relative_to(NEW.parent))] = file_sha(path)
        for row in json.loads(path.read_bytes())["rows"]:
            key = row["condition"],row["method"],row["case"]
            if key in index:
                raise ValueError(f"Duplicate score {key}")
            index[key] = row
            cohort.append({k:row[k] for k in ("condition","case","method","failed","input_sha256","prediction_sha256",
                *METRICS,"true_components","predicted_components","excess_components","missed_components")})
    methods = sorted({r["method"] for r in cohort})
    stats, differences, paired = {}, [], {}
    rng = np.random.default_rng(20261201)
    resamples = rng.integers(len(CASES),size=(10000,len(CASES)))
    for condition in CONDITIONS:
        stats[condition], paired[condition] = {}, {}
        for method in methods:
            rows = [index[condition,method,c] for c in CASES]
            stats[condition][method] = dict(n=len(rows),failed=sum(r["failed"] for r in rows),
                metrics={k:dict(mean=float(np.mean([r[k] for r in rows])),
                                median=float(np.median([r[k] for r in rows]))) for k in METRICS},
                excess_components=sum(r["excess_components"] for r in rows),
                missed_components=sum(r["missed_components"] for r in rows))
        for comparator,candidate in pairs:
            by_case = []
            for case in CASES:
                a,b = index[condition,comparator,case], index[condition,candidate,case]
                if a["input_sha256"] != b["input_sha256"]:
                    raise ValueError(f"Paired observations differ for {case}")
                delta = {k:float(a[k]-b[k]) for k in MAIN}
                differences.append(dict(condition=condition,case=case,comparator=comparator,candidate=candidate,**delta))
                by_case.append(delta)
            entries = {}
            for k in MAIN:
                values = np.array([d[k] for d in by_case])
                entries[k] = dict(mean=float(values.mean()),median=float(np.median(values)),
                                  paired_percentile_95=interval(values,resamples),
                                  positive=int((values>0).sum()),zero=int((values==0).sum()),negative=int((values<0).sum()))
            paired[condition][f"{comparator} minus {candidate}"] = entries
    out_dir.mkdir(parents=True, exist_ok=True)
    table(out_dir/"per_case.csv",cohort)
    table(out_dir/"paired_per_case.csv",differences)
    write_json(out_dir/"summary.json",dict(inputs=hashes,note="Comparator minus candidate. Positive favors candidate on error/time.",
        sampling="Same 16 development cases, 10000 paired bootstrap draws, percentile 95%, seed 20261201.",
        statistics=stats,paired=paired))


def full_parity():
    reference = {"v1": OLD/"scores/development_v1_codex_ablations.json",
                 "v2": V2/"scores/development_v2_ablations.json"}
    summary = {}
    for version, path in reference.items():
        rows = json.loads((SCORES/f"{version}.json").read_bytes())["rows"]
        index = {(r["condition"],r["case"],r["method"]):r for r in rows}
        original = json.loads(path.read_bytes())["rows"]
        keys = [(r["condition"],r["case"],version+"_"+r["arm"]) for r in original]
        if len(keys)!=96 or set(keys)!=set(index):
            raise ValueError("Independent score comparison has different coverage")
        differences = [abs(r["contrast_error"]-index[k]["contrast_error"]) for k,r in zip(keys,original)]
        summary[version] = dict(rows=len(keys),maximum_absolute_contrast_difference=max(differences),
                                reference_sha256=file_sha(path))
    return summary


if __name__=="__main__":
    methods = ("v1","v2","classical","april","october")
    pairs = [(f"v1_{arm}",f"v2_{arm}") for arm in ARMS]
    for version in ("v1","v2"):
        pairs.extend([(f"{version}_raw",f"{version}_projected"),(f"{version}_one",f"{version}_projected")])
        pairs.extend((b,f"{version}_{a}") for b in ("classical","april","october") for a in ARMS)
    summarize([SCORES/f"{method}.json" for method in methods],pairs,SCORES/"paired")
    write_json(SCORES/"paired/parity.json",full_parity())
