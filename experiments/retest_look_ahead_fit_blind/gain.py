"""Activity 40: activity 39's selection rule as one function, for the primary question. No fit.

Gain, on all rows: the committed fit's image error minus the look-ahead fit's, averaged over the rows.
Its 95% interval comes from 10,000 resamples of the geometries, each with its five rows, seed 20261202.
Guard, on the one-disc rows: the look-ahead fit's mean image error is not above the committed fit's by
more than 0.01 over all of them, and not by more than 0.02 in any group. The gain holds if the guard
holds and the lower end is above zero. The arithmetic is that of
experiments/find_why_the_fit_drops_discs/judge.py; test_retest.py checks it returns that script's saved
numbers on activity 39's rows.

Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import numpy as np

GUARD_ALL, GUARD_GROUP = .01, .02
RESAMPLES, SEED = 10000, 20261202
HOLDS = "The look-ahead gain holds on fresh rows"
NOT_SHOWN = "The look-ahead gain is not shown on fresh rows"
BEHIND = "On fresh rows the committed fit is ahead of look-ahead"
GUARD_FAILS = "Look-ahead fails the one-disc guard"
UNDER_SELECTOR = {True: "Look-ahead also helps under the selector", False: "Not shown under the selector"}


def resamples(geometries):
    """Which geometries enter each resample: (resamples, geometries). It draws no scene."""
    return np.random.default_rng(SEED).integers(0, geometries, (RESAMPLES, geometries))


def paired(base, change):
    """Mean of base minus change over every row, with the interval over resampled geometries.

    base, change: (geometries, groups) arrays, or (geometries,) for one group."""
    gain = np.asarray(base, float)-np.asarray(change, float)
    picked = gain[resamples(len(gain))]
    means = picked.mean(axis=tuple(range(1, picked.ndim)))
    return dict(mean=float(gain.mean()), low=float(np.percentile(means, 2.5)), high=float(np.percentile(means, 97.5)))


def rule(committed, changed, discs, groups):
    """Activity 39's rule. committed, changed: (geometries, groups) image errors; discs: (geometries,)."""
    committed, changed, discs = np.asarray(committed, float), np.asarray(changed, float), np.asarray(discs)
    gain, one = paired(committed, changed), discs == 1
    guard_all = float(changed[one].mean()-committed[one].mean())
    guard_groups = {g: float(changed[one, j].mean()-committed[one, j].mean()) for j, g in enumerate(groups)}
    guard = bool(guard_all <= GUARD_ALL and max(guard_groups.values()) <= GUARD_GROUP)
    difference = committed-changed
    return dict(rows=int(committed.size), geometries=int(len(committed)), one_disc_rows=int(one.sum()*committed.shape[1]),
                committed_mean=float(committed.mean()), look_ahead_mean=float(changed.mean()), gain=gain,
                guard=dict(holds=guard, one_disc_change=guard_all, by_group=guard_groups, limit_all=GUARD_ALL, limit_group=GUARD_GROUP),
                holds=bool(guard and gain["low"] > 0), wording=wording(guard, gain),
                rows_better=int((difference > 1e-9).sum()), rows_worse=int((difference < -1e-9).sum()),
                rows_same=int((np.abs(difference) <= 1e-9).sum()))


def wording(guard, gain):
    """The plan's sentence for the primary answer. A failed guard wins over whatever the interval says."""
    if not guard:
        return GUARD_FAILS
    return HOLDS if gain["low"] > 0 else BEHIND if gain["high"] < 0 else NOT_SHOWN


def grid(rows, method, key, scenes, groups):
    """(geometries, groups) values of one method from scored rows of the main variant."""
    values = {(r["group"], r["scene"]): float(r[key]) for r in rows if r["method"] == method and r["variant"] == "main"}
    if len(values) != len(scenes)*len(groups):
        raise SystemExit(f"{method}: not one main row per scene and group.")
    return np.array([[values[g, s] for g in groups] for s in scenes], float)


def read(rows, groups, base="fit", change="look_ahead", as_committed=()):
    """The primary answer and its descriptions, from scored rows.

    `as_committed`: "group/scene" rows whose look-ahead error is replaced by the committed fit's. Only the
    identity check uses it, for the second number it gives beside the primary; the primary itself never does."""
    scenes = sorted({r["scene"] for r in rows if r["method"] == base and r["variant"] == "main"})
    discs = np.array([next(int(r["discs"]) for r in rows if r["scene"] == s and r["method"] == base) for s in scenes])
    committed, changed = (grid(rows, m, "image_error", scenes, groups) for m in (base, change))
    for name in as_committed:
        group, scene = name.split("/")
        changed[scenes.index(scene), groups.index(group)] = committed[scenes.index(scene), groups.index(group)]
    out = rule(committed, changed, discs, groups)
    out["by_group"] = {g: dict(committed=float(committed[:, j].mean()), look_ahead=float(changed[:, j].mean()),
                               gain=paired(committed[:, j], changed[:, j])) for j, g in enumerate(groups)}
    out["by_discs"] = {str(c): dict(committed=float(committed[discs == c].mean()), look_ahead=float(changed[discs == c].mean()),
                                    gain=float((committed-changed)[discs == c].mean())) for c in sorted(set(discs.tolist()))}
    out["area_error"] = dict(note="secondary; it enters no rule",
                             gain=paired(*(grid(rows, m, "area_error", scenes, groups) for m in (base, change))))
    return out


def under_selector(rows, groups, base="selector", change="selector_look_ahead"):
    """The one secondary line: the selector on the committed fit against the selector on the look-ahead fit."""
    scenes = sorted({r["scene"] for r in rows if r["method"] == base and r["variant"] == "main"})
    first, second = (grid(rows, m, "image_error", scenes, groups) for m in (base, change))
    gain = paired(first, second)
    return dict(note="secondary: not the primary answer, and it changes no other reading",
                selector_on_committed_mean=float(first.mean()), selector_on_look_ahead_mean=float(second.mean()), gain=gain,
                wording=UNDER_SELECTOR[gain["low"] > 0],
                by_group={g: paired(first[:, j], second[:, j]) for j, g in enumerate(groups)})
