"""Post-fit paired scoring of the frozen local and single-search comparisons."""
from collections import Counter
import csv
import gzip
import hashlib
import json

import numpy as np
from scipy.stats import binomtest

from experiments.check_local_coverage import report as prior_report, score as prior_score
from experiments.quantify_shape_uncertainty import family as F, local, refit, spread
from experiments.tell_missed_from_ambiguous import line_scene as scene

from . import design as D, run

OUT = D.OUT
FAMILIES = ("A", "C")
SELECTIONS = ("minimum", "candidate", "trusted")
QUANTITIES = ("area", "permittivity", "band")


def read_cells():
    """Read only existing fields. Never attempt to regenerate a missing observation."""
    run.check_prior()
    active = OUT/"continuation.json" if (OUT/"continuation.json").exists() else OUT/"manifest.json"
    if json.loads(active.read_text())["signature"] != run.signature():
        raise ValueError("The run and fit code differ")
    frozen = json.loads((OUT/"inputs.json").read_text())
    for name in D.FRESH:
        if run.digest(OUT/(name+".json")) != frozen[name]:
            raise ValueError(f"Bad clean field {name}")
    return {name: json.loads(((OUT if name in D.FRESH else D.prior.OUT)/(name+".json")).read_text())
            for name in (*D.REUSED, *D.FRESH)}


def old_local():
    results = {}
    for name in D.REUSED:
        with gzip.open(D.prior.OUT/"records"/f"{name}_local.jsonl.gz", "rt") as f:
            for row in map(json.loads, f):
                key = (row["cell"], row["arm"], row["draw"])
                if key in results or key[:2] != (name, "local"):
                    raise ValueError(key)
                results[key] = row
    if len(results) != D.DRAWS*len(D.REUSED):
        raise ValueError("Missing A baselines")
    return results


def paired_records():
    baseline = old_local()
    for key in D.settings():
        row = run.read_record(key)["records"]
        if tuple(row) != D.phases(*key[:2]):
            raise ValueError(f"Incomplete phases at {key}")
        if key in baseline:
            row["A"] = baseline.pop(key)
        yield key, row
    if baseline:
        raise ValueError("Unused baseline")


def scores(label, raw, name, cell, draw):
    """Only here join truth to a completed fit. All scalar statements are marginal."""
    family = F.FAMILIES[label]
    result = {k: raw[k] for k in ("minimum", "candidate", "trusted", "status")}
    if not raw["minimum"]:
        return result
    check = raw["local"]
    if tuple(check["family"]) != family or not check["minimum"]:
        raise ValueError("Bad stored local check")
    q, H = np.asarray(check["q"]), np.asarray(check["H"])
    truth = scene.State.from_record(cell["truth"])
    found = F.state(q, family)
    cov = local.covariance(H)
    g = F.log_area_gradient(q, family)
    for metric, a, b, sd in (
            ("area", found.area, truth.area, np.sqrt(g@cov@g)),
            ("permittivity", found.permittivity, truth.permittivity, np.sqrt(cov[-1, -1]))):
        if not np.isfinite(sd) or sd <= 0:
            raise ValueError(f"Bad {metric} standard deviation")
        error = np.log(a/b)
        result[metric] = dict(error=error, sd=sd, z=error/sd)

    dev, rows = spread.standard_rows(q, H, family)
    multiplier = spread.multiplier(rows)
    band = prior_score.project(truth, found, dev)
    # Unit width makes the same projection measure absolute distance in metres.
    distance = prior_score.project(truth, found, np.ones(F.NODES))
    speed = np.abs(np.exp(2j*np.pi*np.outer(np.arange(F.NODES)/F.NODES, F.STORED))
                   @ (1j*F.STORED*found.coefficients))
    mean_sd = float(np.average(dev, weights=speed))
    result["band"] = dict(band, multiplier=multiplier, mean_sd_mm=mean_sd*1000,
                          half_width_mm=None if multiplier is None else 1000*mean_sd*multiplier,
                          worst_error_mm=None if distance["problem"] else 1000*distance["maximum"])
    result.update(S=check["S"], warnings=raw["distrust"], weakest=check["weakest"],
                  normal_ratio=check["normal_move_ratio"], drop=check["predicted_drop"],
                  H_change=check["H_difference"], derivative_check=check["J_errors"])
    # Descriptive follow-up. Separate tests of the joint axes from the
    # covariance directions for the two reported scalar quantities.
    ratios = [(p["axis"], p["rise_over_predicted"]) for p in check["probes"]
              if p["rise_over_predicted"] is not None]
    result["probe"] = dict(bad_axes=sorted({k for k, r in ratios if not .5 <= r <= 2.}),
                           largest=max((r for k, r in ratios), default=None),
                           endpoints=[p["rise_over_predicted"] for p in check["end_points"]
                                      if p["rise_over_predicted"] is not None])
    try:
        F.numbers(truth, family)
    except ValueError:
        return result
    observed = D.observations(name, cell, draw)
    for res, suffix in (("fit", ""), ("fine", "_fine")):
        S_truth = np.sum(np.abs(D.prior.unpack(cell["predictions"][res])-observed.data)**2)/observed.eta**2
        result[f"rise_{res}"] = S_truth-check["S"+suffix]
    return result


