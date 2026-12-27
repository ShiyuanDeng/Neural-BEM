"""Show abstentions, misses and physical precision on the same paired draws."""
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle

from . import design as D

NAVY, GRAY = "#122E42", "#466074"
HITS, MISSES, MISSING = "#08756F", "#BA491C", "#DCE4E9"
ROWS = [
    ("base_local", "New body", "No extra harmonic"),
    ("plus2_local", "New body", "Added +2   ·   primary"),
    ("minus4_local", "New body", "Added −4"),
    ("plus2_search", "New body", "Added +2   ·   circle search"),
    ("1_many_exact_local", "Body 1, MANY", "No extra harmonic"),
    ("1_many_omitted_local", "Body 1, MANY", "Added +2"),
    ("2_middle_omitted_local", "Body 2, MIDDLE", "Added +2"),
    ("2_many_omitted_local", "Body 2, MANY", "Added +2"),
]


def label(ax, x, y, value, size=10, color=NAVY, bold=False, **kwargs):
    ax.text(x, y, value, color=color, fontsize=size, weight="bold" if bold else "normal",
            va="center", **kwargs)


def grid(groups):
    fig, ax = plt.subplots(figsize=(14, 9.8), dpi=155)
    fig.subplots_adjust(left=.025, right=.98, bottom=.02, top=.985)
    ax.set(xlim=(0, 151), ylim=(0, 105))
    ax.axis("off")
    label(ax, 1, 101, "How often does the band contain the full outline?", 21, bold=True)
    label(ax, 1, 96, "100 paired noise draws per row. Family C frees one extra shape term, order +2.",
          12, GRAY)
    for x, color, text in [(1, HITS, "Covered"), (18, MISSES, "Returned and missed"),
                           (46, MISSING, "No candidate")]:
        ax.add_patch(Rectangle((x, 89.9), 2.6, 1.7, color=color))
        label(ax, x+3.6, 90.75, text, 10.5)
    label(ax, 78, 90.75, "Physical error and width use only draws with both returns.", 10.25, GRAY)
    for x, text in [(1, "Setting"), (34, "Family"), (44, "Outcomes per 100"), (97, "Hits"),
                    (108, "Both"), (122, "Error, mm"), (140, "Half-width, mm")]:
        label(ax, x, 85.6, text, 10, GRAY, True, ha="left" if x < 80 else "center")
    for i, (key, title, sub) in enumerate(ROWS):
        row = groups[key]
        y = 80-9.2*i
        paired = row["paired"]["candidate"]
        if i == 1:
            ax.add_patch(Rectangle((0, y-4.4), 150, 8.85, color="#F0F8F6"))
        ax.plot([0, 150], [y+4.5]*2, color="#BCD0D9", lw=.9)
        label(ax, 1, y+1.42, title, 11.2, bold=True)
        label(ax, 1, y-1.45, sub, 10.15, GRAY)
        label(ax, 108, y, paired["returns"]["both"], 11.2)
        for family, yy in [("A", y+1.77), ("C", y-1.77)]:
            label(ax, 37, yy, family, 11.1, bold=True, ha="center")
            info = row[family]["candidate"]
            hit = info["metrics"]["band"]["conditional"]["hit"]
            x = 44
            for n, color in [(hit, HITS), (info["n"]-hit, MISSES), (100-info["n"], MISSING)]:
                ax.add_patch(Rectangle((x, yy-1.12), n*.46, 2.24, color=color, lw=0))
                x += n*.46
            label(ax, 97, yy, hit, 11.2, bold=True, ha="center")
            for xx, metric in [(122, "worst_error_mm"), (140, "half_width_mm")]:
                dist = paired[metric][family]
                label(ax, xx, yy, f"{dist['median']:.2f}" if dist else "—", 11, ha="center")
    ax.plot([0, 150], [10.7, 10.7], color="#BCD0D9", lw=.9)
    label(ax, 1, 8, "Medians show the largest normal distance and the arc-weighted half-width. Error omits four unresolved pairs on Body 1.", 10.4, GRAY)
    label(ax, 1, 4.8, "All rows except circle search use a local start. The first four rows use MANY. The last four reuse earlier observations.", 10.2, GRAY)
    label(ax, 1, 1.7, "Coverage uses 4,096 true samples. Unresolved projections count as misses. Every C return on the new object raised a warning.", 10.2, GRAY)
    return fig


def main():
    groups = json.loads((D.OUT/"report.json").read_text())["groups"]
    folder = D.DOC/"figures"
    folder.mkdir(exist_ok=True)
    fig = grid(groups)
    fig.savefig(folder/"bands.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
