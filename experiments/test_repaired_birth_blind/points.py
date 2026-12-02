"""Activity 44: activity 42's four points as one function, and the plan's sentence for each outcome. No fit.

The repaired fit against the committed fit, image error, on one set of scenes:
  1. dense: the committed fit's error minus the repaired fit's over the rows of the dense groups: lower end above zero;
  2. all rows: the same over every row: lower end above zero;
  3. one-body guard: on the one-body rows the repaired fit's mean is not above the committed fit's by more
     than 0.01, and not by more than 0.02 in any group;
  4. control guard: on the control rows the repaired fit's mean is not above the committed fit's by more than 0.01.
Intervals: 95%, 10,000 resamples of the geometries, each with all its rows, seed 20261202. A failed guard
wins over whatever the intervals say. The arithmetic is that of
experiments/start_bodies_inside_dense_discs/judge.py; test_blind.py checks it returns the saved numbers
of activities 42 and 43.

Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import numpy as np

GUARD_ALL, GUARD_GROUP, GUARD_CONTROL = .01, .02, .01
RESAMPLES, SEED = 10000, 20261202
DENSE = {"discs": ("eps_plus_1.0", "eps_plus_2.0"), "ellipses": ("eps_plus_1.0",)}
# the plan's sentences, by set
WORDS = {
    "discs": dict(holds="The repaired birth's gain holds on fresh discs", not_shown="The repaired birth's gain is not shown on fresh discs",
                  behind="On fresh discs the committed fit is ahead", fails="The repaired birth fails {}", lead="The gain",
                  body_guard="the one-disc guard", dense="on dense discs", everything="on all rows"),
    "ellipses": dict(holds="The gain carries over to separated ellipses", not_shown="On ellipses the gain is not shown",
                     behind="On ellipses the committed fit is ahead", fails="On ellipses the repaired birth fails {}", lead="On ellipses the gain",
                     body_guard="the one-body guard", dense="at +1.0", everything="on all rows"),
}
UNDER_SELECTOR = {True: "The repaired birth also helps under the selector", False: "Not shown under the selector"}


def resamples(geometries):
    """Which geometries enter each resample: (resamples, geometries). It draws no scene."""
    return np.random.default_rng(SEED).integers(0, geometries, (RESAMPLES, geometries))


def interval(gain, columns=None):
    """Mean of a (geometries, groups) gain over the chosen groups, with the interval over resampled geometries."""
    gain = np.asarray(gain, float)
    part = gain if columns is None else gain[:, columns]
    means = part[resamples(len(part))].mean(axis=(1, 2))
    return dict(mean=float(part.mean()), low=float(np.percentile(means, 2.5)), high=float(np.percentile(means, 97.5)))


def wording(which, guards, dense, everything):
    """The plan's sentence. `guards`: (one-body guard holds, control guard holds); the two gains are intervals."""
    w = WORDS[which]
    failed = [name for name, holds in zip((w["body_guard"], "the control guard"), guards) if not holds]
    if failed:                                                     # this line wins whatever the intervals say
        return w["fails"].format(" and ".join(failed))
    parts = ((w["dense"], dense), (w["everything"], everything))
    held = [name for name, gain in parts if gain["low"] > 0]
    behind = [name for name, gain in parts if gain["high"] < 0]
    if len(held) == 2:
        return w["holds"]
    if len(behind) == 2:
        return w["behind"]
    if held:
        other = next(name for name, _ in parts if name not in held)
        return f"{w['lead']} holds {held[0]}, but {other} the committed fit is ahead" if behind else f"{w['lead']} holds {held[0]} but is not shown {other}"
    return w["not_shown"]+(f"; {behind[0]} the committed fit is ahead" if behind else "")


