"""Report figure of the final single-view comparison, drawn from the frozen outputs and scores. No solves.

The image row shows the first case of the frozen cohort order, clean rows, on one colour scale.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'results/multiple_interfaces/2026-12-01_run_final_single_view_comparison'
sys.path.insert(0, str(HERE.parent/'reconstruct_single_view'))
import neutral_inputs as N  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN = '#2a78d6', '#eb6834', '#1baf7a'   # validated with dataviz validate_palette.js, light surface
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
CONTROLS = (('bim', 'BIM, classical'), ('october', 'October network'), ('pool_april_bim', 'pool April + BIM'),
            ('april', 'April network'), ('bounded_raw', 'boundary fit alone'))
IMAGES = (('truth', 'Truth'), ('finalist', 'Finalist'), ('bounded_raw', 'Boundary fit alone'), ('april', 'April network'),
          ('october', 'October network'), ('bim', 'BIM'))


def style(ax, title, detail):
    ax.set_facecolor(SURFACE)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)
    ax.tick_params(colors=MUTED, labelsize=8.5, length=3, color=SPINE)
    ax.grid(True, color=SPINE, linewidth=.5, alpha=.6)
    ax.set_axisbelow(True)
    ax.set_title(title, loc='left', fontsize=11, fontweight='bold', color=INK, pad=22)
    ax.text(0, 1.035, detail, transform=ax.transAxes, fontsize=8.5, color=MUTED, va='bottom')


def draw(figure):
    summary = json.loads((RUN/'scores/summary.json').read_text())
    freeze = json.loads((RUN/'freeze.json').read_text())
    with (RUN/'scores/per_case.csv').open() as handle:
        rows = list(csv.DictReader(handle))
    cases = summary['cases']
    fig = plt.figure(figsize=(16.5, 9.6), facecolor=SURFACE)
    grid = fig.add_gridspec(2, 12, height_ratios=[1.05, 1], hspace=.36, wspace=1.4, left=.085, right=.985, top=.92, bottom=.07)

    ax = fig.add_subplot(grid[0, :5])
    style(ax, 'Each control against the finalist', 'Mean contrast error of the control minus the finalist’s, 24 cases. Bar: 95% interval.')
    for offset, (condition, colour, label, marker) in zip((.16, -.16), (('evaluation', BLUE, 'clean rows', 'o'),
                                                                       ('evaluation_noise05', ORANGE, '5% stored noise', 's'))):
        for position, (arm, _) in enumerate(CONTROLS):
            pair = summary['conditions'][condition]['finalist_minus_controls'][arm]
            ax.plot(pair['interval_95'], [position+offset]*2, color=colour, lw=2, solid_capstyle='round')
            ax.plot(pair['mean_difference'], position+offset, marker, color=colour, ms=7.5, markeredgecolor=SURFACE, markeredgewidth=1.2,
                    label=label if position == 0 else None)
    ax.axvline(0, color=MUTED, lw=1)
    ax.text(.006, len(CONTROLS)-.45, 'right of this line: finalist better', color=MUTED, fontsize=8, va='center')
    ax.set_yticks(range(len(CONTROLS)), [name for _, name in CONTROLS])
    ax.tick_params(axis='y', labelcolor=INK)
    ax.set_ylim(-.6, len(CONTROLS)-.2)
    ax.set_xlim(-.03, .6)
    ax.set_xlabel('Difference in contrast error', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='center right', bbox_to_anchor=(1, .62))

    ax = fig.add_subplot(grid[0, 5:])
    style(ax, 'Every case, clean rows', 'Contrast error by case, in the frozen cohort order. An empty map scores 1.')
    for arm, colour, label, marker in (('finalist', BLUE, 'finalist', 'o'), ('april', ORANGE, 'April network', 's'),
                                       ('october', GREEN, 'October network', '^')):
        values = [float(next(r['contrast_error'] for r in rows if r['condition'] == 'evaluation' and r['case'] == c and r['arm'] == arm))
                  for c in cases]
        ax.plot(range(len(cases)), values, marker, color=colour, ms=7, linestyle='none', markeredgecolor=SURFACE, markeredgewidth=1.1,
                label=label)
    ax.set_xticks(range(len(cases)), [c[1:] for c in cases], rotation=90)
    ax.set_ylim(0, 1)
    ax.set_xlabel('Case', color=MUTED, fontsize=9)
    ax.set_ylabel('Contrast error', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper right', ncol=3)

    case = cases[0]
    index = int(case[1:])
    truth = np.asarray(N.load_archive()['data']['epsilon_gt'][index], float)
    entries = {(e['condition'], e['case'], e['arm']): e for e in freeze['entries']}
    maps = {'truth': truth}
    for arm, _ in IMAGES[1:]:
        with np.load(RUN/entries['evaluation', case, arm]['file'], allow_pickle=False) as z:
            maps[arm] = np.asarray(z['relative_permittivity'], float)
    low, high = 1.0, max(float(m.max()) for m in maps.values())
    for column, (arm, label) in enumerate(IMAGES):
        ax = fig.add_subplot(grid[1, 2*column:2*column+2])
        image = ax.imshow(maps[arm], cmap=RAMP, vmin=low, vmax=high, extent=(-1, 1, -1, 1), interpolation='nearest')
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1] if column == 0 else [])
        ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
        for side in ax.spines.values():
            side.set_color(SPINE)
        error = '' if arm == 'truth' else next(f'contrast error {float(r["contrast_error"]):.3f}' for r in rows if r['condition'] == 'evaluation'
                                               and r['case'] == case and r['arm'] == arm)
        ax.set_title(label, loc='left', fontsize=10, fontweight='bold', color=INK, pad=16)
        ax.text(0, 1.03, error if error else f'case {case[1:]}, metres', transform=ax.transAxes, fontsize=8.5, color=MUTED, va='bottom')
    bar = fig.colorbar(image, ax=fig.axes[2:], orientation='horizontal', fraction=.045, pad=.11, aspect=60)
    bar.set_label('Relative permittivity, one scale for all six maps', color=MUTED, fontsize=9)
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.012, .012, f'SingleTX-EISP CYLINDER test set, simulated; one transmitter at (3, 0) m, 32 receivers, 0.4 GHz. '
             f'The image row is the first case of the frozen cohort order, not a chosen one. Frozen at {summary["freeze_commit"][:9]} '
             'before truth was read. Drawn from saved outputs; no new solves.', fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
