"""Score only a complete frozen run. No forward solves or access to held-out cases."""
from collections import Counter
import csv
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, norm

from experiments.quantify_shape_uncertainty import refit as R
from . import design as D, run, score

SETS = ("minimum", "candidate", "trusted")
LOGS = ("area", "permittivity")
OUT = D.OUT
Z = float(norm.ppf(.975))


def rate(count, total):
    if not total:
        return dict(hit=0, n=0, fraction=None, wilson=None)
    p = count/total
    d = 1+Z**2/total
    centre = (p+Z**2/(2*total))/d
    margin = Z*math.sqrt((p*(1-p)+Z**2/(4*total))/total)/d
    return dict(hit=count, n=total, fraction=p, wilson=[max(0., centre-margin), min(1., centre+margin)])


def tally(rows, test):
    return rate(sum(bool(test(r)) for r in rows), len(rows))


def location(numbers):
    a = list(numbers)
    return dict(mean=float(np.mean(a)), median=float(np.median(a)),
                minimum=min(a), maximum=max(a)) if a else None


def scalar(rows, quantity):
    a = [r[quantity] for r in rows]
    if not a:
        return None
    errors, sd, z = (np.array([v[k] for v in a]) for k in ("error", "sd", "z"))
    empirical = float(errors.std(ddof=1)) if len(a) > 1 else None
    predicted = float(np.sqrt(np.mean(sd**2)))
    return dict(log_bias=errors.mean(), mean_z=z.mean(), rms_z=np.sqrt(np.mean(z*z)),
                empirical_sd=empirical, predicted_rms_sd=predicted,
                spread_ratio=None if empirical is None else empirical/predicted,
                width95=location(2*score.SCALAR[95]*sd), low_misses=int((z < -1.96).sum()),
                high_misses=int((z > 1.96).sum()))


def inside_band(r, at="maximum", pointwise=False):
    b = r["band"]
    level = 1.96 if pointwise else b["multiplier"]
    return b["problem"] is None and level is not None and b[at] <= level


def counts(rows, level, exact):
    z, critical = score.SCALAR[level], score.JOINT[level]
    events = {k: tally(rows, lambda r: abs(r[k]["z"]) <= z) for k in LOGS}
    if level == 95:
        events.update(band=tally(rows, inside_band),
                      band512=tally(rows, lambda r: inside_band(r, "coarse")),
                      pointwise_over_curve=tally(rows, lambda r: inside_band(r, pointwise=True)))
    if exact:
        for resolution in ("fit", "fine"):
            events[resolution+"_ellipsoid"] = tally(rows, lambda r: r[resolution]["ellipsoid"] <= critical)
            events[resolution+"_rise"] = tally(rows, lambda r: (r[resolution]["valid"] and
                                                                r[resolution]["rise"] <= critical))
            events[resolution+"_signed_rise"] = tally(rows, lambda r: r[resolution]["rise"] <= critical)
    return events


def report_set(rows, exact):
    rates = {level: counts(rows, level, exact) for level in score.LEVELS}
    band = dict(failures=dict(Counter(r["band"]["problem"] for r in rows if r["band"]["problem"])),
                no_multiplier=sum(r["band"]["multiplier"] is None for r in rows),
                different_on_512=sum(inside_band(r) != inside_band(r, "coarse") for r in rows),
                multiplier=location(r["band"]["multiplier"] for r in rows if r["band"]["multiplier"]),
                max_sd_mm=location(r["band"]["max_sd"]*1e3 for r in rows))
    summary = dict(n=len(rows), coverage=rates, band=band, **{k: scalar(rows, k) for k in LOGS})
    if exact:
        for res in ("fit", "fine"):
            summary[res] = dict(worse_than_truth=sum(not r[res]["valid"] for r in rows),
                                mean_square_per_parameter=location(r[res]["ellipsoid"]/8 for r in rows))
    return summary


def by_arm(records, scores, exact):
    sets = {key: report_set([r for r in scores if r[key]], exact) for key in SETS}
    conditional = [r for r in scores if r["candidate"] and not r["trusted"]]
    warnings = dict(reasons=dict(Counter(reason for r in records if r["candidate"] for reason in r["distrust"])),
                    flagged=len(conditional), flagged_95=counts(conditional, 95, exact))
    defaults = [r["default"] for r in records if "default" in r]
    return dict(n=len(records), status=dict(Counter(r["status"] for r in records)),
                default_check=dict(Counter(r["check"] for r in defaults if "check" in r)),
                default_problems=dict(Counter(r["problem"] for r in defaults if r["problem"])),
                default_unchecked=sum("check" not in r for r in defaults),
                invalid_projection=dict(Counter(r["problem"] for r in records if "problem" in r)),
                local_failures=dict(Counter(r["local"]["reason"] for r in records
                                            if "local" in r and not r["local"]["minimum"])),
                timeouts=dict(Counter(r["stage"] for r in records if r["status"] == "timeout")),
                work=R.add(*[r["work"] for r in records]),
                incomplete_work=sum(not r["work_complete"] for r in records),
                cpu_seconds=sum(r["cpu"] for r in records), warnings=warnings, **sets)


