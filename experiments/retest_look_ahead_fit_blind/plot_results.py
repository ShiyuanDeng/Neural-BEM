"""Activity 40: report figures from the scored rows. No fit, no solve. Outside the freeze: a figure decides nothing.

fits_paired_by_group.png: one panel per group; each geometry's image error under the committed fit
(across) against the look-ahead fit (up), coloured by its number of discs. Below the diagonal look-ahead
is better. image_error_by_group.png: one panel per group; one dot per geometry and method, a bar and a
number at the mean, the empty map as a dashed line. It reads scores/per_row.csv only, and it is this
activity's own script: activity 38's plot_results.py is never called.

    PYTHONPATH=solvers:. python experiments/retest_look_ahead_fit_blind/plot_results.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/plan.md.
"""
import argparse
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from experiments.retest_look_ahead_fit_blind import pipeline as P  # noqa: E402

SC = P.configure()
SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"      # the palette of the earlier report figures
BLUE, ORANGE, GREEN, AMBER, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#8a8984"
METHODS = {"look_ahead": ("Look-ahead fit (ours)", GREEN), "selector_look_ahead": ("Selector on look-ahead (ours + April)", AMBER),
           "fit": ("Committed fit", "#8fd3b9"), "selector": ("Selector on committed fit", "#f3cf7a"),
           "april": ("April network", ORANGE), "october": ("October network", "#b0432a"), "bim": ("BIM, 10 updates", GREY)}
DISCS = {1: ("one disc", BLUE), 2: ("two discs", AMBER), 3: ("three discs", ORANGE)}
TITLES = {"control": "Control: 1.001 to 1.5, 5% noise", "eps_plus_0.5": "Permittivity +0.5", "eps_plus_1.0": "Permittivity +1.0",
          "eps_plus_2.0": "Permittivity +2.0", "noise_30": "Noise 30% (5%-trained weights)"}
FIGURES = SC.ROOT/"docs/iterations/recover_multiple_interfaces/40_retest_the_look_ahead_fit_blind/figures"


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(SPINE)
    ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)


def values(rows, group, method):
    """scene -> image error of one method in one group, main rows."""
    return {r["scene"]: float(r["image_error"]) for r in rows if r["group"] == group and r["variant"] == "main" and r["method"] == method}


def paired(rows, output, note):
    fig, axes = plt.subplots(1, len(SC.GROUPS), figsize=(3.1*len(SC.GROUPS)+.4, 3.9), facecolor=SURFACE, sharex=True, sharey=True)
    discs = {r["scene"]: int(r["discs"]) for r in rows if r["method"] == "fit"}
    top = 1.05*max(1., *(float(r["image_error"]) for r in rows if r["method"] in ("fit", "look_ahead")))
    for ax, group in zip(axes, SC.GROUPS):
        style(ax)
        committed, ahead = values(rows, group, "fit"), values(rows, group, "look_ahead")
        ax.plot([0, top], [0, top], color=MUTED, lw=.8, ls=(0, (4, 3)), zorder=1)
        for count, (label, colour) in DISCS.items():
            scenes = [s for s in committed if discs[s] == count]
            ax.scatter([committed[s] for s in scenes], [ahead[s] for s in scenes], s=18, color=colour, alpha=.8, linewidths=0, zorder=3, label=label)
        gain = np.mean([committed[s]-ahead[s] for s in committed])
        moved = sum(abs(committed[s]-ahead[s]) > 1e-9 for s in committed)
        ax.text(.04, .96, f"mean gain {gain:+.3f}\n{moved} of {len(committed)} rows differ", transform=ax.transAxes, va="top", fontsize=8, color=INK)
        ax.set_xlim(0, top)
        ax.set_ylim(0, top)
        ax.set_aspect("equal")
        ax.set_title(TITLES[group], loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel("committed fit, image error", fontsize=8, color=MUTED)
    axes[0].set_ylabel("look-ahead fit, image error", fontsize=8, color=MUTED)
    axes[-1].legend(loc="lower right", fontsize=7.5, frameon=False, labelcolor=INK)
    fig.text(.01, .012, note+" One dot per geometry. Below the dashed diagonal the look-ahead fit is better; on it the two maps score the same.", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def errors(rows, output, note):
    fig, axes = plt.subplots(1, len(SC.GROUPS), figsize=(3.3*len(SC.GROUPS)+2.6, 4.3), facecolor=SURFACE, sharey=True)
    for ax, group in zip(axes, SC.GROUPS):
        style(ax)
        ax.grid(True, axis="x", color=SPINE, linewidth=.5, alpha=.6)
        ax.set_axisbelow(True)
        for position, (method, (_, colour)) in enumerate(METHODS.items()):
            found = list(values(rows, group, method).values())
            ax.scatter(found, position+np.linspace(-.18, .18, len(found)), s=14, color=colour, alpha=.75, linewidths=0, zorder=3)
            ax.plot([np.mean(found)]*2, [position-.32, position+.32], color=INK, lw=1.6, zorder=4)
            ax.text(1.97, position, f"{np.mean(found):.3f}", va="center", ha="right", fontsize=8.5, color=INK,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5), zorder=5)
        ax.axvline(1., color=MUTED, lw=.8, ls=(0, (4, 3)))
        ax.set_xlim(0, 2.0)
        ax.set_ylim(len(METHODS)-.5, -.5)
        ax.set_yticks(range(len(METHODS)), [label for label, _ in METHODS.values()], fontsize=8.5, color=INK)
        ax.set_title(TITLES[group], loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel("image error", fontsize=8, color=MUTED)
    fig.text(.01, .012, note+" One dot per geometry; bar and number: the mean. Dashed grey: an empty map. Dots beyond 2.0 are not drawn; the mean counts them.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .05, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true", help="the three throwaway geometries, into the run folder; not report figures")
    args = parser.parse_args()
    run_root = SC.root(args.throwaway)
    with (run_root/"scores/per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    folder = run_root/"figures" if args.throwaway else FIGURES
    folder.mkdir(parents=True, exist_ok=True)
    count = len({r["scene"] for r in rows})
    note = ("THROWAWAY RUN: a code test, not a result. " if args.throwaway else "")+f"Fresh separated discs, {count} geometries per group."
    paired(rows, folder/"fits_paired_by_group.png", note)
    errors(rows, folder/"image_error_by_group.png", note)


if __name__ == "__main__":
    main()