def covers(item, what):
    if not item["minimum"]:
        return False
    if what == "band":
        return bool(prior_report.inside_band(item))
    return bool(abs(item[what]["z"]) <= 1.96)


def summarise(items, subset):
    selected = [r for r in items if r[subset]]
    summary = dict(n=len(selected), metrics={}, warnings=dict(Counter(
        w for r in selected for w in r["warnings"])))
    for what in QUANTITIES:
        n = sum(covers(r, what) for r in selected)
        summary["metrics"][what] = dict(conditional=prior_report.rate(n, len(selected)),
                                         per_attempt=prior_report.rate(n, len(items)))
    for field in ("half_width_mm", "worst_error_mm", "multiplier"):
        summary[field] = prior_report.location(r["band"][field] for r in selected
                                              if r["band"][field] is not None)
    for field in ("weakest", "normal_ratio", "drop", "H_change"):
        summary[field] = prior_report.location(r[field] for r in selected)
    for field in ("area", "permittivity"):
        summary[field] = prior_report.scalar(selected, field)
    summary["unresolved_projection"] = dict(Counter(r["band"]["problem"] for r in selected
                                                    if r["band"]["problem"]))
    summary["different_on_512"] = sum(prior_report.inside_band(r, "coarse") != covers(r, "band")
                                      for r in selected)
    summary["missing_multiplier"] = sum(r["band"]["multiplier"] is None for r in selected)
    summary["derivative_warning"] = sum(any(e is None or e > 1e-6 for e in r["derivative_check"])
                                         for r in selected)
    summary["near_slide"] = sum(r["normal_ratio"] < .05 for r in selected)
    summary["probe"] = dict(
        bad_axes=dict(Counter(k for r in selected for k in r["probe"]["bad_axes"])),
        largest=prior_report.location(r["probe"]["largest"] for r in selected
                                      if r["probe"]["largest"] is not None),
        endpoints=prior_report.location(v for r in selected for v in r["probe"]["endpoints"]))
    summary["truth_comparable"] = sum("rise_fit" in r for r in selected)
    for res in ("fit", "fine"):
        summary["worse_than_truth_"+res] = sum(r.get("rise_"+res, 0) < -1e-6 for r in selected)
    return summary

def transition(first, second):
    return dict(both=sum(a and b for a, b in zip(first, second)),
                A_only=sum(a and not b for a, b in zip(first, second)),
                C_only=sum(b and not a for a, b in zip(first, second)),
                neither=sum(not (a or b) for a, b in zip(first, second)))


def compare(rows, selection):
    returns = transition(*[[r[f][selection] for r in rows] for f in FAMILIES])
    shared = [r for r in rows if all(r[f][selection] for f in FAMILIES)]
    result = dict(returns=returns, coverage={}, shared_hits={})
    for quantity in QUANTITIES:
        result["coverage"][quantity] = transition(*[
            [r[f][selection] and covers(r[f], quantity) for r in rows] for f in FAMILIES])
        result["shared_hits"][quantity] = transition(*[
            [covers(r[f], quantity) for r in shared] for f in FAMILIES])
    result["score_gain"] = prior_report.location(r["A"]["S"]-r["C"]["S"] for r in shared)
    result["C_higher_score"] = sum(r["C"]["S"]-r["A"]["S"] > 1e-6 for r in shared)
    result["shared"] = {f: summarise([r[f] for r in shared], selection) for f in FAMILIES}
    for metric in ("half_width_mm", "worst_error_mm"):
        pairs = [(r["A"]["band"][metric], r["C"]["band"][metric]) for r in shared]
        values = [(a, c) for a, c in pairs if a is not None and c is not None]
        result[metric] = dict(n=len(values), C_smaller=sum(c < a for a, c in values),
                              A=prior_report.location(a for a, c in values),
                              C=prior_report.location(c for a, c in values),
                              C_over_A=prior_report.location(c/a for a, c in values if a > 0))
    return result


