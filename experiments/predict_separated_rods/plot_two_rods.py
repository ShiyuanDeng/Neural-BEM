"""Report figure for the two-rod forward check, drawn from a finished run. No solves."""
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
NTX, RING = 36, 72


def rows(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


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


def draw(run, figure):
    agreement, residuals = rows(run/'agreement.csv'), rows(run/'residuals.csv')
    summary = json.loads((run/'summary.json').read_text())
    circles = json.loads((HERE/'saved_circles.json').read_text())['scenes']
    fields = np.load(run/'predictions.npz')
    ghz = sorted({float(r['frequency_ghz']) for r in agreement})
    fig, axes = plt.subplots(1, 4, figsize=(17.5, 4.3), facecolor=SURFACE,
                             gridspec_kw=dict(width_ratios=[.8, 1.15, 1.15, 1.25], wspace=.32))

    ax = axes[0]
    style(ax, 'The two scenes', 'Label frame, mm. Permittivity 3 in air.')
    angle = np.linspace(0, 2*np.pi, 241)
    for name, colour, line in (('fitted', BLUE, '-'), ('nominal', ORANGE, '--')):
        for index, (centre, radius) in enumerate(zip(circles[name]['centres_mm'], circles[name]['radii_mm'])):
            ax.plot(centre[0]+radius*np.cos(angle), centre[1]+radius*np.sin(angle), line, color=colour, lw=2,
                    label=f'{name} circles' if index == 0 else None)
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.set_xlim(-75, 75)
    ax.set_ylim(-75, 75)
    ax.set_xlabel('x (mm)', color=MUTED, fontsize=9)
    ax.set_ylabel('y (mm)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='center')

    ax = axes[1]
    style(ax, 'Solver against the series', 'Worst of the four cases at each frequency. Relative norm, 1,764 rows.')
    for key, label, colour, marker in (('agreement_kress128_vs_series', 'Kress 128 nodes − series', BLUE, 'o'),
                                       ('kress_change_128_vs_256', 'Kress 128 − 256 nodes', GREEN, 's'),
                                       ('series_change', 'series order N − (N+8)', ORANGE, '^')):
        worst = [max(float(r[key]) for r in agreement if float(r['frequency_ghz']) == f) for f in ghz]
        ax.semilogy(ghz, np.maximum(worst, 1e-17), color=colour, lw=2, marker=marker, ms=6.5,
                    markeredgecolor=SURFACE, markeredgewidth=1.2, label=label)
    for name, text in (('agreement', 'agreement limit 1e-8'), ('kress_converged', 'Kress limit 1e-9'),
                       ('series_converged', 'series limit 1e-12')):
        limit = summary['settings']['thresholds'][name]
        ax.axhline(limit, color=MUTED, lw=1)
        ax.text(ghz[-1], limit*1.5, text, color=MUTED, fontsize=8, ha='right', va='bottom')
    ax.set_ylim(1e-17, 1e-6)
    ax.set_xlabel('Frequency (GHz)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='center left', bbox_to_anchor=(0, .57))

    ax = axes[2]
    style(ax, 'Prediction against the measured field', 'Relative residual per frequency. Each convention in its own units.')
    for scene, colour in (('fitted', BLUE), ('nominal', ORANGE)):
        for convention, line, marker in (('old_fit', '-', 'o'), ('current_reader', '--', 's')):
            picked = [r for r in residuals if r['scene'] == scene and r['convention'] == convention]
            ax.plot([float(r['frequency_ghz']) for r in picked], [float(r['residual_kress128']) for r in picked], line,
                    color=colour, lw=2, marker=marker, ms=6.5, markeredgecolor=SURFACE, markeredgewidth=1.2,
                    label=f'{scene}, {convention.replace("_", " ")}')
    saved = [r for r in residuals if r['saved_legacy_residual']]
    ax.plot([float(r['frequency_ghz']) for r in saved], [float(r['saved_legacy_residual']) for r in saved], 'o', ms=11,
            markerfacecolor='none', markeredgecolor=MUTED, markeredgewidth=1, label='saved 2 October values')
    ax.set_ylim(0, .9)
    ax.set_xlabel('Frequency (GHz)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc='upper left', ncol=2)

    ax = axes[3]
    key = 'old_fit__fitted__4ghz'
    mask = fields['mask']
    table = np.full((NTX, RING), np.nan, complex)
    measured, kress = table.copy(), table.copy()
    measured[mask], kress[mask] = fields[key+'__measured'], fields[key+'__factor']*fields[key+'__kress128']
    style(ax, 'One view: source 1 at 4 GHz', 'Fitted circles, old-fit convention, measured units.')
    labels = np.flatnonzero(mask[0])
    ax.plot(5*labels, abs(kress[0, labels]), color=BLUE, lw=2, label='Kress, 128 nodes (the series coincides)')
    ax.plot(5*labels, abs(measured[0, labels]), 'o', color=INK, ms=4.5, markeredgecolor=SURFACE, markeredgewidth=.8,
            label='measured')
    ax.set_xlabel('Receiver angle (degrees)', color=MUTED, fontsize=9)
    ax.set_ylabel('|scattered field|', color=MUTED, fontsize=9)
    ax.set_ylim(0, 1.05)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper left')

    fig.text(.012, .012, f'Fresnel 2001 twodielTM_8f, 36 × 49 measured rows, 1–8 GHz. Run of {summary["provenance"]["utc"][:10]}, '
             f'commit {summary["state"]["commit"][:9]}. Drawn from the saved outputs; no new solves, no fit.',
             fontsize=8, color=MUTED)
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
