"""Explain score rises from archived straight steps, without a field solve."""
import csv
import gzip
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.stats import chi2

from experiments.quantify_shape_uncertainty import family as F, pools
from experiments.separate_shape_bias_from_noise import archive
from experiments.tell_missed_from_ambiguous import line_scene
from .geometry import Curve, directions, length2

OUT = Path("results/shape_uncertainty/2026-12-28_explain_straight_probe_warnings")
DOC = Path("docs/iterations/quantify_shape_uncertainty/10_explain_straight_probe_warnings")
METHODS = ("linear", "area", "geometry")
SIGNS = (("up", 1), ("down", -1))


def predictions(H, dx, effect):
    return dict(linear=length2(H, dx), area=length2(H, dx+effect.radius_step),
                geometry=length2(H, dx+effect.shape_step))


def probe_row(curve, check, key, delta, pair, predicted):
    H = np.array(check["H"])
    effect = curve.expand(delta)
    row = dict(axis=key, **effect.metrics)
    # For the even term, a second independent calculation uses only the two stored areas.
    even = (.5*sum(p["area"] for p in pair)-check["area"])*1e6
    if not np.isclose(even, row["area_even_mm2"], rtol=1e-8, atol=1e-9):
        raise ArithmeticError("Inconsistent area")
    row["area_even_sd"] = even/(1e6*check["area"]*check["sd_log_area"])
    for (name, sign), original in zip(SIGNS, pair):
        rise = original["rise_over_predicted"]
        row[name+"_problem"] = original["problem"]
        row[name+"_allowed"] = original["allowed"]
        row[name+"_rise"] = rise
        for method, value in predictions(H, sign*delta, effect).items():
            row[name+"_"+method] = value/predicted
        if key == "0" and original["allowed"]:
            actual = curve.normal_graph(sign*delta, sign*effect.shift)
            if actual is not None:
                diff = actual-sign*effect.first
                row[name+"_first_mm"] = curve.rms(diff)*1000
                row[name+"_second_mm"] = curve.rms(diff-effect.second)*1000
    return row


def truth_row(curve, check, score, truth):
    try:
        at_truth = F.numbers(truth, curve.family)
    except ValueError:
        if "rise_fit" in score:
            raise ValueError("Unexpected truth coordinates")
        return None
    dx = at_truth-curve.q
    effect = curve.expand(dx)
    row = dict(limit=float(chi2.ppf(.95, len(dx))))
    for key, suffix in (("fit", ""), ("fine", "_fine")):
        row[key+"_actual"] = score["rise_"+key]
        for method, value in predictions(np.array(check["H"+suffix]), dx, effect).items():
            row[key+"_"+method] = value
    return row


def record_rows(raw, score, truth):
    check = raw["local"]
    curve = Curve(check["q"], tuple(check["family"]))
    if raw["distrust"] != pools.distrust(check) or raw["distrust"] != score["warnings"]:
        raise ValueError("Archived warning mismatch")
    band = score["band"]
    hit = band["problem"] is None and band["maximum"] <= band["multiplier"]
    fields = dict(candidate=raw["candidate"], warned=bool(raw["distrust"]), sampled_hit=hit)
    probe = [probe_row(curve, check, *args) for args in directions(check)]
    truth_score = truth_row(curve, check, score, truth)
    return fields, probe, truth_score


def distribution(values):
    values = [x for x in values if x is not None]
    if not values:
        return None
    low, med, high = np.percentile(values, [10, 50, 90])
    return dict(n=len(values), p10=low, median=med, p90=high)


def evaluate(rows, method):
    """Within a pair, an unavailable or nonpositive rise never counts as a pass."""
    errors = []
    both = 0
    for row in rows:
        passed = True
        for name, sign in SIGNS:
            rise, prediction = row[name+"_rise"], row[name+"_"+method]
            if rise is None or rise <= 0 or prediction <= 0:
                passed = False
                continue
            ratio = rise/prediction
            passed &= bool(pools.RISE[0] <= ratio <= pools.RISE[1])
            errors.append(abs(np.log(ratio)))
        both += int(passed)
    factors = distribution(errors)
    if factors:
        for key in ("p10", "median", "p90"):
            factors[key] = float(np.exp(factors[key]))
    return dict(both=both, fold_error=factors)


