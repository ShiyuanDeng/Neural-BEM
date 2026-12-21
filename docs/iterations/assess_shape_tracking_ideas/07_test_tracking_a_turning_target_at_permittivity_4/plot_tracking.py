"""Figures of activity 07, per case and data set: the filmstrip of both arms, area error and seconds per frame,
and the area error against seconds inside every fit.

Reads the run's sequence records, frame truths and step traces. No solver, no fit. Frames not yet run are blank.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/07_test_tracking_a_turning_target_at_permittivity_4/plot_tracking.py RUN_DIR clean asymmetric
"""
import json
import sys
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from bem_inverse.continuation.geometry import values  # noqa: E402
from bem_inverse.io import curve_from  # noqa: E402
from experiments.benchmark import campaign  # noqa: E402
from experiments.comparison.report_truth_band_starts import BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402

HERE = Path(__file__).resolve().parent
ANGLES = (0, 5, 10, 25, 40, 85)
GIVEN = ('c_shape',)
LINE, FLOOR = .05, 1e-4
ARMS = (('previous', 'Last answer', 'carry the last\nreturned outline', BLUE),
        ('cold', 'Cold fit', 'centred circle,\nevery frame', ORANGE))
READINGS = ('held: start and end within 5% · corrected: start above 5%, end within 5% · missed: end above 5% '
            '(area error: missing plus extra area over true area, no alignment)')


def mm(record, count=1024):
    z = 1e3*campaign.S.LENGTH*values(curve_from(record).coefficients, count)
    return np.r_[z, z[:1]]


def percent(value):
    if value is None:
        return '–'
    return f'{100*value:.0f}' if value >= .995 else (f'{100*value:.1f}' if value >= .0005 else f'{100*value:.2f}')


def read(path):
    return json.loads(path.read_text()) if path.is_file() else None


def load(root, data_set, case):
    truths, rows = [], []
    sealed = campaign.ROOT/campaign.row(f'{case}__c4')['truth']
    for frame in range(len(ANGLES)):
        truths.append(read(sealed if frame == 0 else root/'frames'/case/str(frame)/'truth.json'))
        rows.append({arm: read(root/data_set/'sequence'/case/str(frame)/arm/'record.json') for arm, *_ in ARMS})
    return truths, rows


def noise_words(data_set):
    return 'clean data' if data_set == 'clean' else '1% noise, draw 0'


def title(case, data_set, rows):
    name = f'{case.replace("_", "-").capitalize()}, contrast 4, {noise_words(data_set)}'
    moving = [rows[f]['previous'] for f in range(1, len(ANGLES))]
    if any(r is None for r in moving) or rows[0]['previous'] is None:
        return f'{name}: run in progress'
    bad = [f for f, r in enumerate(moving, 1) if r['reading'] not in ('held', 'corrected')]
    if not bad:
        worst = np.ceil(1e4*max(r['area_error'] for r in moving))/1e2
        return f'{name}: the last answer tracks every step up to 45°, every frame within {worst:.2f}%'
    f = bad[0]
    end = rows[f]['previous'].get('area_error')
    what = 'has no usable state' if end is None else f'misses at {percent(end)}%'
    return f'{name}: the last answer {what} at frame {f} ({ANGLES[f]}°, a {ANGLES[f]-ANGLES[f-1]}° step)'


def cell_text(record):
    word, end = record['reading'], record.get('area_error')
    word = 'missed' if word == 'miss' else word
    if record.get('frame0') == 'given':
        return 'given', None
    if record.get('frame0') == 'fitted':
        return f'fitted · {percent(end)}%', 'the cold frame-0 fit'
    return f'{percent(record.get("start_area_error"))} → ' + ('–' if end is None else f'{percent(end)}%'), word


def first_try(root, data_set, case, frame, arm):
    """The first try of a slot that was run again on a free GPU (coordinator's decision, 21 December), or None."""
    return read(root/data_set/'sequence'/case/str(frame)/arm/'record_first_try.json')


