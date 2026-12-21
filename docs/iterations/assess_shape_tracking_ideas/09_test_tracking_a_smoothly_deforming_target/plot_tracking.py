"""Figures of activity 09, per case and data set: the filmstrip of every arm, start and end area error and work
per frame, and the area error against work inside every fit. Adapted from activity 07's.

Reads the run's sequence records, frame truths and step traces. No solver, no fit. Frames not yet run are blank.

Run from the repository root, EMNerf environment:
    PYTHONPATH=solvers:. python docs/iterations/assess_shape_tracking_ideas/09_test_tracking_a_smoothly_deforming_target/plot_tracking.py RUN_DIR clean hook
"""
import json
import sys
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
FRAMES = range(6)
TURNS = (5, 5, 15, 15, 45)
GIVEN = ('c_shape',)
LINE, FLOOR, CAP = .05, 1e-4, 259              # the fits' fit_units; each stops 12 units earlier, at 247
PURPLE, GOLD, PINK = '#7d4fc4', '#b07d12', '#c2408a'
ARMS = dict(
    previous=('Carry', 'carry the last\nreturned outline', BLUE),
    cold=('Cold fit', 'centred circle,\nevery frame', ORANGE),
    forecast=('Forecast', 'repeat the last\nnormal move', PURPLE),
    capped=('Capped', f'carry, capped at\n{CAP} units\n(stops at {CAP-12})', GOLD),
    forecast_capped=('Forecast + cap', f'forecast, capped at\n{CAP} units\n(stops at {CAP-12})', PINK))
CAPPED = ('capped', 'forecast_capped')
DATA_ARMS = dict(clean=('previous', 'cold', 'forecast', 'capped', 'forecast_capped'), d0=('previous', 'forecast', 'capped'))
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
    for frame in FRAMES:
        truths.append(read(sealed if frame == 0 else root/'frames'/case/str(frame)/'truth.json'))
        rows.append({arm: read(root/data_set/'sequence'/case/str(frame)/arm/'record.json') for arm in DATA_ARMS[data_set]})
    return truths, rows


def noise_words(data_set):
    return 'clean data' if data_set == 'clean' else '1% noise, draw 0'


def step_size(rows, frame):
    """The step's area error as a short label, or '' for frame 0 and frames not run yet."""
    record = next((r for r in rows[frame].values() if r and r.get('step_area_error') is not None), None)
    return '' if frame == 0 or record is None else f'step {100*record["step_area_error"]:.1f}%'


def title(case, data_set, rows):
    name = f'{case.replace("_", "-").capitalize()}, contrast 4, {noise_words(data_set)}'
    moving = [rows[f]['previous'] for f in FRAMES[1:]]
    if any(r is None for r in moving) or rows[0]['previous'] is None:
        return f'{name}: run in progress'
    bad = [f for f, r in enumerate(moving, 1) if r['reading'] not in ('held', 'corrected')]
    if not bad:
        return f'{name}: carrying tracks every step'
    f = bad[0]
    end = rows[f]['previous'].get('area_error')
    what = 'has no usable state' if end is None else f'misses at {percent(end)}%'
    return f'{name}: carrying {what} at frame {f} (a {TURNS[f-1]}°-sized step)'


def cell_text(record):
    word, end = record['reading'], record.get('area_error')
    word = 'missed' if word == 'miss' else word
    if record.get('frame0') == 'given':
        return 'given', None
    if record.get('frame0') == 'fitted':
        return f'fitted · {percent(end)}%', 'the cold frame-0 fit'
    if record.get('shared_with'):
        return (f'{percent(record.get("start_area_error"))} → {percent(end)}%',
                f'shared with {ARMS[record["shared_with"]][0].lower()}')
    return f'{percent(record.get("start_area_error"))} → ' + ('–' if end is None else f'{percent(end)}%'), word


def trace_rows(root, record):
    if not record or not record.get('trace'):
        return None
    base = campaign.ROOT/record['trace_root'] if record.get('trace_root') else root
    return read(base/record['trace'])['rows']


def first_within_units(root, record):
    rows = trace_rows(root, record)
    return None if rows is None else next((r['work_units'] for r in rows if r['area_error'] <= LINE), None)


