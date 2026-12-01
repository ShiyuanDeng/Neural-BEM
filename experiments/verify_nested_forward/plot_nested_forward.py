"""Report figure for the nested forward check, drawn from a finished run's CSV. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN = '#2a78d6', '#eb6834', '#1baf7a'   # validated with dataviz validate_palette.js, light surface
HERE = Path(__file__).resolve().parent
SCENES = (('coated', 'concentric coating', BLUE, 'o'), ('offset_core', 'offset core', ORANGE, 's'),
          ('air_cavity', 'air cavity', GREEN, '^'))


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


def series_of(rows, scene, key):
    picked = [r for r in rows if r['scene'] == scene and r[key] not in ('', None)]
    return [float(r['frequency_ghz']) for r in picked], [float(r[key]) for r in picked]


def draw(run, figure):
    with (run/'agreement.csv').open() as handle:
        rows = list(csv.DictReader(handle))
    summary = json.loads((run/'summary.json').read_text())
    spec = json.loads((HERE/'scenes.json').read_text())
    limits = summary['settings']['limits']
    fig, axes = plt.subplots(1, 4, figsize=(17.5, 4.3), facecolor=SURFACE,
                             gridspec_kw=dict(width_ratios=[.8, 1.15, 1.15, 1.15], wspace=.3))

    ax = axes[0]
    style(ax, 'The nested scenes', 'mm. Host radius 40, core radius 15.5.')
    angle = np.linspace(0, 2*np.pi, 361)
    radius, core = spec['host']['radius_mm'], spec['core_radius_mm']
    ax.plot(radius*np.cos(angle), radius*np.sin(angle), color=INK, lw=2, label='host wall')
    ax.plot(core*np.cos(angle), core*np.sin(angle), color=BLUE, lw=2, label='core, centred')
    shift = spec['nested']['offset_core']['core_centre_mm']
    ax.plot(shift[0]+core*np.cos(angle), shift[1]+core*np.sin(angle), '--', color=ORANGE, lw=2, label='core, 5 mm off centre')
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.set_xlim(-48, 48)
    ax.set_ylim(-70, 48)
    ax.set_xlabel('x (mm)', color=MUTED, fontsize=9)
    ax.set_ylabel('y (mm)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='lower center')

    ax = axes[1]
    style(ax, 'Solver against the nested series', 'Kress at 128 nodes per curve. Relative norm over 1,928 rows.')
    for scene, label, colour, marker in SCENES:
        x, y = series_of(rows, scene, 'agreement_kress128_vs_series')
        ax.semilogy(x, y, color=colour, lw=2, marker=marker, ms=6.5, markeredgecolor=SURFACE, markeredgewidth=1.2, label=label)
    ax.axhline(limits['agreement'], color=MUTED, lw=1)
    ax.text(10, limits['agreement']*1.6, 'limit 1e-8', color=MUTED, fontsize=8, ha='right', va='bottom')
    ax.set_ylim(1e-16, 1e-6)
    ax.set_xlabel('Frequency (GHz)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='center left', bbox_to_anchor=(0, .62))

    ax = axes[2]
    style(ax, 'Transparent limits and two rods', 'Kress at 128 nodes against the one-rod and two-rod series.')
    for scene, key, label, line, marker in (('core_is_host', 'lone_vs_series', 'core made of its host = lone disk', '-', 'o'),
                                            ('host_is_air', 'lone_vs_series', 'host made of air = lone rod', '--', 's'),
                                            ('two_rods_unequal', 'agreement_kress128_vs_series', 'two rods, permittivity 3 and 1.45', ':', '^')):
        x, y = series_of(rows, scene, key)
        ax.semilogy(x, y, line, color=INK if line == '-' else MUTED, lw=2, marker=marker, ms=6.5,
                    markeredgecolor=SURFACE, markeredgewidth=1.2, label=label)
    ax.axhline(limits['transparent'], color=MUTED, lw=1)
    ax.text(10, limits['transparent']*1.6, 'limit 1e-8', color=MUTED, fontsize=8, ha='right', va='bottom')
    ax.set_ylim(1e-16, 1e-6)
    ax.set_xlabel('Frequency (GHz)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='center left', bbox_to_anchor=(0, .62))

    ax = axes[3]
    style(ax, 'What the inner wall changes', 'Series with the core against the lone host. Relative norm.')
    for scene, label, colour, marker in SCENES:
        x, y = series_of(rows, scene, 'core_effect')
        ax.plot(x, y, color=colour, lw=2, marker=marker, ms=6.5, markeredgecolor=SURFACE, markeredgewidth=1.2, label=label)
    x, y = series_of(rows, 'offset_core', 'offset_effect')
    ax.plot(x, y, ':', color=ORANGE, lw=2, label='offset core against centred core')
    ax.set_ylim(0, 1.75)
    ax.set_xlabel('Frequency (GHz)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper left')

    fig.text(.012, .012, f'Row layout of the measured FoamDielIntTM table (8 views × 241 receivers, 2–10 GHz); no measured field is used. '
             f'Run of {summary["provenance"]["utc"][:10]}, commit {summary["state"]["commit"][:9]}. '
             'Drawn from the saved outputs; no new solves, no fit.', fontsize=8, color=MUTED)
    fig.subplots_adjust(left=.045, right=.99, top=.84, bottom=.16)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=170, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--figure', type=Path, required=True)
    arguments = parser.parse_args()
    draw(arguments.run, arguments.figure)
