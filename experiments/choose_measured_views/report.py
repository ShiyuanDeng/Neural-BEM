"""E1 of choose_measurements_actively: scores against the published target, ranks, the user's line and the decision.

The only file of the activity that reads the truth. It refuses to run until ``picks.json`` exists,
which is written only after the masking test passes, and it scores those locked picks.
No fit and no solve: every outcome is a hosted fit of the tree, scored with activity 37's scorer.

For a rule, a starting view j and the k-th added view: the possible next views are those not in use;
the outcome of a view is the image error of the hosted fit from j on the rows in use plus that view.
Rank 1 is the lowest image error; ties share the mean rank; "above the middle" is rank < (n+1)/2.
The line: above the middle in at least 6 of the 8 starts, and the mean image error of the picks
strictly below the mean over all possible views from the same rows.
Plan: docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/plan.md.

    PYTHONPATH=solvers:. python -m experiments.choose_measured_views.report --run-date 2026-12-23
"""
import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np

from experiments.choose_measured_views import rules as U
from experiments.choose_measured_views import scores as S
from experiments.choose_measured_views import tree as T
from experiments.join_measured_views import report as P
from experiments.join_measured_views import run as J
from experiments.test_measured_fresnel_targets import fresnel_rows as R
from experiments.test_measured_fresnel_targets import truth as TR

NEEDED, STARTS = 6, 8                                  # the user's line: above the middle in at least 6 of the 8 starts
RIVAL_USED = 4                                         # fewer real picks than this on the first view: "by fallback"
RECEIVERS = 241                                        # right-hand sides of one reciprocal batch on kept factors
ROD = np.array(TR.PUBLISHED[T.TARGET][-1][:2])
FIGURES = T.ROOT/"docs/iterations/choose_measurements_actively/01_choose_views_on_the_measured_nested_target/figures"
MODULE = "experiments/choose_measured_views/report.py"


def midrank(values, picked):
    """Rank of ``values[picked]`` among ``values``, 1 the lowest; ties share the mean rank."""
    mine = values[picked]
    lower = sum(value < mine for value in values.values())
    ties = sum(value == mine for value in values.values())
    return lower+(ties+1)/2


def above_middle(rank, count):
    return bool(rank < (count+1)/2)


def outcomes(folder):
    """Truth scores of every hosted fit of the tree, by label. A failed or crossing scene is kept, marked invalid."""
    from bem_inverse import single_view as SV
    from bem_inverse.region_scene import RegionScene
    row = R.read_row(J.SAVED/"inputs"/f"{T.TARGET}_tx01.npz")
    x, y = np.meshgrid(row["grid_x_m"], row["grid_y_m"], indexing="xy")
    out = {}
    for fit in json.loads((folder/"tree_fits.json").read_text())["fits"]:
        if fit["kind"] != "hosted":
            continue
        if fit["status"] != "ok":
            out[fit["label"]] = dict(valid=False, reason=fit["status"])
            continue
        scene = RegionScene.from_record(fit["scene"])
        score = TR.score(SV.rasterize_scene(scene, x, y, 1.0), TR.PUBLISHED[T.TARGET])
        body = P.densest_body(fit["bodies"])
        free = S.crossing_free(scene)
        out[fit["label"]] = dict(valid=free, reason=None if free else "a wall crosses", image_error=score["image_error"],
                                 rod_offset_mm=float(1e3*np.linalg.norm(np.array(body["centre_m"])-ROD)),
                                 area_error_strongest=score["area_error_strongest"], area_error_whole=score["area_error_whole"],
                                 kept=fit["kept"], stop_reason=fit["stop_reason"])
    return out


def reference(first, members, scored):
    """Image error of every possible next view from these rows; None if any of those fits is missing or invalid."""
    values = {}
    for view in range(1, T.VIEWS+1):
        if view in members:
            continue
        row = scored.get(T.label("hosted", first, [*members, view]))
        if row is None or not row["valid"]:
            return None
        values[view] = row["image_error"]
    return values


def read_step(first, step, scored):
    """One pick against its reference."""
    out = dict(start=first, rows=step["rows"], pick=step["pick"], how=step["how"], farthest=step["farthest"])
    values = reference(first, step["rows"], scored)
    if step["pick"] is None or values is None:
        return dict(out, complete=False, reason="no pick" if step["pick"] is None else "a reference fit is missing or invalid")
    rank = midrank(values, step["pick"])
    fit = scored[T.label("hosted", first, [*step["rows"], step["pick"]])]
    return dict(out, complete=True, possible=len(values), rank=rank, above_middle=above_middle(rank, len(values)),
                image_error=values[step["pick"]], same_rows_mean=float(np.mean(list(values.values()))),
                farthest_image_error=values[step["farthest"]], best_view=min(values, key=values.get), best_image_error=min(values.values()),
                rod_offset_mm=fit["rod_offset_mm"], area_error_strongest=fit["area_error_strongest"],
                area_error_whole=fit["area_error_whole"], by_view={str(view): value for view, value in values.items()})


