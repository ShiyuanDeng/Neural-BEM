"""The main figure of the activity: what a rule for the next pair wins over a fixed layout, and how much there is to win.

Owner: investigator-pairs. It reads saved results only (no fits, no solves) and writes
``docs/iterations/choose_measurements_actively/03_find_a_rule_for_the_next_pair_on_a_circle/figures/next_pair_on_a_circle.png``.

    python -m experiments.choose_next_pair.figure [--decisive round2_three_fixed_then_rule] [--control round2_swapped_picks]

Panel A: mean area error by number of pairs on the shapes of the decisive run (fixed layouts, the rule, the control with
swapped picks, the pick with the truth's linear model). Panel B: each rule's third pair on the fresh-noise table, less the
fixed pair. Panel C: the room for a per-shape pick in the linear look with the truth, by setting.
Colours and layout follow the shape-continuation videos (surface, ink, muted, the three track colours).
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from . import report as P
from .run_round import OUT

SURFACE, INK, MUTED, SPINE = '#fcfcfb', '#0b0b0b', '#52514e', '#c9c8c2'
BLUE, ORANGE, GREEN, AMBER = '#2a78d6', '#eb6834', '#1baf7a', '#eda100'
FIGURES = Path('docs/iterations/choose_measurements_actively/03_find_a_rule_for_the_next_pair_on_a_circle/figures')

RULE_NAMES = {'information': 'information gain', 'information@valley': 'information gain,\nmean over the valley',
              'profiled@valley': "the user's formula\non the valley's ends", 'raw@valley': "raw gap between\nthe valley's ends",
              'aimed': 'close pair aimed at\nthe fitted centre', 'oracle': "truth's linear model\n(reads the truth)"}


def style(axis, title, detail):
    axis.set_facecolor(SURFACE)
    for side in ('top', 'right'):
        axis.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        axis.spines[side].set_color(SPINE)
    axis.tick_params(colors=MUTED, labelsize=8.5, length=3, color=SPINE)
    axis.set_title(title, loc='left', fontsize=11, fontweight='bold', color=INK, pad=22)
    axis.text(0, 1.035, detail, transform=axis.transAxes, fontsize=8.5, color=MUTED, va='bottom')


def by_pairs(axis, decisive, control, detail):
    rows = [r for name in list(decisive)+list(control or []) if (OUT/name/'rows.jsonl').exists() for r in P.read(name)]
    seeds = sorted({r['seed'] for r in rows})
    arms = [('layout:free', 'fixed layout of each count', BLUE, '-'), ('information@valley', 'rule: information gain,\nmean over the valley', GREEN, '-'),
            ('given:swapped', "control: another shape's picks", ORANGE, '-'), ('random', 'control: random pairs', AMBER, '-'),
            ('oracle', "truth's linear model (reads the truth)", MUTED, (0, (6, 4)))]
    ends = []
    for arm, name, colour, dash in arms:
        own = [r for r in rows if r['arm'] == arm]
        if not own:
            continue
        counts = sorted({r['n'] for r in own})
        means = [np.mean([P.value(r, 'area_error') for r in own if r['n'] == n]) for n in counts]
        axis.plot(counts, means, color=colour, lw=1.5 if arm == 'oracle' else 2, ls=dash, solid_capstyle='round', label=name, zorder=3)
        if arm != 'oracle':
            axis.plot(counts, means, 'o', color=colour, ms=7, mec=SURFACE, mew=2, zorder=4)
        ends.append((means[-1], f'{means[-1]:.3f}', colour))
    axis.set_xticks([3, 4, 5, 6])
    axis.set_xlim(2.8, 6.45)
    axis.set_ylim(0, None)
    ends.sort()
    points = axis.get_position().height*axis.figure.get_figheight()*72/axis.get_ylim()[1]     # points of paper for one unit of error
    low = [e[0] for e in ends]
    for k in range(1, len(low)):                                                 # end labels 11 points apart at least, never stacked
        low[k] = max(low[k], low[k-1]+11/points)
    for (value, text, colour), y in zip(ends, low):
        axis.annotate(text, (6, value), xytext=(9, (y-value)*points), textcoords='offset points', fontsize=8.5, color=INK, va='center')
    axis.set_xlabel('number of pairs (the first three are fixed)', fontsize=9, color=MUTED)
    axis.set_ylabel('mean area error', fontsize=9, color=MUTED)
    axis.grid(axis='y', color=SPINE, lw=0.6, alpha=0.6)
    axis.set_axisbelow(True)
    axis.legend(frameon=False, fontsize=8, labelcolor=INK, loc='lower left', handlelength=2.2)
    at = {(r['arm'], r['n'], r['seed']): r for r in rows}
    if all((arm, n, seed) in at for arm in ('layout:free', 'information@valley') for n in (4, 5, 6) for seed in seeds):
        gap = P.interval([np.mean([P.value(at['information@valley', n, seed], 'area_error')-P.value(at['layout:free', n, seed], 'area_error') for n in (4, 5, 6)]) for seed in seeds])
        axis.text(0.98, 0.97, f'rule less fixed layouts, pairs 4 to 6:\n{gap[0]:+.3f} [{gap[1]:+.3f}, {gap[2]:+.3f}] (95%)', transform=axis.transAxes, ha='right', va='top', fontsize=8.5, color=INK)
    style(axis, 'Pairs 4 to 6: the rule against fixed layouts', detail.format(shapes=len(seeds)))


def third_pair(axis):
    table = json.loads((OUT/'round0'/'rules_against_expected_main.json').read_text())
    rows = []
    for rule, name in RULE_NAMES.items():
        own = [t['rules'][rule]['area_error']-t['untuned'] for t in table.values() if rule in t['rules']]
        rows.append((name, *P.interval(own), rule == 'oracle'))
    plan = OUT/'round0'/'plan_main_report.json'
    if plan.exists():
        gap = json.loads(plan.read_text())['area_error']['gaps']['plan_valley_minus_untuned_pair']
        rows.insert(-1, ('plan by simulated refits\n(16 shapes, 46,700 solves)', gap['mean'], gap['low'], gap['high'], False))
    ceiling = np.mean([t['ceiling']-t['untuned'] for t in table.values()])
    average = np.mean([t['average']-t['untuned'] for t in table.values()])
    at = np.arange(len(rows))[::-1]
    axis.axvline(0, color=MUTED, lw=1.5, ls=(0, (6, 4)), zorder=1)
    axis.text(0, len(rows)-0.42, 'fixed pair (48,50)', fontsize=8, color=MUTED, ha='center', va='bottom')
    for y, (name, mean, low, high, reads_truth) in zip(at, rows):
        colour = MUTED if reads_truth else BLUE
        axis.plot([low, high], [y, y], color=colour, lw=2, solid_capstyle='round', zorder=2)
        axis.plot([mean], [y], 'o', color=colour, ms=8, mec=SURFACE, mew=2, zorder=3)
    axis.axvline(ceiling, color=GREEN, lw=1.5, zorder=1)
    axis.text(ceiling-0.003, -1.25, f'best pair of each shape,\nwith the truth ({ceiling:+.3f})', fontsize=8, color=INK, ha='right', va='center')
    axis.axvline(average, color=ORANGE, lw=1.5, zorder=1)
    axis.text(average+0.003, -1.25, f'an average pair\n({average:+.3f})', fontsize=8, color=INK, ha='left', va='center')
    axis.set_yticks(at)
    axis.set_yticklabels([r[0] for r in rows], fontsize=8.5, color=INK)
    axis.set_ylim(-1.8, len(rows)-0.3)
    axis.set_xlim(min(ceiling, -0.03)-0.062, max(average, 0.065)+0.012)
    axis.set_xlabel('area error after the third pair, less the fixed pair [95%]', fontsize=9, color=MUTED)
    axis.grid(axis='x', color=SPINE, lw=0.6, alpha=0.6)
    axis.set_axisbelow(True)
    style(axis, 'Third pair: no pick beats one good fixed pair', f'{len(table)} shapes, each pick scored on six fresh noise draws; left of the line is better')


def room(axis):
    found = json.loads((OUT/'room'/'room.json').read_text())
    rows = []
    for bodies in ('as now', 'further out', 'longer', 'further out and longer'):
        for noise in ('5%', '2%', '1%'):
            one = found[f'{bodies} | third pair, from (0,2),(24,26) | {noise}']
            rows.append((f'{bodies}, noise {noise}', 100*one['room'], *(100*v for v in one['room_interval'])))
    at = np.arange(len(rows))[::-1]
    for y, (name, mean, low, high) in zip(at, rows):
        axis.plot([low, high], [y, y], color=BLUE, lw=2, solid_capstyle='round', zorder=2)
        axis.plot([mean], [y], 'o', color=BLUE, ms=8, mec=SURFACE, mew=2, zorder=3)
    for y in (2.5, 5.5, 8.5):
        axis.axhline(y, color=SPINE, lw=0.6)
    axis.set_yticks(at)
    axis.set_yticklabels([r[0] for r in rows], fontsize=8.5, color=INK)
    axis.set_xlim(0, 40)
    axis.set_ylim(-0.75, len(rows)-0.3)
    axis.set_xlabel("room for a per-shape pick, % of the best fixed pair's error [95%]", fontsize=9, color=MUTED)
    axis.grid(axis='x', color=SPINE, lw=0.6, alpha=0.6)
    axis.set_axisbelow(True)
    style(axis, 'How much a per-shape pick could win', 'third pair, linear model at the truth, 96 shapes a setting')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--decisive', nargs='+', default=['round2_three_fixed_then_rule'], help='the runs of panel A (disjoint seeds)')
    parser.add_argument('--control', nargs='*', default=['round2_swapped_picks'], help='runs with the swapped picks of the same shapes')
    parser.add_argument('--detail', default='{shapes} development shapes no run had used; lower is better', help="panel A's second line")
    parser.add_argument('--foot', default='development shapes only', help='what the shapes of the figure are, for the foot line')
    parser.add_argument('--name', default='next_pair_on_a_circle.png')
    args = parser.parse_args()
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.edgecolor': SPINE})
    figure, axes = plt.subplots(1, 3, figsize=(17.5, 5.6), facecolor=SURFACE, gridspec_kw=dict(width_ratios=(1, 1.05, 1.05), wspace=0.62))
    if (OUT/args.decisive[0]/'rows.jsonl').exists():
        by_pairs(axes[0], args.decisive, args.control, args.detail)
    third_pair(axes[1])
    room(axes[2])
    figure.text(0.012, 0.012, 'One body on a ring of 72 antenna places, five frequencies, 5% noise; '+args.foot+'; saved fits, no new solves. '
                'Area error = (missing + excess area) / true area.', fontsize=8, color=MUTED)
    figure.subplots_adjust(left=0.05, right=0.985, top=0.84, bottom=0.2)
    FIGURES.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURES/args.name, dpi=170, facecolor=SURFACE)
    print(FIGURES/args.name)


if __name__ == '__main__':
    main()
