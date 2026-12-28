"""Distinguish systematic outline offsets from scatter on the saved paired draws."""
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from experiments.quantify_shape_uncertainty import family, spread
from . import archive
from .geometry import N, modes, paired, profile, sample

OUT = Path("results/shape_uncertainty/2026-12-28_separate_shape_bias_from_noise")
DOC = Path("docs/iterations/quantify_shape_uncertainty/09_separate_shape_bias_from_noise")
LABELS = ("A", "C")


def moments(errors, deviations, widths, weights, draws):
    """Average over draws before integrating over true arc length. All distances in mm."""
    mean = errors.mean(axis=0)
    variance = errors.var(axis=0, ddof=1)
    reported = (deviations**2).mean(axis=0)
    half = widths.mean(axis=0)
    first = np.asarray(draws) < archive.DRAWS//2
    if first.all() or not first.any():
        raise ValueError("Both halves are needed for the independent mean product")
    halves = errors[first].mean(axis=0)*errors[~first].mean(axis=0)
    avg = lambda x: float(np.average(x, weights=weights))
    noise = avg(variance)
    power = avg(mean**2)
    repeat = power-noise/len(errors)
    split = avg(halves)
    total = avg((errors**2).mean(axis=0))
    if not np.isclose(total, repeat+noise, atol=1e-12, rtol=1e-12):
        raise ArithmeticError("Mean square error does not decompose")
    fields = dict(mean=mean, scatter=np.sqrt(variance), predicted=np.sqrt(reported), half=half)
    facts = dict(n=len(errors), first_half=int(first.sum()), rms_mm=np.sqrt(total),
                 mean_offset_rms_mm=np.sqrt(power), scatter_mm=np.sqrt(noise),
                 reported_mm=np.sqrt(avg(reported)), scatter_over_reported=np.sqrt(noise/avg(reported)),
                 repeat_mm2=repeat, split_mm2=split, scatter_mm2=noise,
                 repeat_share=repeat/total if total else None, dominant=bool(min(repeat, split) > noise),
                 max_abs_mean_mm=float(abs(mean).max()), outside_mean_half_arc=avg(abs(mean) > half),
                 peak_mean_over_half=float((abs(mean)/half).max()))
    return facts, fields


def restored(raw, score, label, points):
    """Recover a signed profile. A mismatch with the archived unsigned scores is an error."""
    if any(raw[k] != score[k] for k in ("minimum", "candidate", "trusted", "status")):
        raise ValueError("Different selection")
    if not raw["minimum"]:
        return None
    local = raw["local"]
    which = family.FAMILIES[label]
    if tuple(local["family"]) != which or local["S"] != score["S"] or raw["distrust"] != score["warnings"]:
        raise ValueError("Mismatched archived fit")
    q = np.array(local["q"])
    sd, rows = spread.standard_rows(q, np.array(local["H"]), which)
    mult = spread.multiplier(rows)
    band = score["band"]
    if band["problem"]:
        return None
    p = profile(points, family.state(q, which).coefficients, sd, mult)
    z = abs(p.error)/p.sd
    measured = [mult, z.max(), z[::8].max(), abs(p.error).max()]
    stored = [band[k] for k in ("multiplier", "maximum", "coarse", "worst_error_mm")]
    if not np.allclose(measured, stored, rtol=1e-9, atol=1e-9) or any(
            (v <= mult) != (b <= band["multiplier"]) for v, b in zip(measured[1:3], stored[1:3])):
        raise ValueError("Stored and reconstructed geometry differ")
    return p


def select(group, label, selection, profiles, trials, weights, curves):
    keep = [r["draw"] for r in trials if (r["paired"] if selection == "paired" else r[label+"_"+selection])
            and r["draw"] in profiles]
    included = [profiles[i] for i in keep]
    readings = [np.stack([getattr(p, field) for p in included]) for field in ("error", "sd", "half")]
    facts, fields = moments(*readings, weights, keep)
    sub, _ = moments(*(x[:, ::8] for x in readings), weights[::8], keep)
    facts["coarse"] = {k: sub[k] for k in ("dominant", "mean_offset_rms_mm", "scatter_mm", "reported_mm")}
    if selection == "minimum":
        arc = np.cumsum(weights)-weights
        for i in range(0, N, 8):
            curves.append(dict(group=group, family=label, node=i, arc=float(arc[i]/weights.sum()),
                               **{k: float(v[i]) for k, v in fields.items()}))
    return facts


