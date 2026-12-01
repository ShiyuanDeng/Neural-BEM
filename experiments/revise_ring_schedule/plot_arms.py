"""Report figure of the schedule revision: scenes succeeding per arm on the six open scenes. No solves."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_revise_the_ring_schedule'
SURFACE, INK, MUTED, SPINE, BLUE, ORANGE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#2a78d6', '#eb6834'
ARMS = (('original', 'Original schedule'), ('nodes128', '128 nodes per curve'), ('moves33', 'Longer schedule: 33 moves, cap 480'),
        ('inner375', 'Inner start 0.375 m'))


def draw(figure):
    summary = json.loads((RUN/'scores/summary_noise00.json').read_text())
    fig, ax = plt.subplots(figsize=(8.6, 3.9), facecolor=SURFACE)
    fig.subplots_adjust(left=.36, right=.97, top=.74, bottom=.2)
    ax.set_facecolor(SURFACE)
    for position, (arm, label) in enumerate(ARMS[::-1]):
        primary = summary[arm]['scenes_succeeding']
        secondary = summary[arm]['secondary_at_fit_resolution']['scenes_succeeding']
        if secondary != primary:
            ax.plot([primary, secondary], [position]*2, color=SPINE, lw=2, zorder=1)
            ax.plot(secondary, position, 's', color=ORANGE, ms=10, markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=3,
                    label='clearance tested at the fitted resolution (secondary)')
            ax.text(secondary+.15, position, str(secondary), va='center', fontsize=9.5, color=INK)
        ax.plot(primary, position, 'o', color=BLUE, ms=10, markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=2,
                label='cavity rule as frozen, clearance at 64 nodes' if position == 0 else None)
        ax.text(primary-.15, position, str(primary), va='center', ha='right', fontsize=9.5, color=INK)
    ax.set_yticks(range(len(ARMS)), [label for _, label in ARMS[::-1]])
    ax.tick_params(axis='y', labelcolor=INK, labelsize=9.5, length=0)
    ax.tick_params(axis='x', colors=MUTED, labelsize=8.5, color=SPINE)
    ax.set_xlim(-.4, 6.4)
    ax.set_ylim(-.6, len(ARMS)-.4)
    ax.set_xticks(range(7))
    ax.grid(True, axis='x', color=SPINE, linewidth=.5, alpha=.6)
    ax.set_axisbelow(True)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(SPINE)
    ax.set_xlabel('Scenes succeeding, of 6: ring found and filled copy kept solid', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='lower left', bbox_to_anchor=(-.58, 1.0), ncol=1)
    fig.text(.03, .93, 'One-factor changes to the ring-fit schedule', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.03, .03, 'Six open MNIST zeros with filled copies, clean rows, one run per fit. No arm drew a false hole. Development, not blind.',
             fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