def line(rows):
    """The user's line over the 8 starts at one added view."""
    if len(rows) < STARTS or not all(row["complete"] for row in rows):
        return dict(reading="incomplete", complete=sum(row.get("complete", False) for row in rows), starts=STARTS)
    above = sum(row["above_middle"] for row in rows)
    mean, bar = float(np.mean([row["image_error"] for row in rows])), float(np.mean([row["same_rows_mean"] for row in rows]))
    used = [row for row in rows if row["how"] == "score"]
    changed = [row for row in used if row["pick"] != row["farthest"]]
    return dict(reading="pass" if above >= NEEDED and mean < bar else "fail", above_middle=above, mean_image_error=mean,
                same_rows_mean=bar, mean_rank=float(np.mean([row["rank"] for row in rows])),
                mean_rod_offset_mm=float(np.mean([row["rod_offset_mm"] for row in rows])),
                picked_by_score=len(used), fallback=sum(row["how"] == "fallback" for row in rows),
                changed_the_farthest_pick=len(changed),
                paired_where_changed=[dict(start=row["start"], pick=row["pick"], image_error=row["image_error"],
                                           farthest=row["farthest"], farthest_image_error=row["farthest_image_error"]) for row in changed])


def decision(first_view):
    """The stop table of the reviewed plan, on the first added view."""
    gain, full = first_view["information_gain"], first_view["full"]
    if "incomplete" in (gain["reading"], full["reading"]):
        return "incomplete comparison: no decision; see the incomplete starts"
    used = full["picked_by_score"]
    if gain["reading"] == "pass":
        return f"information gain passes; the full refitted gap used a rival in {used} of {STARTS} picks and reads {full['reading']}"
    if used >= RIVAL_USED:
        if full["reading"] == "fail":
            return f"both fail (the full refitted gap used a rival in {used} of {STARTS} picks): stop the active line, keep E2"
        return f"information gain fails; the full refitted gap passes with a rival in {used} of {STARTS} picks"
    return (f"information gain fails; the full refitted gap is not tested on this target (a rival in {used} of {STARTS} picks; "
            f"its {STARTS}-start reading, {full['reading']}, is by fallback): keep E2, the active decision goes to the user")


def others(scored):
    """Random paths and the greedy best path by the truth, per added view, averaged over the starts."""
    random, oracle = [], []
    for step in range(1, U.ADDED+1):
        means = []
        for first in range(1, T.VIEWS+1):
            rest = [view for view in range(1, T.VIEWS+1) if view != first]
            values = [scored[T.label("hosted", first, [first, *more])] for more in combinations(rest, step)]
            means.append(np.mean([row["image_error"] for row in values]) if all(row["valid"] for row in values) else np.nan)
        random.append(float(np.mean(means)))
    for first in range(1, T.VIEWS+1):
        members, path = [first], []
        for _ in range(U.ADDED):
            values = reference(first, members, scored)
            if values is None:
                break
            members.append(min(values, key=values.get))
            path.append(values[members[-1]])
        oracle.append(path)
    full = [path for path in oracle if len(path) == U.ADDED]
    return dict(random_path_mean=random, greedy_best_mean=np.mean(full, axis=0).tolist() if full else None)


def nearest_differing(row):
    """The valid state that differs from object 1 with the lowest misfit ratio (the larger of the two node counts)."""
    rows = [(max(state["ratio"], state["ratio_fine"]), name, state) for name, state in row["states"].items()
            if state["crossing_free"] and state.get("dispute")]
    if not rows:
        return None
    ratio, name, state = min(rows, key=lambda item: (item[0], item[1]))
    return dict(name=name, ratio=ratio, misfit=state["misfit"], dispute=state["dispute"])