def switch_counts(shared, source, destination):
    """For a gain in either direction, which change alone would suffice?"""
    answers = Counter()
    for row in shared:
        if row[source*2] or not row[destination*2]:
            continue
        centre, width = row[destination+source], row[source+destination]
        result = ("either" if centre and width else "centre" if centre else "width" if width else "both_needed")
        answers[result] += 1
    return {key: answers[key] for key in ("centre", "width", "either", "both_needed")}


def summarize(group, profiles, trials, weights, curves):
    result = {}
    for label in LABELS:
        tally = {key: sum(row[label+"_"+key] for row in trials)
                 for key in ("minimum", "candidate", "trusted", "hit", "unresolved", "coarse_changed")}
        for selection in ("minimum", "candidate", "paired"):
            tally[selection+"_error"] = select(group, label, selection, profiles[label], trials, weights, curves)
        result[label] = tally
    shared = [r for r in trials if r["paired"]]
    gaps = [r["gap_mm"] for r in shared if r["certified"]]
    result.update(attempts=len(trials), either_hit=sum(r["A_hit"] or r["C_hit"] for r in trials),
                  paired=len(shared), both_candidates=sum(r["A_candidate"] and r["C_candidate"] for r in trials),
                  shared={k: sum(r[k] for r in shared) for k in ("AA", "AC", "CA", "CC", "common_miss", "certified")},
                  worst_case_gap_mm=min(gaps, default=None),
                  gains=switch_counts(shared, "A", "C"), losses=switch_counts(shared, "C", "A"))
    return result


def group_scores(index, scores, group, curves):
    cell = json.loads(archive.load(index, group.split("_")[0]+".json"))
    truth = cell["truth"]
    coeff = np.array(truth["real"])+1j*np.array(truth["imag"])
    points = sample(coeff)
    weights = abs(sample(1j*modes(coeff)*coeff))
    out = []
    profiles = {label: {} for label in LABELS}
    for draw in range(archive.DRAWS):
        raw = archive.record(index, group, draw)
        trial = dict(group=group, draw=draw)
        for label in LABELS:
            fit = raw[label]
            p = restored(fit, scores[group, draw][label], label, points)
            if p is not None:
                profiles[label][draw] = p
            for k in ("minimum", "candidate", "trusted", "status"):
                trial[label+"_"+k] = fit[k]
            trial[label+"_unresolved"] = fit["minimum"] and p is None
            trial[label+"_hit"] = bool(fit["candidate"] and p and np.all(abs(p.error) <= p.half))
            trial[label+"_coarse_changed"] = bool(p and np.all(abs(p.error) <= p.half)
                                                   != np.all(abs(p.error[::8]) <= p.half[::8]))
        trial["paired"] = all(raw[f]["candidate"] and draw in profiles[f] for f in LABELS)
        if trial["paired"]:
            trial.update(paired(points, profiles["A"][draw], profiles["C"][draw]))
        out.append(trial)
    return summarize(group, profiles, out, weights, curves), out


def write_table(name, rows):
    with (OUT/name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    index = archive.hashes()
    scores = archive.scores(index)
    groups, draws, curves = {}, [], []
    original = json.loads(archive.load(index, "report.json"))["groups"]
    for group in archive.GROUPS:
        result, rows = group_scores(index, scores, group, curves)
        for label in LABELS:
            ref = original[group][label]
            if (any(ref[s]["n"] != result[label][s] for s in ("minimum", "candidate", "trusted"))
                    or ref["candidate"]["metrics"]["band"]["conditional"]["hit"] != result[label]["hit"]):
                raise ValueError("Selection or hit count disagrees")
        groups[group] = result
        draws.extend(rows)
        print(group, result["shared"], result["gains"], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    write_table("pairs.csv", draws)
    write_table("curves.csv", curves)
    src = Path(__file__).parent
    paths = [src/k for k in ("analysis.py", "geometry.py", "archive.py")] + [DOC/"plan.md"]
    manifest = dict(utc=datetime.now(timezone.utc).isoformat(), activity08_index=archive.INDEX,
                    hashes={p.name: archive.digest(p.read_bytes()) for p in paths}, groups=groups)
    (OUT/"summary.json").write_text(json.dumps(manifest, allow_nan=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
