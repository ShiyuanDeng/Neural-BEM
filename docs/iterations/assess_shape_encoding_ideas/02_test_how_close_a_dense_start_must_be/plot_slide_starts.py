"""Slide version of figures/starts_and_ends.png: three start kinds on all nine cases, 16:9.

Reads the saved fit records of 19 December 2026 through the driver's own reading rules
(check_truth_band_starts.summarize). No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_encoding_ideas/02_test_how_close_a_dense_start_must_be/plot_slide_starts.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from bem_inverse.io import curve_record, read  # noqa: E402
from experiments.comparison import check_truth_band_starts as T  # noqa: E402
from experiments.comparison.report_truth_band_starts import (  # noqa: E402
    BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE, outline)

HERE = Path(__file__).resolve().parent
OUTPUT = HERE/'figures/slide_starts_and_ends.png'
AMBER = '#eda100'
NAMES = dict(kite='kite', peanut='peanut', star='star', asymmetric='asymmetric', c_shape='C-shape', hook='hook',
             cross='cross', cog='cog', aphex_twin='Aphex Twin')
ROWS = (('disc', 'Disc start', 'true area, centre and contrast'),
        ('band4', 'Band-4 outline start', "the truth's Fourier cut at band 4, given the true area and centre"),
        ('truth', 'Truth start', 'entering at the full catalog'))
COLOUR = dict(recovers=GREEN, holds=GREEN, misses=ORANGE)


def percent(value):
    return f'{100*value:.1f}%'


def main():
    folder = T.OUT/'2026-12-19'
    summary = T.summarize(folder)
    arms = {(r['case'].split('__')[0], r['arm']): r for r in summary['arms']}
    count = {arm: sum(arms[s, arm]['reading'] in ('recovers', 'holds') for s in T.SCENES if (s, arm) in arms)
             for arm in ('disc', 'truth')}
    outlines = [s for s in T.SCENES if arms[s, 'band4'].get('pointer') is None
                or not (arms[s, arms[s, 'band4']['pointer']]['is_truth'] or arms[s, arms[s, 'band4']['pointer']]['is_disc'])]
    outline_wins = sum(arms[s, 'band4']['reading'] == 'recovers' for s in outlines)
    held = [r for r in summary['arms'] if r['kind'] in ('fit', 'pointer') and r['is_truth'] and r['reading'] != 'not run'
            and r.get('pointer') is None]
    held_ok = sum(r['reading'] == 'holds' for r in held)
    details = {'disc': f'Recovers {count["disc"]} of 9 (kite). The benchmark\'s centred 65 mm circle misses all nine.',
               'band4': f'Recovers {outline_wins} of the {len(outlines)} cases that have one. '
                        'On kite and peanut the cut is the truth itself; on cog it is a disc.',
               'truth': f'Holds {count["truth"]} of 9 at 0.000%. Entering earlier holds too: '
                        f'{held_ok} of {len(held)} truth starts over every entry point.'}

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)
    size, gap, left = 1.1, .3, .465                                 # inches
    row_tops = (1.32, 3.42, 5.26)                                     # inches from the top: each row's heading
    panel_tops = (1.99, 3.83, 5.67)
    renderer = fig.canvas.get_renderer()

    def at(x, y_from_top):
        return x/width, 1-y_from_top/height

    fig.text(*at(left, .38), 'At contrast 13.3 the fit holds the truth; a disc start is too far',
             fontsize=19, fontweight='bold', color=INK, va='top')
    fig.text(*at(left, .86), 'Clean TG-002 data, 19 frequencies; the nine cases the default fit misses from its centred start.',
             fontsize=10.5, color=MUTED, va='top')
    tag_w = 3.25
    fig.patches.append(FancyBboxPatch(at(width-left-tag_w, 1.2), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none',
                                      transform=fig.transFigure))
    fig.text(*at(width-left-tag_w/2, 1.04), 'DIAGNOSTIC · starts read from the truth', fontsize=9.5, fontweight='bold',
             color=INK, ha='center', va='center')

    truths = {s: outline(curve_record(T.truth_curve(s))) for s in T.SCENES}
    for r, (arm, title, kind) in enumerate(ROWS):
        top = row_tops[r]
        heading = fig.text(*at(left, top), title, fontsize=12.5, fontweight='bold', color=INK, va='baseline')
        end = heading.get_window_extent(renderer).x1/fig.dpi
        fig.text(*at(end+.14, top), kind, fontsize=10, color=MUTED, va='baseline')
        fig.text(*at(left, top+.26), details[arm], fontsize=10, color=INK, va='baseline')
        panel_top = panel_tops[r]
        for c, scene in enumerate(T.SCENES):
            x = left+c*(size+gap)
            ax = fig.add_axes([x/width, 1-(panel_top+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            truth = truths[scene]
            centre = (truth.real.min()+truth.real.max())/2+1j*(truth.imag.min()+truth.imag.max())/2
            half = .88*max(np.ptp(truth.real), np.ptp(truth.imag))
            ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half*1.06, centre.imag+half*.94)
            ax.set_aspect('equal')
            if r == 0:
                ax.set_title(NAMES[scene], loc='left', fontsize=10, fontweight='bold', color=INK, pad=5)
            ax.plot(truth.real, truth.imag, color=MUTED, lw=1., ls=(0, (3, 2)), zorder=3)
            row = arms[scene, arm]
            pointer = arms[scene, row['pointer']] if row.get('pointer') else None
            if arm == 'band4' and pointer is not None and (pointer['is_truth'] or pointer['is_disc']):
                ax.text(.5, .06, 'cut = the truth' if pointer['is_truth'] else 'cut = a disc', transform=ax.transAxes,
                        ha='center', fontsize=8.5, color=MUTED)
                continue
            saved = read(folder/f'{(pointer or row)["case"]}__{(pointer or row)["arm"]}.json')
            start, end = outline(saved['start']['curve']), outline(saved['final_curve'])
            if not row['is_truth']:
                ax.plot(start.real, start.imag, color=BLUE, lw=1.1, zorder=2)
            ax.plot(end.real, end.imag, color=COLOUR.get(row['reading'], MUTED), lw=2.2, zorder=4,
                    solid_joinstyle='round')
            ax.text(.04, .96, row['reading'], transform=ax.transAxes, va='top', fontsize=8.5, fontweight='bold',
                    color=INK)
            ax.text(.04, .04, f'{percent(row["start_error"])} → {percent(row["end_error"])}', transform=ax.transAxes,
                    va='bottom', fontsize=8, color=MUTED)

    fig.legend(handles=[Line2D([], [], color=MUTED, lw=1., ls=(0, (3, 2)), label='truth'),
                        Line2D([], [], color=BLUE, lw=1.1, label='start'),
                        Line2D([], [], color=GREEN, lw=2.2, label='end: within 5% area error'),
                        Line2D([], [], color=ORANGE, lw=2.2, label='end: a miss'),
                        Line2D([], [], color=MUTED, lw=2.2, label='end: not finished')],
               loc='center left', ncol=5, frameon=False, fontsize=9.5, labelcolor=INK,
               bbox_to_anchor=at(left-.1, 7.06), handlelength=2.2, columnspacing=1.6)
    fig.text(*at(width-left, 7.06), 'In each panel: start → end area error against the truth', fontsize=9.5, color=MUTED,
             ha='right', va='center')
    fig.text(*at(left, 7.3), 'Drawn from activity 02\'s saved fit records (19 December 2026), read by its fixed rules; no new '
             'fits. Every start has the true area, centre and contrast 13.3. Outlines leaving a panel are cut at its frame.',
             fontsize=8, color=MUTED, va='top')
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    print(f'   disc {count["disc"]}/9, band 4 {outline_wins}/{len(outlines)} ({", ".join(outlines)}), '
          f'truth {count["truth"]}/9, truth starts held {held_ok}/{len(held)}')


if __name__ == '__main__':
    main()
