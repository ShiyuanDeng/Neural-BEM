"""One 16:9 slide of activity 05: the frozen joined fit and MR-CSI on unopened 4 and 6 GHz rows of two measured targets.

Reads the run's scores.json (the chosen scenes, misfits, image errors and readings), our chosen scenes' saved maps
and records, and MR-CSI's saved maps. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/05_test_the_frozen_joined_fit_on_unopened_frequencies/plot_slide_unopened.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

from experiments.join_measured_views import report as P  # noqa: E402
from experiments.join_measured_views import run as J  # noqa: E402
from experiments.test_measured_fresnel_targets import fresnel_rows as R  # noqa: E402
from experiments.test_measured_fresnel_targets import truth as T  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = J.OUT/'2026-12-20_test_unopened_frequencies'
OUTPUT = HERE/'figures/slide_unopened.png'
SURFACE, INK, MUTED, SPINE, BLUE, GREEN, ORANGE = P.SURFACE, P.INK, P.MUTED, P.SPINE, P.BLUE, P.GREEN, P.ORANGE
AMBER = '#eda100'
CMAP = LinearSegmentedColormap.from_list('permittivity', [SURFACE, '#9cc3ee', BLUE, '#123a6b'])
TARGETS = (('FoamDielInt', 'rod inside\nthe foam'), ('FoamDielExt', 'rod outside,\ntouching the foam'))
BANDS = (4., 6.)


def main():
    scores = json.loads((RUN/'scores.json').read_text())
    blocks = {(b['target'], b['ghz']): b for b in scores['blocks']}
    leads = scores['readings']['leads']
    x, y = R.grid_axes()
    extent = 1e3*np.array([x[0]-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2, y[-1]+(y[1]-y[0])/2, y[0]-(y[1]-y[0])/2])

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'Unopened rows, frozen method: we tie MR-CSI on the nested target; it leads where our misfit warns',
             fontsize=15, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .78), 'Two measured targets, 8 views at 4 and 6 GHz: rows none of our runs had opened, every setting frozen before '
             'opening, scored once.', fontsize=10.5, color=MUTED, va='top')
    fig.text(*at(.45, 1.0), 'Both methods fit all eight rows at once. Ours: the joined fit, its start chosen by the lowest misfit.',
             fontsize=10.5, color=MUTED, va='top')
    tag_w = 2.55
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.33), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.17), 'UNDER REVIEW · scored once', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    size, gap, left = 1.5, .1, 2.0
    xs = [left+k*(size+gap)+(.2 if k >= 1 else 0)+(.2 if k >= 3 else 0) for k in range(5)]
    tops = (2.12, 4.17)
    for text, first in (('4 GHz', 1), ('6 GHz', 3)):
        x0, x1 = xs[first], xs[first+1]+size
        fig.text(*at((x0+x1)/2, 1.62), text, fontsize=11.5, fontweight='bold', color=INK, ha='center', va='baseline')
        fig.add_artist(plt.Line2D([x0/width, x1/width], [1-1.69/height]*2, color=SPINE, lw=1., transform=fig.transFigure))
    for k, text in enumerate(('Truth', 'Ours', 'MR-CSI', 'Ours', 'MR-CSI')):
        fig.text(*at(xs[k]+size/2, tops[0]-.1), text, fontsize=10.5, fontweight='bold', color=BLUE if text == 'Ours' else INK,
                 ha='center', va='baseline')

    reading_x = xs[4]+size+.35
    for r, (target, kind) in enumerate(TARGETS):
        top = tops[r]
        published = T.PUBLISHED[target]
        fig.text(*at(.45, top+.25), target, fontsize=12, fontweight='bold', color=INK, va='baseline')
        fig.text(*at(.45, top+.48), kind, fontsize=9, color=MUTED, va='top', linespacing=1.3)
        panels = [(T.raster(published), None, None, None)]
        for ghz in BANDS:
            block = blocks[target, ghz]
            folder = RUN/block['chosen']['folder']
            band = f'{ghz:.0f}GHz'
            panels.append((np.load(folder/'map.npz')['relative_permittivity'], json.loads((folder/'record.json').read_text())['scene'],
                           block['chosen']['image_error'], f'misfit {block["chosen"]["misfit"]:.2f}'))
            panels.append((np.load(RUN/'comparators'/band/'mrcsi'/target/'map.npz')['relative_permittivity'], None,
                           block['comparators']['mrcsi']['image_error'], None))
        for k, (image, scene, error, misfit) in enumerate(panels):
            ax = fig.add_axes([xs[k]/width, 1-(top+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            ax.imshow(T.clip(image), cmap=CMAP, vmin=R.RANGE[0], vmax=R.RANGE[1], extent=extent, interpolation='nearest')
            for cx, cy, radius, _ in published:
                ax.add_patch(Circle((1e3*cx, 1e3*cy), 1e3*radius, fill=False, ec=INK, lw=.9, ls=(0, (3.5, 2.2)), zorder=5))
            for z, permittivity in (P.outlines(scene) if scene else ()):
                ax.plot(z.real, z.imag, color=ORANGE if permittivity > 2.2 else GREEN, lw=1.4, zorder=6)
            ax.set_xlim(-75, 75), ax.set_ylim(-75, 75), ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            if error is not None:
                ax.text(.04, .96, f'{error:.3f}', transform=ax.transAxes, va='top', fontsize=10, fontweight='bold', color=INK,
                        zorder=8, bbox=dict(fc=SURFACE, ec='none', pad=1.2, alpha=.85))
            if misfit is not None:
                explained = float(misfit.split()[1]) <= .15
                ax.text(.5, -.05, misfit + (': explained' if explained else ': warns'), transform=ax.transAxes, ha='center', va='top',
                        fontsize=8.8, color=INK if explained else ORANGE, fontweight='normal' if explained else 'bold')

        # The reading by the frozen rule, on the right.
        diff = leads[target]['differences']
        if leads[target]['reading'] == 'no lead':
            head, colour = 'No lead: a tie', INK
            body = (f'ours ahead by {diff[f"{target}_4GHz"]["mrcsi"]:.3f} at 4 GHz,\n'
                    f'MR-CSI by {-diff[f"{target}_6GHz"]["mrcsi"]:.3f} at 6 GHz;\none run each, no interval.\n'
                    'Our misfit explains the rows.')
        else:
            head, colour = 'MR-CSI leads', ORANGE
            body = (f'by {-diff[f"{target}_4GHz"]["mrcsi"]:.2f} at 4 GHz and\n{-diff[f"{target}_6GHz"]["mrcsi"]:.2f} at 6 GHz.\n'
                    'Our misfit warns: no scene of\nours explains the rows (the rod\ntouches the foam).')
        fig.text(*at(reading_x, top+.3), head, fontsize=12.5, fontweight='bold', color=colour, va='baseline')
        fig.text(*at(reading_x, top+.5), body, fontsize=9.5, color=INK, va='top', linespacing=1.35)
    fig.text(*at(reading_x, tops[0]-.1), 'Reading, frozen rule', fontsize=10.5, fontweight='bold', color=INK, va='baseline')

    fig.legend(handles=[Line2D([], [], color=INK, lw=.9, ls=(0, (3.5, 2.2)), label='published'),
                       Line2D([], [], color=ORANGE, lw=1.4, label='our wall, dense body'),
                       Line2D([], [], color=GREEN, lw=1.4, label='our wall, weak body or host')],
               loc='center left', bbox_to_anchor=at(.4, 1.38), ncol=3, frameon=False, fontsize=8.5, labelcolor=INK)
    gaugal = {(b['target'], b['ghz']): b['comparators']['gaugal']['image_error'] for b in scores['blocks']}
    bim = [b['comparators']['bim']['image_error'] for b in scores['blocks']]
    caveats = (
        'Known targets: only the rows and the scores are new. The hosted start was chosen on this nested target at 5 GHz.',
        f'BIM diverged in our multi-view runner; cause not established (its maps score {min(bim):.1f} to {max(bim):.1f}). '
        'Every lead reading is against MR-CSI alone.',
        f'GauGal, reported apart: {gaugal["FoamDielInt", 4.]:.2f} and {gaugal["FoamDielInt", 6.]:.2f} on the nested target, '
        f'{gaugal["FoamDielExt", 4.]:.2f} and {gaugal["FoamDielExt", 6.]:.2f} on the touching one '
        '(4 GHz: its authors\' config, tuned on these rows; 6 GHz: our transfer).',
        'One scene per method and block, so no interval. FoamTwinDiel at 4 GHz was opened and left out by the budget.',
    )
    for k, text in enumerate(caveats):
        fig.text(*at(.45, 6.22+k*.22), '·  '+text, fontsize=9, color=INK if k < 2 else MUTED, va='top')
    fig.text(*at(.45, 7.22), 'Drawn from activity 05\'s scores, maps and records (20 December 2026); no new fits. Image error: map minus '
             'truth over truth minus background; an empty map scores 1.', fontsize=8, color=MUTED, va='top')
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    for (target, ghz), b in blocks.items():
        print(f'   {target} {ghz:.0f} GHz: ours {b["chosen"]["image_error"]:.3f} (misfit {b["chosen"]["misfit"]:.3f}), '
              f'MR-CSI {b["comparators"]["mrcsi"]["image_error"]:.3f}')


if __name__ == '__main__':
    main()
