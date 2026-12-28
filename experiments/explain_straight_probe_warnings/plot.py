"""The same geometric calculation can agree with useful and badly biased bands."""
import gzip
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import ScalarFormatter, NullLocator
import numpy as np

from experiments.quantify_shape_uncertainty import family as F
from experiments.separate_shape_bias_from_noise import archive
from .analysis import OUT, DOC
from .geometry import Curve, directions

INK, GREY, TEAL, ORANGE = "#142F43", "#435D71", "#05766C", "#BA491C"


def format_axis(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for k in ("bottom", "left"):
        ax.spines[k].set_color("#B1C2CE")
    ax.tick_params(colors=GREY, length=0, pad=5)
    ax.set_axisbelow(True)


def example(ax):
    fit = archive.record(archive.hashes(), "plus2_local", 0)["C"]["local"]
    q = np.array(fit["q"])
    _, step, _, _ = next(directions(fit))
    curve = Curve(q, F.C)
    start = 1000*curve.points
    finish = 1000*F.state(q+step, F.C).points(F.NODES)
    for z, color, name in ((start, INK, "Fit"), (finish, TEAL, "Straight step")):
        loop = np.r_[z, z[0]]
        ax.plot(loop.real, loop.imag, color=color, lw=2, label=name)
    for i in range(0, len(start), 32):
        ax.annotate("", (finish[i].real, finish[i].imag), (start[i].real, start[i].imag),
                    arrowprops=dict(arrowstyle="-|>", mutation_scale=10, color=ORANGE,
                                    shrinkA=0, shrinkB=0, lw=1.3))
    ax.set_aspect("equal", adjustable="box")
    ax.set(xlim=(-70, 14), ylim=(170, 86), xticks=[-60, -40, -20, 0], yticks=[100, 120, 140, 160])
    ax.set_xlabel("Horizontal position (mm)", color=GREY, labelpad=6)
    ax.set_ylabel("Depth (mm)", color=GREY, labelpad=6)
    ax.legend(frameon=False, loc="center", fontsize=10, labelcolor=INK, handlelength=1.5)
    ax.set_title("Where the points move", fontsize=13, color=INK, weight="bold", pad=18)
    format_axis(ax)


def scatter(ax, group, term, color, all_rows):
    rows = [r for r in all_rows if r["group"] == group]
    hits = sum(r["sampled_hit"] for r in rows)
    values = np.array([(r[s+"_rise"], r[s+"_geometry"]) for r in rows for s in ("up", "down")])
    ticks = [1, 2, 5, 10, 20, 50]
    line = np.geomspace(.8, 85)
    ax.fill_between(line, .5*line, 2*line, facecolor="#E6EDF1")
    ax.plot(line, line, color=GREY, lw=1.1)
    ax.axhline(1., color=INK, lw=1.2, ls=(0, (4, 3)))
    ax.scatter(*values.T, color=color, alpha=.62, s=13, lw=0)
    ax.set(xscale="log", yscale="log", xlim=(.8, 85), ylim=(.8, 85), xticks=ticks, yticks=ticks)
    ax.set_box_aspect(1.)
    for item in (ax.xaxis, ax.yaxis):
        item.set_major_formatter(ScalarFormatter())
        item.set_minor_locator(NullLocator())
    ax.set_ylabel("Geometry prediction (factor)", color=GREY, labelpad=6)
    ax.set_xlabel("Recorded rise factor", color=GREY, labelpad=6)
    ax.text(.035, .085, "Original prediction", color=INK, transform=ax.transAxes, fontsize=9.5)
    ax.set_title(f"{term}    /    {hits} of {len(rows)} bands hit", color=color, weight="bold", fontsize=13, pad=18)
    format_axis(ax)


def main():
    with gzip.open(OUT/"probes.jsonl.gz", "rt") as f:
        data = [r for r in map(json.loads, f) if r["axis"] == "0" and r["family"] == "C" and r["candidate"]]
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 6.35), dpi=148)
    fig.subplots_adjust(left=.065, right=.975, bottom=.247, top=.765, wspace=.28)
    fig.text(.035, .917, "Accounting for sliding points explains large score rises in both cases",
             color=INK, weight="bold", fontsize=19)
    fig.text(.035, .854, "Family C, weakest direction. Both signs of a two-standard-deviation step appear for every local candidate.",
             color=GREY, fontsize=12)
    example(axes[0])
    scatter(axes[1], "plus2_local", "+2", TEAL, data)
    scatter(axes[2], "minus4_local", "−4", ORANGE, data)
    fig.text(.035, .073, "Left, arrows join equal parameter values on the first +2 draw. Right, each rise is divided by the original prediction of four.",
             color=GREY, fontsize=10.5)
    fig.text(.035, .033, "The solid line marks exact agreement. Shading marks agreement within a factor of two. The dashed line shows the original prediction.",
             color=GREY, fontsize=10.5)
    folder = DOC/"figures"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder/"warning.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
