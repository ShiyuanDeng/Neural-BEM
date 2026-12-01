"""Report figure of activity 24: per scene, the truth and the nested map of the baseline, arm A and arm B, clean and noisy. No solves."""
import argparse
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.fit_curves_with_known_materials.known_materials import ROOT, RUN, SOURCE  # noqa: E402

sys.path.insert(0, str(ROOT/'experiments/reconstruct_a_released_ring'))
import released_ring as RR  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
ARMS = (('baseline', 'Free fit (act. 19)'), ('fixed', 'A: materials fixed'), ('started', 'B: started there, free'))


def folder(arm, case):
    return SOURCE/'cases/original'/case/'outer_plus_nested' if arm == 'baseline' else RUN/'cases'/arm/case


def draw(figure):
    with (RUN/'per_observation.csv').open() as handle:
        rows = {(int(r['scene']), float(r['noise_level'])): r for r in csv.DictReader(handle)}
    scenes = sorted({s for s, _ in rows})
    data = RR.load_archive()['data']
    x, y = np.asarray(data['x_dom'], float), np.asarray(data['y_dom'], float)
    height = 1.9*len(scenes)+1.8
    fig, axes = plt.subplots(len(scenes), 8, figsize=(14.2, height), facecolor=SURFACE,
                             gridspec_kw=dict(width_ratios=[1, 1, 1, 1, .1, 1, 1, 1]))
    fig.subplots_adjust(left=.02, right=.99, top=1-1.5/height, bottom=.75/height, hspace=.42, wspace=.05)
    for i, index in enumerate(scenes):
        truth = np.asarray(data['epsilon_gt'][index], float)
        air = RR.ring(truth)['hole']
        axes[i, 4].axis('off')
        panels = [(0, truth, f'scene {index} · wall {float(rows[index, 0.]["true_wall"]):.2f}', INK)]
        for block, level in ((1, 0.), (5, .05)):
            r = rows[index, level]
            for j, (arm, _) in enumerate(ARMS):
                with np.load(folder(arm, r['case'])/'prediction.npz', allow_pickle=False) as z:
                    image = np.asarray(z['relative_permittivity'], float)
                train, iou = float(r[f'{arm}_train']), float(r[f'{arm}_hole_iou'])
                text = f'train {train:.2f} · overlap {iou:.2f}'
                colour = INK
                if arm != 'baseline':
                    verdict = r[f'{arm}_train_vs_baseline']
                    colour = GOOD if verdict == 'lower' else BAD if verdict == 'higher' else MUTED
                if arm != 'fixed':
                    text += f'\nhost {float(r[f"{arm}_host"]):.2f} · core {float(r[f"{arm}_core"]):.2f}'
                panels.append((block+j, image, text, colour))
        for column, image, text, colour in panels:
            ax = axes[i, column]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=.8, linestyles='--')
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, -.03, text, transform=ax.transAxes, fontsize=7.4, color=colour, va='top', linespacing=1.15)
    heads = ['Ring, truth']+[name for _, name in ARMS]+['']+[name for _, name in ARMS]
    for column, head in enumerate(heads):
        if head:
            axes[0, column].set_title(head, loc='left', fontsize=9.2, fontweight='bold', color=INK, pad=6)
    for column, label in ((1, 'Clean rows'), (5, '5% stored noise')):
        box = axes[0, column].get_position()
        fig.text(box.x0, box.y1+.42/height, label, fontsize=10.5, fontweight='bold', color=MUTED)
    bar = fig.colorbar(shown, cax=fig.add_axes([.02, .42/height, .97, .09/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    fig.text(.02, 1-.4/height, 'Nested fits with the materials known, on the ten open activity 19 rings', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.02, 1-.88/height, 'A: core 1.00 and host at the true wall value, both fixed. B: the same start, both free. Train: misfit on the 24 fit receivers,\n'
             'green lower and orange higher than the free fit by at least 0.01. Overlap: hole overlap with the truth. Dashes: the true air region.',
             fontsize=8.2, color=MUTED, va='bottom')
    fig.text(.02, .12/height, 'Open scenes, seen before; a diagnostic of where the optimiser stops, not a method. Relative permittivity, one scale.',
             fontsize=7.6, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=110, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
