"""Plot just the choice with an identical starting fit, using saved rows only."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(steps, output):
    rows = [json.loads(line) for line in steps.read_text().splitlines()]
    grid = {(r['shape'], r['repeat']): r for r in rows if r['n'] == 4 and r['arm'] == 'grid'}
    free = [r for r in rows if r['n'] == 4 and r['arm'] == 'free']
    matched = [grid[r['shape'], r['repeat']] for r in free]
    gain = [r['pick']['gain']-b['pick']['gain'] for r, b in zip(free, matched)]
    reduction = [100*(b['capped_area']-r['capped_area']) for r, b in zip(free, matched)]
    names = [r['shape'].capitalize() + '  ·  ' + str(r['repeat']+1) for r in free]
    ink, muted, teal, rust = '#142a3b', '#4c6170', '#007865', '#b44128'
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.3), gridspec_kw=dict(width_ratios=(1, 1.2)))
    fig.subplots_adjust(left=.155, right=.96, bottom=.17, top=.72, wspace=.16)
    fig.text(.042, .902, 'What changed at the fourth pair?', fontsize=19, weight='bold', color=ink)
    fig.text(.043, .84, 'Free angles versus the old grid, starting from the same three readings and fit. '
             'Each shape has two noise draws.', fontsize=10.5, color=muted)
    y = np.arange(len(free))
    for ax, values, title, unit, limits, ticks in zip(axes, (gain, reduction),
            ('Extra predicted information', 'Reduction in area error'),
            ('Free minus grid, in nats', 'Grid minus free, in percentage points'),
            ((0, .125), (-1.18, .41)), ([0., .025, .05, .075, .1], [-1., -.75, -.5, -.25, 0., .25])):
        ax.set_title(title, fontsize=12, color=ink, weight='bold', loc='left', pad=10)
        ax.set(xlim=limits, ylim=(len(free)-.5, -.5), xticks=ticks)
        ax.set_xlabel(unit, color=muted, fontsize=10, labelpad=8)
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.grid(axis='x', color='#e2e9eb', lw=.75)
        ax.axvline(0, lw=1., color=muted)
        for edge in np.arange(1.5, len(free)-1, 2.):
            ax.axhline(edge, color='#e2e9eb', lw=.8)
        ax.tick_params(axis='both', length=0, pad=6, colors=muted, labelsize=9.5)
        ax.set_yticks(y, names if ax is axes[0] else ['']*len(y), color=ink)
        for i, val in enumerate(values):
            color = '#315f98' if ax is axes[0] else (teal if val > 0 else rust)
            ax.barh(i, val, color=color, height=.46)
            ax.annotate(f'{val:+.3f}', (val, i), xytext=(5 if val >= 0 else -5, 0), textcoords='offset points',
                        ha='left' if val >= 0 else 'right', va='center', color=color, fontsize=9.5, weight='bold')
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=160, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('steps', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.steps, args.output)
