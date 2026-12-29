"""Overlay the old and added disagreement regions at equal physical scale."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as PlotPath
from matplotlib.ticker import MultipleLocator
from shapely.geometry.polygon import orient
import numpy as np
import shapely

from .run import OLD, OUT, S, polygon, read_case, region
from experiments.profile_the_outline.score import samples, xy

FIGURES = Path('docs/iterations/quantify_shape_uncertainty/15_expand_the_passing_range/figures')
INK, EXTRA, BASE, TRUE = '#142F46', '#FABF64', '#81D4C7', '#972B54'


def fill(ax, area, color):
    for part in shapely.get_parts(area):
        if part.area < 1.e-7:
            continue
        p = orient(part)
        path = PlotPath.make_compound_path(*(PlotPath(np.array(r.coords))
                                            for r in (p.exterior, *p.interiors)))
        ax.add_patch(PathPatch(path, fc=color, ec='none'))


def main():
    scores = json.loads((OUT/'scores.json').read_text())
    before = json.loads((OLD/'scores.json').read_text())
    fig, axes = plt.subplots(2, 2, figsize=(10, 11.5))
    fig.subplots_adjust(left=.065, right=.97, bottom=.055, top=.848, hspace=.25, wspace=.17)
    fig.text(.06, .957, 'What four more starts found', fontsize=21, color=INK, weight='bold')
    fig.text(.06, .925, 'Three zero-gap pairs. Shading shows where passing outlines disagree. All axes use mm.',
             fontsize=11, color=INK)
    handles = [Patch(fc=BASE, label='Earlier range'), Patch(fc=EXTRA, label='Added range'),
               Line2D([], [], color=INK, label='Saved fit'), Line2D([], [], color=TRUE, ls='--', label='Truth')]
    fig.legend(handles=handles, frameon=False, loc='upper left', bbox_to_anchor=(.05, .916),
               labelcolor=INK, ncol=4)
    for ax, key in zip(axes.flat, sorted(scores)):
        shape, draw = key.split('-')
        outer, inner, fit = region(key)
        old = [polygon(r['q']) for r in read_case(OLD/key)[1]]
        fill(ax, outer.difference(inner), EXTRA)
        fill(ax, shapely.union_all(old).difference(shapely.intersection_all(old)), BASE)
        z = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
        truth = samples(1000*S.LENGTH*(np.array(z['real'])+1j*np.array(z['imag'])), 4096)
        ax.plot(*fit.exterior.xy, color=INK, lw=1.25)
        ax.plot(*xy(np.r_[truth,truth[0]]).T, color=TRUE, ls='--', lw=1.3)
        x, y = (18, 12) if shape == 'circle' else (-35, 10)
        ax.set(xlim=(x-60,x+60), ylim=(y-60,y+60), aspect='equal')
        ax.set_axisbelow(True)
        ax.grid(color='#E5ECEF', lw=.55)
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_locator(MultipleLocator(25))
        ax.tick_params(length=0, colors=INK, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color('#D6E2E5')
        ax.set_title(f'{shape.title()}  /  Draw {draw}', loc='left', color=INK, fontsize=11, weight='bold', pad=9)
        counts = f"{before[key]['combined']['covered']:,} → {scores[key]['covered']:,} inside"
        ax.set_title(counts, loc='right', color=INK, fontsize=10, pad=9)
    fig.text(.06, .012, 'Counts refer to 4,096 true outline samples. Shading has no assigned confidence level.',
             color=INK, fontsize=10)
    FIGURES.mkdir(exist_ok=True)
    fig.savefig(FIGURES/'range.png', dpi=175)


if __name__ == '__main__':
    main()
