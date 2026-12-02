"""Activity 44: report figures from the scored rows of both sets. No fit, no solve. Outside the freeze: a figure decides nothing.

fits_paired_discs.png and fits_paired_ellipses.png: one panel per group; each geometry's image error under
the committed fit (across) against the repaired fit (up), coloured by its number of bodies. Below the
diagonal the repaired fit is better. image_error_by_group.png: one panel per group of both sets; one dot
per geometry and method, a bar and a number at the mean, the empty map as a dashed line. It reads the two
scores/per_row.csv files only and chooses no set.

    PYTHONPATH=solvers:. python experiments/test_repaired_birth_blind/plot_results.py [--throwaway]
Rules: docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/plan.md.
"""
import argparse
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from experiments.test_repaired_birth_blind import pipeline as P  # noqa: E402

SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"      # the palette of the earlier report figures
BLUE, ORANGE, GREEN, AMBER, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#8a8984"
METHODS = {"repaired": ("Repaired fit (ours)", GREEN), "selector_repaired": ("Selector on repaired (ours + April)", AMBER),
           "fit": ("Committed fit", "#8fd3b9"), "selector": ("Selector on committed fit", "#f3cf7a"),
           "april": ("April network", ORANGE), "october": ("October network", "#b0432a"), "bim": ("BIM, 10 updates", GREY)}
BODIES = {1: ("one body", BLUE), 2: ("two bodies", AMBER), 3: ("three bodies", ORANGE)}
GROUPS = {"discs": {"control": "Discs, control: 1.001 to 1.5, 5% noise", "eps_plus_0.5": "Discs, permittivity +0.5", "eps_plus_1.0": "Discs, permittivity +1.0",
                    "eps_plus_2.0": "Discs, permittivity +2.0", "noise_30": "Discs, noise 30% (5%-trained weights)"},
          "ellipses": {"control": "Ellipses, control: 1.001 to 1.5", "eps_plus_1.0": "Ellipses, permittivity +1.0"}}
FIGURES = P.ROOT/"docs/iterations/recover_multiple_interfaces/44_test_the_repaired_birth_blind/figures"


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


def paired(rows, which, output, note):
    groups = GROUPS[which]
    fig, axes = plt.subplots(1, len(groups), figsize=(3.1*len(groups)+.4, 3.9), facecolor=SURFACE, sharex=True, sharey=True, squeeze=False)
    bodies = {r["scene"]: int(r["discs"]) for r in rows if r["method"] == "fit"}
    top = 1.05*max(1., *(float(r["image_error"]) for r in rows if r["method"] in ("fit", "repaired") and r["variant"] == "main"))
    for ax, (group, title) in zip(axes[0], groups.items()):
        style(ax)
        committed, repaired = values(rows, group, "fit"), values(rows, group, "repaired")
        ax.plot([0, top], [0, top], color=MUTED, lw=.8, ls=(0, (4, 3)), zorder=1)
        for count, (label, colour) in BODIES.items():
            scenes = [s for s in committed if bodies[s] == count]
            ax.scatter([committed[s] for s in scenes], [repaired[s] for s in scenes], s=18, color=colour, alpha=.8, linewidths=0, zorder=3, label=label)
        gain = np.mean([committed[s]-repaired[s] for s in committed])
        better, worse = (sum(sign*(committed[s]-repaired[s]) > 1e-9 for s in committed) for sign in (1, -1))
        ax.text(.04, .96, f"mean gain {gain:+.3f}\n{better} better, {worse} worse of {len(committed)}", transform=ax.transAxes, va="top", fontsize=8, color=INK)
        ax.set_xlim(0, top)
        ax.set_ylim(0, top)
        ax.set_aspect("equal")
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel("committed fit, image error", fontsize=8, color=MUTED)
    axes[0][0].set_ylabel("repaired fit, image error", fontsize=8, color=MUTED)
    axes[0][-1].legend(loc="lower right", fontsize=7.5, frameon=False, labelcolor=INK)
    lines = [note, "One dot per geometry. Below the dashed diagonal the repaired fit is better."]
    fig.text(.01, .012, " ".join(lines) if len(groups) > 2 else "\n".join(lines), fontsize=7.5, color=MUTED)   # a narrow figure takes two lines
    fig.tight_layout(rect=(0, .05 if len(groups) > 2 else .08, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def errors(tables, output, note):
    panels = [(which, group, title) for which in tables for group, title in GROUPS[which].items()]
    columns = len(GROUPS["discs"])
    fig = plt.figure(figsize=(3.3*columns+2.6, 4.2*len(tables)+.3), facecolor=SURFACE)
    first = None
    for n, (which, group, title) in enumerate(panels):
        row, column = (0, n) if which == "discs" else (len(tables)-1, n-(columns if "discs" in tables else 0))
        ax = fig.add_subplot(len(tables), columns, row*columns+column+1, sharey=first)
        first = first or ax
        style(ax)
        ax.grid(True, axis="x", color=SPINE, linewidth=.5, alpha=.6)
        ax.set_axisbelow(True)
        for position, (method, (_, colour)) in enumerate(METHODS.items()):
            found = list(values(tables[which], group, method).values())
            ax.scatter(found, position+np.linspace(-.18, .18, len(found)), s=14, color=colour, alpha=.75, linewidths=0, zorder=3)
            ax.plot([np.mean(found)]*2, [position-.32, position+.32], color=INK, lw=1.6, zorder=4)
            ax.text(1.97, position, f"{np.mean(found):.3f}", va="center", ha="right", fontsize=8.5, color=INK,
                    bbox=dict(facecolor=SURFACE, edgecolor="none", pad=1.5), zorder=5)
        ax.axvline(1., color=MUTED, lw=.8, ls=(0, (4, 3)))
        ax.set_xlim(0, 2.0)
        ax.set_ylim(len(METHODS)-.5, -.5)
        ax.set_yticks(range(len(METHODS)), [label for label, _ in METHODS.values()], fontsize=8.5, color=INK)
        if column:
            ax.tick_params(labelleft=False)
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=INK, pad=8)
        ax.set_xlabel("image error", fontsize=8, color=MUTED)
    fig.text(.01, .012, note+" One dot per geometry; bar and number: the mean. Dashed grey: an empty map. Dots beyond 2.0 are not drawn; the mean counts them.",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(output, dpi=150, facecolor=SURFACE)
    plt.close(fig)
    print(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--throwaway", action="store_true", help="the three throwaway geometries, into the run folder; not report figures")
    args = parser.parse_args()
    tables = {}
    for which in P.SETS:
        path = P.run_root_of(which, args.throwaway)/"scores/per_row.csv"
        if path.exists():                                          # a set that was stopped by its check has no scores
            with path.open() as handle:
                tables[which] = list(csv.DictReader(handle))
    folder = P.run_root_of("discs", True)/"figures" if args.throwaway else FIGURES
    folder.mkdir(parents=True, exist_ok=True)
    lead = "THROWAWAY RUN: a code test, not a result. " if args.throwaway else ""
    for which, rows in tables.items():
        count = len({r["scene"] for r in rows})
        paired(rows, which, folder/f"fits_paired_{which}.png", lead+f"Fresh separated {which}, {count} geometries per group.")
    errors(tables, folder/"image_error_by_group.png", lead+"Fresh separated discs (exact series) and ellipses (the finer pixel solver).")


if __name__ == "__main__":
    main()
