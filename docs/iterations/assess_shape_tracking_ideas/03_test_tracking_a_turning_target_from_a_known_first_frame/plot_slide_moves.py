"""Slide of activity 03 Part A: the exact outline moved by one known step, start -> end, beside the cold centred fit.

Reads the Part A records (start_area_error, area_error), the saved zero-move anchors as Part A defines them
(start and end 0), the 19 November default cold fits at contrast 13.3, and the TG-002 truth outlines. The cold
column's start is the centred circle scored against the truth geometrically. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/03_test_tracking_a_turning_target_from_a_known_first_frame/plot_slide_moves.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from bem_inverse.io import curve_record  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.benchmark import scenes as S  # noqa: E402
from experiments.comparison import check_truth_band_starts as T  # noqa: E402
from experiments.comparison.report_truth_band_starts import GREEN, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402

HERE = Path(__file__).resolve().parent
OUTPUT = HERE/'figures/slide_moves.png'
MOVES = campaign.ROOT/'results/bem/turning_target/2026-12-20/moves'
COLD = campaign.ROOT/'results/bem/stage_scheduling/2026-11-19/clean_tg002/warmup'
CASES = ('kite', 'peanut', 'star', 'asymmetric', 'c_shape', 'hook', 'cross', 'cog', 'aphex_twin')
SHIFTS, TURNS = ('shift-1', 'shift-2', 'shift-4', 'shift-8'), ('turn-5', 'turn-15', 'turn-45')
LINE = .05
AMBER = '#eda100'
FILL = dict(held='#e9e8e3', corrected='#cfeee1', miss='#fbd9c8', cold='#fbd9c8')


def reading(start, end):
    """The plan's labels: within 5% at the end is held if the start already was, corrected otherwise."""
    if end > LINE:
        return 'miss'
    return 'held' if start <= LINE else 'corrected'


def percent(value):
    return f'{100*value:.0f}' if value >= .995 else f'{100*value:.1f}'


