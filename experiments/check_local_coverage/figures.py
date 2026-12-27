"""Two views of the same saved coverage counts, drawn without any fit or solver input."""
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

from .design import DOC, OUT, LAYOUTS, MODELS, ARMS

ROWS = [(k, layout) for layout in LAYOUTS for k in range(3)]
Y = [8-i for i in range(9)]
INK, MUTED, GUIDE = "#142e43", "#42576a", "#dce4ea"
TEAL, BLUE, ORANGE = "#06766b", "#1d5d99", "#bb4f2c"
MISSING = "#d8e1e7"
MODELS_LABEL = {"exact": "Exact family", "omitted": "Omitted harmonic"}
METHOD = {"search": "Circle search then refit", "local": "Local start"}
FIG = DOC/"figures"


def prepare(fig, title, line):
    fig.suptitle(title, x=.035, y=.972, ha="left", fontsize=19, weight="bold", color=INK)
    fig.text(.035, .912, line, va="top", fontsize=11, color=MUTED)


def setup_axis(ax, title, header):
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=13, weight="bold")
    ax.set_ylim(-.65, 8.73)
    ax.set_xlim(0, 1)
    ax.set_yticks(Y, [f"{layout.capitalize()} · {i}" for i, layout in ROWS], fontsize=9)
    ax.set_xticks([0, .25, .5, .75, 1])
    ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="both", length=0, colors=MUTED, pad=5, labelsize=9)
    ax.set_axisbelow(True)
    ax.grid(axis="x", lw=.7, color=GUIDE)
    for y in (5.5, 2.5):
        ax.axhline(y, lw=.7, color=GUIDE)
    ax.text(1.045, 1.05, header, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=9, color=MUTED, weight="bold")


def conditional(cells):
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.6))
    fig.subplots_adjust(left=.082, right=.92, bottom=.105, top=.804, wspace=.68, hspace=.51)
    prepare(fig, "How often does a nominal 95% interval contain the truth?",
            "Local start, checked minima before data and trust filters. Dots show observed coverage. "
            "Lines show 95% Wilson intervals. The dashed marker is 95%.")
    for row, model in enumerate(MODELS):
        color = BLUE if row == 0 else TEAL
        for col, (metric, label) in enumerate((("area", "Area"), ("permittivity", "Permittivity"),
                                             ("band", "Outline"))):
            ax = axs[row, col]
            setup_axis(ax, f"{label} · {MODELS_LABEL[model].lower()}", "Hit / given")
            ax.axvline(.95, color=INK, linestyle=(0, (3, 3)), lw=1)
            for y, (i, layout) in zip(Y, ROWS):
                entry = cells[f"{i}_{layout}_{model}"]["local"]["minimum"]["coverage"]["95"][metric]
                if entry["n"]:
                    ax.hlines(y, *entry["wilson"], color=color, linewidth=2.3)
                    ax.scatter(entry["fraction"], y, color=color, s=42, edgecolors="white",
                               linewidths=.65, zorder=3, clip_on=False)
                ax.text(1.045, y, f"{entry['hit']} / {entry['n']}", color=INK, fontsize=9, va="center")
    fig.text(.035, .028,
             "Few, Middle and Many use 20, 40 and 80 real measurements. The number after each layout identifies "
             "the fixed object. Each row starts with 100 draws.", color=MUTED, fontsize=10)
    fig.savefig(FIG/"conditional_coverage.png", dpi=170, facecolor="white")
    plt.close(fig)


def returns(cells):
    fig, axs = plt.subplots(2, 2, figsize=(13, 8.7))
    fig.subplots_adjust(left=.115, right=.868, bottom=.135, top=.798, wspace=.79, hspace=.49)
    prepare(fig, "What comes back from 100 attempts?",
            "Area intervals at 95% after the data and local minimum checks. Every attempt stays in the denominator. "
            "The trust warning does not remove an interval here.")
    for row, model in enumerate(MODELS):
        for col, arm in enumerate(ARMS):
            ax = axs[row, col]
            setup_axis(ax, f"{METHOD[arm]} · {MODELS_LABEL[model].lower()}", "Hit / miss / none")
            for y, (i, layout) in zip(Y, ROWS):
                group = cells[f"{i}_{layout}_{model}"][arm]
                event = group["candidate"]["coverage"]["95"]["area"]
                nums = [event["hit"], event["n"]-event["hit"], group["n"]-event["n"]]
                left = 0
                for n, color in zip(nums, (TEAL, ORANGE, MISSING)):
                    ax.barh(y, n/group["n"], left=left, height=.63, color=color)
                    left += n/group["n"]
                ax.text(1.045, y, " / ".join(map(str, nums)), color=INK, fontsize=9, va="center")
    handles = [Patch(facecolor=c, label=s) for c, s in zip(
        (TEAL, ORANGE, MISSING), ("Returned and covers", "Returned and misses", "No interval returned"))]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .023), ncol=3, frameon=False,
               labelcolor=INK, fontsize=11)
    fig.savefig(FIG/"area_returns.png", dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    observed = json.loads((OUT/"summary.json").read_text())["cells"]
    conditional(observed)
    returns(observed)
