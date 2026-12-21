"""Report figures of one sensing setting, from the saved records only: no solve, no fit.

The layout is the toy's ``figs.py`` (instructions, section 0.8): ``fig_case`` has the outlines at four
times on top and the error against time below, with a band over the noise draws; the animation has
normal processing and the table side by side, frame by frame. Colours are the project's.

Each method is drawn at a setting chosen without the truth: its fixed setting, and for the table the
number of time terms picked by the misfit rule. ``summary.json`` names both.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.figures --setting B --noise 0.05 \
        --run-date 2026-12-21 --out docs/iterations/assess_space_time_fourier_shapes/<activity>/figures

Setting A is run at several noise levels, so its two files carry the level in their names. ``--against-noise``
draws one more figure for it, the judged rows against the noise level, from the summaries of the levels given:

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.figures --setting A --noise 0.3 \
        --run-date 2026-12-21 --against-noise 0.05 0.1 0.3 0.6 1.0 --out <activity>/figures
"""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.animation import FuncAnimation, PillowWriter  # noqa: E402
from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter  # noqa: E402

from . import methods as M  # noqa: E402
from . import run_setting as R  # noqa: E402
from . import scene as S  # noqa: E402
from . import placeholders
from .toy_slider import evalc, tnodes  # noqa: E402

SURFACE, INK, MUTED, SPINE, FILL = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2', '#ececea'
COLOUR = dict(table='#2a78d6', static='#eb6834', penalty='#1baf7a', sweep='#c2478f', alone='#eda100')
NAME = dict(table='joint table', static='normal processing', penalty='joint, change penalty',
            sweep='frame after frame', alone='each frame alone')
SCORE_FLOOR = 0.006           # what a perfect fit scores with the toy's point-sampled error (plan of activity 01)
TITLES = {'A': 'Setting A. Fixed array of 8 antennas; the body grows, changes shape and drifts',
          'B': 'Setting B. One antenna pair scans back and forth while the body grows',
          'D': 'Setting D, the control. Antennas fixed; the body grows, changes shape and drifts'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': SPINE, 'axes.labelcolor': INK,
                     'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
                     'figure.dpi': 150, 'savefig.dpi': 150})


def level_summary(run_date, setting, noise, draws):
    """The driver's summary of a level: its file when that covers ``draws``, else formed here and not written.

    A level cut to the judged rows has no summary file for all its draws (the driver withholds it), but its
    judged rows are all there; the driver's own ``summarise`` reads them. None when the level has no records.
    """
    path = R.folder(run_date, setting, noise)/'summary.json'
    if path.exists():
        summary = json.loads(path.read_text())
        if {row['draw'] for row in summary['draws']} >= set(draws):
            return summary
    if not any((R.folder(run_date, setting, noise)/f'draw_{draw}').is_dir() for draw in draws):
        return None
    return json.loads(json.dumps(R.summarise(run_date, setting, noise, list(draws), write=False)))


def chosen_records(run_date, setting, noise, draws):
    """Per method, one record per draw at its truth-free setting; and the label of that setting."""
    summary = level_summary(run_date, setting, noise, draws)
    fixed = summary['fixed_settings']
    by_draw = {row['draw']: row for row in summary['draws']}
    names, labels = {}, {}
    for draw in draws:
        terms = by_draw[draw]['table_leg']['chosen']
        names[draw] = dict(static='static', alone='alone_lam{:g}_nit{:g}'.format(*fixed['alone']),
                           sweep='sweep_lam{:g}_nit{:g}'.format(*fixed['sweep']),
                           penalty='penalty_mu{:g}'.format(*fixed['penalty']),
                           table=None if terms is None else f'table_leg_nt{terms}')
    labels = dict(static='', alone=' (λ {:g}, {:g} steps)'.format(*fixed['alone']),
                  sweep=' (λ {:g}, {:g} steps)'.format(*fixed['sweep']), penalty=' (μ {:g})'.format(*fixed['penalty']),
                  table=' (Legendre in time, {} terms)'.format(
                      '/'.join(str(n) for n in sorted({by_draw[d]['table_leg']['chosen'] for d in draws
                                                       if by_draw[d]['table_leg']['chosen'] is not None}))))
    records = {}
    for method in NAME:
        records[method] = {}
        for draw in draws:
            name = names[draw][method]
            path = None if name is None else R.folder(run_date, setting, noise)/f'draw_{draw}'/f'{name}.json'
            record = json.loads(path.read_text()) if path is not None and path.exists() else None
            if R.usable(record):
                records[method][draw] = record
    return records, labels


