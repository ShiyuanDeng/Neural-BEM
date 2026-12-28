"""Show the two largest differences between the fixed fallback and original grid, from saved fits."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter


def plot(steps, output):
    rows = [json.loads(line) for line in steps.read_text().splitlines()]
    ink, muted, blue, red = '#172e42', '#475f72', '#1b6597', '#b34424'
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 5.1), sharey=True)
    fig.subplots_adjust(left=.098, right=.96, top=.70, bottom=.22, wspace=.14)
    fig.text(.04, .895, 'Where the fixed fallback lost accuracy', color=ink, weight='bold', fontsize=18)
    fig.text(.04, .828, 'Missing plus excess area as a percentage of true area. Both policies start from the same three pairs.',
             color=muted, fontsize=10.3)
    for ax, name, title in zip(axes, ['peanut', 'c_shape'], ['Peanut', 'C shape']):
        ax.set_title(title, color=ink, weight='bold', loc='left', pad=10)
        ax.set(xticks=[3, 4, 5, 6], xlim=(2.84, 6.18), ylim=(-4, 247), yticks=np.arange(0, 241, 50))
        ax.yaxis.set_major_formatter(PercentFormatter(100))
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, colors=muted, pad=5)
        ax.grid(axis='y', color='#e0e7ea')
        ax.set_axisbelow(True)
        ax.set_xlabel('Pairs measured', color=muted, labelpad=6)
        for policy, label, color, marker in [('old_grid', 'Original grid', blue, 'o'),
                                             ('checked_grid', 'Fixed fallback', red, 's')]:
            block = [x for x in rows if x['shape']==name and x['policy'] in (policy, 'shared')]
            block.sort(key=lambda x: (x['repeat'], x['n']))
            values = 100*np.array([x['errors']['area_error'] for x in block]).reshape(2, 4)
            counts = np.arange(3, 7)
            ax.fill_between(counts, values.min(0), values.max(0), color=color, alpha=.14, linewidth=0)
            ax.plot(counts, values.mean(0), marker=marker, lw=2.2, ms=6, color=color, label=label)
            if policy == 'checked_grid':
                position = values.mean(0).argmax()
                value = values.mean(0)[position]
                ax.annotate(f'{value:.1f}%', (3+position, value),
                            xytext=(-8, -4) if position==3 else (0, 8), textcoords='offset points',
                            ha='right' if position==3 else 'center', color=color, weight='bold')
    axes[1].legend(loc='upper right', frameon=False, fontsize=10, labelcolor=ink)
    fig.text(.04, .044, 'Lines show the mean of two draws. Shading spans the draws. Values here are uncapped.',
             color=muted, fontsize=10)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150, facecolor='white')
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('steps', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    plot(args.steps, args.output)
