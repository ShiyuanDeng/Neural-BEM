"""Figures of activity 11, from the saved records only (no fit): end area error per frame, work per frame, and the
drift of the new-policy carry against its no-inheritance fits. Palette and axes as in 07 and 09.

Run from the repository root, EMNerf environment:
    CUDA_VISIBLE_DEVICES= PYTHONPATH=solvers:. python \
        docs/iterations/assess_shape_tracking_ideas/11_test_the_tracking_stop_rule_on_the_sequences/plot_results.py
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_drift_rule as DR  # noqa: E402

from experiments.comparison import track_with_stop_rule_c4 as D  # noqa: E402
from experiments.comparison.report_truth_band_starts import BLUE, GREEN, INK, MUTED, ORANGE, SPINE, SURFACE  # noqa: E402
from bem_inverse.io import read  # noqa: E402

ROOT = D.C.ROOT/'results/bem/stop_rule_c4/2026-12-21'
FIGURES = HERE/'figures'
PURPLE, GOLD = '#7d4fc4', '#b07d12'
FRAMES = (1, 2, 3, 4, 5)
LOW, HIGH, TOP = 3e-3, 600., 300.               # axis limits in %; TOP marks a frame with no usable state
ROWS = (('turning', 'clean'), ('turning', 'd0'), ('deforming', 'clean'), ('deforming', 'd0'))
ROW_NAMES = {('turning', 'clean'): '07 turning, clean', ('turning', 'd0'): '07 turning, 1% noise',
             ('deforming', 'clean'): '09 deforming, clean', ('deforming', 'd0'): '09 deforming, 1% noise'}
LINES = (  # key, label, colour, style, width, where
    ('full', 'full-schedule carry (saved)', BLUE, (0, (4, 2)), 1.2, 'saved'),
    ('carry_rule', 'new-policy carry', BLUE, '-', 2.2, 'new'),
    ('no_inheritance', 'no inheritance (new policy, saved start)', GREEN, '-', 1.4, 'new'),
    ('forecast_rule', 'new-policy forecast', PURPLE, '-', 1.4, 'new'),
    ('capped', '09 capped (saved)', GOLD, (0, (2, 1.5)), 1.2, 'saved'),
    ('cold', 'cold (saved)', MUTED, (0, (1, 1.8)), 1.2, 'saved'))


def record(motion, data_set, scene, frame, key):
    if key == 'full':
        return D.saved_record(motion, data_set, scene, frame, 'previous')
    if key in ('capped', 'cold'):
        return D.saved_record(motion, data_set, scene, frame, key)
    path = D.sequence_folder(ROOT, motion, data_set, scene, frame, key)/'record.json'
    return read(path) if path.is_file() else None


def end(r):
    if r is None:
        return None
    if r.get('reading') in ('unavailable', 'no usable state') or r.get('area_error') is None:
        return 'lost'
    return r['area_error']


def style(ax):
    ax.set_facecolor(SURFACE)
    ax.tick_params(colors=MUTED, labelsize=8)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(SPINE)


def grid(title, subtitle):
    fig, axes = plt.subplots(4, 3, figsize=(13.333, 12.4), facecolor=SURFACE, sharex=True)
    fig.subplots_adjust(left=.085, right=.985, top=.865, bottom=.06, hspace=.34, wspace=.2)
    fig.text(.02, .975, title, fontsize=15, fontweight='bold', color=INK, va='top')
    fig.text(.02, .945, subtitle, fontsize=9.5, color=MUTED, va='top')
    for r, (motion, data_set) in enumerate(ROWS):
        for c, scene in enumerate(D.CASES):
            ax = axes[r, c]
            style(ax)
            if (motion, data_set, scene) not in D.SEQUENCES:
                ax.set_visible(False)
                continue
            ax.set_title(f'{ROW_NAMES[motion, data_set]} · {scene}', fontsize=9.5, color=INK, loc='left')
            ax.set_xticks(FRAMES)
            ax.set_xticklabels([f'{f}\n{D.STEP_DEG[f]}°' for f in FRAMES])
    return fig, axes


def ends_figure():
    fig, axes = grid('The new policy against the full schedule: end area error per frame',
                     'Log scale. Above the dashed 5% line a frame is missed; a cross at the top has no usable state '
                     'or could not be reached.\nStep sizes under the frames are 07\'s turns (09\'s steps match them '
                     'in area error). Frame 1 of the no-inheritance line is the new-policy carry\'s own frame 1.')
    for r, (motion, data_set) in enumerate(ROWS):
        for c, scene in enumerate(D.CASES):
            ax = axes[r, c]
            if not ax.get_visible():
                continue
            ax.axhline(5, color=ORANGE, lw=.9, ls=(0, (5, 3)), zorder=1)
            for k, (key, label, colour, ls, lw, where) in enumerate(LINES):
                if key in ('no_inheritance',) and data_set != 'clean':
                    continue
                if key in ('forecast_rule', 'capped') and motion != 'deforming':
                    continue
                ends = [end(record(motion, data_set, scene, f, key)) for f in FRAMES]
                if key == 'no_inheritance':
                    ends = [end(record(motion, data_set, scene, 1, 'carry_rule')) if f == 1 else e
                            for f, e in zip(FRAMES, ends)]
                if key == 'forecast_rule':
                    ends = [None if f == 1 else e for f, e in zip(FRAMES, ends)]
                x = np.array(FRAMES, float)+(k-2.5)*.03
                y = np.array([np.nan if e in (None, 'lost') else max(100*e, LOW) for e in ends])
                ax.plot(x, y, color=colour, ls=ls, lw=lw, marker='o', ms=3.2 if lw < 2 else 4.5, zorder=3+lw)
                for xi, e in zip(x, ends):
                    if e == 'lost':
                        ax.plot([xi], [TOP], marker='x', color=colour, ms=6, mew=1.6, zorder=6)
            ax.set_yscale('log')
            ax.set_ylim(LOW, HIGH)
            ax.set_yticks([.01, .1, 1, 5, 100])
            ax.set_yticklabels(['0.01%', '0.1%', '1%', '5%', '100%'])
    handles = [Line2D([], [], color=c, ls=ls, lw=lw, marker='o', ms=4) for _, _, c, ls, lw, _ in LINES]
    fig.legend(handles, [label for _, label, *_ in LINES], loc='upper left', bbox_to_anchor=(.02, .925), ncol=6,
               frameon=False, fontsize=8.5, labelcolor=INK)
    save(fig, 'ends_by_frame')


def cost_figure():
    fig, axes = grid('Work per frame: full schedule against the new policy',
                     'Work units at the end of each fit. Bars: full-schedule carry (saved, light) and new-policy carry '
                     '(dark); green: no inheritance. The gold line is 09\'s cap (hand-over at 247 units).')
    for r, (motion, data_set) in enumerate(ROWS):
        for c, scene in enumerate(D.CASES):
            ax = axes[r, c]
            if not ax.get_visible():
                continue
            for k, (key, colour, alpha) in enumerate((('full', BLUE, .35), ('carry_rule', BLUE, 1.),
                                                      ('no_inheritance', GREEN, 1.))):
                if key == 'no_inheritance' and data_set != 'clean':
                    continue
                units = []
                for f in FRAMES:
                    rec = record(motion, data_set, scene, f, key)
                    units.append(rec.get('work_units') if rec and rec.get('attempt') is not None else None)
                x = np.array(FRAMES)+(k-1)*.27
                ax.bar(x, [0 if v is None else v for v in units], width=.26, color=colour, alpha=alpha, zorder=3)
                for xi, v, f in zip(x, units, FRAMES):
                    rec = record(motion, data_set, scene, f, key)
                    if rec and rec.get('outcome') == 'TRIAL_WALL_LIMIT':
                        ax.text(xi, (v or 0)+80, 'wall', rotation=90, fontsize=6.5, color=ORANGE, ha='center',
                                va='bottom')
            if motion == 'deforming':
                ax.axhline(247, color=GOLD, lw=1, zorder=4)
            ax.set_ylim(0, 5600)
    save(fig, 'cost_by_frame')


def drift_figure():
    fig, axes = plt.subplots(1, 2, figsize=(13.333, 4.6), facecolor=SURFACE, sharey=True)
    fig.subplots_adjust(left=.07, right=.985, top=.68, bottom=.14, wspace=.08)
    fig.text(.02, .97, 'Drift: new-policy carry minus its no-inheritance fit, clean sequences', fontsize=15,
             fontweight='bold', color=INK, va='top')
    fig.text(.02, .89, f'Points of area error on frames 2–4. A sequence drifts above the {100*DR.FLOOR:g}-point line on '
             '2 of the 3 frames, or when it loses a frame its no-inheritance fit holds (marked "lost"). '
             '09\'s capped arm, which drifted, is shown for reference against its own exact reference.',
             fontsize=9.5, color=MUTED, va='top', wrap=True)
    for ax, motion in zip(axes, ('turning', 'deforming')):
        style(ax)
        ax.set_title('07 turning' if motion == 'turning' else '09 deforming', fontsize=10, color=INK, loc='left')
        for c, scene in enumerate(D.CASES):
            for k, f in enumerate(D.NO_INHERITANCE_FRAMES):
                x = c*4+k
                ours = end(record(motion, 'clean', scene, f, 'carry_rule'))
                ref = end(record(motion, 'clean', scene, f, 'no_inheritance'))
                if ours not in (None, 'lost') and ref not in (None, 'lost'):
                    value = 100*(ours-ref)
                    ax.bar(x, value, width=.42, color=BLUE, zorder=3)
                    if ours > DR.LINE >= ref:
                        ax.text(x, max(value, 0)+.1, 'lost', fontsize=7, color=ORANGE, ha='center', va='bottom')
                elif ours in (None, 'lost') and ref not in (None, 'lost'):
                    ax.text(x, .1, 'lost\n(no state)', fontsize=7, color=ORANGE, ha='center', va='bottom')
                if motion == 'deforming':
                    capped = D.saved_record(motion, 'clean', scene, f, 'capped')
                    carry = D.saved_record(motion, 'clean', scene, f, 'previous')
                    rows = [x_ for x_ in read(D.RUNS[motion]/carry['trace'])['rows']
                            if x_['work_units'] <= DR.CAPPED_STOP]
                    ax.bar(x+.42, 100*(capped['area_error']-rows[-1]['area_error']), width=.42, color=GOLD,
                           zorder=3)
            ax.text(c*4+1+(.2 if motion == 'deforming' else 0), -0.12, scene, transform=ax.get_xaxis_transform(),
                    ha='center', va='top', fontsize=9, color=INK)
        ax.axhline(100*DR.FLOOR, color=ORANGE, lw=1, ls=(0, (5, 3)), zorder=2)
        ax.axhline(0, color=SPINE, lw=.8, zorder=2)
        ticks = [c*4+k+(.21 if motion == 'deforming' else 0) for c in range(3) for k in range(3)]
        ax.set_xticks(ticks)
        ax.set_xticklabels([f'f{f}' for _ in range(3) for f in D.NO_INHERITANCE_FRAMES])
        ax.set_yscale('symlog', linthresh=1)
        ax.set_ylim(-.5, 15)
        ax.set_yticks([-.25, 0, .25, 1, 10])
        ax.set_yticklabels(['−0.25', '0', '0.25', '1', '10'])
        ax.tick_params(labelleft=True)
        ax.set_ylabel('points (symmetric log)', color=MUTED, fontsize=9)
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GOLD),
               Line2D([], [], color=ORANGE, ls=(0, (5, 3)))]
    fig.legend(handles, ['new-policy carry', '09 capped (saved)', f'{100*DR.FLOOR:g}-point floor'],
               loc='upper left', bbox_to_anchor=(.02, .8), ncol=3, frameon=False, fontsize=8.5, labelcolor=INK)
    save(fig, 'drift_clean')


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    for suffix in ('png', 'pdf'):
        fig.savefig(FIGURES/f'{name}.{suffix}', dpi=150, facecolor=SURFACE, metadata=dict(CreationDate=None)
                    if suffix == 'pdf' else None)
    plt.close(fig)


if __name__ == '__main__':
    ends_figure()
    cost_figure()
    drift_figure()