def axes_style(ax):
    ax.set_facecolor(SURFACE)
    ax.tick_params(colors=MUTED, labelsize=8.5)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)


def sequence_figure(root, data_set, case, truths, rows):
    arms = DATA_ARMS[data_set]
    size, gap, left, top, row_gap = .98, .1, 1.95, 1.7, .56
    bottom = top+len(arms)*size+(len(arms)-1)*row_gap
    width, height = 13.333, max(7.5, bottom+1.95)
    fig = plt.figure(figsize=(width, height), facecolor=SURFACE)

    def at(x_in, y_from_top):
        return x_in/width, 1-y_from_top/height

    fig.text(*at(.45, .36), title(case, data_set, rows), fontsize=15, fontweight='bold', color=INK, va='top')
    frame0 = 'given to the carry arm' if case in GIVEN else 'fitted by the cold arm, then carried'
    fig.text(*at(.45, .8), f'TG-002 {case}__c4 stretches in place about its area centroid: longer along lab x, shorter '
             f'along y. Frame 0 is {frame0}.', fontsize=9.5, color=MUTED, va='top')
    shapes = [mm(t) for t in truths if t] + [mm(rows[f][a]['final_curve']) for f in FRAMES for a in arms
                                              if rows[f][a] and rows[f][a].get('final_curve')]
    every = np.concatenate(shapes)
    centre = (every.real.max()+every.real.min())/2+1j*(every.imag.max()+every.imag.min())/2
    half = .53*max(np.ptp(every.real), np.ptp(every.imag))
    for f in FRAMES:
        x0 = left+f*(size+gap)
        fig.text(*at(x0+size/2, top-.4), f'frame {f}', fontsize=8.5, fontweight='bold', color=INK,
                 ha='center', va='bottom')
        if f:
            fig.text(*at(x0+size/2, top-.23), step_size(rows, f), fontsize=8, color=INK, ha='center', va='bottom')
            fig.text(*at(x0+size/2, top-.08), f'as 07\'s {TURNS[f-1]}° turn', fontsize=7, color=MUTED,
                     ha='center', va='bottom')
    for r, arm in enumerate(arms):
        name, role, colour = ARMS[arm]
        y0 = top+r*(size+row_gap)
        fig.text(*at(.45, y0+.3), name, fontsize=11, fontweight='bold', color=colour, va='baseline')
        fig.text(*at(.45, y0+.46), role, fontsize=8.5, color=MUTED, va='top', linespacing=1.25)
        for f in FRAMES:
            record = rows[f][arm]
            ax = fig.add_axes([(left+f*(size+gap))/width, 1-(y0+size)/height, size/width, size/height])
            ax.set_facecolor(SURFACE)
            if truths[f]:
                t = mm(truths[f])
                ax.plot(t.real, t.imag, color=INK, lw=.9, ls=(0, (3.5, 2.2)), zorder=4)
            ax.set_xlim(centre.real-half, centre.real+half), ax.set_ylim(centre.imag-half, centre.imag+half)
            ax.set_aspect('equal'), ax.set_xticks([]), ax.set_yticks([])
            for side in ax.spines.values():
                side.set_color(SPINE)
            if record is None:
                ax.text(.5, -.05, 'not run yet', transform=ax.transAxes, ha='center', va='top', fontsize=8, color=MUTED)
                continue
            if record.get('final_curve'):
                z = mm(record['final_curve'])
                ax.plot(z.real, z.imag, color=colour, lw=1.6, zorder=3)
            else:
                gone = 'unavailable' if record.get('reading') == 'unavailable' else 'no usable\nstate'
                ax.text(.5, .5, gone, transform=ax.transAxes, ha='center', va='center', fontsize=8,
                        fontweight='bold', color=ORANGE, zorder=6)
            text, word = cell_text(record)
            ax.text(.5, -.05, text, transform=ax.transAxes, ha='center', va='top', fontsize=8,
                    color=INK if word in ('held', 'corrected', 'missed', 'no usable state') else MUTED,
                    fontweight='bold' if word == 'corrected' else 'normal')
            if word:
                good = word in ('held', 'corrected')
                ax.text(.5, -.2, word, transform=ax.transAxes, ha='center', va='top', fontsize=7.2,
                        color=(GREEN if word == 'corrected' else MUTED) if good or ' ' in word else ORANGE)
            marks = [m for m, on in (('forecast refused,\ncarried', record.get('forecast_fallback')),
                                     ('120 s wall', record.get('outcome') == 'TRIAL_WALL_LIMIT'),
                                     ('GPU shared', record.get('gpu_shared'))) if on]
            if marks:
                ax.text(.5, -.33, '\n'.join(marks), transform=ax.transAxes, ha='center', va='top', fontsize=6.5,
                        color=ORANGE, linespacing=1.1)

    gx, gw = 9.95, 3.0
    error_axes = fig.add_axes([gx/width, 1-(top+2.2)/height, gw/width, 2.2/height])
    work_axes = fig.add_axes([gx/width, 1-(top+2.95+1.75)/height, gw/width, 1.75/height])
    fig.text(*at(gx-.1, top-.1), 'Area error per frame', fontsize=10, fontweight='bold', color=INK, va='bottom')
    fig.text(*at(gx-.1, top+2.85), 'Work per frame (work units)', fontsize=10, fontweight='bold', color=INK, va='bottom')
    for k, arm in enumerate(arms):
        _, _, colour = ARMS[arm]
        nudge = (k-(len(arms)-1)/2)*.06
        ends = [rows[f][arm].get('area_error') if rows[f][arm] else None for f in FRAMES]
        xs = [f for f in FRAMES if ends[f] is not None]
        error_axes.plot([f+nudge for f in xs], [max(ends[f], FLOOR) for f in xs], color=colour, lw=1.6, marker='o', ms=4,
                        zorder=3)
        begins = [(f, rows[f][arm].get('start_area_error')) for f in FRAMES[1:] if rows[f][arm]]
        begins = [(f, s) for f, s in begins if s is not None]
        error_axes.plot([f+nudge for f, _ in begins], [max(s, FLOOR) for _, s in begins], lw=0, marker='o', ms=5.5,
                        mfc=SURFACE, mec=colour, mew=1.3, zorder=4)
        for f in FRAMES:
            record = rows[f][arm]
            if record and ends[f] is None and record.get('reading') in ('no usable state', 'unavailable'):
                error_axes.plot([f+nudge], [9.], marker='x', ms=7, mew=2, color=colour, zorder=4, clip_on=False)
        fits = [(f, rows[f][arm]) for f in FRAMES if rows[f][arm] and rows[f][arm].get('work_units') is not None
                and not rows[f][arm].get('frame0') and not rows[f][arm].get('shared_with')]
        work_axes.plot([f+nudge for f, _ in fits], [r['work_units'] for _, r in fits], color=colour, lw=1.6, marker='o',
                       ms=4)
        early = [(f, first_within_units(root, r)) for f, r in fits]
        work_axes.plot([f+nudge for f, u in early if u is not None], [u for _, u in early if u is not None], lw=0,
                       marker='o', ms=5.5, mfc=SURFACE, mec=colour, mew=1.3)
    if any(a in arms for a in CAPPED):
        work_axes.axhline(CAP, color=GOLD, lw=.9, ls=(0, (2, 2)))
        work_axes.text(5.45, CAP*1.15, f'cap {CAP}', fontsize=7.5, color=GOLD, ha='right', va='bottom')
    error_axes.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
    error_axes.text(-.3, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    error_axes.set_yscale('log'), error_axes.set_ylim(FLOOR*.6, 16.), error_axes.minorticks_off()
    error_axes.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.])
    error_axes.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    work_axes.set_yscale('log'), work_axes.set_ylim(40, 8000), work_axes.minorticks_off()
    work_axes.set_yticks([50, 100, 300, 1000, 3000])
    work_axes.set_yticklabels(['50', '100', '300', '1000', '3000'])
    for ax in (error_axes, work_axes):
        axes_style(ax)
        ax.set_xlim(-.4, 5.6), ax.set_xticks(list(FRAMES)), ax.set_xticklabels([f'{f}' for f in FRAMES])
    work_axes.set_xlabel('frame', fontsize=9, color=MUTED)
    fig.legend(handles=[Line2D([], [], color=INK, lw=1., ls=(0, (3.5, 2.2)), label='truth')] +
               [Line2D([], [], color=ARMS[a][2], lw=1.8, label=ARMS[a][0]) for a in arms] +
               [Line2D([], [], color=MUTED, lw=0, marker='o', ms=6, mfc=SURFACE, mec=MUTED,
                       label='hollow: start error (top graph) · first within 5% (lower graph)')],
               loc='upper left', bbox_to_anchor=at(.4, bottom+.5), ncol=len(arms)+2, frameon=False, fontsize=8.5,
               labelcolor=INK, handlelength=1.8, columnspacing=1.3)
    notes = [READINGS,
             'Step: the area error between consecutive truths, set equal to activity 07\'s turn of the same frame.',
             'Each cell: area error of the start → of the fit. Carry and capped start from their own last outline; the forecast '
             'arms repeat the normal move between their own last two outlines (08, rank 3); cold starts from the centred circle.',
             'Work: the runner\'s work units for the whole fit (solid) and at its first step within 5% (hollow, from the '
             'step trace). Work units do not change with GPU load; seconds are in results.md for fits that had the GPU alone.',
             f'Activity 09 records ({noise_words(data_set)}). modal_muller + slider, real data only, recovered contrast, '
             'localization none, 120 s wall. Contrast 4 is the ratio to a permittivity-6 background.']
    for i, note in enumerate(notes):
        fig.text(*at(.45, bottom+.95+.17*i), note, fontsize=7.4, color=MUTED if i else INK, va='top')
    return fig


