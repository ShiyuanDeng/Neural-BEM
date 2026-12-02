"""Activity 33 figures, drawn from the saved summary. No scoring is done here."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/"results/multiple_interfaces/2026-12-02_rescore_the_blind_tests"
OUT = ROOT/"docs/iterations/recover_multiple_interfaces/33_rescore_the_blind_tests_by_image_and_area_error/figures"
SURFACE, INK, MUTED, SPINE = "#fcfcfb", "#0b0b0b", "#52514e", "#c9c8c2"
OURS, LEARNED, PAIR, OTHER = "#2a78d6", "#eb6834", "#1baf7a", "#8a8984"     # our fits, released networks, a pair of both, baselines
METRICS = (("image_error", "Image error"), ("area_error_truth_level", "Area error, truth level"))
ARMS = dict(
    a12=[("finalist", "Selector: boundary fit or network", PAIR), ("bounded_raw", "Boundary fit alone", OURS), ("april", "April network", LEARNED),
         ("october", "October network", LEARNED), ("pool_april_bim", "Same rule, no boundary fit", OTHER), ("bim", "BIM", OTHER)],
    a29=[("two_fit", "Two-fit rule", OURS), ("air_core", "Air-core fit", OURS), ("learned", "Learned network", LEARNED), ("bim", "BIM", OTHER)],
    a32_zeros=[("two_fit", "Two-fit rule", OURS), ("network", "Network alone", LEARNED), ("network_interpolated", "Network, interpolated input", LEARNED),
               ("checked_held_out", "Checked network, held-out", PAIR), ("checked_replay", "Checked network, replay", PAIR)],
    a32_transfer=[("network", "Network alone", LEARNED), ("network_interpolated", "Network, interpolated input", LEARNED),
                  ("checked_held_out", "Checked network, held-out", PAIR)])
TITLES = dict(a12="Activity 12 · CYLINDER · 24 scenes", a29="Activity 29 · MNIST zeros · 20 scenes",
              a32_zeros="Activity 32 · MNIST zeros · 38 scenes", a32_transfer="Activity 32 · MNIST sixes and nines · 44 scenes")
CELLS = dict(clean=("o", True), noisy=("o", False), ring_clean=("o", True), ring_noisy=("o", False), copy_clean=("s", True), copy_noisy=("s", False))


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(SPINE)
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.grid(axis="x", color=SPINE, linewidth=.6, alpha=.6)
    ax.set_axisbelow(True)


def errors(summary):
    """Mean error of each arm in each cell: one row per cohort, image error left and area error right."""
    keys = list(ARMS)
    fig, axes = plt.subplots(len(keys), 2, figsize=(11.5, 10.4), facecolor=SURFACE,
                             gridspec_kw=dict(height_ratios=[len(ARMS[k])+.6 for k in keys], hspace=.62, wspace=.06))
    for row, key in enumerate(keys):
        block = summary["cohorts"][key]["arms"]
        for column, (metric, name) in enumerate(METRICS):
            ax = axes[row, column]
            style(ax)
            for position, (arm, label, colour) in enumerate(ARMS[key]):
                y = len(ARMS[key])-1-position
                values = {cell: block[arm][cell][metric]["mean"] for cell in block[arm] if cell != "all_rows"}
                ax.plot([min(values.values()), max(values.values())], [y, y], color=colour, linewidth=1.2, alpha=.45, zorder=1)
                for cell, value in values.items():
                    marker, filled = CELLS[cell]
                    ax.plot(value, y, marker=marker, markersize=7.5, markerfacecolor=colour if filled else SURFACE, markeredgecolor=colour,
                            markeredgewidth=1.6, linestyle="none", zorder=3)
            ax.set_ylim(-.6, len(ARMS[key])-.4)
            ax.set_xlim(0, 1.25)
            ax.set_yticks(range(len(ARMS[key])))
            ax.set_yticklabels([label for _, label, _ in reversed(ARMS[key])] if column == 0 else [], color=INK, fontsize=9.5)
            if column == 0:
                ax.set_title(TITLES[key], loc="left", fontsize=11, fontweight="bold", color=INK, pad=16)
            ax.text(0, 1.03, name+" · lower is better", transform=ax.transAxes, fontsize=9, color=MUTED, va="bottom")
    handles = [Line2D([], [], marker="o", color=MUTED, markerfacecolor=MUTED, linestyle="none", markersize=7, label="ring or cylinder scene, clean"),
               Line2D([], [], marker="o", color=MUTED, markerfacecolor=SURFACE, linestyle="none", markersize=7, markeredgewidth=1.6, label="the same, 5% noise"),
               Line2D([], [], marker="s", color=MUTED, markerfacecolor=MUTED, linestyle="none", markersize=7, label="filled copy, clean"),
               Line2D([], [], marker="s", color=MUTED, markerfacecolor=SURFACE, linestyle="none", markersize=7, markeredgewidth=1.6, label="filled copy, 5% noise"),
               Line2D([], [], marker="o", color=OURS, linestyle="none", markersize=7, label="our boundary fits"),
               Line2D([], [], marker="o", color=LEARNED, linestyle="none", markersize=7, label="released networks"),
               Line2D([], [], marker="o", color=PAIR, linestyle="none", markersize=7, label="our physics with a network"),
               Line2D([], [], marker="o", color=OTHER, linestyle="none", markersize=7, label="other baselines")]
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, fontsize=9, labelcolor=INK, bbox_to_anchor=(.5, .985))
    fig.text(.012, .012, "Mean over scenes of the saved blind maps, rescored on 2 December 2026. No new solves. Post hoc, except the image error of activity 12.",
             fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=.235, right=.985, top=.905, bottom=.06)
    fig.savefig(OUT/"errors_by_arm.png", dpi=170, facecolor=SURFACE)
    plt.close(fig)


def check(summary):
    """What the check changes: paired differences with their 95% intervals, per cell."""
    rows = [("a32_zeros", "checked_held_out | network", "Zeros · held-out check against network alone"),
            ("a32_zeros", "checked_held_out | network_interpolated", "Zeros · the check alone (same interpolated-input maps)"),
            ("a32_zeros", "checked_replay | network", "Zeros · replay check against network alone"),
            ("a32_transfer", "checked_held_out | network", "Sixes and nines · held-out check against network alone"),
            ("a32_transfer", "checked_held_out | network_interpolated", "Sixes and nines · the check alone")]
    cells = (("ring_clean", "ring, clean"), ("ring_noisy", "ring, 5% noise"), ("copy_clean", "filled copy, clean"), ("copy_noisy", "filled copy, 5% noise"))
    fig, axes = plt.subplots(len(rows), 2, figsize=(11.5, 9.6), facecolor=SURFACE, sharex=True, gridspec_kw=dict(hspace=.5, wspace=.06))
    for r, (key, pair, title) in enumerate(rows):
        for c, (metric, name) in enumerate(METRICS):
            ax = axes[r, c]
            style(ax)
            ax.axvline(0, color=MUTED, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
            for i, (cell, label) in enumerate(cells):
                d = summary["cohorts"][key]["pairs"][pair][metric]["cells"][cell]
                y = len(cells)-1-i
                clear = d["interval_95"][0] > 0 or d["interval_95"][1] < 0
                ax.plot(d["interval_95"], [y, y], color=PAIR, linewidth=2, solid_capstyle="round", zorder=2)
                ax.plot(d["mean_difference"], y, marker="o", markersize=8, markerfacecolor=PAIR if clear else SURFACE, markeredgecolor=PAIR,
                        markeredgewidth=1.6, zorder=3)
            ax.set_ylim(-.6, len(cells)-.4)
            ax.set_xlim(-.03, .05)
            ax.set_xticks([-.02, -.01, 0, .01, .02, .03, .04])
            ax.set_yticks(range(len(cells)))
            ax.set_yticklabels([label for _, label in reversed(cells)] if c == 0 else [], color=INK, fontsize=9.5)
            if c == 0:
                ax.set_title(title, loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=15)
            ax.text(0, 1.03, f"Drop in {name.lower()} · right of the line favours the check", transform=ax.transAxes, fontsize=8.8, color=MUTED, va="bottom")
    handles = [Line2D([], [], marker="o", color=PAIR, markerfacecolor=PAIR, linewidth=2, markersize=8, label="mean paired difference; 95% interval clear of zero"),
               Line2D([], [], marker="o", color=PAIR, markerfacecolor=SURFACE, linewidth=2, markersize=8, markeredgewidth=1.6, label="interval includes zero")]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=9, labelcolor=INK, bbox_to_anchor=(.5, .985))
    fig.text(.012, .012, "Saved blind maps of activity 32, rescored on 2 December 2026. 10,000 paired resamples of the scenes. No new solves. Post hoc.",
             fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=.16, right=.985, top=.915, bottom=.065)
    fig.savefig(OUT/"check_effect.png", dpi=170, facecolor=SURFACE)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    record = json.loads((RUN/"summary.json").read_text())
    errors(record)
    check(record)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
