"""Report figure of the blind ring replication: per scene, the ring and its filled copy with the selected maps. No solves."""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import replication as P  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, GOOD, BAD = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#1baf7a', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
WORDS = dict(found='hole found', misplaced='hole misplaced', missed='hole missed', kept_solid='kept solid', false_hole='false hole')
HEADS = ('Ring, truth', 'Ring, clean row', 'Ring, 5% noise', 'Filled copy, truth', 'Copy, clean row', 'Copy, 5% noise')


def draw(figure):
    summary = json.loads((P.RUN/'scores/summary.json').read_text())
    freeze = json.loads((P.RUN/'freeze.json').read_text())
    files = {(e['case'], e['topology']): e for e in freeze['entries']}
    rows = {(r['scene'], r['object'], r['noise_level']): r for r in summary['observations']}
    archive = P.RR.load_archive()
    truths = {i: np.asarray(archive['data']['epsilon_gt'][i], float) for i in summary['chosen']}
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    fig, axes = plt.subplots(len(truths), 6, figsize=(15.6, 2.95*len(truths)+1.5), facecolor=SURFACE)
    fig.subplots_adjust(left=.05, right=.99, top=1-1.25/(2.95*len(truths)+1.5), bottom=.95/(2.95*len(truths)+1.5), hspace=.3, wspace=.06)
    for i, (index, truth) in enumerate(truths.items()):
        control = P.D.fill_hole(truth)[0]
        air = P.RR.ring(truth)['hole']
        panels = [(truth, f'scene {index}', INK)]
        for kind, reference in (('ring', None), ('copy', control)):
            if reference is not None:
                panels.append((reference, f'scene {index}, hole filled', INK))
            for level in (0., P.NOISE):
                r = rows[index, kind, level]
                entry, image = files[r['case'], 'outer_plus_nested' if r['call'] else 'outer_only'], np.ones_like(truth)
                if entry['valid']:
                    with np.load(P.RUN/entry['file'], allow_pickle=False) as z:
                        image = np.asarray(z['relative_permittivity'], float)
                good = r['outcome'] in ('found', 'kept_solid')
                value = (f'air {r["selected_air"]:.2f}' if kind == 'ring' else f'filled region {r["selected_filled_region"]:.2f}')
                panels.append((image, f'{WORDS[r["outcome"]]} · {value}', GOOD if good else BAD))
        for j, (image, text, colour) in enumerate(panels):
            ax = axes[i, j]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=.9, linestyles='--')
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            ax.text(0, 1.025, text, transform=ax.transAxes, fontsize=8.6, color=colour, va='bottom',
                    fontweight='bold' if colour != INK else 'normal')
            if i == 0:
                ax.set_title(HEADS[j], loc='left', fontsize=10.5, fontweight='bold', color=INK, pad=20)
    height = fig.get_figheight()
    bar = fig.colorbar(shown, cax=fig.add_axes([.05, .55/height, .94, .1/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    levels = summary['by_noise_level']
    fig.text(.05, 1-.38/height, 'Blind replication: five released zeros and their filled copies', fontsize=13, fontweight='bold', color=INK)
    fig.text(.05, 1-.68/height, f'Scenes succeeding, ring found and copy kept solid: {levels["0.0"]["scenes_succeeding"]} of 5 clean, '
             f'{levels[str(P.NOISE)]["scenes_succeeding"]} of 5 at 5% noise. Maps are the ones selected by the frozen cavity calls. '
             'Dashes: the ring\'s air region. Relative permittivity, one scale.', fontsize=9, color=MUTED)
    fig.text(.05, .12/height, f'SingleTX-EISP MNIST test scenes, transmitter 0. Identities were sealed until the maps and calls were frozen at '
             f'{summary["freeze_commit"][:9]}. Five paired scenes, one run per fit; not twenty independent specimens.', fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=140, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