def tags(root, data_set, case, frame, arm, record):
    """Small marks under a cell: a rerun, and a stop at the 120 s wall."""
    out = []
    if first_try(root, data_set, case, frame, arm) is not None:
        out.append('rerun, GPU alone' if record.get('attempt') else 'rerun slot, no fit')
    if record.get('outcome') == 'TRIAL_WALL_LIMIT':
        out.append('120 s wall')
    return '\n'.join(out)


def ending(record):
    end = record.get('area_error')
    if record.get('outcome') == 'missing predecessor' or record.get('reading') == 'unavailable':
        return 'unavailable'
    if end is None:
        return 'no usable state'
    word = 'missed' if record['reading'] == 'miss' else record['reading']
    return f'{word} at {percent(end)}%'


def rerun_note(root, data_set, case):
    """Lines naming each rerun of the last-answer arm: its first try and the rerun."""
    parts = []
    for frame in range(1, len(ANGLES)):
        first = first_try(root, data_set, case, frame, 'previous')
        again = read(root/data_set/'sequence'/case/str(frame)/'previous'/'record.json')
        if first is None or again is None:
            continue
        wall = ', at the 120 s wall' if again.get('outcome') == 'TRIAL_WALL_LIMIT' else ''
        parts.append(f'frame {frame} {ending(first)} at first, {ending(again)} on the rerun{wall}')
    if not parts:
        return []
    return textwrap.wrap('Last answer: reruns with the GPU alone replace first tries on a shared GPU (coordinator, '
                         '21 December): ' + '; '.join(parts) + '.', 190)


def first_within_units(root, record):
    """Work units at the fit's first accepted step within 5%, from its trace; None without a trace or a pass."""
    if not record.get('trace'):
        return None
    return next((r['work_units'] for r in read(root/record['trace'])['rows'] if r['area_error'] <= LINE), None)


def axes_style(ax):
    ax.set_facecolor(SURFACE)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)