def outline(ax, z, **style):
    ax.plot(np.append(z.real, z.real[0]), np.append(z.imag, z.imag[0]), **style)


def bare(ax):
    ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)


def plain_log(ax):
    low, high = ax.get_ylim()
    ticks = [v for v in (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0) if low <= v <= high]
    ax.yaxis.set_major_locator(FixedLocator(ticks)); ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'))
    ax.yaxis.set_minor_formatter(NullFormatter())


def stored(record, frame):
    return evalc(np.array(record['X'][frame]), M.K, tnodes(256))[0]


def window(setting, shown=()):
    """Axis limits that hold every truth of the window with room for a poor fit, and every fitted curve in ``shown``."""
    z = np.concatenate([setting.truth(frame).values(200) for frame in setting.frames])
    low, high = [z.real.min()-0.4, z.imag.min()-0.4], [z.real.max()+0.4, z.imag.max()+0.4]
    if len(shown):                                     # a fit that wandered off is drawn whole, not cut at the edge
        fits = np.concatenate(list(shown))
        low = [min(low[0], fits.real.min()-0.05), min(low[1], fits.imag.min()-0.05)]
        high = [max(high[0], fits.real.max()+0.05), max(high[1], fits.imag.max()+0.05)]
    return (low[0], high[0]), (low[1], high[1])


