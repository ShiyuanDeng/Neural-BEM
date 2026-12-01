"""Report figure of activity 28: per scene, clean rows, ring and filled copy: truth, the air-core selection, the best BIM map
and the learned map, each marked under the truth-level reading. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.compare_cavity_methods.compare import AIR_CORE, RUN, SOURCE  # noqa: E402
from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])


def image(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z['relative_permittivity'], float)


def draw(figure):
    summary = json.loads((RUN/'scores/summary.json').read_text())
    best = summary['best_bim']
    with (RUN/'scores/per_observation.csv').open() as handle:
        table = {(r['method'], r['case']): r for r in csv.DictReader(handle) if r['reading'] == 'truth_level' and r['size'] == 'any'}
    calls = json.loads((AIR_CORE/'calls.json').read_text())['calls']
    rows = {(o['scene'], o['object']): case for case, o in S.observations().items() if o['noise_level'] == 0.}
    scenes = sorted({s for s, _ in rows})
    truths, grid_x, grid_y = S.truth_of(scenes)
    x, y = S.axes(grid_x, grid_y)
    updates, cutoff = best.removeprefix('bim_u').split('_c')
    methods = (('air_core', 'Air-core fit'), (best, 'BIM, best setting'), ('learned', 'Learned network'))
    height = 1.95*len(scenes)+1.7
    fig, axes = plt.subplots(len(scenes), 9, figsize=(15.6, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, 1, 1, .12, 1, 1, 1, 1]))
    fig.subplots_adjust(left=.015, right=.995, top=1-1.45/height, bottom=.75/height, hspace=.42, wspace=.05)
    for i, scene in enumerate(scenes):
        axes[i, 4].axis('off')
        t = truths[scene]
        for block, kind in ((0, 'ring'), (5, 'copy')):
            case = rows[scene, kind]
            panels = [(t['truth'] if kind == 'ring' else t['control'], f'scene {scene}' + ('' if kind == 'ring' else ', filled copy'), INK)]
            for method, _ in methods:
                if method == 'air_core':
                    path = AIR_CORE/'cases'/case/'prediction.npz' if calls[case]['call']['cavity'] else SOURCE/'cases/original'/case/'outer_only/prediction.npz'
                else:
                    path = RUN/'maps'/method/f'{case}.npz'
                r = table[method, case]
                if kind == 'ring':
                    good = r['ring_found'] == 'True'
                    text = f'found · overlap {float(r["hole_iou"]):.2f}' if good else 'missed'
                else:
                    good = r['copy_hole'] == 'False'
                    text = 'kept solid' if good else 'hole'
                panels.append((image(path), text, GOOD if good else BAD))
            for j, (shown_image, text, colour) in enumerate(panels):
                ax = axes[i, block+j]
                shown = ax.imshow(shown_image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
                ax.contour(x, y, t['air'].astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
                ax.set_xticks([])
                ax.set_yticks([])
                for side in ax.spines.values():
                    side.set_color(SPINE)
                ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7.6, color=colour, va='top', fontweight='normal' if colour == INK else 'bold')
    heads = ['Ring, truth', *[n for _, n in methods], '', 'Filled copy, truth', *[n for _, n in methods]]
    for column, head in enumerate(heads):
        if head:
            axes[0, column].set_title(head, loc='left', fontsize=9, fontweight='bold', color=INK, pad=6)
    bar = fig.colorbar(shown, cax=fig.add_axes([.015, .42/height, .98, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    m = summary['methods']
    fig.text(.015, 1-.42/height, 'Cavity or solid: our air-core fit against Born iterative and the released network, clean rows', fontsize=12.5,
             fontweight='bold', color=INK)
    fig.text(.015, 1-.72/height, f'Scenes succeeding of 20 (ring found and copy solid, truth-level reading): air-core {m["air_core"]["primary"]["scenes_succeeding_of_20"]}, '
             f'BIM {m[best]["primary"]["scenes_succeeding_of_20"]}, learned {m["learned"]["primary"]["scenes_succeeding_of_20"]} '
             f'({m["learned"]["most_favourable"]["scenes_succeeding_of_20"]} at its most favourable reading). The air-core panel is its selected map.',
             fontsize=8.4, color=MUTED)
    fig.text(.015, 1-.95/height, f"BIM's best setting: {updates} updates, spectral cutoff {cutoff}. Dashes: the ring's air region, filled in the copy. "
             "Open activity 19 scenes, seen before; not a blind result. "
             'Relative permittivity, one scale.', fontsize=8.0, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=105, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