def rule(committed, repaired, bodies, groups, which):
    """The four points. committed, repaired: (geometries, groups) image errors; bodies: (geometries,)."""
    committed, repaired, bodies = np.asarray(committed, float), np.asarray(repaired, float), np.asarray(bodies)
    groups = list(groups)
    gain, one, control = committed-repaired, bodies == 1, groups.index("control")
    dense, everything = interval(gain, [groups.index(g) for g in DENSE[which]]), interval(gain)
    guard_all = float(repaired[one].mean()-committed[one].mean())
    guard_groups = {g: float(repaired[one, j].mean()-committed[one, j].mean()) for j, g in enumerate(groups)}
    control_change = float(repaired[:, control].mean()-committed[:, control].mean())
    points = dict(dense=bool(dense["low"] > 0), all_rows=bool(everything["low"] > 0),
                  one_body_guard=bool(guard_all <= GUARD_ALL and max(guard_groups.values()) <= GUARD_GROUP),
                  control_guard=bool(control_change <= GUARD_CONTROL))
    return dict(set=which, rows=int(committed.size), geometries=int(len(committed)), one_body_rows=int(one.sum()*committed.shape[1]),
                dense_groups=list(DENSE[which]), committed_mean=float(committed.mean()), repaired_mean=float(repaired.mean()),
                dense_gain=dense, all_rows_gain=everything, one_body_change=guard_all, one_body_change_by_group=guard_groups,
                control_change=control_change, limits=dict(guard_all=GUARD_ALL, guard_group=GUARD_GROUP, guard_control=GUARD_CONTROL),
                points=points, holds=all(points.values()),
                wording=wording(which, (points["one_body_guard"], points["control_guard"]), dense, everything),
                rows_better=int((gain > 1e-9).sum()), rows_worse=int((gain < -1e-9).sum()), rows_same=int((np.abs(gain) <= 1e-9).sum()))


def grid(rows, method, key, scenes, groups):
    """(geometries, groups) values of one method from scored rows of the main variant."""
    values = {(r["group"], r["scene"]): float(r[key]) for r in rows if r["method"] == method and r["variant"] == "main"}
    if len(values) != len(scenes)*len(groups):
        raise SystemExit(f"{method}: not one main row per scene and group.")
    return np.array([[values[g, s] for g in groups] for s in scenes], float)


def read(rows, groups, which, base="fit", change="repaired"):
    """The four points and their descriptions, from scored rows."""
    groups = list(groups)
    scenes = sorted({r["scene"] for r in rows if r["method"] == base and r["variant"] == "main"})
    bodies = np.array([next(int(r["discs"]) for r in rows if r["scene"] == s and r["method"] == base) for s in scenes])
    committed, repaired = (grid(rows, m, "image_error", scenes, groups) for m in (base, change))
    out = rule(committed, repaired, bodies, groups, which)
    gain = committed-repaired
    out["by_group"] = {g: dict(committed=float(committed[:, j].mean()), repaired=float(repaired[:, j].mean()), gain=interval(gain, [j]))
                       for j, g in enumerate(groups)}
    out["by_bodies"] = {str(c): dict(committed=float(committed[bodies == c].mean()), repaired=float(repaired[bodies == c].mean()),
                                     gain=float(gain[bodies == c].mean())) for c in sorted(set(bodies.tolist()))}
    dense = [groups.index(g) for g in DENSE[which]]
    out["dense_by_bodies"] = {str(c): dict(committed=float(committed[bodies == c][:, dense].mean()), repaired=float(repaired[bodies == c][:, dense].mean()))
                              for c in sorted(set(bodies.tolist()))}
    area = grid(rows, base, "area_error", scenes, groups)-grid(rows, change, "area_error", scenes, groups)
    out["area_error"] = dict(note="secondary; it enters no rule", dense_gain=interval(area, dense), all_rows_gain=interval(area))
    return out


def under_selector(rows, groups, base="selector", change="selector_repaired"):
    """The one secondary line: the selector on the committed fit against the selector on the repaired fit."""
    groups = list(groups)
    scenes = sorted({r["scene"] for r in rows if r["method"] == base and r["variant"] == "main"})
    first, second = (grid(rows, m, "image_error", scenes, groups) for m in (base, change))
    gain = interval(first-second)
    return dict(note="secondary: not the primary answer, and it changes no other reading; on the ellipse rows it is a description",
                selector_on_committed_mean=float(first.mean()), selector_on_repaired_mean=float(second.mean()), gain=gain,
                wording=UNDER_SELECTOR[gain["low"] > 0], by_group={g: interval(first-second, [j]) for j, g in enumerate(groups)})