def probe_summary(rows):
    out = dict(n=len(rows), warned=sum(r["warned"] for r in rows),
               hits=sum(r["sampled_hit"] for r in rows))
    for key in ("slide_share", "slide_mm", "normal_mm", "area_even_mm2", "area_even_sd",
                "second_mm", "remaining_mm"):
        out[key] = distribution(r[key] for r in rows)
    sides = [(r, name) for r in rows for name, sign in SIGNS]
    out["disallowed"] = sum(not r[k+"_allowed"] for r, k in sides)
    out["failed"] = sum(r[k+"_allowed"] and r[k+"_rise"] is None for r, k in sides)
    out["nonpositive"] = sum(r[k+"_rise"] is not None and r[k+"_rise"] <= 0 for r, k in sides)
    for key in ("rise", "area", "geometry", "first_mm", "second_mm"):
        out[key+"_dist"] = distribution(r.get(k+"_"+key) for r, k in sides)
    for method in METHODS:
        out[method] = evaluate(rows, method)
    out["graph_unresolved"] = sum(r["axis"] == "0" and r[k+"_allowed"]
                                  and k+"_first_mm" not in r for r, k in sides)
    return out


def truth_summary(trials):
    if not trials:
        return None
    out = dict(n=len(trials), sampled_hits=sum(r["sampled_hit"] for r in trials),
               limit=trials[0]["limit"])
    for method in ("actual", *METHODS):
        within = lambda r, res: -1e-6 <= r[res+"_"+method] <= r["limit"]
        out[method] = dict(fit=sum(within(r, "fit") for r in trials),
                           fine=sum(within(r, "fine") for r in trials),
                           switches=sum(within(r, "fit") != within(r, "fine") for r in trials),
                           negative=sum(r["fit_"+method] < -1e-6 for r in trials),
                           values=distribution(r["fit_"+method] for r in trials))
    return out


def summaries(steps, joint):
    summary = {}
    for subset in ("minimum", "candidate"):
        include = lambda r: subset == "minimum" or r["candidate"]
        groups = {k: [] for k in ("0", "1", "remaining", "log area", "log permittivity")}
        for row in steps:
            if include(row):
                key = row["axis"]
                groups[key if key in groups else "remaining"].append(row)
        summary[subset] = {k: probe_summary(rows) for k, rows in groups.items()}
        summary[subset]["joint"] = truth_summary([r for r in joint if include(r)])
    return summary


def write_table(name, rows):
    with (OUT/name).open("w", newline="") as f:
        fields = dict.fromkeys(key for r in rows for key in r)
        writer = csv.DictWriter(f, fieldnames=list(fields), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    index = archive.hashes()
    scores = archive.scores(index)
    output, probes, truth_rows = {}, [], []
    for group in archive.GROUPS:
        cell = json.loads(archive.load(index, group.split("_")[0]+".json"))
        truth = line_scene.State.from_record(cell["truth"])
        collected = {label: ([], []) for label in ("A", "C")}
        for draw in range(archive.DRAWS):
            raw = archive.record(index, group, draw)
            for label, (steps, joint) in collected.items():
                fit = raw[label]
                score = scores[group, draw][label]
                if any(fit[k] != score[k] for k in ("candidate", "trusted", "status", "minimum")):
                    raise ValueError("Selection mismatch")
                if not fit["minimum"]:
                    continue
                fields, probe, at_truth = record_rows(fit, score, truth)
                info = dict(group=group, family=label, draw=draw, **fields)
                steps.extend(dict(info, **p) for p in probe)
                if at_truth is not None:
                    joint.append(dict(info, **at_truth))
        output[group] = {}
        for label, (steps, joint) in collected.items():
            output[group][label] = summaries(steps, joint)
            probes.extend(steps)
            truth_rows.extend(joint)
            weak = output[group][label]["candidate"]["0"]
            print(group, label, weak["n"], [weak[m]["both"] for m in METHODS], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    write_table("joint.csv", truth_rows)
    with (OUT/"probes.jsonl.gz").open("wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as stream:
            for row in probes:
                stream.write((json.dumps(row, allow_nan=False, separators=(",", ":"))+"\n").encode())
    src = Path(__file__).parent
    paths = [src/"analysis.py", src/"geometry.py", Path(archive.__file__), DOC/"plan.md"]
    manifest = dict(utc=datetime.now(timezone.utc).isoformat(), activity08_index=archive.INDEX,
                    hashes={p.name: archive.digest(p.read_bytes()) for p in paths}, groups=output)
    (OUT/"summary.json").write_text(json.dumps(manifest, allow_nan=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