def sequence_figure(root, data_set, case, truths, rows):
    frames, width, height = len(ANGLES), 13.333, 7.5
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), title(case, data_set, rows), fontsize=15, fontweight='bold', color=INK, va='top')
    frame0 = 'given to the last-answer arm' if case in GIVEN else 'fitted by the cold arm, then carried'
    fig.text(*at(.45, .8), f'TG-002 {case}__c4: the target turns counterclockwise about its area centroid. '
             f'Frame 0 is {frame0}.', fontsize=10.5, color=MUTED, va='top')
    shapes = [mm(t) for t in truths if t] + [mm(rows[f][a]['final_curve']) for f in range(frames) for a, *_ in ARMS
                                              if rows[f][a] and rows[f][a].get('final_curve')]
    every = np.concatenate(shapes)
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))
    size, gap, left, top, row_gap = 1.12, .12, 1.95, 1.75, .62
    for f in range(frames):
        x0 = left+f*(size+gap)
        fig.text(*at(x0+size/2, top-.1), f'frame {f} · {ANGLES[f]}°', fontsize=9, fontweight='bold', color=INK,
                 ha='center', va='bottom')
        if f:
            fig.text(*at(x0+size/2, top-.28), f'+{ANGLES[f]-ANGLES[f-1]}°', fontsize=8.5, color=MUTED, ha='center', va='bottom')
    for r, (arm, name, role, colour) in enumerate(ARMS):
        y0 = top+r*(size+row_gap)
        fig.text(*at(.45, y0+.32), name, fontsize=11, fontweight='bold', color=colour, va='baseline')
        fig.text(*at(.45, y0+.5), role, fontsize=8.5, color=MUTED, va='top', linespacing=1.25)
        for f in range(frames):
            record = rows[f][arm]
            ax = fig.add_axes([(left+f*(size+gap))/width, 1-(y0+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            if truths[f]:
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
            else:
                gone = 'unavailable' if record.get('reading') == 'unavailable' else 'no usable\nstate'
                ax.text(.5, .5, gone, transform=ax.transAxes, ha='center', va='center', fontsize=8.5,
                        fontweight='bold', color=ORANGE, zorder=6)
            text, word = cell_text(record)
            ax.text(.5, -.05, text, transform=ax.transAxes, ha='center', va='top', fontsize=8.5,
                    color=INK if word else MUTED, fontweight='bold' if word == 'corrected' else 'normal')
            if word:
                good = word in ('held', 'corrected')
                ax.text(.5, -.19, word, transform=ax.transAxes, ha='center', va='top', fontsize=7.5,
                        color=(GREEN if word == 'corrected' else MUTED) if good or ' ' in word else ORANGE)
            mark = tags(root, data_set, case, f, arm, record)
            if mark:
                ax.text(.5, -.31, mark, transform=ax.transAxes, ha='center', va='top', fontsize=6.8, color=ORANGE,
                        linespacing=1.1)

    gx, gw = 10.0, 2.95
    error_axes = fig.add_axes([gx/width, 1-(1.75+2.2)/height, gw/width, 2.2/height])
    seconds_axes = fig.add_axes([gx/width, 1-(4.55+1.55)/height, gw/width, 1.55/height])
    fig.text(*at(gx-.1, 1.65), 'Area error per frame', fontsize=10.5, fontweight='bold', color=INK, va='bottom')
    fig.text(*at(gx-.1, 4.45), 'Work per frame (work units)', fontsize=10.5, fontweight='bold', color=INK, va='bottom')
    for arm, _, _, colour in ARMS:
        ys = [rows[f][arm].get('area_error') if rows[f][arm] else None for f in range(frames)]
        xs = [f for f in range(frames) if ys[f] is not None]
        error_axes.plot(xs, [max(ys[f], FLOOR) for f in xs], color=colour, lw=1.8, marker='o', ms=4.5, zorder=3)
        for f in range(frames):
            record = rows[f][arm]
            if record and record.get('frame0') == 'given':
                error_axes.plot([f], [FLOOR], marker='o', ms=8, mfc=SURFACE, mec=colour, mew=1.6, zorder=4)
            if record and ys[f] is None and record.get('reading') in ('no usable state', 'unavailable'):
                error_axes.plot([f], [9.], marker='x', ms=8, mew=2, color=colour, zorder=4, clip_on=False)
        fits = [(f, rows[f][arm]) for f in range(frames) if rows[f][arm] and rows[f][arm].get('work_units') is not None
                and not rows[f][arm].get('frame0')]
        seconds_axes.plot([f for f, _ in fits], [r['work_units'] for _, r in fits], color=colour, lw=1.8, marker='o', ms=4.5)
        early = [(f, first_within_units(root, r)) for f, r in fits]
        early = [(f, u) for f, u in early if u is not None]
        seconds_axes.plot([f for f, _ in early], [u for _, u in early], color=colour, lw=0, marker='o', ms=6,
                          mfc=SURFACE, mec=colour, mew=1.4)
        shared = [(f, r['work_units']) for f, r in fits if r.get('gpu_shared')]
        seconds_axes.plot([f for f, _ in shared], [s for _, s in shared], lw=0, marker='s', ms=9, mfc='none', mec=MUTED)
    error_axes.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
    error_axes.text(-.3, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    error_axes.set_yscale('log'), error_axes.set_ylim(FLOOR*.6, 16.), error_axes.minorticks_off()
    error_axes.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.])
    error_axes.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    seconds_axes.set_ylim(bottom=0)
    seconds_axes.set_ylabel('units', fontsize=9, color=MUTED)
    for ax in (error_axes, seconds_axes):
        axes_style(ax)
        ax.set_xlim(-.4, frames-.6), ax.set_xticks(range(frames)), ax.set_xticklabels([f'{a}°' for a in ANGLES])
    seconds_axes.set_xlabel('frame angle', fontsize=9, color=MUTED)
    fig.legend(handles=[Line2D([], [], color=INK, lw=1., ls=(0, (3.5, 2.2)), label='truth')] +
               [Line2D([], [], color=c, lw=1.8, label=n) for _, n, _, c in ARMS] +
               [Line2D([], [], color=MUTED, lw=0, marker='o', ms=6, mfc=SURFACE, mec=MUTED, label='first within 5%'),
                Line2D([], [], color=MUTED, lw=0, marker='s', ms=8, mfc='none', mec=MUTED, label='GPU shared')],
               loc='upper left', bbox_to_anchor=at(.4, 5.3), ncol=5, frameon=False, fontsize=8.5, labelcolor=INK,
               handlelength=1.8, columnspacing=1.4)
    notes = [READINGS,
             'Each cell: area error of the start → of the fit. The last answer enters the full catalog with its own last '
             'outline and contrast; the cold fit starts from the centred 65 mm circle.',
             'Work: the runner\'s work units for the whole fit (solid) and at its first step within 5% (hollow, from the step '
             'trace). Work units do not change with GPU load; seconds are in results.md for fits that had the GPU alone.',
             f'Activity 07 records ({noise_words(data_set)}). modal_muller + slider, real data only, recovered contrast, '
             'localization none, 120 s wall. Contrast 4 is the ratio to a permittivity-6 background.']
    rerun = rerun_note(root, data_set, case)
    notes[1:1] = rerun
    first_line = 6.72-.17*(len(notes)-4)
    for i, note in enumerate(notes):
        fig.text(*at(.45, first_line+.17*i), note, fontsize=7.6, color=ORANGE if note in rerun else (MUTED if i else INK),
                 va='top')
    return fig


def trace_figure(root, data_set, case, rows):
    width, height = 13.333, 5.0
    fig, axes = plt.subplots(1, 2, figsize=(width, height), facecolor=SURFACE, sharey=True)
    fig.subplots_adjust(left=.07, right=.98, top=.8, bottom=.2, wspace=.08)
    fig.text(.07, .95, f'{case.replace("_", "-").capitalize()}, contrast 4, {noise_words(data_set)}: area error inside '
             'each fit, against work', fontsize=14, fontweight='bold', color=INK, va='top')
    shades = plt.get_cmap('viridis')(np.linspace(0, .9, len(ANGLES)))
    for ax, (arm, name, _, colour) in zip(axes, ARMS):
        axes_style(ax)
        ax.set_title(name, fontsize=11, fontweight='bold', color=colour, loc='left')
        for f in range(len(ANGLES)):
            record = rows[f][arm]
            if not record or not record.get('trace'):
                continue
            trace = read(root/record['trace'])['rows']
            ax.plot([r['work_units'] for r in trace], [max(r['area_error'], FLOOR) for r in trace], color=shades[f], lw=1.5,
                    label=f'frame {f} · {ANGLES[f]}°')
        ax.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
        ax.set_yscale('log'), ax.set_ylim(FLOOR*.6, 16.), ax.minorticks_off()
        ax.set_xlim(left=0)
        ax.set_xlabel('work units into the fit', fontsize=9, color=MUTED)
        ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc='upper right')
    axes[0].set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.])
    axes[0].set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    axes[0].text(.2, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    fig.text(.07, .08, 'One point per accepted step, against the runner\'s work units, which do not change with GPU load. '
             'Archived 19 November frame-0 fits have no trace, except asymmetric clean (the base check, the same fit).\n'
             + READINGS + '.',
             fontsize=7.6, color=MUTED, va='top', linespacing=1.5)
    return fig


def plot(root, data_set, case):
    root = Path(root)
    truths, rows = load(root, data_set, case)
    out = HERE/'figures'
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, fig in ((f'sequence_{data_set}_{case}', sequence_figure(root, data_set, case, truths, rows)),
                      (f'trace_{data_set}_{case}', trace_figure(root, data_set, case, rows))):
        for suffix in ('png', 'pdf'):
            fig.savefig(out/f'{name}.{suffix}', dpi=200, facecolor=SURFACE)
            written.append(out/f'{name}.{suffix}')
        plt.close(fig)
    return written


if __name__ == '__main__':
    print('\n'.join(str(p) for p in plot(Path(sys.argv[1]), sys.argv[2], sys.argv[3])))
