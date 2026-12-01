"""Report figure of the ring diagnostic: each input's truth and its two fitted topologies, one colour scale. No solves."""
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
import ring_diagnostic as D  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
ROWS = ((D.RING, 'The released ring'), (D.CONTROL, 'Its filled copy'))
COLUMNS = (('outer_only', 'Outer boundary only'), ('outer_plus_nested', 'Outer plus one nested interface'))


def note(case, s):
    r = s['truth_level']
    if case == D.RING:
        hole = (f'hole seen: {r["overlap_pixels"]} of {s["true_level_hole_pixels"]} pixels shared' if r['hole_seen'] else 'no hole at the right place')
        values = f'air {s["mean_permittivity_in_true_hole"]:.2f}, wall {s["mean_permittivity_in_true_wall"]:.2f}'
    else:
        count = len(r['false_holes'])
        hole = f'{count} false hole'+'s'*(count != 1) if count else 'no false hole'
        values = f'filled region {s["mean_permittivity_in_filled_region"]:.2f}, wall {s["mean_permittivity_in_true_wall"]:.2f}'
    return f'{hole}\n{values}\nheld-back misfit {s["replay_misfit"]["tx0_held_back"]:.2f}; error {s["contrast_error"]:.2f}'


def draw(figure):
    summary = json.loads((D.RUN/'scores/summary.json').read_text())
    freeze = json.loads((D.RUN/'freeze.json').read_text())
    files = {(e['case'], e['topology']): e for e in freeze['entries']}
    archive = D.RR.load_archive()
    truth = np.asarray(archive['data']['epsilon_gt'][D.SCENE], float)
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    control, hole, strong, value = D.fill_hole(truth)
    air = D.RR.ring(truth)['hole']
    truths = {D.RING: (truth, f'air 1.00, wall {truth[strong].mean():.2f}'), D.CONTROL: (control, f'hole filled at {value:.2f}')}
    fig, axes = plt.subplots(2, 3, figsize=(12.6, 9.9), facecolor=SURFACE)
    fig.subplots_adjust(left=.07, right=.985, top=.83, bottom=.15, hspace=.5, wspace=.12)
    for i, (case, name) in enumerate(ROWS):
        panels = [(truths[case][0], name, truths[case][1]+'\ntruth, metres')]
        for topology, title in COLUMNS:
            entry, image = files[case, topology], np.ones_like(truth)
            if entry['valid']:
                with np.load(D.RUN/entry['file'], allow_pickle=False) as z:
                    image = np.asarray(z['relative_permittivity'], float)
            panels.append((image, title if i == 0 else '', note(case, summary['maps'][case][topology])))
        for j, (image, title, text) in enumerate(panels):
            ax = axes[i, j]
            shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
            ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=1.1, linestyles='--')
            if j:
                ax.contour(x, y, strong.astype(float), levels=[.5], colors=ORANGE, linewidths=.7, linestyles=':')
            ax.set_xticks([-1, 0, 1] if i else [])
            ax.set_yticks([-1, 0, 1] if j == 0 else [])
            ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
            for side in ax.spines.values():
                side.set_color(SPINE)
            if title:
                ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', color=INK, pad=46 if j else 32)
            ax.text(0, 1.03, text, transform=ax.transAxes, fontsize=8.5, color=MUTED, va='bottom', linespacing=1.25)
    bar = fig.colorbar(shown, cax=fig.add_axes([.07, .085, .915, .014]), orientation='horizontal')
    bar.set_label('Relative permittivity, one scale for all maps', color=MUTED, fontsize=9)
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    change = summary['sensitivity_of_fields_to_filling']['tx0_all']
    fig.text(.07, .962, 'Two supplied topologies on the ring and on its filled copy', fontsize=13, fontweight='bold', color=INK)
    fig.text(.07, .935, f'MNIST test scene {D.SCENE}, transmitter 0, clean rows. Filling the hole changes the row by {100*change:.0f}%. '
             'Dashes: the ring\'s air region. Dots: its wall at half peak.', fontsize=9, color=MUTED)
    fig.text(.07, .016, f'Diagnostic on an open scene, four fits, one run each; not blind and not a rate. Maps frozen at {summary["freeze_commit"][:9]} '
             'before scoring. Misfits replay each map with the release\'s pixel forward model.', fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