def case_figure(setting_name, noise, run_date, draws, methods, times, target, shown_draw=0, lines=()):
    setting = S.SETTINGS[setting_name]()
    records, labels = chosen_records(run_date, setting_name, noise, draws)
    tt = np.array([frame.time for frame in setting.frames])
    columns = [int(np.argmin(np.abs(tt-t))) for t in times]
    xlim, ylim = window(setting, [stored(records[method][shown_draw], f) for method in ('static', 'table')
                                  if shown_draw in records[method] for f in columns])
    fig = plt.figure(figsize=(11.5, 7.2))
    grid = fig.add_gridspec(2, len(times), height_ratios=[1.15, 1], hspace=0.36, wspace=0.04, top=0.86)
    for column, t in enumerate(times):
        f = int(np.argmin(np.abs(tt-t)))
        ax = fig.add_subplot(grid[0, column]); bare(ax)
        truth = setting.truth(setting.frames[f]).values(600)
        ax.fill(truth.real, truth.imag, color=FILL, zorder=0)
        outline(ax, truth, color=INK, lw=1.6, label='true boundary')
        for method in ('static', 'table'):
            if shown_draw in records[method]:
                outline(ax, stored(records[method][shown_draw], f), color=COLOUR[method], lw=2.0, label=NAME[method])
        ax.set_xlim(*xlim); ax.set_ylim(*ylim)
        ax.set_title(f't = {tt[f]:.2f}', loc='center', fontsize=11, color=INK)
        if column == 0:
            ax.legend(loc='lower left', bbox_to_anchor=(-0.02, 1.10), frameon=False, ncol=3, fontsize=10, labelcolor=INK)
    ax = fig.add_subplot(grid[1, :])
    for method in methods:
        errors = np.array([records[method][draw]['error'] for draw in draws if draw in records[method]])
        if not len(errors):
            continue
        mean = errors.mean(axis=0)
        ax.plot(tt, mean, color=COLOUR[method], lw=2.6 if method == 'table' else 1.8,
                label=f'{NAME[method]}{labels[method]}: mean {mean.mean():.3f}'
                      + ('' if len(errors) == len(draws) else f', {len(errors)} of {len(draws)} draws'))
        ax.fill_between(tt, errors.min(axis=0), errors.max(axis=0), color=COLOUR[method], alpha=0.14, lw=0)
    ax.set_yscale('log'); ax.set_xlim(0, 1)
    ax.axhline(SCORE_FLOOR, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(0.005, SCORE_FLOOR*1.07, 'a perfect fit scores 0.006', color=MUTED, fontsize=9, ha='left', va='bottom')
    for value, text in lines:
        ax.axhline(value, color=MUTED, lw=1, ls=(0, (1, 3)))
        ax.text(0.995, value*1.05, text, color=MUTED, fontsize=9, ha='right', va='bottom')
    if setting_name == 'B':
        low, high = ax.get_ylim()
        ax.set_ylim(low, high*1.3)                    # room for the pass labels above the curves, clear of the floor's caption
        for edge in (0.25, 0.5, 0.75):
            ax.axvline(edge, color=SPINE, lw=1, zorder=0)
        for number in range(4):
            ax.text(0.125+0.25*number, 0.985, f'pass {number+1}', transform=ax.get_xaxis_transform(), color=MUTED,
                    fontsize=9, ha='center', va='top')
    ax.set_xlabel('time t'); ax.set_ylabel('boundary error\n(fraction of the body radius)'); plain_log(ax)
    ax.grid(color=SPINE, lw=0.6, alpha=0.6, which='major', axis='y'); ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=2, fontsize=9.5, loc='lower left', bbox_to_anchor=(0.0, 1.0), labelcolor=INK)
    fig.suptitle(TITLES.get(setting_name, f'Setting {setting_name}'), x=0.125, ha='left', fontsize=13, fontweight='bold',
                 color=INK, y=1.0)
    fig.text(0.125, 0.955, f'project solver (modal Müller), {noise:.0%} noise; outlines: noise draw {shown_draw}; '
             + ('lines: that draw alone' if len(draws) == 1 else
                f'lines: mean of the {len(draws)} noise draws, bands: lowest to highest draw'), color=MUTED, fontsize=9.5)
    fig.text(0.125, 0.012, f'From the saved records of {run_date} (results/bem/space_time_shapes); no new solves. '
             'Every method at a setting chosen without the truth.', color=MUTED, fontsize=9)
    fig.savefig(target, bbox_inches='tight'); plt.close(fig)


