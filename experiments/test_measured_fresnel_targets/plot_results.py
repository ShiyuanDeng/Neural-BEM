"""Activity 37: report figure from saved maps and scores. No fit, no solve.

One row per target (or synthetic scene): the truth, each method's map for one transmitter on one colour
scale, and every transmitter's image error by method.
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402
from experiments.test_measured_fresnel_targets.fresnel_rows import BOX_M, RANGE  # noqa: E402

SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"
BLUE, ORANGE, GREEN, AMBER, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#8a8984"
RAMP = LinearSegmentedColormap.from_list("blue", ["#0a1628", "#123a6b", "#2a78d6", "#9cc7f2", "#f2f8fe"])
LABELS = {"boundary_fit": ("Boundary fit (ours)", GREEN), "mrcsi": ("MR-CSI", BLUE), "bim": ("BIM", GREY),
          "gaugal": ("GauGal", AMBER), "network_april": ("April network (trained)", ORANGE),
          "network_october": ("October network (trained)", "#b0432a")}


def circles(kind, name):
    if kind == "measured":
        return T.PUBLISHED[name]
    from experiments.test_measured_fresnel_targets.synthetic import SCENES
    return SCENES[name]["bodies"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maps", type=Path, required=True)
    parser.add_argument("--scores", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--kind", choices=("synthetic", "measured"), required=True)
    parser.add_argument("--methods", nargs="+", required=True, help="folder=label key, e.g. mrcsi_i2048=mrcsi")
    parser.add_argument("--transmitter", type=int, default=1, help="the view whose maps are drawn")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    methods = [tuple(item.split("=")) if "=" in item else (item, item) for item in args.methods]
    manifest = json.loads(args.manifest.read_text())
    field = "scene" if args.kind == "synthetic" else "target"
    with (args.scores/"per_row.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    names = list(dict.fromkeys(entry[field] for entry in manifest["rows"].values()))
    extent = 1e3*np.array([BOX_M[0, 0], BOX_M[1, 0], BOX_M[0, 1], BOX_M[1, 1]])
    columns = len(methods)+1
    height = 2.75*len(names)+1.3
    fig = plt.figure(figsize=(2.15*columns+7.2, height), facecolor=SURFACE)
    grid = fig.add_gridspec(len(names), columns+2, width_ratios=[1]*columns+[.95, 2.6], hspace=.42, wspace=.12,
                            left=.03, right=.985, top=1-.62/height, bottom=1.0/height)
    for r, name in enumerate(names):
        mine = [x for x in rows if x[field] == name]
        case = next(c for c, e in manifest["rows"].items() if e[field] == name and e["transmitter_label"] == args.transmitter)
        panels = [("Truth" if args.kind == "synthetic" else "Published geometry", T.raster(circles(args.kind, name)), None)]
        for folder, key in methods:
            path, score = args.maps/folder/case/"map.npz", next((x for x in mine if x["method"] == folder and x["case"] == case), None)
            image = T.clip(np.load(path)["relative_permittivity"]) if path.is_file() else np.ones((64, 64))
            panels.append((LABELS[key][0], image, None if score is None else float(score["image_error"])))
        for c, (title, image, error) in enumerate(panels):
            ax = fig.add_subplot(grid[r, c])
            shown = ax.imshow(image, cmap=RAMP, vmin=RANGE[0], vmax=RANGE[1], extent=extent, interpolation="nearest")
            ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.set_title(title, loc="left", fontsize=9, fontweight="bold", color=INK, pad=14)
            ax.text(0, 1.02, f"{name}, transmitter {args.transmitter}" if error is None else f"image error {error:.2f}",
                    transform=ax.transAxes, fontsize=8, color=MUTED, va="bottom")
        ax = fig.add_subplot(grid[r, columns+1])
        ax.set_facecolor(SURFACE)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(SPINE)
        ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
        ax.grid(True, axis="x", color=SPINE, linewidth=.5, alpha=.6)
        ax.set_axisbelow(True)
        for position, (folder, key) in enumerate(methods):
            values = [float(x["image_error"]) for x in mine if x["method"] == folder]
            if not values:
                continue
            ax.scatter(values, [position]*len(values), s=22, color=LABELS[key][1], alpha=.75, linewidths=0, zorder=3)
            ax.plot([np.mean(values)]*2, [position-.3, position+.3], color=INK, lw=1.6, zorder=4)
            ax.text(1.52, position, f"{np.mean(values):.2f}", va="center", ha="right", fontsize=8.5, color=INK)
        ax.axvline(1., color=MUTED, lw=.8, ls=(0, (4, 3)))
        ax.set_yticks(range(len(methods)), [LABELS[key][0] for _, key in methods], fontsize=8.5, color=INK)
        ax.set_ylim(len(methods)-.5, -.5)
        ax.set_xlim(0, 1.55)
        ax.set_title(f"{name}: image error of every transmitter", loc="left", fontsize=9, fontweight="bold", color=INK, pad=14)
        ax.text(0, 1.02, "One dot per transmitter; bar and number: the mean. Dashed: an empty map.",
                transform=ax.transAxes, fontsize=8, color=MUTED, va="bottom")
    bar = fig.colorbar(shown, cax=fig.add_axes([.03, .62/height, .22, .11/height]), orientation="horizontal")
    bar.set_label("relative permittivity", fontsize=8, color=MUTED)
    bar.ax.tick_params(labelsize=8, colors=MUTED)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.03, .1/height, args.note or "Drawn from saved maps and scores; no new solves.", fontsize=8, color=MUTED)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=150, facecolor=SURFACE)
    print(args.output)


if __name__ == "__main__":
    main()
