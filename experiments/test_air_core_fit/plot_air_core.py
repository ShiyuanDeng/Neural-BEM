"""Report figure of activity 27: per scene, clean rows, ring and filled copy: truth, the frozen two-fit selection and the air-core
selection, each with its call and outcome. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_air_core_fit.air_core_fit import ROOT, RUN, SOURCE  # noqa: E402
from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
WORDS = dict(found='hole found', misplaced='hole misplaced', missed='hole missed', kept_solid='kept solid', false_hole='false hole')


def image(path):
    with np.load(path, allow_pickle=False) as z:
        return np.asarray(z['relative_permittivity'], float)


def draw(figure):
    with (RUN/'scores/per_observation.csv').open() as handle:
        rows = {(int(r['scene']), r['object']): r for r in csv.DictReader(handle) if float(r['noise_level']) == 0.}
    frozen = json.loads((SOURCE/'calls_original.json').read_text())['calls']
    scenes = sorted({s for s, _ in rows})
    truths, grid_x, grid_y = S.truth_of(scenes)
    x, y = S.axes(grid_x, grid_y)
    height = 1.95*len(scenes)+1.7
    fig, axes = plt.subplots(len(scenes), 7, figsize=(13.6, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, 1, .12, 1, 1, 1]))
    fig.subplots_adjust(left=.02, right=.99, top=1-1.45/height, bottom=.75/height, hspace=.45, wspace=.05)
    for i, scene in enumerate(scenes):
        axes[i, 3].axis('off')
        t = truths[scene]
        for block, kind in ((0, 'ring'), (4, 'copy')):
            r = rows[scene, kind]
            case = r['case']
            two_fit = frozen[case]['primary']['cavity']
            panels = [(t['truth'] if kind == 'ring' else t['control'], f'scene {scene}' + ('' if kind == 'ring' else ', filled copy'), INK)]
            panels.append((image(SOURCE/'cases/original'/case/('outer_plus_nested' if two_fit else 'outer_only')/'prediction.npz'),
                           f'{"cavity" if two_fit else "no cavity"} · {WORDS[r["frozen_two_fit_outcome"]]}',
                           GOOD if r['frozen_two_fit_outcome'] in ('found', 'kept_solid') else BAD))
            air_core = r['call'] == 'True'
            overlap = f' · overlap {float(r["hole_iou"]):.2f}' if kind == 'ring' and r['hole_iou'] not in ('', None) and air_core else ''
            panels.append((image(RUN/'cases'/case/'prediction.npz' if air_core else SOURCE/'cases/original'/case/'outer_only/prediction.npz'),
                           f'{"cavity" if air_core else "no cavity"} · {WORDS[r["outcome"]]}{overlap}', GOOD if r['outcome'] in ('found', 'kept_solid') else BAD))
            for j, (shown_image, text, colour) in enumerate(panels):
                ax = axes[i, block+j]
                shown = ax.imshow(shown_image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
                ax.contour(x, y, t['air'].astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
                ax.set_xticks([])
                ax.set_yticks([])
                for side in ax.spines.values():
                    side.set_color(SPINE)
                ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7.6, color=colour, va='top', fontweight='normal' if colour == INK else 'bold')
    heads = ['Ring, truth', 'Two-fit rule (act. 19)', 'Air-core fit', '', 'Filled copy, truth', 'Two-fit rule (act. 19)', 'Air-core fit']
    for column, head in enumerate(heads):
        if head:
            axes[0, column].set_title(head, loc='left', fontsize=9.4, fontweight='bold', color=INK, pad=6)
    bar = fig.colorbar(shown, cax=fig.add_axes([.02, .42/height, .97, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    summary = json.loads((RUN/'scores/summary.json').read_text())
    a, f = summary['air_core'], summary['frozen_two_fit']
    fig.text(.02, 1-.42/height, 'The air-core fit against the free two-fit rule, clean rows', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.02, 1-.72/height, f'Rings found: air-core {a["clean"]} of 10 clean and {a["noisy"]} of 10 noisy, two-fit {f["clean"]} and {f["noisy"]}. '
             f'Holes drawn in filled copies: {a["copy_holes"]} and {f["copy_holes"]} of 20. Each panel shows the selected map, with its call and outcome.',
             fontsize=8.4, color=MUTED)
    fig.text(.02, 1-.95/height, 'Dashes: the ring\'s air region, filled in the copy. Open activity 19 scenes, seen before; not a blind result. '
             'Relative permittivity, one scale.', fontsize=8.0, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=110, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
