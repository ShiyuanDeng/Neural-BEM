"""Illustrate the cost of replacing just the joint rise prediction."""
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Patch

from .report import DOC, OUT

INK, GREY, HIT, MISS, MISSING = "#103148", "#415D70", "#08776D", "#BD491D", "#E1E8ED"
ROWS = [
    ("base_local", "Fresh body, base"),
    ("plus2_local", "Fresh body, +2"),
    ("minus4_local", "Fresh body, −4"),
    ("plus2_search", "Fresh body, +2 from a circle"),
    ("1_many_exact_local", "Body 1, base"),
    ("1_many_omitted_local", "Body 1, +2"),
    ("2_middle_omitted_local", "Body 2, +2, MIDDLE"),
    ("2_many_omitted_local", "Body 2, +2, MANY"),
]


def main():
    stats = json.loads((OUT/"summary.json").read_text())["decisions"]
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.7), dpi=150)
    fig.subplots_adjust(left=.256, right=.928, top=.724, bottom=.14, wspace=.31)
    fig.text(.04, .924, "The same warning change admits 94 hits on +2 and 94 misses on −4",
             color=INK, fontsize=18, weight="bold")
    fig.text(.04, .868, "Family C, 100 attempts per row. Both columns keep the original fits, widths and all other checks.",
             fontsize=12, color=GREY)
    fig.legend([Patch(fc=c) for c in (HIT, MISS, MISSING)], ["Outline covered", "Outline missed", "No accepted band"],
               frameon=False, ncols=3, loc="center left", bbox_to_anchor=(.03, .807), labelcolor=GREY, fontsize=11)
    for j, (key, name) in enumerate((("original", "Original warning"), ("adjusted", "Geometry used in the warning"))):
        ax = axes[j]
        ax.set(xlim=(0, 100), ylim=(7.54, -.54), xticks=[0, 25, 50, 75, 100])
        ax.set_yticks(range(len(ROWS)), labels=[name for _, name in ROWS] if not j else [])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=10.5, pad=9, colors=INK)
        ax.tick_params(axis="x", colors=GREY, pad=5)
        ax.set_title(name, loc="left", color=INK, weight="bold", pad=9, fontsize=12)
        ax.text(1.022, 1.025, "Hit / Miss", color=GREY, fontsize=10, transform=ax.transAxes)
        for i, (group, _) in enumerate(ROWS):
            d = stats[group]["C"][key]
            ax.barh(i, 100, color=MISSING, height=.62)
            ax.barh(i, d["hits"], color=HIT, height=.62)
            ax.barh(i, d["misses"], left=d["hits"], color=MISS, height=.62)
            ax.text(102.2, i, f"{d['hits']} / {d['misses']}", va="center", color=INK, fontsize=10.5,
                    weight="bold" if i in (1, 2) else "normal")
    fig.text(.04, .038, "The comparison is retrospective. The centred search uses the same +2 observations as the local start.",
             color=GREY, fontsize=10.5)
    folder = DOC/"figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/"warning_decisions.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