def primary(transitions):
    gain, loss = transitions["C_only"], transitions["A_only"]
    p = 1. if gain+loss == 0 else float(binomtest(gain, gain+loss, .5, alternative="greater").pvalue)
    return dict(cell="plus2_local", selection="candidate", metric="band", gain=gain,
                loss=loss, p_one_sided=p, reject_at_five_percent=p < .05)


def saved_pairs(data):
    groups, totals = {}, Counter()
    with gzip.open(OUT/"scores.jsonl.gz", "wt") as out:
        for key, raw in paired_records():
            name, arm, draw = key
            cell = data[name]
            group = groups.setdefault(f"{name}_{arm}", [])
            pair = dict(name=name, arm=arm, draw=draw)
            for label in FAMILIES:
                pair[label] = scores(label, raw[label], name, cell, draw)
            if "default" in raw:
                pair["default"] = raw["default"]["status"]
            for phase in D.phases(name, arm):
                record = raw[phase]
                totals["phase_records"] += 1
                totals["cpu_seconds"] += record["cpu"]
                totals["incomplete_work"] += int(not record["work_complete"])
                totals.update(record["work"])
                if phase == "default":
                    totals["search_cpu"] += record["cpu"]
                else:
                    totals[phase+"_refit_cpu"] += record["cpu"]
                    if "start_q" in record:
                        totals[phase+"_recorded_starts"] += 1
                    if "end" in record:
                        totals[phase+"_completed_refits"] += 1
            out.write(json.dumps(run.prior_run.plain(pair), allow_nan=False, separators=(",", ":"))+"\n")
            group.append(pair)
    totals["preparation_cpu"] = sum(data[k]["cpu"] for k in D.FRESH)
    totals["preparation"] = refit.add(*(w for k in D.FRESH for w in data[k]["costs"].values()))
    return groups, dict(totals)


def group_report(rows):
    if len(rows) != D.DRAWS:
        raise ValueError("Incomplete comparison")
    result = dict(default_status=dict(Counter(r["default"] for r in rows if "default" in r)))
    for f in FAMILIES:
        items = [r[f] for r in rows]
        result[f] = dict(status=dict(Counter(r["status"] for r in items)),
                         **{s: summarise(items, s) for s in SELECTIONS})
    result["paired"] = {s: compare(rows, s) for s in SELECTIONS}
    return result


def write_csv(summaries):
    with (OUT/"coverage.csv").open("w", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(("cell", "family", "selection", "quantity", "hits", "returned", "total",
                         "conditional", "lo", "hi", "per_attempt", "overall_lo", "overall_hi",
                         "both_returned", "hits_on_shared", "paired_gains_C", "paired_losses_C"))
        for group, item in summaries.items():
            for family in FAMILIES:
                for selection in SELECTIONS:
                    paired = item["paired"][selection]
                    for what in QUANTITIES:
                        rates = item[family][selection]["metrics"][what]
                        cond, total = rates["conditional"], rates["per_attempt"]
                        successes = paired["coverage"][what]
                        shared = paired["shared_hits"][what]
                        writer.writerow((group, family, selection, what, cond["hit"], cond["n"], total["n"],
                                         cond["fraction"], *(cond["wilson"] or [None, None]),
                                         total["fraction"], *total["wilson"], paired["returns"]["both"],
                                         shared["both"]+shared[family+"_only"],
                                         successes["C_only"], successes["A_only"]))


def report():
    if json.loads((OUT/"finished.json").read_text())["jobs"] != 800:
        raise RuntimeError("Unfinished run")
    groups, totals = saved_pairs(read_cells())
    summaries = {name: group_report(rows) for name, rows in groups.items()}
    result = primary(summaries["plus2_local"]["paired"]["candidate"]["coverage"]["band"])
    run.prior_run.write(OUT/"report.json", dict(primary=result, groups=summaries, work=totals))
    write_csv(summaries)
    with (OUT/"sha256.txt").open("w") as output:
        for path in sorted(OUT.rglob("*")):
            if path.is_file() and path.name not in ("sha256.txt", "launch.lock"):
                print(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.relative_to(OUT)}", file=output)
    print(result)


if __name__ == "__main__":
    report()
