"""Activity 34 figure: every large miss of the clean rows. Truth, the map the fit returned, the map of the body it refused, the April network."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.diagnose_cylinder_misses import diagnose as D  # noqa: E402

OUT = D.ROOT/"docs/iterations/recover_multiple_interfaces/34_diagnose_the_cylinder_misses/figures"
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"
RAMP = LinearSegmentedColormap.from_list("blue", ["#0a1628", "#123a6b", "#2a78d6", "#9cc7f2", "#f2f8fe"])


def main():
    import neutral_inputs as N
    groups, _ = D.sets()
    with (D.RUN/"per_row.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if r["condition"] == "clean" and r["large_miss"] == "True"]
    rows.sort(key=lambda r: -float(r["gap_to_april"]))
    refused = np.load(D.RUN/"refused_maps.npz")
    data = N.load_archive()["data"]                                # truth of the open scenes of these rows only
    fig, axes = plt.subplots(len(rows), 4, figsize=(8.6, 2.05*len(rows)+.9), facecolor=SURFACE)
    for ax_row, r in zip(axes, rows):
        group, case = groups[r["set"]], r["case"]
        truth = np.asarray(data["epsilon_gt"][int(case[1:])], float)
        key = f"{r['set']}/clean/{case}"
        panels = [("Truth", truth, f"{r['true_cylinders']} cylinders"),
                  ("Returned by the fit", D.load_map(group["fit"]("clean", case)/"prediction.npz"), f"{r['bodies_kept']} bodies · error {float(r['image_error']):.2f}"),
                  ("Refused next body", refused[key] if key in refused.files else None,
                   f"error {float(r['refused_image_error']):.2f}" if r["refused_image_error"] else "none: three bodies used"),
                  ("April network", D.load_map(group["april"]("clean", case)), f"error {float(r['april_image_error']):.2f}")]
        for ax, (title, image, detail) in zip(ax_row, panels):
            ax.set_facecolor(SURFACE)
            if image is not None:
                ax.imshow(image, cmap=RAMP, vmin=1., vmax=max(1.5, float(truth.max())), interpolation="nearest")
            ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color("#c9c8c2")
            ax.set_title(f"{title}\n", fontsize=8.5, fontweight="bold", color=INK, loc="left", pad=2)
            ax.text(0, 1.02, detail, transform=ax.transAxes, fontsize=7.5, color=MUTED, va="bottom")
        ax_row[0].set_ylabel(f"{case}\n{r['main_cause']}", fontsize=7.5, color=INK, rotation=0, ha="right", va="center", labelpad=6)
    fig.suptitle("The 19 large misses of the boundary fit on the clean open rows", x=.02, ha="left", fontsize=11, fontweight="bold", color=INK, y=.995)
    fig.text(.02, .004, "Saved fits of activities 08 to 12 on open CYLINDER scenes, rescored on 2 December 2026. No new solves. Relative permittivity, 1.0 dark to 1.5 light.",
             fontsize=7, color=MUTED)
    fig.subplots_adjust(left=.2, right=.99, top=1-.75/(2.05*len(rows)+.9), bottom=.35/(2.05*len(rows)+.9), hspace=.42, wspace=.08)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT/"large_misses.png", dpi=130, facecolor=SURFACE)
    print("wrote", OUT/"large_misses.png", len(rows), "rows")


if __name__ == "__main__":
    main()
