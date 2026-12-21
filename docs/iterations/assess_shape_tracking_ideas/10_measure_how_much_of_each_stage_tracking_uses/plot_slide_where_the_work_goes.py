"""Activity 10, redrawn for the overnight one-page summary: where a tracking fit's work goes, stage by stage.

Left: each tracked fit at contrast 4 (07 and 09) as one bar of work units, coloured by stage, with the points where it
is first within 5% and where it settles. Right: the replay of "hand over after stage 1 / stage 3" against the full
schedule, read from the Q6 table of count_stage_use_output.md.

Reads saved records through count_stage_use.load_c4 (no solver import, no fit, no GPU).
Run from the repository root:
    CUDA_VISIBLE_DEVICES= ~/miniconda3/envs/EMNerf/bin/python \
        docs/iterations/assess_shape_tracking_ideas/10_measure_how_much_of_each_stage_tracking_uses/plot_slide_where_the_work_goes.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import count_stage_use as csu  # noqa: E402

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
GREEN = '#1baf7a'
STAGE_COLOUR = ['#123a6b', '#2a78d6', '#9cc7f2']        # stages 1, 2, 3 (1500-unit quota each)
LATE = '#dcdad3'                                         # stages 4 to 15 (304-unit quota each)
GROUPS = [('clean', 5, 'clean, 5° steps'), ('clean', 15, 'clean, 15° steps'),
          ('d0', 5, '1% noise, 5° steps'), ('d0', 15, '1% noise, 15° steps')]


def replay_table():
    """Q6 'Tracked fits, by data and step size': {(rule, group): (seconds median, area % median, within 5%)}."""
    text = (HERE/'count_stage_use_output.md').read_text()
    block = text.split('## Q6.')[1].split('#### Tracked fits, by data and step size')[1].split('####')[0]
    table = {}
    for line in block.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) != 11 or cells[0] in ('rule', '---'):
            continue
        rule, group = cells[0], cells[1]
        seconds = float(cells[6].split()[0])
        area = float(cells[7].split()[0])
        within = cells[10].split('/')[0].strip()
        table[(rule, group)] = (seconds, area, int(within), int(cells[2]))
    return table


def main():
    fits, *_ = csu.load_c4()
    tracked = [f for f in fits if f['group'] == 'tracked']
    replay = replay_table()

    fig = plt.figure(figsize=(13.333, 6.6), facecolor=SURFACE)
    ax = fig.add_axes([.125, .17, .50, .63], facecolor=SURFACE)
    bx = fig.add_axes([.775, .17, .205, .63], facecolor=SURFACE)
    fig.text(.03, .955, 'A tracking fit is within 5% early in stage 1, then keeps running: '
             'median 94% of its work comes after that point', fontsize=14.5, fontweight='bold', color=INK, va='top')
    fig.text(.03, .895, 'Activity 10, read from the saved records of activities 07 (turns) and 09 (stretches) at '
             'contrast 4: the 52 fits that tracked. No new fits.', fontsize=10, color=MUTED, va='top')

    # ---- left: one bar per fit
    y, ticks, labels, after = 0., [], [], []
    for ds, step, label in GROUPS:
        group = sorted([f for f in tracked if f['data_set'] == ds and f['step'] == step], key=lambda f: f['units'])
        top = y
        for f in group:
            entries = [(r['stage'], r['work_units']) for r in f['rows'] if r['iteration'] == 0]
            edges = [0.] + [u for _, u in entries[1:]] + [f['units']]
            for k, (stage, _) in enumerate(entries):
                i = csu.STAGES.index(stage)
                colour = STAGE_COLOUR[i] if i < 3 else LATE
                ax.barh(-y, edges[k+1]-edges[k], left=edges[k], height=.78, color=colour, lw=.5, ec=SURFACE)
            p = csu.points(f)
            first = f['rows'][p['first']]['work_units']
            settled = f['rows'][p['settled']]['work_units']
            after.append((f['units']-first)/f['units'])
            ax.plot(first, -y, marker='|', ms=7.5, mew=2.4, color=GREEN, zorder=4)
            ax.plot(settled, -y, marker='o', ms=3.4, mfc=SURFACE, mec=INK, mew=.9, zorder=4)
            y += 1
        ticks.append(-(top+y-1)/2)
        labels.append(f'{label}\n{len(group)} fits')
        y += 1.6
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=9.5, color=INK, linespacing=1.3)
    ax.tick_params(axis='y', length=0, pad=8)
    ax.tick_params(axis='x', colors=MUTED, labelsize=9)
    ax.set_xlim(0, 5000)
    ax.set_ylim(-y+1.2, 1.2)
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(SPINE)
    ax.set_xlabel('work units into the fit (one forward batch at 19 frequencies = 19 units)', fontsize=9.5, color=MUTED)
    ax.set_title('Each tracked fit, as one bar of work, coloured by stage', fontsize=11, fontweight='bold',
                 color=INK, loc='left', pad=22)
    ax.text(0, 1.012, f'Median share of work after the fit is first within 5%: '
            f'{100*np.median(after):.0f}%', transform=ax.transAxes, fontsize=9.5, color=MUTED, va='bottom')
    handles = [Patch(color=c, label=f'stage {k+1}') for k, c in enumerate(STAGE_COLOUR)]
    handles += [Patch(color=LATE, label='stages 4–15'),
                Line2D([], [], color=GREEN, marker='|', ms=8, mew=2.4, lw=0, label='first within 5%'),
                Line2D([], [], color=INK, marker='o', ms=4, mfc=SURFACE, mew=.9, lw=0,
                       label='settled (final error + 0.1 point)')]
    ax.legend(handles=handles, loc='lower right', frameon=False, fontsize=8.8, labelcolor=INK, ncol=1,
              bbox_to_anchor=(1.0, .0))

    # ---- right: replay of hand-over after stage 1 / stage 3 against the full schedule
    rules = [('F(1)', 'stop after stage 1', STAGE_COLOUR[0]), ('F(3)', 'stop after stage 3', STAGE_COLOUR[2]),
             ('full schedule', 'full schedule', '#8f8d86')]
    names = {'clean': 'clean', 'd0': 'noisy'}
    ticklabels = []
    for row, (ds, step, label) in enumerate(GROUPS):
        key = f'{names[ds]} {step}°'
        xs = [replay[(rule, key)][0] for rule, *_ in rules]
        bx.plot([min(xs), max(xs)], [-row, -row], color=SPINE, lw=1.4, zorder=1)
        for j, (rule, _, colour) in enumerate(rules):
            seconds, area, within, n = replay[(rule, key)]
            bx.plot(seconds, -row, 'o', ms=8.5, color=colour, mec=INK if j == 1 else colour, mew=.7, zorder=3)
            bx.text(seconds, -row+(.17 if j != 1 else -.17), f'{area:.2f}%', ha='center',
                    va='bottom' if j != 1 else 'top', fontsize=8.6, color=INK)
        n = replay[('full schedule', key)][3]
        lost = n-min(replay[(rule, key)][2] for rule, *_ in rules)
        ticklabels.append(f'{label}\n' + (f'early stops: {lost} of {n} > 5%' if lost else f'all {n} within 5%'))
    bx.set_yticks([-r for r in range(len(GROUPS))])
    bx.set_yticklabels(ticklabels, fontsize=9.2, color=INK, linespacing=1.35)
    bx.tick_params(axis='y', length=0, pad=6)
    bx.tick_params(axis='x', colors=MUTED, labelsize=9)
    bx.set_ylim(-len(GROUPS)+.35, .75)
    bx.set_xlim(0, 28.5)
    for side in ('top', 'right', 'left'):
        bx.spines[side].set_visible(False)
    bx.spines['bottom'].set_color(SPINE)
    bx.set_xlabel('median seconds on the fit clock\n(GPU alone; setup ~2.9 s apart)', fontsize=9.5, color=MUTED)
    bx.set_title('Replay: stop earlier', fontsize=11, fontweight='bold', color=INK, loc='left', pad=22)
    bx.text(0, 1.012, 'Label: median area error at hand-over', transform=bx.transAxes, fontsize=9.5,
            color=MUTED, va='bottom')
    bx.legend(handles=[Line2D([], [], marker='o', lw=0, ms=7.5, color=c, mec=INK if j == 1 else c, mew=.7, label=t)
                       for j, (_, t, c) in enumerate(rules)],
              loc='lower right', frameon=False, fontsize=8.8, labelcolor=INK, bbox_to_anchor=(1.02, -.02))

    fig.text(.03, .02, 'Area error: missing plus extra area over the true area, no alignment. "Settled": first step '
             'within 0.1 point of the fit\'s final error (uses the truth). Each replayed frame starts from its saved '
             'start, so drift along a\nsequence is not shown. Source: activity 10 count_stage_use_output.md (Q3a, Q5, '
             'Q6); records in results/bem/turning_target_c4/2026-12-20 and deforming_target_c4/2026-12-21.',
             fontsize=7.8, color=MUTED, va='bottom', linespacing=1.5)
    (HERE/'figures').mkdir(exist_ok=True)
    for suffix in ('png', 'pdf'):
        fig.savefig(HERE/'figures'/f'slide_where_the_work_goes.{suffix}', dpi=200, facecolor=SURFACE)
    plt.close(fig)
    print(f'{len(tracked)} tracked fits; median share after first within 5%: {np.median(after):.3f}')


if __name__ == '__main__':
    main()
