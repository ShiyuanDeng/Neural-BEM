"""One slide per case of activity 06: both arms frame by frame under 1% noise, and the area error per frame.

Reads the sequence records of one noise draw, the frame truths of activity 03, and activity 03's clean
previous-fit records for the grey comparison trace. No solver, no fit. Frames not yet run are left blank.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/06_test_tracking_under_measurement_noise/plot_slide_sequence.py asymmetric 0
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
from experiments.comparison.track_turning_target import ANGLES as ALL_ANGLES  # noqa: E402

HERE = Path(__file__).resolve().parent
RUN = campaign.ROOT/'results/bem/turning_target_noise/2026-12-20'
CLEAN = campaign.ROOT/'results/bem/turning_target/2026-12-20'
ANGLES = ALL_ANGLES[:5]
AMBER, GREY = '#eda100', '#9a9a9a'
LINE, FLOOR = .05, 1e-4
ARMS = (('previous', 'Previous fit', 'carry the last\nanswer', BLUE),
        ('cold', 'Cold fit', 'centred circle,\nevery frame', ORANGE))


def mm(curve_or_record, count=1024):
    curve = curve_from(curve_or_record) if isinstance(curve_or_record, dict) else curve_or_record
    z = 1e3*campaign.S.LENGTH*values(curve.coefficients, count)
    return np.r_[z, z[:1]]


def percent(value):
    if value is None:
        return '–'
    return f'{100*value:.0f}' if value >= .995 else (f'{100*value:.1f}' if value >= .0005 else f'{100*value:.2f}')


def read(path):
    return json.loads(path.read_text()) if path.is_file() else None


def load(root, number, case):
    truths, rows, clean = [], [], []
    for frame in range(len(ANGLES)):
        truths.append(T.truth_curve(case) if frame == 0 else curve_from(read(CLEAN/'frames'/case/str(frame)/'truth.json')))
        rows.append({arm: read(root/f'd{number}'/'sequence'/case/str(frame)/arm/'record.json') for arm, *_ in ARMS})
        clean.append(read(CLEAN/'sequence'/case/str(frame)/'previous'/'record.json'))
    return truths, rows, clean


def title(case, rows, others=()):
    name = case.capitalize()
    moving = [rows[f]['previous'] for f in range(1, len(ANGLES))]
    both = moving + [o[f]['previous'] for o in others for f in range(1, len(ANGLES))]
    if others and all(r and r['reading'] in ('held', 'corrected') for r in both):
        ends = [100*r['area_error'] for r in both]
        return (f'{name} under 1% noise: the last fit tracks steps of up to 15°, ending at {min(ends):.2f} to '
                f'{max(ends):.2f}% in {1+len(others)} draws')
    if any(r is None for r in moving):
        return f'{name} under 1% noise: run in progress'
    bad = [f for f, r in enumerate(moving, 1) if r['reading'] not in ('held', 'corrected')]
    if not bad:
        worst = np.ceil(1e4*max(r['area_error'] for r in moving))/1e2      # percent, rounded up to 0.01
        return f'{name} under 1% noise: the last fit tracks steps of up to 15°, every frame within {worst:.2f}%'
    f = bad[0]
    end = rows[f]['previous'].get('area_error')
    what = 'returns no usable state' if end is None else f'misses at {percent(end)}%'
    return f'{name} under 1% noise: the last fit {what} at frame {f} ({ANGLES[f]}°, a {ANGLES[f]-ANGLES[f-1]}° step)'


def plot(root, number, case):
    root = Path(root)
    truths, rows, clean = load(root, number, case)
    frames = len(ANGLES)
    width, height = 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    complete = []
    for other in (d for d in (0, 1) if d != number):
        others = load(root, other, case)[1]
        if all(others[f][arm] for f in range(frames) for arm, *_ in ARMS):
            complete.append((other, others))
    fig.text(*at(.45, .36), title(case, rows, [o for _, o in complete]), fontsize=15, fontweight='bold', color=INK, va='top')
    realized = [v for f in range(frames) for r in rows[f].values() if r and r.get('realized_noise_relative')
                for v in r['realized_noise_relative']]
    level = f' (realised {100*min(realized):.2f} to {100*max(realized):.2f}% per frequency)' if realized else ''
    fig.text(*at(.45, .8), f'Activity 03\'s frames at contrast 13.3, with 1% complex Gaussian noise{level}. '
             f'Outlines: noise draw {number}. Frame 0 is given.', fontsize=10.5, color=MUTED, va='top')
    tag_w = 3.9
    fig.patches.append(FancyBboxPatch(at(width-.45-tag_w, 1.42), tag_w/width, .32/height,
                                      boxstyle='round,pad=0,rounding_size=0.01', fc=AMBER, ec='none', transform=fig.transFigure))
    tag = 'PRELIMINARY · REVIEWED · ' + (f'{1+len(complete)} noise draws' if complete else 'one noise draw')
    fig.text(*at(width-.45-tag_w/2, 1.26), tag, fontsize=9.5, fontweight='bold', color=INK,
             ha='center', va='center')

    curves = [mm(t) for t in truths] + [mm(rows[f][a]['final_curve']) for f in range(frames) for a, *_ in ARMS
                                         if rows[f][a] and rows[f][a].get('final_curve')]
    every = np.concatenate(curves)
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))
    size, gap, left, top, row_gap = 1.3, .14, 2.0, 2.05, .62
    for f in range(frames):
        x0 = left+f*(size+gap)
        fig.text(*at(x0+size/2, top-.1), f'frame {f} · {ANGLES[f]}°', fontsize=9.5, fontweight='bold', color=INK, ha='center',
                 va='bottom')
        if f:
            fig.text(*at(x0+size/2, top-.29), f'+{ANGLES[f]-ANGLES[f-1]}°', fontsize=8.5, color=MUTED, ha='center', va='bottom')
    for r, (arm, name, role, colour) in enumerate(ARMS):
        y0 = top+r*(size+row_gap)
        fig.text(*at(.45, y0+.42), name, fontsize=11, fontweight='bold', color=colour, va='baseline')
        contrasts = [rows[f][arm]['contrast'] for f in range(frames) if rows[f][arm] and rows[f][arm].get('contrast')]
        if arm == 'cold' and contrasts:
            role += f'\nends at contrast\n{min(contrasts):.2f} to {max(contrasts):.2f}\n(true 13.3)'
        fig.text(*at(.45, y0+.6), role, fontsize=8.5, color=MUTED, va='top', linespacing=1.25)
        for f in range(frames):
            record = rows[f][arm]
            ax = fig.add_axes([(left+f*(size+gap))/width, 1-(y0+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            t = mm(truths[f])
            ax.plot(t.real, t.imag, color=INK, lw=1., ls=(0, (3.5, 2.2)), zorder=4)
            ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
            ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            if record is None:
                ax.text(.5, -.05, 'not run yet', transform=ax.transAxes, ha='center', va='top', fontsize=8.5, color=MUTED)
                continue
            if record.get('final_curve'):
                z = mm(record['final_curve'])
                ax.plot(z.real, z.imag, color=colour, lw=1.7, zorder=3)
            elif record.get('start'):
                z = mm(record['start']['curve'])
                ax.plot(z.real, z.imag, color=colour, lw=1., alpha=.45, ls=(0, (1, 1.5)), zorder=3)
                ax.text(.5, .5, 'no usable\nstate', transform=ax.transAxes, ha='center', va='center', fontsize=8.5,
                        fontweight='bold', color=ORANGE, zorder=6, bbox=dict(fc=SURFACE, ec='none', pad=1.5, alpha=.85))
            word, end = record['reading'], record.get('area_error')
            text = 'given' if word == 'given' else f'{percent(record["start_area_error"])} → ' + ('–' if end is None else f'{percent(end)}%')
            good = word in ('held', 'corrected', 'given')
            ax.text(.5, -.05, text, transform=ax.transAxes, ha='center', va='top', fontsize=8.5,
                    color=INK if word != 'given' else MUTED, fontweight='bold' if word == 'corrected' else 'normal')
            if word != 'given':
                ax.text(.5, -.19, word, transform=ax.transAxes, ha='center', va='top', fontsize=7.5,
                        color=(GREEN if word == 'corrected' else MUTED) if good else ORANGE)

    gx, gw, gy, gh = 9.6, 3.25, 2.15, 3.2
    ax = fig.add_axes([gx/width, 1-(gy+gh)/height, gw/width, gh/height])
    ax.set_facecolor(SURFACE)
    fig.text(*at(gx-.1, top-.1), 'Area error per frame', fontsize=10.5, fontweight='bold', color=INK, va='bottom')
    traces = [(clean, 'previous', 'Previous, clean (03)', GREY, (0, (3, 2)))] + \
             [(rows, arm, f'{name.split()[0]}, noise draw {number}', colour, '-') for arm, name, _, colour in ARMS]
    for other, others in complete:
        traces.append((others, 'previous', f'Previous, noise draw {other}', '#8fb8ef', (0, (1, 1.2))))
    for source, arm, _, colour, style in traces:
        ys = [source[f][arm].get('area_error') if isinstance(source[f], dict) and arm in source[f] and source[f][arm]
              else (source[f].get('area_error') if source is clean and source[f] else None) for f in range(frames)]
        xs = [f for f in range(frames) if ys[f] is not None]
        ax.plot(xs, [max(ys[f], FLOOR) for f in xs], color=colour, lw=1.8, ls=style, marker='o', ms=4.5, zorder=3)
        for f in range(frames):
            record = source[f] if source is clean else source[f][arm]
            if record and record.get('reading') == 'given' and ys[f] is not None:
                ax.plot([f], [max(ys[f], FLOOR)], marker='o', ms=8, mfc=SURFACE, mec=colour, mew=1.6, zorder=4)
            if record and ys[f] is None and record.get('reading') in ('no usable state', 'unavailable'):
                ax.plot([f], [9.], marker='x', ms=8, mew=2, color=colour, zorder=4, clip_on=False)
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
               [Line2D([], [], color=c, lw=1.8, ls=s, label=n) for _, _, n, c, s in traces] +
               [Line2D([], [], color=MUTED, lw=0, marker='o', mfc=SURFACE, mec=MUTED, label='given frame')],
               loc='upper left', bbox_to_anchor=at(gx-.75, gy+gh+.5), ncol=2, frameon=False, fontsize=8.5, labelcolor=INK,
               handlelength=2.)

    fig.text(*at(.45, 6.66), 'Entry test changed after draw 0\'s first pass. As first coded, it read frame 2 as "no usable state" on both '
             'cases, so tracking did not hold, and the frames after it went unfitted.', fontsize=8, color=INK, va='top')
    fig.text(*at(.45, 6.83), 'It now allows the policy\'s band-64 noise crop at entry and nothing else (difference 0 in all 16 carried fits). '
             'Draw 0\'s frame 2 was rescored from its saved outline, with no refit.', fontsize=8, color=INK, va='top')
    fig.text(*at(.45, 7.02), 'Each cell: area error of the start → of the fit. The previous fit starts from its last answer, not turned. '
             'Every fit is told the noise level of each frequency and stops once its misfit reaches it.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.19), 'Frame 0: the truth is given to the previous fit; the cold fit is fitted on frame 0\'s noisy data. '
             'Later frames: activity 03\'s noiseless frames with fresh fixed noise; one turn sequence, one case.',
             fontsize=8, color=MUTED, va='top')
    fig.text(*at(.45, 7.36), 'Activity 06 records (20 December 2026). Area error: missing plus excess area over true area, '
             'no alignment. Grey dashed: the same arm on clean data, activity 03.', fontsize=8, color=MUTED, va='top')
    output = HERE/f'figures/slide_sequence_noisy_{case}_d{number}.png'
    output.parent.mkdir(exist_ok=True)
    fig.savefig(output, dpi=200, facecolor=SURFACE)
    plt.close(fig)
    print(output)
    for arm, *_ in ARMS:
        print(f'   {arm:10s}', '  '.join('–' if rows[f][arm] is None else
                                         f'{percent(rows[f][arm]["start_area_error"])}->{percent(rows[f][arm].get("area_error"))}'
                                         f' {rows[f][arm]["reading"]}' for f in range(frames)))
    return output


if __name__ == '__main__':
    plot(RUN, int(sys.argv[2]) if len(sys.argv) > 2 else 0, sys.argv[1])
