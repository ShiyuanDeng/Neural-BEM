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


def chosen_records(run_date, setting, noise, draws):
    """Per method, one record per draw at its truth-free setting; and the label of that setting."""
    summary = json.loads((R.folder(run_date, setting, noise)/'summary.json').read_text())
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


def noise_figure(setting_name, run_date, levels, target):
    """The judged rows against the noise level: six-draw mean, band from the lowest to the highest draw.

    From each level's ``summary.json``. A row is drawn at a level only when all of the level's draws have a score.
    """
    rows = (('static', lambda v: v['static']), ('alone', lambda v: v['fixed']['alone']),
            ('sweep', lambda v: v['fixed']['sweep']), ('penalty', lambda v: v['fixed']['penalty']),
            ('table', lambda v: v['table_leg']))
    verdicts, draws = {}, set()
    for noise in levels:
        path = R.folder(run_date, setting_name, noise)/'summary.json'
        if path.exists():
            summary = json.loads(path.read_text())
            verdicts[noise] = summary['verdict']
            draws.add(len(summary['draws']))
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
    count = '/'.join(str(n) for n in sorted(draws)) or 'no'
    fig.text(0.11, 0.935, 'Error against noise, project solver (modal Müller).\n'
             f"Lines: mean over the noise draws ({count} at each level); bands: lowest to highest draw."
             + (f"\nNo summary yet: {', '.join(missing)}." if missing else ''), color=MUTED, fontsize=9.5, va='top', linespacing=1.35)
    fig.text(0.11, 0.02, f'From the summaries of {run_date} (results/bem/space_time_shapes); no new solves. '
             'Every method at a setting chosen without the truth.', color=MUTED, fontsize=9)
    fig.savefig(target, bbox_inches='tight'); plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True)
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='+', default=[0, 1, 2, 3, 4, 5])
    parser.add_argument('--methods', nargs='+', default=['static', 'sweep', 'penalty', 'table'])
    parser.add_argument('--times', type=float, nargs='+', default=[0.02, 0.26, 0.5, 0.98])
    parser.add_argument('--against-noise', type=float, nargs='+', help='also draw the judged rows against these noise levels')
    parser.add_argument('--out', required=True)
    arguments = parser.parse_args()
    out = Path(arguments.out); out.mkdir(parents=True, exist_ok=True)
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
        noise_figure(arguments.setting, arguments.run_date, arguments.against_noise, sweep)
        print(f'wrote {sweep}')


if __name__ == '__main__':
    main()
