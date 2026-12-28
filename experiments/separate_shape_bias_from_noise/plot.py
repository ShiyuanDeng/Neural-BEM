"""Place mean signed error and the mean local half-width on the same scale."""
import csv
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

from .analysis import DOC, OUT

NAVY, GREY, TEAL, LIGHT, MISS = "#143149", "#425C70", "#0D776C", "#D7EFEB", "#BD4214"


def main():
    groups = json.loads((OUT/"summary.json").read_text())["groups"]
    with (OUT/"curves.csv").open() as f:
        data = list(csv.DictReader(f))
    fig, axes = plt.subplots(2, 2, figsize=(13.3, 8.2), dpi=150)
    fig.subplots_adjust(left=.078, right=.97, top=.732, bottom=.145, hspace=.54, wspace=.14)
    fig.text(.05, .94, "Adding +2 reduced bias on the +2 case but left the −4 error in place",
             fontsize=17.5, color=NAVY, weight="bold")
    fig.text(.05, .89, "Mean of 100 local fits per panel. Positive error means the fitted outline extends past the true point.",
             fontsize=12, color=GREY)
    fig.legend([Line2D([], [], c=NAVY, lw=2.5), Patch(fc=LIGHT, ec=TEAL), Line2D([], [], c=MISS, lw=3)],
               ["Mean signed error", "Mean band half-width on each side of zero", "Mean error beyond that width"],
               frameon=False, labelcolor=GREY, loc="center left", bbox_to_anchor=(.043, .838),
               ncols=3, fontsize=11)
    for i, (group, term, limit, ticks) in enumerate((
            ("plus2_local", "+2", 2.05, [-2, -1, 0, 1, 2]),
            ("minus4_local", "−4", 5., [-4, -2, 0, 2, 4]))):
        for j, (family, name) in enumerate((("A", "A"), ("C", "C adds +2"))):
            ax = axes[i, j]
            here = [r for r in data if (r["group"], r["family"]) == (group, family)]
            x = np.r_[[100*float(r["arc"]) for r in here], 100.]
            line = lambda key: np.array([float(r[key]) for r in here+[here[0]]])
            mean, half = line("mean"), line("half")
            ax.fill_between(x, -half, half, color=LIGHT, lw=0)
            ax.plot(x, half, lw=.95, c=TEAL)
            ax.plot(x, -half, lw=.95, c=TEAL)
            ax.axhline(0, color=GREY, ls=(0, (3, 4)), lw=.85)
            ax.plot(x, mean, color=NAVY, lw=2)
            ax.plot(x, np.ma.masked_where(abs(mean) <= half, mean), color=MISS, lw=2.8)
            ax.set(xlim=(0, 100), ylim=(-limit, limit), xticks=[0, 25, 50, 75, 100], yticks=ticks)
            ax.spines[["left", "top", "right"]].set_visible(False)
            ax.spines["bottom"].set_color("#B7C7D0")
            ax.tick_params(colors=GREY, length=0, pad=6)
            ax.grid(axis="y", color="#DEE6EA", lw=.75)
            ax.set_axisbelow(True)
            if j == 0:
                ax.set_ylabel("Error in mm", color=GREY, fontsize=11, labelpad=9)
            ax.set_title(f"Truth includes {term}    /    {name}", color=NAVY, loc="left", fontsize=12,
                         weight="bold", pad=12)
            f = groups[group][family]["minimum_error"]
            ax.set_title(f"Mean offset RMS   {f['mean_offset_rms_mm']:.2f} mm",
                         loc="right", fontsize=10, color=GREY, pad=12)
    fig.text(.52, .069, "Distance around the true outline (%)", ha="center", fontsize=11, color=NAVY)
    fig.text(.05, .018, "The vertical scale changes between rows. Widths are averaged over fits. Coverage is scored on each draw separately.",
             color=GREY, fontsize=10.5)
    folder = DOC/"figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/"offsets.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