def trace_figure(root, data_set, case, rows):
    arms = DATA_ARMS[data_set]
    width, height = 13.333, 5.0
    fig, axes = plt.subplots(1, len(arms), figsize=(width, height), facecolor=SURFACE, sharey=True)
    fig.subplots_adjust(left=.07, right=.98, top=.8, bottom=.2, wspace=.08)
    fig.text(.07, .95, f'{case.replace("_", "-").capitalize()}, contrast 4, {noise_words(data_set)}: area error inside '
             'each fit, against work', fontsize=14, fontweight='bold', color=INK, va='top')
    shades = plt.get_cmap('viridis')(np.linspace(0, .9, len(FRAMES)))
    for ax, arm in zip(np.atleast_1d(axes), arms):
        name, _, colour = ARMS[arm]
        axes_style(ax)
        ax.set_title(name, fontsize=11, fontweight='bold', color=colour, loc='left')
        for f in FRAMES:
            record = rows[f][arm]
            if record and record.get('shared_with') and f:
                continue
            trace = trace_rows(root, record)
            if not trace:
                continue
            ax.plot([max(r['work_units'], 1) for r in trace], [max(r['area_error'], FLOOR) for r in trace],
                    color=shades[f], lw=1.4, label=f'frame {f}')
        ax.axhline(LINE, color=INK, lw=1., ls=(0, (2, 2)))
        if arm in CAPPED:
            ax.axvline(CAP, color=GOLD, lw=1., ls=(0, (2, 2)))
        ax.set_xscale('log'), ax.set_xlim(10, 8000)
        ax.set_yscale('log'), ax.set_ylim(FLOOR*.6, 16.), ax.minorticks_off()
        ax.set_xlabel('work units into the fit', fontsize=9, color=MUTED)
        ax.legend(frameon=False, fontsize=7.5, labelcolor=INK, loc='upper right')
    first = np.atleast_1d(axes)[0]
    first.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1.])
    first.set_yticklabels(['≤0.01%', '0.1%', '1%', '10%', '100%'])
    first.text(12, LINE*1.25, '5%', fontsize=8.5, color=INK, va='bottom')
    fig.text(.07, .08, 'One point per accepted step, against the runner\'s work units (log scale), which do not change '
             'with GPU load. A shared frame is drawn only in the panel of the arm that fitted it; frame 0 is the cold fit.\n'
             + READINGS + '.', fontsize=7.4, color=MUTED, va='top', linespacing=1.5)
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
