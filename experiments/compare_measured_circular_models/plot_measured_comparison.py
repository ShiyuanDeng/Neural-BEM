"""Report figure for the measured circular-model comparison, drawn after scoring from frozen endpoints.

It refits nothing. The last panel recomputes the frozen models' fields on one held-out view,
which the scoring step has already opened.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'bem_on_baseline_data')]
from csi_runtime import ROOT  # noqa: E402,F401  pins BLAS threads and puts the repository on the path

import argparse  # noqa: E402
import json  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import circle_models as C  # noqa: E402
import measured_rows as M  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN = '#2a78d6', '#eb6834', '#1baf7a'   # validated with dataviz validate_palette.js, light surface
MODEL_NAMES = dict(disk='disk', centred_core='centred core', offset_core='offset core')
SETS = (('main__foam', 'nested target, six training views', BLUE, 'o'),
        ('one_view__foam', 'nested target, one training view', ORANGE, 's'),
        ('main__rod', 'single rod, the control', INK, '^'))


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


def ring(centre, radius):
    angle = np.linspace(0, 2*np.pi, 361)
    return (centre[0]+radius*np.cos(angle))*1e3, (centre[1]+radius*np.sin(angle))*1e3


def draw(run, figure):
    manifest = json.loads((run/'fits'/'endpoints.json').read_text())
    summary = json.loads((run/'incident'/'summary.json').read_text())
    scores = json.loads((run/'scores'/'scores.json').read_text())
    fig, axes = plt.subplots(1, 4, figsize=(18, 4.4), facecolor=SURFACE,
                             gridspec_kw=dict(width_ratios=[.8, 1.1, 1.1, 1.3], wspace=.3))

    ax = axes[0]
    best = C.circles('offset_core', C.vector('offset_core', manifest['fits']['main__foam__offset_core']['endpoint']))
    plain = C.circles('disk', C.vector('disk', manifest['fits']['main__foam__disk']['endpoint']))
    style(ax, 'Fitted to six training views', 'Nested target at 5 GHz. Lengths in mm.')
    ax.plot(*ring(plain['centre'], plain['radius']), ':', color=MUTED, lw=1.6, label='disk model')
    ax.plot(*ring(best['centre'], best['radius']), color=BLUE, lw=2, label='offset-core model: host')
    ax.plot(*ring(best['core_centre'], best['core_radius']), color=ORANGE, lw=2, label='offset-core model: core')
    ax.set_aspect('equal')
    ax.set_anchor('N')
    ax.set_xlim(-52, 52)
    ax.set_ylim(-80, 48)
    ax.set_xlabel('x (mm)', color=MUTED, fontsize=9)
    ax.set_ylabel('y (mm)', color=MUTED, fontsize=9)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='lower center')

    ax = axes[1]
    style(ax, 'Error on the two held-out views', 'Relative error of each frozen model on each view.')
    for shift, (name, label, colour, marker) in zip((-.18, 0, .18), SETS):
        for position, model in enumerate(C.MODELS):
            errors = sorted((r['view'], r['relative_error']) for r in scores['individual_gains'][name]['errors']
                            if r['model'] == model)
            ax.plot([position+shift]*len(errors), [e for _, e in errors], marker, color=colour, ms=7.5, linestyle='none',
                    markeredgecolor=SURFACE, markeredgewidth=1.2, label=label if position == 0 else None)
    ax.set_xticks(range(3), [MODEL_NAMES[m] for m in C.MODELS])
    ax.set_xlim(-.5, 2.5)
    ax.set_ylim(0, .45)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper right')

    ax = axes[2]
    style(ax, 'Gain from each addition', 'Simpler model’s held-out error minus the richer one’s, per view.')
    pairs = (('disk', 'centred_core', 'add a core'), ('centred_core', 'offset_core', 'move it off centre'))
    for shift, (name, label, colour, marker) in zip((-.18, 0, .18), SETS):
        for position, (simple, rich, _) in enumerate(pairs):
            gains = [r['gain'] for r in scores['individual_gains'][name]['gains'] if r['simple'] == simple and r['rich'] == rich]
            ax.plot([position+shift]*len(gains), gains, marker, color=colour, ms=7.5, linestyle='none',
                    markeredgecolor=SURFACE, markeredgewidth=1.2, label=label if position == 0 else None)
    ax.axhline(.01, color=MUTED, lw=1)
    ax.text(1.48, .013, 'smallest gain that would count, 0.01', color=MUTED, fontsize=8, ha='right', va='bottom')
    ax.set_xticks(range(2), [p[2] for p in pairs])
    ax.set_xlim(-.5, 1.5)
    ax.set_ylim(-.02, .25)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper right')

    ax = axes[3]
    table = M.Table('foam', None)
    spec, view = table.spec, table.spec['heldout'][0]
    rows = M.select_rows(table, spec['main_ghz'], (view,), allowed_views=spec['heldout'], rule=manifest['layout_rules']['foam'],
                         factors=M.stored_factors(summary, 'foam', spec['main_ghz'], (view,)))
    angle = np.array([key[3]-1 for key in rows.keys], float)
    relative = (angle-45*(view-1)) % 360
    order = np.argsort(relative)
    style(ax, f'Held-out view {view} of the nested target', 'Scattered-field size at 5 GHz, calibrated.')
    ax.plot(relative[order], abs(rows.data)[order], 'o', color=INK, ms=3, markeredgewidth=0, label='measured')
    for model, colour, line in (('disk', MUTED, ':'), ('offset_core', BLUE, '-')):
        field = C.predict(model, C.vector(model, manifest['fits'][f'main__foam__{model}']['endpoint']), rows)
        ax.plot(relative[order], abs(field)[order], line, color=colour, lw=2, label=f'{MODEL_NAMES[model]} model')
    ax.set_xlabel('Receiver angle from the source (degrees)', color=MUTED, fontsize=9)
    ax.set_ylim(0, None)
    ax.legend(frameon=False, fontsize=8.5, labelcolor=INK, loc='upper left')

    fig.text(.012, .012, 'Fresnel FoamDielIntTM and dielTM_dec8f at 5 GHz. Endpoints frozen before the held-out views were opened. '
             'Headline verdict: unresolved (no defensible uncertainty bound, no qualifying control). '
             f'Scored {scores["provenance"]["utc"][:10]}; no refit.', fontsize=8, color=MUTED)
    fig.subplots_adjust(left=.04, right=.99, top=.84, bottom=.16)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=160, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--figure', type=Path, required=True)
    arguments = parser.parse_args()
    draw(arguments.run, arguments.figure)
