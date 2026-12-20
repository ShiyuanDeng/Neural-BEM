"""Slide figure for check 5: the measured nested target FoamDielInt, eight single views and their average.

Draws from activity 37's saved maps, fit records and input rows only. No solver, no fit.
Scores come from activity 37's own scorer, as in checks.py, check 5.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/01_assess_what_to_borrow_from_fourier_shape_tracking/plot_joined_views.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402
from experiments.test_measured_fresnel_targets.plot_results import (  # noqa: E402
    AMBER, INK, MUTED, ORANGE, RAMP, SPINE, SURFACE)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MEASURED = ROOT/"results/multiple_interfaces/2026-12-02_test_measured_fresnel_targets"
OUTPUT = HERE/"figures/check5_joined_views_foamdielint.png"
CASES = [f"FoamDielInt_tx{k:02d}" for k in range(1, 9)]
BODIES = T.PUBLISHED["FoamDielInt"]
ROD = np.array(BODIES[-1][:2])
EXTENT = 1e3*np.array([R.BOX_M[0, 0], R.BOX_M[1, 0], R.BOX_M[0, 1], R.BOX_M[1, 1]])
WAVE = "#fcfcfb"
# (folder, title, detail) in the order drawn on the right; the truth comes first.
JOINED = (("boundary_fit", "Boundary fit (ours)", True), ("network_april", "April network (trained)", False),
          ("gaugal", "GauGal", False), ("mrcsi", "MR-CSI", False), ("bim", "BIM", False))


def maps(method):
    return [T.clip(np.load(MEASURED/"maps"/method/case/"map.npz")["relative_permittivity"]) for case in CASES]


def views():
    """Per view: the transmitter direction, the densest fitted body's centre, its range and cross-range offset."""
    rows = []
    for case in CASES:
        source = R.read_row(MEASURED/"inputs"/f"{case}.npz")["sources_m"][0]
        wave = -source/np.linalg.norm(source)                       # the way the wave travels, transmitter to target
        record = json.loads((MEASURED/"maps/boundary_fit"/case/"record.json").read_text())
        body = max(record["bodies"], key=lambda b: b["relative_permittivity"])
        centre = np.array(body["centre_m"])
        offset = centre-ROD
        rows.append(dict(angle=float(np.degrees(np.arctan2(source[1], source[0]))), wave=wave, centre=centre,
                         range_mm=1e3*float(offset@wave), across_mm=1e3*float(offset@np.array([-wave[1], wave[0]]))))
    return rows


def frame(ax):
    ax.set_xticks([]), ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color(SPINE)


def published(ax, lw=.9):
    for cx, cy, radius, _ in BODIES:
        ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=AMBER, lw=lw, ls=(0, (3, 2)), zorder=4))


def draw(ax, image):
    frame(ax)
    return ax.imshow(image, cmap=RAMP, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=EXTENT, interpolation="nearest")


def heading(fig, x, y, title, detail):
    fig.text(x, y, title, fontsize=12.5, fontweight="bold", color=INK, va="bottom")
    fig.text(x, y-.012, detail, fontsize=9.5, color=MUTED, va="top")