def animation(setting_name, noise, run_date, target, shown_draw=0, frames_per_second=8):
    setting = S.SETTINGS[setting_name]()
    records, _ = chosen_records(run_date, setting_name, noise, [shown_draw])
    xlim, ylim = window(setting, [stored(records[method][shown_draw], f) for method in ('static', 'table')
                                  if shown_draw in records[method] for f in range(len(setting.frames))])
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.9), dpi=100)
    fig.subplots_adjust(wspace=0.03, top=0.80, bottom=0.14, left=0.02, right=0.98)
    artists = []
    for ax, method in zip(axes, ('static', 'table')):
        bare(ax); ax.set_xlim(*xlim); ax.set_ylim(*ylim)
        fill, = ax.fill([0], [0], color=FILL)
        true_line, = ax.plot([], [], color=INK, lw=1.6)
        fit_line, = ax.plot([], [], color=COLOUR[method], lw=2.4)
        ax.set_title(NAME[method], loc='left', fontsize=11.5, color=INK, fontweight='bold')
        text = ax.text(0.02, -0.02, '', transform=ax.transAxes, color=MUTED, fontsize=10, va='top')   # below the outlines
        artists.append((fill, true_line, fit_line, text, method))
    title = fig.suptitle('', x=0.02, ha='left', fontsize=12, fontweight='bold', color=INK, y=0.975)
    detail = fig.text(0.02, 0.875, '', color=MUTED, fontsize=10)
    fig.text(0.02, 0.015, f'Saved records of {run_date}, noise draw {shown_draw}; no new solves. Black: true boundary.',
             color=MUTED, fontsize=8.5)

    one_fixed_pair = all(len(fr.sources) == 1 and np.array_equal(fr.sources, setting.frames[0].sources)
                         and np.array_equal(fr.receivers, setting.frames[0].receivers) for fr in setting.frames)

    def draw(f):
        frame = setting.frames[f]
        truth = frame_truth = setting.truth(frame).values(500)
        for fill, true_line, fit_line, text, method in artists:
            fill.set_xy(np.stack([truth.real, truth.imag], 1))
            true_line.set_data(np.append(frame_truth.real, frame_truth.real[0]), np.append(frame_truth.imag, frame_truth.imag[0]))
            record = records[method].get(shown_draw)
            if record is None:
                text.set_text('no usable result'); continue
            z = stored(record, f)
            fit_line.set_data(np.append(z.real, z.real[0]), np.append(z.imag, z.imag[0]))
            text.set_text(f"boundary error {record['error'][f]:.3f} of the radius")
        title.set_text(TITLES.get(setting_name, f'Setting {setting_name}') + ' (project solver)')
        if len(frame.sources) > 1:                         # an array: every transmitter with every receiver, or pairs
            detail.set_text(f'Frame {f+1} of {len(setting.frames)}, t = {frame.time:.2f}; {len(frame.sources)} transmitters and '
                            f'{len(frame.receivers)} receivers on the line 3.2 radii above, {frame.traces} traces')
            return []
        where = (f'transmitter at x = {frame.sources[0, 0]:g}, receiver at x = {frame.receivers[0, 0]:g}, both fixed'
                 if one_fixed_pair else f'the pair is at x = {frame.sources[0, 0]:+.1f}')
        detail.set_text(f'Trace {f+1} of {len(setting.frames)}, t = {frame.time:.2f}; {where} on the line 3.2 radii above')
        return []

    FuncAnimation(fig, draw, frames=len(setting.frames), blit=False).save(target, writer=PillowWriter(fps=frames_per_second))
    plt.close(fig)


def noise_figure(setting_name, run_date, levels, target, draws=(0, 1, 2, 3, 4, 5)):
    """The judged rows against the noise level: six-draw mean, band from the lowest to the highest draw.

    From each level's summary (``level_summary``). A row is drawn at a level only when all of the level's draws
    have a score. A level without records is named as not run.
    """
    rows = (('static', lambda v: v['static']), ('alone', lambda v: v['fixed']['alone']),
            ('sweep', lambda v: v['fixed']['sweep']), ('penalty', lambda v: v['fixed']['penalty']),
            ('table', lambda v: v['table_leg']))
    verdicts, counts = {}, set()
    for noise in levels:
        summary = level_summary(run_date, setting_name, noise, draws)
        if summary is not None:
            verdicts[noise] = summary['verdict']
            counts.add(len(summary['draws']))
    fig, ax = plt.subplots(figsize=(8.6, 5.4))
    fig.subplots_adjust(top=0.71, bottom=0.17, left=0.11, right=0.97)
    for method, pick in rows:
        points = [(noise, pick(v)) for noise, v in sorted(verdicts.items()) if pick(v)['complete']]
        if not points:
            continue
        x = [100*noise for noise, _ in points]
        ax.plot(x, [value['mean'] for _, value in points], color=COLOUR[method], lw=2.6 if method == 'table' else 1.8,
                marker='o', ms=5 if method == 'table' else 4, label=NAME[method])
        ax.fill_between(x, [value['lowest'] for _, value in points], [value['highest'] for _, value in points],
                        color=COLOUR[method], alpha=0.14, lw=0)
    ax.set_xscale('log'); ax.set_yscale('log')
    ax.set_xlim(100*min(levels)/1.15, 100*max(levels)*1.15)              # every level asked for, with or without a summary
    ax.xaxis.set_major_locator(FixedLocator([100*noise for noise in levels]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}%')); ax.xaxis.set_minor_formatter(NullFormatter())
    ax.axhline(SCORE_FLOOR, color=MUTED, lw=1, ls=(0, (4, 3)))
    ax.text(0.01, SCORE_FLOOR*1.07, 'a perfect fit scores 0.006', transform=ax.get_yaxis_transform(), color=MUTED, fontsize=9,
            ha='left', va='bottom')
    ax.axhline(R.FAIL_LINE, color=MUTED, lw=1, ls=(0, (1, 3)))
    ax.text(0.99, R.FAIL_LINE*1.05, f'"each frame alone fails" above {R.FAIL_LINE:g}', transform=ax.get_yaxis_transform(),
            color=MUTED, fontsize=9, ha='right', va='bottom')
    ax.set_xlabel('noise on each trace (fraction of the rms scattered field)')
    ax.set_ylabel('boundary error\n(fraction of the body radius)'); plain_log(ax)
    ax.grid(color=SPINE, lw=0.6, alpha=0.6, which='major', axis='y'); ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=3, fontsize=9.5, loc='lower left', bbox_to_anchor=(0.0, 1.0), labelcolor=INK)
    fig.suptitle(TITLES.get(setting_name, f'Setting {setting_name}'), x=0.11, ha='left', fontsize=12.5, fontweight='bold',
                 color=INK, y=0.975)
    missing = [f'{noise:.0%}' for noise in levels if noise not in verdicts]
    count = '/'.join(str(n) for n in sorted(counts)) or 'no'
    fig.text(0.11, 0.935, 'Error against noise, project solver (modal Müller).\n'
             f"Lines: mean over the noise draws ({count} at each level); bands: lowest to highest draw."
             + (f"\nNot run: {', '.join(missing)}." if missing else ''), color=MUTED, fontsize=9.5, va='top', linespacing=1.35)
    fig.text(0.11, 0.02, f'From the saved records of {run_date} (results/bem/space_time_shapes); no new solves. '
             'Every method at a setting chosen without the truth.', color=MUTED, fontsize=9)
    fig.savefig(target, bbox_inches='tight'); plt.close(fig)


