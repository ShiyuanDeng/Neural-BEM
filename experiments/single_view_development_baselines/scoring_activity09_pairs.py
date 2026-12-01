"""Pair frozen activity 09 endpoints within one development cohort and noise condition."""
from itertools import combinations

import numpy as np
from scipy.stats import spearmanr

from scoring_pairs import MAIN, METRICS, interval

ARMS = ("april", "april_clipped", "bem", "fixed", "selector", "scalar", "regional", "regional_april")
CONDITIONS = ("clean", "noise05")


def stats(values):
    available = [v for v in values if v is not None]
    return dict(n_available=len(available),mean=float(np.mean(available)) if available else None,
                median=float(np.median(available)) if available else None)


def rank_correlation(x, y):
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    return float(spearmanr(x, y).statistic)


def compare(cases, arms, rows):
    """Each bootstrap draw indexes the same cases in every arm and metric."""
    by_key = {(r["condition"], r["case"], r["arm"]): r for r in rows}
    expected = {(co, case, arm) for co in CONDITIONS for case in cases for arm in arms}
    if len(by_key) != len(rows) or set(by_key) != expected:
        raise ValueError("Scored endpoints differ from the complete paired cohort")
    indices = np.random.default_rng(20261201).integers(len(cases), size=(10000, len(cases)))
    summaries, paired, differences, choices = {}, {}, [], []
    for condition in CONDITIONS:
        summaries[condition] = per_method = {}
        paired[condition] = per_pair = {}
        for arm in arms:
            group = [by_key[condition, case, arm] for case in cases]
            per_method[arm] = dict(
                n=len(group), failures=sum(r["failed"] for r in group),
                metrics={k: stats([r[k] for r in group]) for k in METRICS},
                background_returns=sum(r["background_only"] for r in group),
                undercount_cases=sum(r["predicted_components"] < r["true_components"] for r in group),
                overcount_cases=sum(r["predicted_components"] > r["true_components"] for r in group),
            )
        # Put the proposed regional arm last, so every regional comparison has the same sign.
        order = [arm for arm in arms if arm != "regional"] + ["regional"]
        for comparator, candidate in combinations(order, 2):
            cell = []
            for case in cases:
                a, b = by_key[condition, case, comparator], by_key[condition, case, candidate]
                if a["input_sha256"] != b["input_sha256"]:
                    raise ValueError(f"Different observations for {case}/{comparator}/{candidate}")
                delta = {k: a[k]-b[k] if a[k] is not None and b[k] is not None else None for k in MAIN}
                differences.append(dict(condition=condition, case=case, comparator=comparator,
                                        candidate=candidate, **delta))
                cell.append(delta)
            metrics = {}
            for k in MAIN:
                if any(r[k] is None for r in cell):
                    metrics[k] = dict(**stats([r[k] for r in cell]), paired_95=None,
                                      note="A complete paired cost interval requires a time on every case")
                    continue
                values = np.array([r[k] for r in cell])
                metrics[k] = dict(**stats(values), paired_95=interval(values, indices),
                                  positive=int((values > 0).sum()), tie=int((values == 0).sum()),
                                  negative=int((values < 0).sum()))
            per_pair[f"{comparator} minus {candidate}"] = metrics
        for case in cases:
            a, b, selected = (by_key[condition, case, arm] for arm in ("april_clipped", "bem", "selector"))
            gap_image = b["contrast_error"]-a["contrast_error"]
            gap_field = b["field_measured"]-a["field_measured"]
            better = "tie" if gap_image == 0 else ("bem" if gap_image < 0 else "april_clipped")
            replay_winner = "bem" if gap_field < 0 else "april_clipped"
            same_a = a["map_sha256"] == selected["map_sha256"]
            same_b = b["map_sha256"] == selected["map_sha256"]
            actual = "both_identical" if same_a and same_b else "april_clipped" if same_a else "bem" if same_b else "neither"
            failed = any(r["failed"] for r in (a,b,selected))
            choices.append(dict(condition=condition, case=case, constituent_or_selector_failure=failed,
                                replay_bem_minus_april=gap_field, contrast_bem_minus_april=gap_image,
                                replay_winner=replay_winner, image_winner=better, selector_output=actual,
                                lower_error_selected=None if failed or better == "tie" else actual == better,
                                actual_regret=selected["contrast_error"]-min(a["contrast_error"],b["contrast_error"]),
                                replay_matches_return=None if failed else actual in (replay_winner,"both_identical")))
    diagnostics = {}
    for co in CONDITIONS:
        group = [r for r in choices if r["condition"] == co]
        valid = [r for r in group if not r["constituent_or_selector_failure"]]
        diagnostics[co] = dict(total_cases=len(group), valid_pairs=len(valid),
            image_ties=sum(r["image_winner"] == "tie" for r in valid),
            lower_error_selections=sum(r["lower_error_selected"] is True for r in valid),
            replay_match=sum(r["replay_matches_return"] is True for r in valid),
            gap_spearman=rank_correlation([r["replay_bem_minus_april"] for r in valid],
                                          [r["contrast_bem_minus_april"] for r in valid]) if len(valid)>1 else None)
    return summaries, paired, differences, choices, diagnostics
