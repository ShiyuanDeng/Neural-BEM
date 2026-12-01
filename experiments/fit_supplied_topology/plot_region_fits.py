"""Report figure for the three supplied-topology fits, drawn from finished runs. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE = '#2a78d6', '#eb6834'   # validated with dataviz validate_palette.js, light surface
HERE = Path(__file__).resolve().parent
TITLES = dict(separated_rods='Two separated rods', offset_core='Offset core in a host', air_cavity='Air cavity in a host')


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


def circle(centre, radius):
    angle = np.linspace(0, 2*np.pi, 361)
    return centre[0]+radius*np.cos(angle), centre[1]+radius*np.sin(angle)


def fitted_points_mm(record, length):
    real, imag = np.asarray(record['coefficients']['real']), np.asarray(record['coefficients']['imag'])
    coefficients = real+1j*imag
    band = (len(coefficients)-1)//2
    angle = np.linspace(0, 2*np.pi, 361)
    points = (coefficients[None, :]*np.exp(1j*np.arange(-band, band+1)[None, :]*angle[:, None])).sum(axis=1)*length*1e3
    return points.real, points.imag


def draw(run, figure):
    spec = json.loads((HERE/'scenes.json').read_text())
    length = spec['length_unit_m']
    fig, axes = plt.subplots(2, 3, figsize=(15.5, 9.2), facecolor=SURFACE, gridspec_kw=dict(hspace=.42, wspace=.25))
    commit = date = ''
    for column, name in enumerate(TITLES):
        scene = spec['scenes'][name]
        score = json.loads((run/f'fit_{name}'/'score.json').read_text())
        commit, date = score['state']['last_solver_commit'][:9], score['provenance']['utc'][:10]
        materials = ', '.join(f'{m} {v["start"]} → {v["fitted"]:.3f}' for m, v in score['materials'].items())
        ax = axes[0, column]
        style(ax, TITLES[name], f'Permittivity: {materials}. Lengths in mm.')
        for index, (interface, record) in enumerate(zip(scene['interfaces'], score['final_scene']['interfaces'])):
            ax.plot(*circle(interface['start']['centre_mm'], interface['start']['radius_mm']), ':', color=MUTED, lw=1.6,
                    label='start' if index == 0 else None)
            ax.plot(*circle(interface['truth']['centre_mm'], interface['truth']['radius_mm']), color=INK, lw=4, alpha=.25,
                    label='truth' if index == 0 else None)
            ax.plot(*fitted_points_mm(record, length), '--', color=BLUE if index == 0 else ORANGE, lw=2,
                    label=f'fitted, {interface["id"]}')
        ax.set_aspect('equal')
        ax.set_anchor('N')
        ax.set_xlim(-75, 75)
        ax.set_ylim(-75, 75)
        ax.set_xlabel('x (mm)', color=MUTED, fontsize=9)
        ax.set_ylabel('y (mm)', color=MUTED, fontsize=9)
        ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc='center' if name == 'separated_rods' else 'lower center',
                  ncol=1 if name == 'separated_rods' else 2)

        with (run/f'fit_{name}'/'trials.csv').open() as handle:
            trials = list(csv.DictReader(handle))
        accepted = [row for row in trials if row['status'] == 'accepted']
        path = [max(json.loads(row['relative_residuals'])) for row in accepted]
        first_full = next((i for i, row in enumerate(accepted) if row['stage'] != accepted[0]['stage']), None)
        rejected = len(trials)-len(accepted)
        refused = sum('intersect' in row['reason'] for row in trials)
        ax = axes[1, column]
        note = f'{len(accepted)} accepted moves, {rejected} rejected' + (f' ({refused} refused: walls would touch)' if refused else '')
        style(ax, 'Residual at each accepted move', note + '.')
        moves = np.arange(1, len(path)+1)
        ax.semilogy(np.r_[0, moves], np.r_[max(score['loss']['start_relative_residuals'][:1]), path], color=BLUE, lw=2, marker='o',
                    ms=6.5, markeredgecolor=SURFACE, markeredgewidth=1.2)
        if first_full is not None:
            ax.axvline(first_full+.5, color=MUTED, lw=1)
            ax.text(first_full+.45, 3e-1, 'one frequency ', color=MUTED, fontsize=8, ha='right', va='top')
            ax.text(first_full+.55, 3e-1, ' all four', color=MUTED, fontsize=8, ha='left', va='top')
        ax.set_ylim(1e-10, 2)
        ax.set_xlabel('Accepted move', color=MUTED, fontsize=9)
        ax.set_ylabel('Largest relative residual in the stage', color=MUTED, fontsize=9)
        ax.set_xlim(-.4, len(path)+1.1)
    fig.text(.012, .012, f'Data: exact series on the measured-row layouts, no noise. One centred start per scene, no search. '
             f'Runs of {date}, solver commit {commit}. Drawn from the saved outputs; no new solves.', fontsize=8, color=MUTED)
    fig.subplots_adjust(left=.05, right=.985, top=.92, bottom=.08)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--figure', type=Path, required=True)
    arguments = parser.parse_args()
    draw(arguments.run, arguments.figure)
