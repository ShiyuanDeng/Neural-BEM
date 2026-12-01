"""Report figure of the blind fine-mesh test: each fresh ring with the map each arm selected, clean rows. No solves."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

from experiments.test_fine_mesh.fine_mesh import ARMS, RUN  # noqa: E402
from experiments.validate_ring_schedule import validation as V  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
WORDS = dict(found='hole found', misplaced='hole misplaced', missed='hole missed', failed_selection='failed')
HEADS = ('Ring, truth', 'Original, 64 nodes', 'Fine mesh, 128 nodes')


def draw(figure, level):
    summary = json.loads((RUN/'scores/summary.json').read_text())
    with (RUN/'scores/per_observation.csv').open() as handle:
        rows = {(r['arm'], int(r['scene']), r['object'], float(r['noise_level'])): r for r in csv.DictReader(handle)}
    archive = V.RR.load_archive()
    truths = {i: np.asarray(archive['data']['epsilon_gt'][i], float) for i in summary['chosen']}
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    half = (len(truths)+1)//2
    height = 2.55*half+1.5
    fig, axes = plt.subplots(half, 7, figsize=(15.4, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, 1, .12, 1, 1, 1]))
    fig.subplots_adjust(left=.03, right=.99, top=1-1.25/height, bottom=.95/height, hspace=.3, wspace=.06)
    for row in axes:
        row[3].axis('off')
    for n, (index, truth) in enumerate(truths.items()):
        i, block = n % half, 4*(n//half)
        air = V.RR.ring(truth)['hole']
        panels = [(truth, f'scene {index}', INK)]
        for arm in ARMS:
            r = rows[arm, index, 'ring', level]
            topology = 'outer_plus_nested' if r['call'] == 'True' else 'outer_only'
            with np.load(RUN/'cases'/arm/r['case']/topology/'prediction.npz', allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
            panels.append((image, f'{WORDS[r["outcome"]]} · error {float(r["contrast_error"]):.2f}', GOOD if r['outcome'] == 'found' else BAD))
        for j, (image, text, colour) in enumerate(panels):
            ax = axes[i, block+j]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=.9, linestyles='--')
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, 1.025, text, transform=ax.transAxes, fontsize=8.6, color=colour, va='bottom', fontweight='bold' if colour != INK else 'normal')
            if i == 0:
                ax.set_title(HEADS[j], loc='left', fontsize=10.2, fontweight='bold', color=INK, pad=20)
    bar = fig.colorbar(shown, cax=fig.add_axes([.03, .55/height, .96, .1/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    p = summary['paired'][str(level)]
    name = 'clean rows' if level == 0 else '5% noise'
    fig.text(.03, 1-.38/height, f'Blind test of the fine mesh on ten fresh rings, {name}', fontsize=13, fontweight='bold', color=INK)
    fig.text(.03, 1-.68/height, f'Scenes succeeding: original {p["succeeding"]["original"]} of 10, fine mesh {p["succeeding"]["nodes128"]} of 10; '
             f'{p["gains"]} gain, {p["losses"]} loss. Every filled copy was kept solid by both. Dashes: the ring\'s air region. Relative permittivity, one scale.',
             fontsize=9, color=MUTED)
    fig.text(.03, .12/height, f'SingleTX-EISP MNIST test scenes, transmitter 0. Maps and calls frozen at {summary["freeze_commit"][:9]} before the cohort was opened. '
             'Ten paired scenes in archive order; not a random sample and not a rate.', fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=120, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    parser.add_argument('--noise-level', type=float, default=0.)
    args = parser.parse_args()
    draw(args.figure, args.noise_level)