def paired(records, scores, exact):
    pairs = [score.pair(a, b) for a, b in zip(records["local"], records["search"])]
    def label(pair):
        return "missing" if pair is None else "same" if pair["same"] else "different"
    matched = [i for i, pair in enumerate(pairs) if label(pair) == "same"]
    gaps = [p["gap"] for p in pairs if p is not None]
    output = dict(agreement=dict(Counter(map(label, pairs))), gap=location(gaps),
                  search_lower=sum(x < -1e-6 for x in gaps), search_higher=sum(x > 1e-6 for x in gaps),
                  matched_95={a: counts([scores[a][i] for i in matched], 95, exact) for a in D.ARMS})
    for selection in SETS:
        output[selection] = dict(Counter(("both" if x[selection] and y[selection] else
                                          "local" if x[selection] else "search" if y[selection] else "neither")
                                         for x, y in zip(scores["local"], scores["search"])))
    return output, pairs


def holm(tests):
    ordered = sorted(tests, key=lambda t: t["p"])
    previous = 0.
    for i, t in enumerate(ordered):
        previous = max(previous, min(1., (len(ordered)-i)*t["p"]))
        t["holm_p"] = previous
        t["reject"] = bool(previous <= .05)
    return ordered


def primary(cells):
    tests = []
    for i, layout, quantity in itertools.product(range(len(D.OBJECTS)), ("middle", "many"), LOGS):
        key = D.name(i, layout, "exact")
        rate95 = cells[key]["local"]["minimum"]["coverage"][95][quantity]
        hit, n = rate95["hit"], rate95["n"]
        p = binomtest(hit, n, .95, alternative="less").pvalue if n else 1.
        tests.append(dict(cell=key, quantity=quantity, **rate95, p=p, tested=n > 0))
    return holm(tests)


def table(cells, path):
    """Every cell, selection, target and nominal level, with conditional and all-draw counts."""
    with path.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("cell", "arm", "selection", "level", "metric", "hit", "reported", "missing",
                         "total", "conditional", "wilson_lower", "wilson_upper", "returned_and_hit",
                         "overall_lower", "overall_upper", "median_full_log_width"))
        for key, cell in cells.items():
            for arm, selection in itertools.product(D.ARMS, SETS):
                block, total = cell[arm][selection], cell[arm]["n"]
                for level, metrics in block["coverage"].items():
                    for metric, event in metrics.items():
                        overall = rate(event["hit"], total)
                        width = None
                        if metric in LOGS and block[metric]:
                            width = block[metric]["width95"]["median"]*score.SCALAR[level]/1.96
                        writer.writerow((key, arm, selection, level, metric, event["hit"], event["n"],
                                         total-event["n"], total, event["fraction"], *(event["wilson"] or [None]*2),
                                         overall["fraction"], *overall["wilson"], width))


def validated_records():
    if not (OUT/"finished.json").is_file():
        raise ValueError("Missing completion record")
    manifest = json.loads((OUT/"run.json").read_text())
    if manifest["signature"]["source_hash"] != run.source_hash():
        raise ValueError("Source differs from frozen generation code")
    rows = {}
    for r in run.rows(OUT):
        k = (r["cell"], r["arm"], r["draw"])
        if k in rows or r["trusted"] > r["candidate"] or r["candidate"] > r["minimum"]:
            raise ValueError(k)
        if r["status"] == "numerical failure":
            print("Check numerical failure", k, r["stage"])
        rows[k] = r
    expected = len(D.OBJECTS)*len(D.LAYOUTS)*len(D.MODELS)*len(D.ARMS)*D.DRAWS
    if len(rows) != expected:
        raise ValueError("Check denominators")
    return rows


def main():
    rows = validated_records()
    cells = {}
    all_costs = []
    inputs = []
    with (OUT/"scores.jsonl.gz").open("wb") as target, gzip.GzipFile(fileobj=target, mode="wb", mtime=0) as gz:
        for i, layout, model in itertools.product(range(len(D.OBJECTS)), D.LAYOUTS, D.MODELS):
            key = D.name(i, layout, model)
            cell = json.loads((OUT/(key+".json")).read_text())
            inputs.append(cell)
            exact = model == "exact"
            data = {a: [rows[key, a, d] for d in range(D.DRAWS)] for a in D.ARMS}
            scores = {a: [score.score(cell, r) for r in data[a]] for a in D.ARMS}
            pairs, details = paired(data, scores, exact)
            groups = {a: by_arm(data[a], scores[a], exact) for a in D.ARMS}
            cells[key] = dict(index=i, model=model, layout=layout, paired=pairs, **groups)
            all_costs.extend([*cell["costs"].values(), *(groups[a]["work"] for a in D.ARMS)])
            for d, match in enumerate(details):
                entry = dict(cell=key, draw=d, pair=match, **{a: scores[a][d] for a in D.ARMS})
                gz.write((json.dumps(run.plain(entry), allow_nan=False, separators=(",", ":"))+"\n").encode())
    result = dict(primary=primary(cells), cells=cells, work=R.add(*all_costs),
                  work_incomplete=sum(not r["work_complete"] for r in rows.values()),
                  task_cpu_seconds=sum(r["cpu"] for r in rows.values()),
                  preparation_cpu_seconds=sum(c["cpu"] for c in inputs),
                  max_mismatch=max(max(c["mismatch"].values()) for c in inputs),
                  max_doubling=max(c["nodal_difference"] for c in inputs))
    run.write(OUT/"summary.json", result)
    table(cells, OUT/"coverage.csv")
    files = [p for p in OUT.rglob("*") if p.is_file() and p.name not in ("launch.lock", "sha256.txt")]
    with (OUT/"sha256.txt").open("w") as dest:
        for p in sorted(files):
            dest.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(OUT)}\n")
    print(f"{len(rows)} records, {sum(t['reject'] for t in result['primary'])}/12 primary rejections")


if __name__ == "__main__":
    main()
