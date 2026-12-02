"""Activity 38: report figures from the scored rows and the locked maps. No fit, no solve.

image_error_by_group.png: one panel per group; one dot per geometry and method, a bar and a number at the
mean, the empty map as a dashed line and the April network's clamp line as a tick.
maps_<scene>.png: one row per group; the truth and each method's map on the row's own colour scale.

    PYTHONPATH=solvers:. python experiments/test_off_distribution_cylinders/plot_results.py [--throwaway] [--scenes g000 ...]
Rules: docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/plan.md.
"""
import argparse
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_off_distribution_cylinders import scenes as SC  # noqa: E402

SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"
BLUE, ORANGE, GREEN, AMBER, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#8a8984"
RAMP = LinearSegmentedColormap.from_list("blue", ["#0a1628", "#123a6b", "#2a78d6", "#9cc7f2", "#f2f8fe"])
METHODS = {"fit": ("Boundary fit (ours)", GREEN), "selector": ("Selector (ours + April)", AMBER), "april": ("April network", ORANGE),
           "october": ("October network", "#b0432a"), "bim": ("BIM, 10 updates", GREY)}
TITLES = {"control": "Control: 1.001 to 1.5, 5% noise", "eps_plus_0.5": "Permittivity +0.5", "eps_plus_1.0": "Permittivity +1.0",
          "eps_plus_2.0": "Permittivity +2.0", "noise_30": "Noise 30% (5%-trained weights)"}
FIGURES = SC.ROOT/"docs/iterations/recover_multiple_interfaces/38_test_the_fit_off_the_training_distribution/figures"


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(SPINE)
    ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)


def errors(rows, output, note):
    fig, axes = plt.subplots(1, len(SC.GROUPS), figsize=(3.3*len(SC.GROUPS)+1.6, 3.6), facecolor=SURFACE, sharey=True)
    for ax, group in zip(axes, SC.GROUPS):
        style(ax)
        ax.grid(True, axis="x", color=SPINE, linewidth=.5, alpha=.6)
        ax.set_axisbelow(True)
        for position, (method, (_, colour)) in enumerate(METHODS.items()):
            values = [float(r["image_error"]) for r in rows if r["group"] == group and r["variant"] == "main" and r["method"] == method]
            ax.scatter(values, position+np.linspace(-.18, .18, len(values)), s=14, color=colour, alpha=.7, linewidths=0, zorder=3)
            ax.plot([np.mean(values)]*2, [position-.32, position+.32], color=INK, lw=1.6, zorder=4)
            ax.text(1.72, position, f"{np.mean(values):.2f}", va="center", ha="right", fontsize=8.5, color=INK)
        ceiling = [float(r["image_error"]) for r in rows if r["group"] == group and r["method"] == "april_ceiling"]
        if np.mean(ceiling) > 0:                                  # zero wherever the truth stays under 1.6
            ax.plot([np.mean(ceiling)]*2, [2-.45, 2+.45], color=ORANGE, lw=1, ls=(0, (2, 2)), zorder=2)
        ax.axvline(1., color=MUTED, lw=.8, ls=(0, (4, 3)))
        ax.set_xlim(0, 1.75)
        ax.set_ylim(len(METHODS)-.5, -.5)
        ax.set_yticks(range(len(METHODS)), [label for label, _ in METHODS.values()], fontsize=8.5, color=INK)
        ax.set_title(TITLES[group], loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel("image error", fontsize=8, color=MUTED)
    fig.text(.01, .012, note+" One dot per geometry; bar and number: the mean. Dashed grey: an empty map. Dotted orange: the truth cut off at 1.6, the April network's ceiling.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def maps(run_root, rows, scene, output, note):
    columns = ["truth", *METHODS]
    fig, axes = plt.subplots(len(SC.GROUPS), len(columns), figsize=(1.75*len(columns)+.8, 1.95*len(SC.GROUPS)+.5), facecolor=SURFACE, squeeze=False)
    for r, group in enumerate(SC.GROUPS):
        with np.load(run_root/"truth_scoring_only"/group/f"{scene}.npz", allow_pickle=False) as z:
            truth = z["relative_permittivity"]
        for c, name in enumerate(columns):
            ax = axes[r, c]
            path = SC.map_file(run_root, name, group, scene) if name != "truth" else None
            image = truth if path is None else SC.load_map(path) if path.exists() else np.ones_like(truth)
            ax.imshow(image, cmap=RAMP, vmin=1., vmax=float(truth.max()), extent=(-1, 1, -1, 1), interpolation="nearest")
            ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            score = next((float(x["image_error"]) for x in rows if x["group"] == group and x["variant"] == "main" and x["method"] == name and x["scene"] == scene), None)
            ax.set_title(f"{TITLES[group].split(':')[0].split(' (')[0]}\ntruth, up to {truth.max():.2f}" if name == "truth" else f"{METHODS[name][0]}\nimage error {score:.2f}",
                         loc="left", fontsize=7.5, color=INK if name == "truth" else MUTED, pad=4)
    fig.text(.01, .008, f"{note} Geometry {scene}; each row on its own colour scale, 1 to the truth's largest value.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .025, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true")
    parser.add_argument("--scenes", nargs="*", help="geometries whose maps are drawn; default the first with one, two and three discs")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    SC.require_freeze(run_root)
    with (run_root/"scores/per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    folder = FIGURES/("throwaway" if args.throwaway else "")
    folder.mkdir(parents=True, exist_ok=True)
    note = "Throwaway geometries: the code runs, the numbers are not results." if args.throwaway else "Drawn from the locked maps and the scores; no new solves."
    errors(rows, folder/"image_error_by_group.png", note)
    firsts = {int(r["discs"]): r["scene"] for r in reversed(sorted(rows, key=lambda r: r["scene"]))}
    for scene in args.scenes or [firsts[c] for c in sorted(firsts)]:
        maps(run_root, rows, scene, folder/f"maps_{scene}.png", note)


if __name__ == "__main__":
    main()
