"""Report figure of the released ring: truth and the returned maps on one colour scale. No solves."""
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
import released_ring as R  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
TITLES = dict(bounded_raw='Fourier-boundary solver', modal_muller_slider='Modal Müller + slider')


def note(s):
    r = s['truth_level']
    hole = (f'hole seen: {r["overlap_pixels"]} of {s["true_level_hole_pixels"]} pixels shared' if r['hole_seen']
            else 'hole missed: one filled region' if s['map_max'] > 1. else 'empty map')
    return (f'{hole}\nair {s["mean_permittivity_in_true_hole"]:.2f}, wall {s["mean_permittivity_in_true_wall"]:.2f}; '
            f'error {s["contrast_error"]:.2f}')


def draw(figure):
    summary = json.loads((R.RUN/'scores/summary.json').read_text())
    freeze = json.loads((R.RUN/'freeze.json').read_text())
    archive = R.load_archive()
    truth = np.asarray(archive['data']['epsilon_gt'][summary['specimen']['index']], float)
    x, y = np.asarray(archive['data']['x_dom'], float), np.asarray(archive['data']['y_dom'], float)
    del archive
    air, strong = R.ring(truth)['hole'], R.wall(truth)
    first = next(iter(summary['maps'].values()))
    panels = [(truth, 'Truth', f'air 1.00, wall {first["truth_mean_permittivity_in_wall"]:.2f}\n'
               f'air region {first["true_air_pixels"]} pixels')]
    for entry in freeze['entries']:
        image = np.ones_like(truth)
        if entry['valid']:
            with np.load(R.RUN/entry['file'], allow_pickle=False) as z:
                image = np.asarray(z['relative_permittivity'], float)
        panels.append((image, TITLES.get(entry['arm'], entry['arm']), note(summary['maps'][entry['arm']])))
    high = max(2.5, max(float(p[0].max()) for p in panels))
    fig, axes = plt.subplots(1, len(panels), figsize=(4.3*len(panels), 5.9), facecolor=SURFACE)
    fig.subplots_adjust(left=.06, right=.985, top=.79, bottom=.25, wspace=.12)
    for j, (ax, (image, title, text)) in enumerate(zip(axes, panels)):
        shown = ax.imshow(image, cmap=RAMP, vmin=1., vmax=high, extent=(-1, 1, -1, 1), interpolation='nearest')
        ax.contour(x, y, air.astype(float), levels=[.5], colors=ORANGE, linewidths=1.1, linestyles='--')
        if j:
            ax.contour(x, y, strong.astype(float), levels=[.5], colors=ORANGE, linewidths=.7, linestyles=':')
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1] if j == 0 else [])
        ax.tick_params(colors=MUTED, labelsize=8, length=3, color=SPINE)
        for side in ax.spines.values():
            side.set_color(SPINE)
        ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', color=INK, pad=32)
        ax.text(0, 1.03, text, transform=ax.transAxes, fontsize=8.5, color=MUTED, va='bottom', linespacing=1.25)
    bar = fig.colorbar(shown, cax=fig.add_axes([.06, .15, .925, .018]), orientation='horizontal')
    bar.set_label('Relative permittivity, one scale for all maps', color=MUTED, fontsize=9)
    bar.ax.tick_params(colors=MUTED, labelsize=8)
    bar.outline.set_edgecolor(SPINE)
    specimen = summary['specimen']
    fig.text(.06, .945, 'One released ring, one transmitter', fontsize=13, fontweight='bold', color=INK)
    fig.text(.06, .9, f'SingleTX-EISP MNIST test scene {specimen["index"]}, a zero. Orange dashes: the true air region. '
             'Dots: the true wall at half its peak. Metres.', fontsize=9, color=MUTED)
    fig.text(.06, .025, f'Released clean row of transmitter 0 at (3, 0) m, 32 receivers, 0.4 GHz; material bounds 1 to 2.5. '
             f'Maps frozen at {summary["freeze_commit"][:9]} before the truth was opened. One scene, one run each; not a rate.',
             fontsize=8, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=150, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
