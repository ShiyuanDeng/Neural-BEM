"""Activity 42: one report figure from saved scores. No fit, no solve.

image_error_by_group.png: two rows of panels, the development rows and the check rows; one panel per group;
one dot per geometry and method, a bar and a number at the mean, the empty map as a dashed line.

    PYTHONPATH=solvers:. python experiments/start_bodies_inside_dense_discs/plot_results.py
Rules: docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/plan.md.
"""
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from experiments.start_bodies_inside_dense_discs import rows as R  # noqa: E402

SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"      # the palette of the earlier report figures
ORANGE, GREEN, AMBER, GREY = "#eb6834", "#1baf7a", "#eda100", "#8a8984"
CHOSEN = "exact_sizes+look_ahead_no_top"
METHODS = {CHOSEN: ("Three-size exact birth + look-ahead, no pair at the top", GREEN), "exact_sizes": ("Three-size exact birth alone", "#8fd3b9"),
           "fit": ("Committed fit", GREY), "selector": ("Selector on the committed fit (saved)", AMBER), "april": ("April network (saved)", ORANGE)}
TITLES = {"control": "Control: 1.001 to 1.5, 5% noise", "eps_plus_0.5": "Permittivity +0.5", "eps_plus_1.0": "Permittivity +1.0",
          "eps_plus_2.0": "Permittivity +2.0", "noise_30": "Noise 30%"}
SETS = {"development": ("Development rows (activity 38's)", R.RUN/"changes_per_row.csv"), "check": ("Check rows (activity 40's)", R.RUN/"check/changes_per_row.csv")}
FIGURES = R.SC.ROOT/"docs/iterations/recover_multiple_interfaces/42_start_bodies_inside_dense_discs/figures"


def errors(which, path):
    """method -> group -> list of image errors over the geometries."""
    out = {m: {g: [] for g in R.GROUPS} for m in METHODS}
    if path.exists():
        with path.open() as handle:
            for r in csv.DictReader(handle):
                if r["change"] in out:
                    out[r["change"]][r["group"]].append(float(r["image_error"]))
    for (method, group, _), row in R.scored(which).items():
        if method in ("fit", "selector", "april"):
            out[method][group].append(float(row["image_error"]))
    return out


def main():
    fig, axes = plt.subplots(len(SETS), len(R.GROUPS), figsize=(3.3*len(R.GROUPS)+3.6, 3.3*len(SETS)+.6), facecolor=SURFACE, sharey=True, sharex=True)
    for line, (which, (label, path)) in zip(axes, SETS.items()):
        found = errors(which, path)
        for ax, group in zip(line, R.GROUPS):
            ax.set_facecolor(SURFACE)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color(SPINE)
            ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
            ax.grid(True, axis="x", color=SPINE, linewidth=.5, alpha=.6)
            ax.set_axisbelow(True)
            for position, (method, (_, colour)) in enumerate(METHODS.items()):
                values = found[method][group]
                if not values:
                    continue
                ax.scatter(values, position+np.linspace(-.18, .18, len(values)), s=13, color=colour, alpha=.75, linewidths=0, zorder=3)
                ax.plot([np.mean(values)]*2, [position-.32, position+.32], color=INK, lw=1.6, zorder=4)
                ax.text(1.97, position, f"{np.mean(values):.3f}", va="center", ha="right", fontsize=8.5, color=INK, bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5), zorder=5)
            ax.axvline(1., color=MUTED, lw=.8, ls=(0, (4, 3)))
            ax.set_xlim(0, 2.0)
            ax.set_ylim(len(METHODS)-.5, -.5)
            ax.set_yticks(range(len(METHODS)), [name for name, _ in METHODS.values()], fontsize=8.5, color=INK)
            ax.set_title(f"{TITLES[group]}" if which == "development" else "", loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
            if which == "check":
                ax.set_xlabel("image error", fontsize=8, color=MUTED)
        line[0].set_ylabel(label, fontsize=9, fontweight="bold", color=INK)
    fig.text(.01, .012, "Development only: every row's truth is open. One dot per geometry; bar and number: the mean. Dashed grey: an empty map. "
             "Dots beyond 2.0 are not drawn; the mean counts them. The three-size birth alone was not run on the check rows.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .04, 1, 1))
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES/"image_error_by_group.png", dpi=150, facecolor=SURFACE)
    print(FIGURES/"image_error_by_group.png")


if __name__ == "__main__":
    main()