def main():
    records = {}
    for case in CASES:
        for arm in SHIFTS+TURNS:
            record = json.loads((MOVES/case/arm/'record.json').read_text())
            assert record['usable'] and record['entry'] == 'full', (case, arm)
            records[case, arm] = (record['start_area_error'], record['area_error'], record['outcome'])
    disc = S.start_fixture()
    cold = {}
    for case in CASES:
        saved = json.loads((COLD/f'{case}__c13.3.json').read_text())
        start = T.area_score(curve_record(disc), T.curve_region(T.truth_curve(case)))
        cold[case] = (start, float(saved['area_error']), saved['outcome'])
    circle = json.loads((COLD/'circle__c13.3.json').read_text())

    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), 'A known shape moved 8 mm comes back in 9 of 9; turned 15°, in 7 of 9. A centred start: 1 of 10',
             fontsize=16.5, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .74), 'Each start is the exact outline at the true contrast 13.3, only moved: pose error only.',
             fontsize=10.5, fontweight='bold', color=INK, va='top')
    fig.text(*at(.45, .97), 'Clean TG-002 data; our default fit, contrast recovered. Each cell: area error of the start → of the fit, in %.',
             fontsize=10.5, color=MUTED, va='top')
    tag_w = 3.05
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.17), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.01), 'REVIEWED · fixes being applied', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    # The grid: a saved anchor, four shifts, three turns, then the cold centred fit.
    columns = [('anchor', '0\n(saved)')] + [(a, f'{a.split("-")[1]} mm') for a in SHIFTS] + \
              [(a, f'{a.split("-")[1]}°') for a in TURNS] + [('cold', 'centred\ncircle')]
    left, cell_w, gap_x = 2.05, 1.12, .07
    xs = [left+k*(cell_w+gap_x)+(.18 if k >= 5 else 0)+(.18 if k >= 8 else 0) for k in range(len(columns))]
    top, row_h, gap_y = 2.32, .43, .04
    groups = (('Start moved along x', 1, 4), ('Start turned clockwise', 5, 7), ('Cold, 19 Nov.', 8, 8))
    for text, first, last in groups:
        x0, x1 = xs[first], xs[last]+cell_w
        fig.text(*at((x0+x1)/2, top-.62), text, fontsize=10, fontweight='bold', color=INK, ha='center', va='baseline')
        fig.add_artist(plt.Line2D([x0/width, x1/width], [1-(top-.56)/height]*2, color=SPINE, lw=1., transform=fig.transFigure))
    for (key, label), x0 in zip(columns, xs):
        fig.text(*at(x0+cell_w/2, top-.1), label, fontsize=9.5, color=INK if key != 'anchor' else MUTED, ha='center',
                 va='bottom', linespacing=1.1)

    every = [50.*values(T.truth_curve(case).coefficients, 512) for case in CASES]
    half = .55*max(max(np.ptp(z.real), np.ptp(z.imag)) for z in every)
    counts = {key: 0 for key, _ in columns}
    for r, case in enumerate(CASES):
        y0 = top+r*(row_h+gap_y)
        z = every[r]
        centre = (z.real.max()+z.real.min())/2+1j*(z.imag.max()+z.imag.min())/2
        ax = fig.add_axes([.45/width, 1-(y0+row_h)/height, row_h/width, row_h/height])
        ax.fill(z.real, z.imag, color='#9cc3ee', lw=0)
        ax.plot(np.r_[z.real, z.real[:1]], np.r_[z.imag, z.imag[:1]], color=INK, lw=.8)
        ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
        ax.set_aspect('equal'), ax.set_axis_off()
        fig.text(*at(.45+row_h+.1, y0+row_h/2), case.replace('_', ' '), fontsize=10.5, color=INK, va='center')
        for (key, _), x0 in zip(columns, xs):
            if key == 'anchor':
                start, end, outcome = 0., 0., None
            elif key == 'cold':
                start, end, outcome = cold[case]
            else:
                start, end, outcome = records[case, key]
            kind = 'cold' if key == 'cold' and end > LINE else reading(start, end)
            counts[key] += end <= LINE
            fig.patches.append(Rectangle(at(x0, y0+row_h), cell_w/width, row_h/height, fc=FILL[kind], ec='none',
                                         transform=fig.transFigure))
            muted = key == 'anchor'
            fig.text(*at(x0+cell_w/2, y0+.165), f'{percent(start)} → {percent(end)}', fontsize=9.3, ha='center', va='center',
                     color=MUTED if muted else INK, fontweight='bold' if kind == 'corrected' else 'normal')
            note = {'held': 'held', 'corrected': 'corrected', 'miss': 'miss', 'cold': 'miss'}[kind]
            if case == 'cog' and key == 'turn-45':
                note = 'held: symmetric'
            if outcome == 'TRIAL_WALL_LIMIT':
                note += ' · wall'
            fig.text(*at(x0+cell_w/2, y0+.33), note, fontsize=7.3, ha='center', va='center',
                     color=GREEN if kind == 'corrected' else (ORANGE if kind in ('miss', 'cold') else MUTED))

    y_count = top+len(CASES)*(row_h+gap_y)+.08
    fig.text(*at(.45, y_count+.12), 'within 5% at the end', fontsize=9.5, fontweight='bold', color=INK, va='center')
    for (key, _), x0 in zip(columns, xs):
        fig.text(*at(x0+cell_w/2, y_count+.12), f'{counts[key]} of {len(CASES)}', fontsize=10, fontweight='bold',
                 color=MUTED if key == 'anchor' else INK, ha='center', va='center')

    # The legend of the three readings, top left under the subtitle.
    x0 = .45
    for kind, text in (('corrected', 'corrected: start above 5%, end within'), ('held', 'held: start already within 5%'),
                       ('miss', 'miss: end above 5%   · wall: stopped at the 120 s limit')):
        fig.patches.append(Rectangle(at(x0, 1.45), .26/width, .17/height, fc=FILL[kind], ec='none', transform=fig.transFigure))
        fig.text(*at(x0+.33, 1.365), text, fontsize=8.8, color=INK, va='center')
        x0 += .33+.075*len(text)+.35

    fig.text(*at(.45, 6.93), 'The moved starts enter the full catalog: all 19 frequencies, stored band 192; the centred start knows '
             'neither shape nor contrast. One move in one direction per cell; tested steps, not a limit.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.1), f'Cog turned 45° is its own outline, so it holds by symmetry. The cold column is the saved default fit '
             f'from the centred 65 mm circle; its 1 of 10 is the circle case (end area error {circle["area_error"]:.0e}), not in Part A.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.27), 'Drawn from activity 03 Part A records (20 December 2026) and the 19 November cold records; '
             'no new fits. Area error: missing plus excess area over true area, no alignment.', fontsize=8, color=MUTED, va='top')
    fig.savefig(OUTPUT, dpi=200, facecolor=SURFACE)
    print(OUTPUT)
    print('   within 5%:', ', '.join(f'{key} {counts[key]}' for key, _ in columns))


if __name__ == '__main__':
    main()
