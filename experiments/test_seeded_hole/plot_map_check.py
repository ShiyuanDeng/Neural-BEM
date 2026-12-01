"""Report figure of activity 26, which stopped at the map check: the ten clean rings, truth beside the map. No solves."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from bem_inverse import RegionScene  # noqa: E402
from experiments.test_seeded_hole import seeded_hole as S  # noqa: E402

SURFACE, INK, MUTED, SPINE, ORANGE, BLUE, NEUTRAL = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#eb6834', '#2a78d6', '#efefef'
RAMP = LinearSegmentedColormap.from_list('blue', ['#0a1628', '#123a6b', '#2a78d6', '#9cc7f2', '#f2f8fe'])
SIGNED = LinearSegmentedColormap.from_list('signed', [ORANGE, NEUTRAL, BLUE])          # negative: an air disc lowers the misfit
LIMIT = 1.8


def draw(figure):
    seeds = json.loads((S.RUN/'seeds.json').read_text())['rows']
    check = json.loads((S.RUN/'map_check.json').read_text())
    rings = sorted(((s['scene'], case) for case, s in seeds.items() if s['object'] == 'ring' and s['noise_level'] == 0.))
    truths, grid_x, grid_y = S.truth_of([scene for scene, _ in rings])
    x, y = S.axes(grid_x, grid_y)
    half = (len(rings)+1)//2
    height = 2.75*half+2.0
    fig, axes = plt.subplots(half, 5, figsize=(12.4, height), facecolor=SURFACE, gridspec_kw=dict(width_ratios=[1, 1, .14, 1, 1]))
    fig.subplots_adjust(left=.02, right=.99, top=1-1.7/height, bottom=1.0/height, hspace=.34, wspace=.05)
    for row in axes:
        row[2].axis('off')
    for n, (scene, case) in enumerate(rings):
        i, block = n % half, 3*(n//half)
        s, t = seeds[case], truths[scene]
        air = t['air'].astype(float)
        ai, aj = np.nonzero(t['air'])
        mi, mj = s['minimum_pixel']
        distance = float(np.hypot(x[aj]-x[mj], y[ai]-y[mi]).min())
        inside = check['rows'][case]['minimum_in_true_air']
        with np.load(S.RUN/'maps'/f'{case}.npz', allow_pickle=False) as z:
            values = np.asarray(z['values'], float)
        solid = RegionScene.from_record(json.loads((S.SOURCE/'cases/original'/case/'outer_only/result.json').read_text())['scene'])
        outer = solid.interfaces[0].curve.values(256)
        truth_ax, map_ax = axes[i, block], axes[i, block+1]
        truth_ax.imshow(t['truth'], cmap=RAMP, vmin=1., vmax=2.5, extent=(-1, 1, -1, 1), interpolation='nearest')
        truth_ax.contour(x, y, air, levels=[.5], colors=ORANGE, linewidths=.9, linestyles='--')
        shown = map_ax.imshow(np.ma.masked_invalid(values), cmap=SIGNED, norm=TwoSlopeNorm(0., -LIMIT, LIMIT), extent=(-1, 1, -1, 1),
                              interpolation='nearest')
        map_ax.set_facecolor(SURFACE)
        map_ax.contour(x, y, air, levels=[.5], colors=INK, linewidths=.9, linestyles='--')
        map_ax.plot(np.append(outer.real, outer.real[0]), np.append(outer.imag, outer.imag[0]), color=MUTED, lw=1.1)
        cx, cy = s['seed']['centre_m']
        circle = s['seed']['radius_m']*np.exp(2j*np.pi*np.linspace(0, 1, 120))
        map_ax.plot(cx+circle.real, cy+circle.imag, color=INK, lw=1.4)
        map_ax.plot(x[mj], y[mi], marker='x', color=INK, ms=7, mew=1.8)
        map_ax.annotate('', xy=(.97, -.86), xytext=(.62, -.86), arrowprops=dict(arrowstyle='->', color=MUTED, lw=1.1))
        map_ax.text(.6, -.86, 'Tx', color=MUTED, fontsize=7.5, ha='right', va='center')
        for ax in (truth_ax, map_ax):
            ax.set_xlim(-1, 1)
            ax.set_ylim(-1, 1)
            ax.set_xticks([])
            ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
        truth_ax.text(0, 1.03, f'scene {scene}', transform=truth_ax.transAxes, fontsize=9, color=INK, va='bottom')
        words = 'minimum inside the air' if inside else f'minimum outside, {distance:.2f} m away'
        map_ax.text(0, 1.03, words, transform=map_ax.transAxes, fontsize=9, color=INK, va='bottom', fontweight='normal' if inside else 'bold')
        if i == 0:
            truth_ax.set_title('Ring, truth', loc='left', fontsize=10, fontweight='bold', color=INK, pad=18)
            map_ax.set_title('Map of the solid fit', loc='left', fontsize=10, fontweight='bold', color=INK, pad=18)
    bar = fig.colorbar(shown, cax=fig.add_axes([.52, .5/height, .46, .1/height]), orientation='horizontal')
    bar.ax.tick_params(colors=MUTED, labelsize=7.5)
    bar.outline.set_edgecolor(SPINE)
    bar.set_label('Change of squared training misfit per m² of air; orange: air there would lower the misfit', fontsize=7.8, color=MUTED)
    keys = [Line2D([], [], color=INK, ls='--', lw=.9, label='true air region (orange dashes on the truth)'),
            Line2D([], [], color=MUTED, lw=1.1, label='fitted outer curve of the solid'),
            Line2D([], [], color=INK, lw=0, marker='x', ms=7, mew=1.8, label="map's minimum"),
            Line2D([], [], color=INK, lw=1.4, label='seed circle, 0.10 m')]
    fig.legend(handles=keys, loc='lower left', bbox_to_anchor=(.02, .2/height), ncol=2, frameon=False, fontsize=7.8, labelcolor=INK)
    fig.text(.02, 1-.42/height, 'The map check stopped the seeded-hole test', fontsize=12.5, fontweight='bold', color=INK)
    fig.text(.02, 1-.75/height, f'Clean rings: the minimum lies in the true air region in {check["clean_rings"]-check["clean_misses"]} of {check["clean_rings"]}; '
             f'the plan stops at 3 misses. The transmitter (Tx) is at x = 3 m, to the right of every panel.', fontsize=8.6, color=MUTED)
    fig.text(.02, 1-.98/height, 'Activity 19 scenes, open and seen before. No fit was run. Map: one forward and one reciprocal solve of the saved outer-only fit.',
             fontsize=8.0, color=MUTED)
    figure.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure, dpi=120, facecolor=SURFACE)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, required=True)
    draw(parser.parse_args().figure)
