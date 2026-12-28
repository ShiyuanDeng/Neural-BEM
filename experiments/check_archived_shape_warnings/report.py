"""Apply the unchanged geometric reading to earlier shapes and probe the proposed warning change."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path

import numpy as np

from experiments.check_a_wider_shape_family import report as prior
from experiments.explain_straight_probe_warnings import analysis as warn
from experiments.quantify_shape_uncertainty.pools import RISE
from experiments.separate_shape_bias_from_noise import analysis as bias, archive, geometry
from experiments.tell_missed_from_ambiguous import line_scene

OUT = Path("results/shape_uncertainty/2026-12-28_check_warnings_on_earlier_shapes")
DOC = Path("docs/iterations/quantify_shape_uncertainty/11_check_warnings_on_earlier_shapes")
PROBE_HASH = "f17f1d22fe0fcb269e9e1dfcd4bfe9dc49f4463d4961f628c4638275332b4453"
EARLIER = tuple(name+"_local" for name in prior.D.REUSED)
ALL = (*EARLIER, *archive.GROUPS)


def passes(score, probes, method, size):
    """Substitute only the predicted joint rise. No change to the actual fit or its archive."""
    if not score["candidate"]:
        return False
    axes = {p["axis"]: p for p in probes if p["axis"].isdigit()}
    if set(axes) != {str(i) for i in range(size)}:
        raise ValueError("Incomplete axes")
    if set(score["warnings"])-{"probe rise outside 0.5 to 2"}:
        return False
    for row in axes.values():
        for side in ("up", "down"):
            observed, expected = row[side+"_rise"], row[side+"_"+method]
            if (not row[side+"_allowed"] or observed is None or not expected > 0.
                    or not RISE[0] <= observed/expected <= RISE[1]):
                return False
    return True


def decision(group, draw, label, score, probes):
    def check(method):
        return passes(score, probes, method, 8 if label == "A" else 10)
    if check("linear") != score["trusted"]:
        raise ValueError("Original decision differs")
    return dict(group=group, draw=draw, family=label, status=score["status"],
                candidate=score["candidate"], original=score["trusted"],
                adjusted=check("geometry"), hit=score["candidate"] and prior.covers(score, "band"))


def tally(rows):
    if sorted(r["draw"] for r in rows) != list(range(archive.DRAWS)):
        raise ValueError("Incomplete attempts")
    result = {}
    for key in ("candidate", "original", "adjusted", "gain", "loss"):
        if key == "gain":
            subset = [r for r in rows if r["adjusted"] and not r["original"]]
        elif key == "loss":
            subset = [r for r in rows if r["original"] and not r["adjusted"]]
        else:
            subset = [r for r in rows if r[key]]
        hits = sum(r["hit"] for r in subset)
        result[key] = dict(returned=len(subset), hits=hits, misses=len(subset)-hits)
    return result


def previous_group(group, cell, index, old, scores, decisions, all_steps, all_joint):
    truth = line_scene.State.from_record(cell["truth"])
    points = geometry.sample(truth.coefficients)
    weights = abs(geometry.sample(1j*geometry.modes(truth.coefficients)*truth.coefficients))
    trials = []
    profiles = {f: {} for f in bias.LABELS}
    pieces = {f: ([], []) for f in bias.LABELS}
    for draw in range(archive.DRAWS):
        data = json.loads(archive.load(index, f"records/{group}/{draw:03d}.json.gz"))
        key = (group.removesuffix("_local"), "local", draw)
        if tuple(data["key"]) != key:
            raise ValueError("Different source observation")
        raw = dict(A=old.pop(key), C=data["records"]["C"])
        trial = dict(group=group, draw=draw)
        for label, (steps, joint) in pieces.items():
            fit, score = raw[label], scores[group, draw][label]
            p = bias.restored(fit, score, label, points)
            if p is not None:
                profiles[label][draw] = p
            probes = []
            if fit["minimum"]:
                fields, probes, as_truth = warn.record_rows(fit, score, truth)
                meta = dict(group=group, draw=draw, family=label, **fields)
                steps.extend(dict(meta, **probe) for probe in probes)
                if as_truth is not None:
                    joint.append(dict(meta, **as_truth))
            reading = decision(group, draw, label, score, probes)
            decisions.append(reading)
            for key_field in ("minimum", "candidate", "trusted", "status"):
                trial[label+"_"+key_field] = fit[key_field]
            trial[label+"_unresolved"] = fit["minimum"] and p is None
            trial[label+"_hit"] = reading["hit"]
            trial[label+"_coarse_changed"] = prior.covers(score, "band") != (
                score["minimum"] and prior.prior_report.inside_band(score, "coarse"))
        trial["paired"] = all(raw[f]["candidate"] and draw in profiles[f] for f in bias.LABELS)
        if trial["paired"]:
            trial.update(geometry.paired(points, profiles["A"][draw], profiles["C"][draw]))
        trials.append(trial)
    analysis = dict(bias=bias.summarize(group, profiles, trials, weights, []))
    for label, (steps, joint) in pieces.items():
        analysis[label] = warn.summaries(steps, joint)
        all_steps.extend(steps)
        all_joint.extend(joint)
    return analysis, trials


def saved_controls(scores, decisions):
    source = (warn.OUT/"probes.jsonl.gz").read_bytes()
    if archive.digest(source) != PROBE_HASH:
        raise ValueError("Changed activity 10 readings")
    mapping = defaultdict(list)
    for row in map(json.loads, gzip.decompress(source).splitlines()):
        mapping[row["group"], row["draw"], row["family"]].append(row)
    for group in archive.GROUPS:
        for draw in range(archive.DRAWS):
            for label in bias.LABELS:
                probes = mapping.pop((group, draw, label), [])
                score = scores[group, draw][label]
                if bool(probes) != score["minimum"]:
                    raise ValueError("Different control slot")
                decisions.append(decision(group, draw, label, score, probes))
    if mapping:
        raise ValueError("Unused readings")


def table(name, rows):
    with (OUT/name).open("w", newline="") as f:
        keys = dict.fromkeys(k for row in rows for k in row)
        writer = csv.DictWriter(f, list(keys), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    index = archive.hashes()
    cells, old = prior.read_cells(), prior.old_local()
    scores = {}
    for row in map(json.loads, archive.load(index, "scores.jsonl.gz").splitlines()):
        scores[row["name"]+"_"+row["arm"], row["draw"]] = row
    if len(scores) != len(ALL)*archive.DRAWS:
        raise ValueError("Incomplete archive")
    groups, trials, steps, checks, decisions = {}, [], [], [], []
    for group in EARLIER:
        report, pairs = previous_group(group, cells[group.removesuffix("_local")], index, old, scores, decisions, steps, checks)
        groups[group] = report
        trials.extend(pairs)
        print(group, report["C"]["candidate"]["0"]["geometry"], flush=True)
    if old:
        raise ValueError("Unused A baseline")
    saved_controls(scores, decisions)
    counts = {group: {f: tally([r for r in decisions if r["group"] == group and r["family"] == f])
                      for f in bias.LABELS} for group in ALL}
    original = json.loads(archive.load(index, "report.json"))["groups"]
    for g, methods in counts.items():
        for f, stats in methods.items():
            for selection, key in (("candidate", "candidate"), ("original", "trusted")):
                saved = original[g][f][key]["metrics"]["band"]["conditional"]
                if (stats[selection]["returned"], stats[selection]["hits"]) != (saved["n"], saved["hit"]):
                    raise ValueError("Band hit count differs")
    OUT.mkdir(parents=True, exist_ok=True)
    table("decisions.csv", decisions)
    table("pairs.csv", trials)
    table("joint.csv", checks)
    with (OUT/"probes.jsonl.gz").open("wb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as stream:
            for row in steps:
                stream.write((json.dumps(row, allow_nan=False, separators=(",", ":"))+"\n").encode())
    files = [Path(__file__), DOC/"plan.md", Path(bias.__file__), Path(warn.__file__),
             Path(warn.__file__).parent/"geometry.py", Path(geometry.__file__)]
    meta = dict(utc=datetime.now(timezone.utc).isoformat(), activity03_index=prior.run.PRIOR_LIST,
                activity08_index=archive.INDEX, activity10_probes=PROBE_HASH,
                source={str(p.resolve().relative_to(Path.cwd())): archive.digest(p.read_bytes()) for p in files})
    summary = dict(inputs=meta, decisions=counts, earlier=groups)
    (OUT/"summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