def rival_counts(sets, paths):
    """Fit-free: how many row sets hold a differing state within each factor of the best misfit. No pick uses it."""
    def count(rows):
        resolved = [row for row in rows if row["object_1"] is not None]
        return dict(sets=len(rows), unresolved=len(rows)-len(resolved),
                    best_misfit=[min(row["e"] for row in resolved), max(row["e"] for row in resolved)] if resolved else None,
                    rival_by_the_check=sum(row["rival"] is not None for row in resolved),
                    within={factor: sum(bool(row["differing_within"][factor]) for row in resolved)
                            for factor in (resolved[0]["differing_within"] if resolved else ())})

    by_size = {str(size): count([row for row in sets.values() if len(row["rows"]) == size]) for size in range(1, U.ADDED+1)}
    along = []
    for index in range(U.ADDED):
        steps = [paths["farthest"][str(first)][index] for first in range(1, T.VIEWS+1) if index < len(paths["farthest"][str(first)])]
        rows = [sets[U.key(step["rows"])] for step in steps]
        along.append(dict(count(rows), added_view=index+1, starts=[
            dict(start=first, rows=row["rows"], object_1=row["object_1"], best_misfit=row["e"], within=row["differing_within"],
                 nearest_differing=nearest_differing(row)) for first, row in zip(range(1, T.VIEWS+1), rows)]))
    return dict(by_size=by_size, along_the_farthest_path=along)


def costs(folder, sets, full):
    fits = json.loads((folder/"tree_fits.json").read_text())["fits"]
    done = [fit for fit in fits if fit["status"] == "ok"]
    tree = dict(fits=len(fits), ok=len(done), solves=sum(fit["solves"] for fit in done),
                reciprocal_batches=sum(fit["reciprocal_batches"] for fit in done),
                fit_seconds=sum(fit["wall_seconds"] for fit in done))
    scoring = dict(forward_solves=sum(row["counts"]["forward_solves"]+row["counts"]["material_solves"] for row in sets.values()),
                   reciprocal_batches=sum(row["counts"]["reciprocal_batches"] for row in sets.values()),
                   seconds=sum(row["seconds"] for row in sets.values()))
    searches = [record for record in full.values() if record.get("totals")]
    held = dict(searches=len(full), fits=sum(record["totals"]["fits"] for record in searches),
                solves=sum(record["totals"]["solves"] for record in searches),
                reciprocal_batches=sum(record["totals"]["reciprocal_batches"] for record in searches),
                fit_seconds=sum(record["totals"]["fit_seconds"] for record in searches))
    for row in (tree, held):
        row.update(factorisations=row["solves"], right_hand_sides=row["solves"]+RECEIVERS*row["reciprocal_batches"])
    scoring.update(factorisations=scoring["forward_solves"],
                   right_hand_sides=scoring["forward_solves"]+RECEIVERS*scoring["reciprocal_batches"])
    return dict(tree=tree, scoring=scoring, held_refits=held, receivers_per_reciprocal_batch=RECEIVERS)


