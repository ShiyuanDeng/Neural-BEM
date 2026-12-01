"""Report figure of the blind schedule validation: each fresh ring with the map each schedule selected. No solves."""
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
sys.path.insert(0, str(HERE.parents[1]))
from experiments.validate_ring_schedule import validation as V  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
WORDS = dict(found='hole found', misplaced='hole misplaced', missed='hole missed', failed_selection='failed')
COLUMNS = (('original', 'outcome', 'call', 'Original schedule'), ('moves33', 'outcome', 'call', 'Revised: longer schedule'),
           ('nodes128', 'outcome', 'call', '128 nodes, clearance at 64'),
           ('nodes128', 'outcome_at_fit_resolution', 'call_at_fit_resolution', '128 nodes, clearance at 128'))


def draw(figure, level):
    summary = json.loads((V.RUN/'scores/summary.json').read_text())
    with (V.RUN/'scores/per_observation.csv').open() as handle:
        rows = {(r['schedule'], int(r['scene']), r['object'], float(r['noise_level'])): r for r in csv.DictReader(handle)}
    archive = V.RR.load_archive()
    truths = {i: np.asarray(archive['data']['epsilon_gt'][i], float) for i in summary['chosen']}
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    height = 2.75*len(truths)+1.5
    fig, axes = plt.subplots(len(truths), 5, figsize=(13.2, height), facecolor=SURFACE)
    fig.subplots_adjust(left=.05, right=.99, top=1-1.25/height, bottom=.95/height, hspace=.3, wspace=.06)
    for i, (index, truth) in enumerate(truths.items()):
        air = V.RR.ring(truth)['hole']
        panels = [(truth, f'scene {index}', INK)]
        for schedule, outcome, call, _ in COLUMNS:
            r = rows[schedule, index, 'ring', level]
            topology = 'outer_plus_nested' if r[call] == 'True' else 'outer_only'
            with np.load(V.RUN/'cases'/schedule/r['case']/topology/'prediction.npz', allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
            panels.append((image, WORDS[r[outcome]], GOOD if r[outcome] == 'found' else BAD))
        for j, (image, text, colour) in enumerate(panels):
            ax = axes[i, j]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=.9, linestyles='--')
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, 1.025, text, transform=ax.transAxes, fontsize=8.8, color=colour, va='bottom', fontweight='bold' if colour != INK else 'normal')
            if i == 0:
                ax.set_title('Ring, truth' if j == 0 else COLUMNS[j-1][3], loc='left', fontsize=10.2, fontweight='bold', color=INK, pad=20)
    bar = fig.colorbar(shown, cax=fig.add_axes([.05, .55/height, .94, .1/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    counts = {s: summary['primary'][s][str(level)]['scenes_succeeding'] for s in ('original', 'moves33')}
    name = 'clean rows' if level == 0 else '5% noise'
    fig.text(.05, 1-.38/height, f'Blind validation on five fresh rings, {name}', fontsize=13, fontweight='bold', color=INK)
    fig.text(.05, 1-.68/height, f'Scenes succeeding: original {counts["original"]} of 5, revised {counts["moves33"]} of 5. Every filled copy was kept solid by every '
             'schedule. Dashes: the ring\'s air region. Relative permittivity, one scale.', fontsize=9, color=MUTED)
    fig.text(.05, .12/height, f'SingleTX-EISP MNIST test scenes, transmitter 0. Maps and calls frozen at {summary["freeze_commit"][:9]} before the cohort was opened. '
             'The two right columns are the secondary mesh diagnostic. Five paired scenes; not a rate.', fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=130, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    parser.add_argument('--noise-level', type=float, default=0.)
    args = parser.parse_args()
    draw(args.figure, args.noise_level)
