"""One slide per Part B case of activity 03: the three arms frame by frame, and the area error per frame.

Reads the sequence records (start and end area error, the returned curve, the start curve), the frame truths
the run wrote, and the sealed TG-002 truth for frame 0. No solver, no fit.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/03_test_tracking_a_turning_target_from_a_known_first_frame/plot_slide_sequence.py asymmetric
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from bem_inverse.io import curve_from  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.comparison import check_truth_band_starts as T  # noqa: E402
from experiments.comparison.report_truth_band_starts import BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402
from experiments.comparison.track_turning_target import ANGLES  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = campaign.ROOT/'results/bem/turning_target/2026-12-20'
AMBER = '#eda100'
LINE, FLOOR = .05, 1e-4                                   # the 5% line; errors below 0.01% drawn at 0.01%
ARMS = (('previous', 'Previous fit', 'carry the last answer', BLUE),
        ('known_turn', 'Known turn', 'control: the last\nanswer turned\nexactly', GREEN),
        ('cold', 'Cold fit', 'centred circle,\nevery frame', ORANGE))
TITLES = dict(
    asymmetric='Asymmetric: the last fit tracks steps of up to 15° within 0.11%; the 45° step returns no usable state',
    hook='Hook: the last fit tracks steps of up to 15° below 0.03%; at the 45° step it misses, ending 38% off',
)


def mm(curve_or_record, count=1024):
    curve = curve_from(curve_or_record) if isinstance(curve_or_record, dict) else curve_or_record
    z = 1e3*campaign.S.LENGTH*values(curve.coefficients, count)
    return np.r_[z, z[:1]]


def percent(value):
    if value is None:
        return '–'
    return f'{100*value:.0f}' if value >= .995 else (f'{100*value:.1f}' if value >= .0005 else f'{100*value:.2f}')


def load(case):
    truths, rows = [], []
    for frame in range(len(ANGLES)):
        truth = T.truth_curve(case) if frame == 0 else curve_from(json.loads((RUN/'frames'/case/str(frame)/'truth.json').read_text()))
        truths.append(truth)
        rows.append({arm: json.loads((RUN/'sequence'/case/str(frame)/arm/'record.json').read_text()) for arm, *_ in ARMS})
    return truths, rows


def main(case):
    truths, rows = load(case)
    frames = len(ANGLES)
    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), TITLES[case], fontsize=15, fontweight='bold', color=INK, va='top')
    cold_ends = [rows[f]['cold']['area_error'] for f in range(frames)]
    fig.text(*at(.45, .8), f'Clean data at contrast 13.3, turned about its centroid: frames at {", ".join(f"{a}°" for a in ANGLES)}. '
             f'Frame 0 is given. The cold fit misses every frame ({100*min(cold_ends):.0f} to {100*max(cold_ends):.0f}%).',
             fontsize=10.5, color=MUTED, va='top')
    tag_w = 3.05
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.42), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    fig.text(*at(width-.45-tag_w/2, 1.26), 'PRELIMINARY · not yet reviewed', fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    # Filmstrip: one row per arm, one column per frame, common physical limits.
    every = np.concatenate([mm(t) for t in truths] + [mm(rows[f][a]['final_curve']) for f in range(frames) for a, *_ in ARMS
                                                      if rows[f][a].get('final_curve')])
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))
    size, gap, left, top, row_gap = 1.12, .12, 2.0, 1.95, .4
    for f in range(frames):
        x0 = left+f*(size+gap)
        step = '' if f == 0 else f'  (+{ANGLES[f]-ANGLES[f-1]}°)'
        fig.text(*at(x0+size/2, top-.1), f'frame {f} · {ANGLES[f]}°', fontsize=9.5, fontweight='bold', color=INK, ha='center',
                 va='bottom')
        if step:
            fig.text(*at(x0+size/2, top-.29), step.strip(), fontsize=8.5, color=MUTED, ha='center', va='bottom')
    for r, (arm, name, role, colour) in enumerate(ARMS):
        y0 = top+r*(size+row_gap)
        fig.text(*at(.45, y0+.42), name, fontsize=11, fontweight='bold', color=colour, va='baseline')
        if arm == 'cold':
            contrasts = [rows[f]['cold']['contrast'] for f in range(frames)]
            role += f'\nends at contrast\n{min(contrasts):.2f} to {max(contrasts):.2f}\n(true 13.3)'
        fig.text(*at(.45, y0+.6), role, fontsize=8.5, color=MUTED, va='top',
                 linespacing=1.25)
        for f in range(frames):
            record = rows[f][arm]
            ax = fig.add_axes([(left+f*(size+gap))/width, 1-(y0+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            t = mm(truths[f])
            ax.plot(t.real, t.imag, color=INK, lw=1., ls=(0, (3.5, 2.2)), zorder=4)
            if record.get('final_curve'):
                z = mm(record['final_curve'])
                ax.plot(z.real, z.imag, color=colour, lw=1.7, zorder=3)
            elif record.get('start'):
                z = mm(record['start']['curve'])
                ax.plot(z.real, z.imag, color=colour, lw=1., alpha=.45, ls=(0, (1, 1.5)), zorder=3)
                ax.text(.5, .5, 'no usable\nstate', transform=ax.transAxes, ha='center', va='center', fontsize=8.5,
                        fontweight='bold', color=ORANGE, zorder=6, bbox=dict(fc=SURFACE, ec='none', pad=1.5, alpha=.85))
            ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
            ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            word = record['reading']
            end = record.get('area_error')
            text = 'given' if word == 'given' else f'{percent(record["start_area_error"])} → ' + ('–' if end is None else f'{percent(end)}%')
            good = word in ('held', 'corrected', 'given')
            ax.text(.5, -.05, text, transform=ax.transAxes, ha='center', va='top', fontsize=8.5,
                    color=INK if word != 'given' else MUTED, fontweight='bold' if word == 'corrected' else 'normal')
            if word != 'given':
                ax.text(.5, -.19, word, transform=ax.transAxes, ha='center', va='top', fontsize=7.5,
                        color=(GREEN if word == 'corrected' else MUTED) if good else ORANGE)

    # Area error per frame, log scale; values below 0.01% sit on the floor.
    gx, gw, gy, gh = 9.85, 3.0, 2.05, 3.55
    ax = fig.add_axes([gx/width, 1-(gy+gh)/height, gw/width, gh/height])
    ax.set_facecolor(SURFACE)
    fig.text(*at(gx-.1, top-.1), 'Area error per frame', fontsize=10.5, fontweight='bold', color=INK, va='bottom')
    for arm, name, _, colour in ARMS:
        ys = [rows[f][arm].get('area_error') for f in range(frames)]
        xs = [f for f in range(frames) if ys[f] is not None]
        drawn = [max(ys[f], FLOOR) for f in xs]
        ax.plot(xs, drawn, color=colour, lw=1.8, marker='o', ms=5, zorder=3, label=name)
        for f in range(frames):
            if rows[f][arm]['reading'] == 'given':
                ax.plot([f], [max(ys[f], FLOOR)], marker='o', ms=8, mfc=SURFACE, mec=colour, mew=1.6, zorder=4)
            if ys[f] is None:
                ax.plot([f], [9.], marker='x', ms=8, mew=2, color=colour, zorder=4, clip_on=False)
                ax.annotate('no usable state', (f, 9.), xytext=(-9, 0), textcoords='offset points', ha='right', va='center',
                            fontsize=7.5, color=colour)
    ax.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
    ax.text(-.3, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    ax.set_yscale('log'), ax.set_ylim(FLOOR*.6, 16.)
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.]), ax.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    ax.set_xlim(-.4, frames-.6), ax.set_xticks(range(frames)), ax.set_xticklabels([f'{a}°' for a in ANGLES])
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)
    ax.set_xlabel('frame angle', fontsize=9, color=MUTED)

    fig.legend(handles=[Line2D([], [], color=INK, lw=1., ls=(0, (3.5, 2.2)), label='truth')] +
               [Line2D([], [], color=c, lw=1.8, label=n) for _, n, _, c in ARMS] +
               [Line2D([], [], color=MUTED, lw=0, marker='o', mfc=SURFACE, mec=MUTED, label='given frame')],
               loc='upper left', bbox_to_anchor=at(gx-.6, gy+gh+.5), ncol=3, frameon=False, fontsize=8.5, labelcolor=INK,
               handlelength=2.)

    fig.text(*at(.45, 7.02), 'Each cell: area error of the start → of the fit. The previous fit starts from its last answer, not turned; '
             'the known turn starts from it turned exactly, so it only tests that an exact start stays exact.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.19), 'Frame 0: the truth is given to both tracking arms; the cold frame 0 is the saved 19 November fit. '
             'Later frames: fresh noiseless data from the benchmark generator, one turn sequence, one case.',
             fontsize=8, color=MUTED, va='top')
    unusable = any(not rows[f][arm].get('final_curve') for f in range(frames) for arm, *_ in ARMS)
    fig.text(*at(.45, 7.36), 'Drawn from activity 03 Part B records (20 December 2026); no new fits. Area error: missing plus excess '
             'area over true area, no alignment.' + (' Faint dotted outline: the start, where no usable state was returned.'
                                                     if unusable else ''),
             fontsize=8, color=MUTED, va='top')
    output = HERE/f'figures/slide_sequence_{case}.png'
    fig.savefig(output, dpi=200, facecolor=SURFACE)
    print(output)
    for arm, *_ in ARMS:
        print(f'   {arm:10s}', '  '.join(f'{percent(rows[f][arm]["start_area_error"])}->{percent(rows[f][arm].get("area_error"))}'
                                         f' {rows[f][arm]["reading"]}' for f in range(frames)))


if __name__ == '__main__':
    main(sys.argv[1])
