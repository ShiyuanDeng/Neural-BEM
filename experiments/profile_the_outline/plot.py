"""Physical scale plots from the archived shapes. No fitting or field solves."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.ticker import MultipleLocator
import numpy as np
import shapely
from shapely.geometry.polygon import orient

from .run import read_case
from .score import S, samples, xy, NODES

DATA = Path('results/shape_uncertainty/2026-12-29_profile_the_outline')
FIGURES = Path('docs/iterations/quantify_shape_uncertainty/13_profile_the_outline/figures')
EXAMPLE = '#276C7D'
INK, TRUE, BAND, EDGE, MUTED = '#112E46', '#C53E18', '#91DBD1', '#2D9D99', '#445C70'
CASES = ['circle-2', 'circle-3', 'kite-2', 'kite-3']


def draw(ax, folder, case, result):
    saved, states, _, _ = read_case(folder/case)
    shape = case.split('-')[0]
    truth = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
    z = samples(1000*S.LENGTH*(np.asarray(truth['real'])+1j*np.asarray(truth['imag'])), 4096)
    curves = [xy(samples(1000*S.state(np.asarray(r['q'])).coefficients, NODES)) for r in states]
    polygons = [shapely.Polygon(c) for c in curves]
    region = shapely.union_all(polygons).difference(shapely.intersection_all(polygons))
    np.testing.assert_allclose(region.area/polygons[0].length, result['mean_width_mm'], rtol=1e-6)
    for part in shapely.get_parts(region):
        polygon = orient(part)
        rings = [polygon.exterior, *polygon.interiors]
        path = MplPath.make_compound_path(*(MplPath(np.array(r.coords)) for r in rings))
        ax.add_patch(PathPatch(path, fc=BAND, ec=EDGE, lw=.32))
    if result['widest_found']:
        for i in result['widest_found']['indices']:
            ax.plot(*np.vstack((curves[i], curves[i][0])).T, color=EXAMPLE, lw=.75)
    ax.plot(*np.vstack((curves[0], curves[0][0])).T, color=INK, lw=1.3)
    ax.plot(*xy(np.r_[z, z[0]]).T, color=TRUE, ls=(0, (4, 2)), lw=1.35)
    if not result['hit']:
        distance = shapely.distance(region, shapely.points(xy(z)))
        point = z[np.argmax(distance)]
        np.testing.assert_allclose(distance.max(), result['worst_mm'], atol=1.e-6)
        ax.plot(point.real, point.imag, 'o', mfc='none', mec=TRUE, mew=1.5, ms=9)
    x, y = (20, 10) if shape == 'circle' else (-35, 10)
    ax.set(xlim=(x-60, x+60), ylim=(y-60, y+60), aspect='equal')
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_major_locator(MultipleLocator(25))
    ax.set_axisbelow(True)
    ax.grid(color='#E5ECEF', lw=.55)
    ax.tick_params(length=0, pad=4, colors=MUTED, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color('#D6E2E5')
    ax.set_title(f"{shape.title()}  /  Draw {case[-1]}", loc='left', fontsize=11,
                 color=INK, fontweight='bold', pad=8)
    ax.set_title(f"{result['covered']:,} of 4,096 inside", loc='right', fontsize=9,
                 color=MUTED, pad=8)


def main():
    FIGURES.mkdir(exist_ok=True)
    fig, axes = plt.subplots(4, 2, figsize=(10, 19.2))
    fig.subplots_adjust(top=.90, bottom=.034, left=.065, right=.967, hspace=.22, wspace=.17)
    fig.text(.055, .978, 'Which outlines fit three pairs of readings?', color=INK,
             fontsize=20, weight='bold')
    fig.text(.055, .959, 'The shaded region shows where passing shapes disagree. All axes are in mm at the same scale.',
             color=MUTED, fontsize=11)
    handles = [Patch(fc=BAND, label='Range found'), Line2D([], [], color=INK, label='Fit'),
               Line2D([], [], color=TRUE, ls='--', label='True outline'),
               Line2D([], [], color=EXAMPLE, lw=1, label='Two passing examples'),
               Line2D([], [], marker='o', color=TRUE, mfc='none', ls='', label='Largest miss')]
    fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(.045, .953), frameon=False,
               ncol=5, columnspacing=1.45, labelcolor=INK, fontsize=10)
    for col, (label, title) in enumerate([('ten', '10 degree starts'), ('zero', 'Zero-gap starts')]):
        folder = DATA/label
        scores = json.loads((folder/'scores.json').read_text())
        for row, case in enumerate(CASES):
            draw(axes[row, col], folder, case, scores[case]['combined'])
        fig.text(axes[0, col].get_position().x0, .922, title, fontsize=15, weight='bold', color=INK)
    fig.text(.055, .009, 'Counts refer to sampled points on the true outline. The width and bracket rules are applied separately.',
             fontsize=10, color=MUTED)
    fig.savefig(FIGURES/'profiles.png', dpi=180)


if __name__ == '__main__':
    main()