def turn_figure(run_date, target, shown_draw=0, times=(0.1, 0.36, 0.5, 0.64, 0.9)):
    """Setting C, both cases: outlines in the body's own frame with the direction to the antennas, and error against time.

    From ``compare_turns`` (saved records only). Row 1 is normal processing, row 5 the two-cycle table at the
    term count the misfit rule chose. The matched split is plan 04's judged one: the same true points in both cases.
    """
    from . import compare_turns as C                 # it imports the cut launcher; only this figure needs it

    result = C.compare(run_date)
    dashes = {'C_turns0': (0, (4, 2)), 'C_turns1': 'solid'}          # colour is the method everywhere; the dash is the case
    fig = plt.figure(figsize=(12.4, 9.6))
    grid = fig.add_gridspec(3, len(times), height_ratios=[1, 1, 1.25], hspace=0.30, wspace=0.04, top=0.90, bottom=0.07)
    for line, (case, words) in enumerate(C.CASES):
        setting = S.SETTINGS[case]()
        tt = np.array([frame.time for frame in setting.frames])
        got = C.read_case(run_date, case, [shown_draw])['draws'][shown_draw]['rows']
        matched, now = C.directions(case)
        for column, t in enumerate(times):
            f = int(np.argmin(np.abs(tt-t)))
            ax = fig.add_subplot(grid[line, column]); bare(ax)
            truth = setting.truth(setting.frames[f]).values(600)
            ax.fill(truth.real, truth.imag, color=FILL, zorder=0)
            outline(ax, truth, color=INK, lw=1.5, label='true boundary')
            for key, colour, label in (('static', COLOUR['static'], 'normal processing'), ('table', COLOUR['table'], 'two-cycle table')):
                if got[key] is not None:
                    outline(ax, stored(got[key], f), color=colour, lw=1.9, label=label)
            for toward, style, label in ((now[f], dict(color=INK, lw=1.6), 'to the antennas now'),
                                         (matched[f], dict(color=MUTED, lw=1.2, ls=(0, (2, 2))), 'matched direction (the still case)')):
                unit = toward/abs(toward)
                ax.plot([0, 1.75*unit.real], [0, 1.75*unit.imag], label=label, **style)
            ax.set_xlim(-2.0, 2.0); ax.set_ylim(-2.0, 2.0)
            ax.set_title(f't = {tt[f]:.2f}', loc='center', fontsize=10.5, color=INK)
            if column == 0:
                ax.text(-0.02, 0.5, f'the body\n{words}', transform=ax.transAxes, rotation=90, ha='right', va='center',
                        fontsize=10.5, color=INK, fontweight='bold')
            if line == 0 and column == 0:
                ax.legend(loc='lower left', bbox_to_anchor=(-0.02, 1.16), frameon=False, ncol=5, fontsize=9.5, labelcolor=INK)
    panels = [fig.add_subplot(grid[2, :2]), fig.add_subplot(grid[2, 3:])]
    readings = ((panels[0], 'whole boundary (the E1 score)', lambda rows, key: rows[key]['by_frame']),
                (panels[1], 'far side, matched split (the judged side)', lambda rows, key: rows[key]['sides']['matched']['far']['by_frame']))
    for ax, title, pick in readings:
        for case, words in C.CASES:
            rows = result['cases'][case]['rows']
            tt = np.array([frame.time for frame in S.SETTINGS[case]().frames])
            for key, width, label in (('table', 2.4, 'two-cycle table'), ('static', 1.4, 'normal processing')):
                errors = np.array([e for e in pick(rows, key) if e is not None], float)
                if not len(errors):
                    continue
                ax.plot(tt, np.nanmean(errors, axis=0), color=COLOUR[key], lw=width, ls=dashes[case], label=f'{label}, the body {words}')
                if key == 'table':
                    ax.fill_between(tt, np.nanmin(errors, axis=0), np.nanmax(errors, axis=0), color=COLOUR[key], alpha=0.13, lw=0)
        ax.set_yscale('log'); ax.set_xlim(0, 1); ax.set_xlabel('time t'); plain_log(ax)
        ax.set_title(title, loc='left', fontsize=10.5, color=INK)
        ax.grid(color=SPINE, lw=0.6, alpha=0.6, which='major', axis='y'); ax.set_axisbelow(True)
    panels[0].set_ylabel('boundary error\n(fraction of the body radius)')
    handles, labels = panels[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9.5, loc='center', bbox_to_anchor=(0.5, 0.385), ncol=4, labelcolor=INK)
    fig.suptitle('Setting C. Three fixed antenna pairs; the body passes below them, pulsing, with its pose known',
                 x=0.07, ha='left', fontsize=13, fontweight='bold', color=INK, y=0.985)
    fig.text(0.07, 0.952, f'project solver (modal Müller), 5% noise; outlines in the body\'s own frame, noise draw {shown_draw}; '
             'lines: mean of the noise draws, bands: lowest to highest draw', color=MUTED, fontsize=9.5)
    fig.text(0.07, 0.012, f'From the saved records of {run_date} (results/bem/space_time_shapes); no new solves. '
             'Only the judged rows ran (the user\'s time limit).', color=MUTED, fontsize=9)
    fig.savefig(target, bbox_inches='tight'); plt.close(fig)