def main():
    view_rows = views()
    single = {method: maps(method) for method, _, _ in JOINED}
    alone = {m: float(np.mean([T.score(x, BODIES)["image_error"] for x in single[m]])) for m in single}
    joined = {m: T.score(np.mean(single[m], axis=0), BODIES)["image_error"] for m in single}
    mean_centre = np.mean([v["centre"] for v in view_rows], axis=0)
    joined_mm = 1e3*float(np.linalg.norm(mean_centre-ROD))

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)
    size, gap, row_gap = 1.62, .14, .58                              # inches
    left0, right0, top = .45, 7.75, 5.36-1.62                        # inches; bottom of the first map row

    def axes(x, y):
        return fig.add_axes([x/width, y/height, size/width, size/height])

    fig.text(.45/width, 1-.38/height, "Eight views, each wrong in range; joined, the rod lands within 1 mm",
             fontsize=19, fontweight="bold", color=INK, va="top")
    fig.text(.45/width, 1-.84/height,
             "FoamDielInt, measured (Institut Fresnel, 2005): a 31 mm rod of permittivity 3 inside an 80 mm foam "
             "cylinder of 1.45.\nScanned at 5 GHz from eight transmitter positions 45° apart. Each view was fitted "
             "alone; here the eight maps are joined.", fontsize=10.5, color=MUTED, va="top", linespacing=1.5)
    tag_w, tag_x = 2.95, width-.45-2.95
    fig.patches.append(FancyBboxPatch((tag_x/width, 1-1.13/height), tag_w/width, .34/height,
                                      boxstyle="round,pad=0,rounding_size=0.01", fc=AMBER, ec="none",
                                      transform=fig.transFigure))
    fig.text((tag_x+tag_w/2)/width, 1-.96/height, "PRELIMINARY · read after the scores", fontsize=9.5,
             fontweight="bold", color=INK, ha="center", va="center")

    # Left: our eight single-view maps.
    heading(fig, left0/width, (top+size+.66)/height, "Our boundary fit, each view alone",
            f"The rod lands {min(abs(v['range_mm']) for v in view_rows):.0f} to "
            f"{max(abs(v['range_mm']) for v in view_rows):.0f} mm too far along the wave, within 1 mm across it. "
            f"Image error {alone['boundary_fit']:.2f} on average.")
    for k, (case, image, v) in enumerate(zip(CASES, single["boundary_fit"], view_rows)):
        x, y = left0+(k % 4)*(size+gap), top-(k//4)*(size+row_gap)
        ax = axes(x, y)
        shown = draw(ax, image)
        published(ax, lw=.7)
        wave, rod = v["wave"], 1e3*ROD
        ax.plot(*np.c_[rod-110*wave, rod+110*wave], color=WAVE, lw=.7, ls=(0, (1, 2)), alpha=.75, zorder=3)
        tail = rod-66*wave
        ax.annotate("", xy=tail+24*wave, xytext=tail, zorder=6,
                    arrowprops=dict(arrowstyle="-|>,head_width=.25,head_length=.45", color=WAVE, lw=1.6))
        centre = 1e3*v["centre"]
        ax.plot(*np.c_[rod, centre], color=ORANGE, lw=1.6, zorder=5, solid_capstyle="butt")
        ax.plot(*rod, marker="+", ms=7, mew=1.4, color=AMBER, zorder=6)
        ax.plot(*centre, marker="o", ms=4.6, mfc=ORANGE, mec=INK, mew=.6, zorder=7)
        ax.set_xlim(*EXTENT[:2]), ax.set_ylim(*EXTENT[2:])
        ax.set_title(f"View {k+1} · from {v['angle'] % 360:.1f}°", loc="left", fontsize=8.5, fontweight="bold",
                     color=INK, pad=13)
        ax.text(0, 1.025, f"rod {v['range_mm']:.0f} mm too far in range", transform=ax.transAxes, fontsize=8,
                color=MUTED, va="bottom")

    # Right: the published truth, then each method's eight maps averaged.
    heading(fig, right0/width, (top+size+.66)/height, "The eight maps averaged, pixel by pixel",
            "Image error of the averaged map; in brackets, each view alone.")
    panels = [("Published truth", T.raster(BODIES), None, None, False)]
    panels += [(title, np.mean(single[m], axis=0), joined[m], alone[m], ours) for m, title, ours in JOINED]
    for k, (title, image, error, before, ours) in enumerate(panels):
        x, y = right0+(k % 3)*(size+gap), top-(k//3)*(size+row_gap)
        ax = axes(x, y)
        draw(ax, image)
        if error is not None:
            published(ax)
        if ours:
            ax.plot(*(1e3*ROD), marker="+", ms=7, mew=1.4, color=AMBER, zorder=6)
            ax.plot(*(1e3*mean_centre), marker="o", ms=4.6, mfc=ORANGE, mec=INK, mew=.6, zorder=7)
            for side in ax.spines.values():
                side.set_color(INK), side.set_linewidth(1.6)
            ax.text(.04, .04, f"rod centre {joined_mm:.1f} mm off", transform=ax.transAxes, fontsize=8,
                    fontweight="bold", color=WAVE, va="bottom")
        ax.set_xlim(*EXTENT[:2]), ax.set_ylim(*EXTENT[2:])
        ax.set_title(title, loc="left", fontsize=8.5, fontweight="bold", color=INK, pad=13)
        detail = "rod 31 mm, foam 80 mm" if error is None else f"image error {error:.2f} ({before:.2f})"
        ax.text(0, 1.025, detail, transform=ax.transAxes, fontsize=8, color=INK if ours else MUTED, va="bottom",
                fontweight="bold" if ours else "normal")

    # Key, colour scale and footnote.
    key_y = top-size-row_gap-.48                                      # inches
    bar = fig.colorbar(shown, cax=fig.add_axes([right0/width, (key_y+.07)/height, 2.4/width, .1/height]),
                       orientation="horizontal")
    fig.text((right0+2.55)/width, (key_y+.12)/height, "relative permittivity", fontsize=9, color=MUTED, va="center")
    bar.ax.tick_params(labelsize=8, colors=MUTED, color=SPINE)
    bar.outline.set_edgecolor(SPINE)
    marks = fig.add_axes([left0/width, (key_y-.25)/height, 6.9/width, .5/height])
    marks.set_axis_off(), marks.set_xlim(0, 6.9), marks.set_ylim(0, 1)
    marks.plot([.05, .42], [.75, .75], color=MUTED, lw=.7, ls=(0, (1, 2)))
    marks.annotate("", xy=(.42, .75), xytext=(.05, .75),
                   arrowprops=dict(arrowstyle="-|>,head_width=.25,head_length=.45", color=MUTED, lw=1.6))
    marks.text(.55, .75, "the transmitter's wave; dotted, its line through the published rod centre", fontsize=9,
               color=MUTED, va="center")
    marks.plot(.12, .22, marker="+", ms=7, mew=1.4, color=AMBER)
    marks.plot([.22, .42], [.22, .22], color=AMBER, lw=1, ls=(0, (3, 2)))
    marks.text(.55, .22, "published rod centre; dashed, the published outlines", fontsize=9, color=MUTED, va="center")
    marks.plot(4.12, .22, marker="o", ms=4.6, mfc=ORANGE, mec=INK, mew=.6)
    marks.text(4.25, .22, "fitted rod centre (the densest fitted body)", fontsize=9, color=MUTED, va="center")

    fig.text(left0/width, .5/height,
             "Drawn from activity 37's saved maps and fit records (2 December 2026), scored by its own scorer against the "
             "published circles; no new solves. Averaging was fixed in no plan: a reading after the scores, one target.",
             fontsize=8, color=MUTED, va="top")
    fig.text(left0/width, .3/height,
             "MR-CSI, BIM and GauGal can take all views at once and were not run that way here. The published rod alone, "
             f"with no foam, scores {T.score(T.raster([BODIES[-1]]), BODIES)['image_error']:.3f}: the floor for any rod-only "
             "answer. Joined, our fitted rod centre is the mean of the eight.",
             fontsize=8, color=MUTED, va="top")
    OUTPUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT.relative_to(ROOT))
    for m, title, _ in JOINED:
        print(f"   {title:24s} alone {alone[m]:.3f}  averaged {joined[m]:.3f}")
    print(f"   joined rod centre {joined_mm:.1f} mm from the published one")


if __name__ == "__main__":
    main()
