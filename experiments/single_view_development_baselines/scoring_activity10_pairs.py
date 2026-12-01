"""Compare released local updates with the unchanged activity 09 controls."""
from itertools import combinations
import numpy as np

from scoring_activity09_pairs import CONDITIONS, stats
from scoring_pairs import MAIN, METRICS, interval

PRIOR = ("april", "april_clipped", "bem", "selector", "scalar")
LOCAL = ("april_local", "april_gain_local", "local_raw", "local_projected")
ARMS = PRIOR + LOCAL
PRIMARY = ("local_raw", "selector", "scalar", "april_local", "april_gain_local")


def chord_metrics(base, image, april, bem):
    change = image - base
    size = float(np.linalg.norm(change))
    outside = image - np.clip(image, np.minimum(april, bem), np.maximum(april, bem))
    chord = bem - april
    squared = float(np.vdot(chord, chord).real)
    perpendicular = change if squared == 0 else change - chord * (np.vdot(change, chord).real / squared)
    return dict(update_l2=size, update_peak=float(np.abs(change).max()),
                off_chord_fraction=float(np.linalg.norm(perpendicular) / size) if size else None,
                outside_pixel_interval_fraction=float(np.linalg.norm(outside) / size) if size else None)


def summarize(cases, rows):
    index = {(r["condition"], r["case"], r["arm"]): r for r in rows}
    expected = {(co, case, arm) for co in CONDITIONS for case in cases for arm in ARMS}
    if set(index) != expected or len(index) != len(rows):
        raise ValueError("Incomplete or duplicated endpoint scores")
    draws = np.random.default_rng(20261201).integers(len(cases), size=(10000, len(cases)))
    comparisons, summaries, differences, support_changes = {}, {}, [], []
    for co in CONDITIONS:
        groups = {a: [index[co, c, a] for c in cases] for a in ARMS}
        summaries[co] = {}
        comparisons[co] = {}
        for arm, group in groups.items():
            summaries[co][arm] = dict(
                n=len(group), failures=sum(r["failed"] for r in group),
                metrics={k: stats([r[k] for r in group]) for k in METRICS},
                undercount_cases=sum(r["predicted_components"] < r["true_components"] for r in group),
                overcount_cases=sum(r["predicted_components"] > r["true_components"] for r in group))
        for comparator, candidate in combinations(ARMS, 2):
            pairs = []
            for a, b in zip(groups[comparator], groups[candidate]):
                if a["input_sha256"] != b["input_sha256"] or a["true_components"] != b["true_components"]:
                    raise ValueError("Paired rows differ on input or truth")
                row = {key: a[key] - b[key] if None not in (a[key], b[key]) else None for key in MAIN}
                pairs.append(row)
                differences.append(dict(condition=co, case=a["case"], comparator=comparator,
                                        candidate=candidate, **row))
            cell = {}
            for key in MAIN:
                values = [r[key] for r in pairs]
                complete = all(v is not None for v in values)
                available = np.array([v for v in values if v is not None])
                cell[key] = dict(**stats(values), paired_95=interval(available, draws) if complete else None,
                                 positive=int((available > 0).sum()), tie=int((available == 0).sum()),
                                 negative=int((available < 0).sum()))
            comparisons[co][f"{comparator} minus {candidate}"] = cell
        for c in cases:
            correct = {arm: index[co, c, arm]["predicted_components"] == index[co, c, arm]["true_components"]
                       for arm in ARMS}
            for arm in LOCAL:
                start = "scalar" if arm.startswith("local_") else "april_clipped"
                support_changes.append(dict(condition=co, case=c, arm=arm, start=start,
                    true_count=index[co,c,arm]["true_components"], start_count=index[co,c,start]["predicted_components"],
                    output_count=index[co,c,arm]["predicted_components"],
                    clipped_and_bem_wrong=not (correct["april_clipped"] or correct["bem"]),
                    restored_count=correct[arm] and not correct[start],
                    lost_count=correct[start] and not correct[arm], correct=correct[arm]))
    return summaries, comparisons, differences, support_changes


def decision(paired):
    lower = {co: {a: paired[co][f"{a} minus local_projected"]["contrast_error"]["paired_95"][0]
                  for a in PRIMARY} for co in CONDITIONS}
    passes = all(v > 0 for condition in lower.values() for v in condition.values())
    return dict(lower_95=lower, all_ten_positive=passes, selected_for_both="local_projected" if passes else "selector")