def turn_animation(run_date, target, shown_draw=0, frames_per_second=8):
    """Setting C, both cases side by side, frame by frame, in the body's own frame: rows 1 and 5 on the truth.

    The same records, colours and direction lines as the outline panels of ``turn_figure``; no solve.
    """
    from . import compare_turns as C

    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.9), dpi=100)
    fig.subplots_adjust(wspace=0.03, top=0.76, bottom=0.15, left=0.02, right=0.98)
    panels = []
    for ax, (case, words) in zip(axes, C.CASES):
        setting = S.SETTINGS[case]()
        got = C.read_case(run_date, case, [shown_draw])['draws'][shown_draw]['rows']
        matched, now = C.directions(case)
        bare(ax); ax.set_xlim(-2.0, 2.0); ax.set_ylim(-2.0, 2.0)
        fill, = ax.fill([0], [0], color=FILL, zorder=0)
        true_line, = ax.plot([], [], color=INK, lw=1.5, label='true boundary')
        fits = {key: ax.plot([], [], color=COLOUR[key], lw=2.1, label=label)[0]
                for key, label in (('static', 'normal processing'), ('table', 'two-cycle table'))}
        now_line, = ax.plot([], [], color=INK, lw=1.6, label='to the antennas now')
        matched_line, = ax.plot([], [], color=MUTED, lw=1.2, ls=(0, (2, 2)), label='matched direction (the still case)')
        ax.set_title(f'the body {words}', loc='left', fontsize=11.5, color=INK, fontweight='bold')
        text = ax.text(0.02, -0.02, '', transform=ax.transAxes, color=MUTED, fontsize=9.5, va='top', linespacing=1.35)
        panels.append((setting, got, matched, now, fill, true_line, fits, now_line, matched_line, text))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9.5, loc='upper left', bbox_to_anchor=(0.012, 0.885), ncol=5,
               labelcolor=INK, columnspacing=1.2, handlelength=1.6)
    fig.suptitle('Setting C. Three fixed antenna pairs; the body passes below them, pulsing, with its pose known',
                 x=0.02, ha='left', fontsize=12, fontweight='bold', color=INK, y=0.975)
    detail = fig.text(0.02, 0.905, '', color=MUTED, fontsize=10)
    fig.text(0.02, 0.015, f'Saved records of {run_date}, noise draw {shown_draw}; no new solves. '
             'Only the judged rows ran (the user\'s time limit).', color=MUTED, fontsize=8.5)
    count = len(panels[0][0].frames)

    def draw(f):
        for setting, got, matched, now, fill, true_line, fits, now_line, matched_line, text in panels:
            truth = setting.truth(setting.frames[f]).values(500)
            fill.set_xy(np.stack([truth.real, truth.imag], 1))
            true_line.set_data(np.append(truth.real, truth.real[0]), np.append(truth.imag, truth.imag[0]))
            scores = []
            for key, line in fits.items():
                if got[key] is None:
                    scores.append(f"{'normal processing' if key == 'static' else 'two-cycle table'}: no usable result"); continue
                z = stored(got[key], f)
                line.set_data(np.append(z.real, z.real[0]), np.append(z.imag, z.imag[0]))
                scores.append(f"{'normal processing' if key == 'static' else 'two-cycle table'} {got[key]['error'][f]:.3f}")
            for toward, line in ((now[f], now_line), (matched[f], matched_line)):
                unit = toward/abs(toward)
                line.set_data([0, 1.75*unit.real], [0, 1.75*unit.imag])
            text.set_text('boundary error, as a fraction of the radius:\n' + ', '.join(scores))
        detail.set_text(f"Frame {f+1} of {count}, t = {panels[0][0].frames[f].time:.2f}; project solver (modal Müller), 5% noise; "
                        "outlines in the body's own frame")
        return []

    FuncAnimation(fig, draw, frames=count, blit=False).save(target, writer=PillowWriter(fps=frames_per_second))
    plt.close(fig)