def figure(summary, target):
    """The first added view: image error of every possible view per start, each rule's pick marked."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    marks = dict(raw=("v", P.GREEN), quick=("^", P.GREEN), full=("D", P.ORANGE), information_gain=("s", P.BLUE), farthest=("x", P.INK))
    fig, axes = plt.subplots(2, 4, figsize=(13.33, 6.6), facecolor=P.SURFACE, sharey=True)
    for first, ax in zip(range(1, T.VIEWS+1), axes.ravel()):
        ax.set_facecolor(P.SURFACE)
        rows = {rule: summary["rules"][rule]["steps"][0][first-1] for rule in U.RULES}
        base = rows["farthest"]
        if base["complete"]:
            views = sorted(int(view) for view in base["by_view"])
            ax.bar(views, [base["by_view"][str(view)] for view in views], color=P.SPINE, width=.62, zorder=2)
            ax.axhline(base["same_rows_mean"], color=P.MUTED, lw=1., ls=(0, (2, 2)), zorder=3)
            for offset, (rule, (marker, colour)) in enumerate(marks.items()):
                row = rows[rule]
                if row["complete"]:
                    ax.scatter([row["pick"]+.11*(offset-2)], [row["image_error"]+.035], marker=marker, s=44, color=colour,
                               facecolor="none" if row["how"] == "fallback" else colour, linewidth=1.4, zorder=4)
        ax.set_title(f"Start: view {first}", fontsize=11.5, fontweight="bold", color=P.INK, loc="left")
        ax.set_xticks(range(1, T.VIEWS+1))
        ax.tick_params(colors=P.MUTED, labelsize=8.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(P.SPINE)
        ax.grid(axis="y", color=P.SPINE, lw=.6, alpha=.6, zorder=1)
    for ax in axes[-1]:
        ax.set_xlabel("view added first", fontsize=9.5, color=P.MUTED)
    for ax in axes[:, 0]:
        ax.set_ylabel("image error after the refit", fontsize=9.5, color=P.MUTED)
    from matplotlib.lines import Line2D
    names = dict(raw="raw gap", quick="quick refitted gap", full="full refitted gap", information_gain="information gain", farthest="farthest view")
    handles = [Line2D([], [], marker=marker, ls="", color=colour, label=names[rule]) for rule, (marker, colour) in marks.items()]
    handles.append(Line2D([], [], color=P.MUTED, lw=1., ls=(0, (2, 2)), label="mean over the seven views"))
    fig.legend(handles=handles, loc="lower center", ncol=6, frameon=False, fontsize=9, labelcolor=P.INK)
    fig.suptitle("E1, the first added view on FoamDielInt: every possible view, and each rule's pick", x=.02, ha="left",
                 fontsize=15, fontweight="bold", color=P.INK)
    fig.text(.02, .925, "Hosted fit from each start's saved warm-up on two measured rows. Hollow marker: a gap rule with no rival, "
             "so the farthest view. Scored with the published circles; no new solves.", ha="left", fontsize=9.3, color=P.MUTED)
    fig.subplots_adjust(left=.06, right=.985, top=.86, bottom=.13, hspace=.36, wspace=.08)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, facecolor=P.SURFACE)
    plt.close(fig)


def summarise(paths, sets, full, scored):
    """Every read-out from the locked picks, the truth-free scores, the searches and the truth scores of the hosted fits."""
    rules = {}
    for rule in U.RULES:
        steps = []
        for index in range(U.ADDED):
            rows = []
            for first in range(1, T.VIEWS+1):
                path = paths[rule][str(first)]
                rows.append(read_step(first, path[index], scored) if index < len(path) else
                            dict(start=first, complete=False, reason="the path ended at an incomplete step"))
            steps.append(rows)
        rules[rule] = dict(steps=steps, lines=[line(rows) for rows in steps])
    first_view = {rule: rules[rule]["lines"][0] for rule in U.RULES}
    single = []
    for record in full.values():
        for view, gap in (record.get("gap") or {}).items():
            one = (record.get("single_start_gap") or {}).get(view)
            if one is not None and gap > 0:
                single.append(one/gap)
    return dict(rules=rules, first_added_view=first_view, decision=decision(first_view), **others(scored),
                rival_counts=rival_counts(sets, paths),
                invalid_reference_fits=sorted(label for label, row in scored.items() if not row["valid"]),
                single_over_many_start_gap=dict(count=len(single), at_least_3=sum(ratio >= 3 for ratio in single),
                                                largest=max(single) if single else None))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-date", required=True)
    parser.add_argument("--throwaway", action="store_true")
    args = parser.parse_args()
    folder = T.run_folder(args.run_date, args.throwaway)
    locked = folder/"picks.json"
    if not locked.is_file():
        raise SystemExit("picks.json is missing: the masking test must pass and the picks be locked before any score.")
    picks = json.loads(locked.read_text())
    if not picks["masking_test"]["passed"]:
        raise SystemExit("The masking test has not passed.")
    body = json.dumps(dict(run=picks["run"], paths=picks["paths"]), sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != picks["paths_sha256"]:
        raise SystemExit("picks.json does not match its hash.")
    sets = json.loads((folder/"scores.json").read_text())["sets"]
    full = json.loads((folder/"full_gap_summary.json").read_text())["searches"]
    scored = outcomes(folder)
    summary = dict(run=folder.name, module_sha256=hashlib.sha256((T.ROOT/MODULE).read_bytes()).hexdigest(),
                   picks_sha256=picks["paths_sha256"], **summarise(picks["paths"], sets, full, scored),
                   costs=costs(folder, sets, full), outcomes=scored)
    rules = summary["rules"]
    (folder/"summary.json").write_text(json.dumps(summary, allow_nan=True)+"\n")
    figure(summary, FIGURES/"first_added_view.png")
    names = dict(raw="Raw gap", quick="Quick refitted gap", full="Full refitted gap", information_gain="Information gain", farthest="Farthest view")
    lines = ["| Rule | Added view | Above the middle | Mean image error | Mean over possible views | Mean rank | Rod off, mm | Picked by score | Reading |",
             "|---|---|---|---|---|---|---|---|---|"]
    for rule in U.RULES:
        for index, row in enumerate(rules[rule]["lines"], 1):
            if row["reading"] == "incomplete":
                lines.append(f"| {names[rule]} | {index} | – | – | – | – | – | – | incomplete ({row['complete']} of {STARTS}) |")
            else:
                lines.append(f"| {names[rule]} | {index} | {row['above_middle']} of {STARTS} | {row['mean_image_error']:.3f} | "
                             f"{row['same_rows_mean']:.3f} | {row['mean_rank']:.2f} | {row['mean_rod_offset_mm']:.1f} | "
                             f"{row['picked_by_score']} of {STARTS} | {row['reading']} |")
    text = "\n".join(lines)+f"\n\nDecision on the first added view: {summary['decision']}\n"
    (folder/"summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