def sides_figure(run_date, target):
    """Setting C, row 5: the three ways to split the boundary, both cases side by side, every noise draw."""
    from . import compare_turns as C

    result = C.compare(run_date)
    names = (('matched', 'matched split (judged)\nthe direction of the case that does not turn'),
             ('now', "each case's own direction at each time\nfacing now, away now"),
             ('halves', "body-fixed halves\nupper half 'facing', lower half 'far'"))
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.6), sharey=True)
    for ax, (split, title) in zip(axes, names):
        ticks = []
        for place, side in enumerate(('far', 'facing')):
            got = result['rule_6']['table'][split][side]
            still, turning = np.array(got['still'], float), np.array(got['turning'], float)
            x0, x1 = 5*place, 5*place+1
            for a, b in zip(still, turning):
                ax.plot([x0, x1], [a, b], color=SPINE, lw=1.0, zorder=1)
            ax.scatter(np.full(still.size, x0), still, s=34, facecolor=SURFACE, edgecolor=COLOUR['table'], lw=1.6, zorder=2,
                       label='the body does not turn' if place == 0 else None)
            ax.scatter(np.full(turning.size, x1), turning, s=34, color=COLOUR['table'], zorder=2,
                       label='the body turns once' if place == 0 else None)
            for x, values, align, shift in ((x0, still, 'right', -0.42), (x1, turning, 'left', 0.42)):
                ax.plot([x-0.32, x+0.32], [values.mean()]*2, color=INK, lw=2.0, zorder=3)
                ax.text(x+shift, values.mean(), f'{values.mean():.4f}', ha=align, va='center', fontsize=9, color=INK)
            ticks.append(f'{side} side' if 'ratio' not in got else
                         f"{side} side\nratio {got['ratio']:.2f}\nturning better\nin {got['turning_better_in']} of {got['of']} draws")
        ax.set_xticks([0.5, 5.5]); ax.set_xticklabels(ticks, fontsize=9.5); ax.set_xlim(-2.0, 8.0)
        ax.set_yscale('log'); plain_log(ax); ax.set_title(title, loc='left', fontsize=10, color=INK, pad=10)
        ax.grid(color=SPINE, lw=0.6, alpha=0.6, which='major', axis='y'); ax.set_axisbelow(True)
    axes[0].set_ylabel('boundary error of the side\n(fraction of the body radius)')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9.5, loc='upper left', bbox_to_anchor=(0.06, 1.075), ncol=2, labelcolor=INK)
    fig.suptitle('Setting C, the two-cycle table: far and facing side, not turning against turning', x=0.07, ha='left',
                 fontsize=13, fontweight='bold', color=INK, y=1.20)
    fig.text(0.07, 1.085, 'project solver (modal Müller), 5% noise; one dot per noise draw, lines join the same draw, bars and numbers are six-draw means',
             color=MUTED, fontsize=9.5)
    fig.text(0.07, -0.14, f'From the saved records of {run_date} (compare_turns); no new solves.', color=MUTED, fontsize=9)
    fig.savefig(target, bbox_inches='tight'); plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True, help='A, B, D, or C for the figure of both cases of setting C')
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='+', default=[0, 1, 2, 3, 4, 5])
    parser.add_argument('--methods', nargs='+', default=['static', 'sweep', 'penalty', 'table'])
    parser.add_argument('--times', type=float, nargs='+', default=[0.02, 0.26, 0.5, 0.98])
    parser.add_argument('--against-noise', type=float, nargs='+', help='also draw the judged rows against these noise levels')
    parser.add_argument('--out', required=True)
    arguments = parser.parse_args()
    placeholders.refuse(arguments.run_date)
    out = Path(arguments.out); out.mkdir(parents=True, exist_ok=True)
    if arguments.setting == 'C':
        turn_figure(arguments.run_date, out/'case_C_both.png')
        sides_figure(arguments.run_date, out/'sides_C.png')
        turn_animation(arguments.run_date, out/'setting_C_both.gif')
        print(f"wrote {out/'case_C_both.png'}, {out/'sides_C.png'} and {out/'setting_C_both.gif'}")
        return
    lines = {'D': [(0.1, "E4's line: 0.1")], 'A': [(R.FAIL_LINE, f'"each frame alone fails" above {R.FAIL_LINE:g}')]}.get(arguments.setting, [])
    level = f'_noise_{arguments.noise:g}' if arguments.setting == 'A' else ''      # setting A has one pair of files per level
    case = out/f'case_{arguments.setting}{level}.png'
    case_figure(arguments.setting, arguments.noise, arguments.run_date, arguments.draws, arguments.methods,
                arguments.times, case, lines=lines)
    movie = out/f'setting_{arguments.setting}{level}.gif'
    animation(arguments.setting, arguments.noise, arguments.run_date, movie)
    print(f'wrote {case} and {movie}')
    if arguments.against_noise:
        sweep = out/f'error_against_noise_{arguments.setting}.png'
        noise_figure(arguments.setting, arguments.run_date, arguments.against_noise, sweep, arguments.draws)
        print(f'wrote {sweep}')


if __name__ == '__main__':
    main()
