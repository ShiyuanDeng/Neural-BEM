"""Plot the activity 06 grid from its combined summary without rerunning fits."""

import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

def main():
    root = Path('results/shape_uncertainty/2026-12-27_finish_the_local_profiles')
    output = Path('docs/iterations/quantify_shape_uncertainty/06_finish_the_local_profiles/figures')
    summary = json.loads((root / 'summary.json').read_text())
    fig, panels = plt.subplots(3, 2, figsize=(9.6, 8.4), sharex=True)
    styles = {'fit': ('#164e66', 'o', '-'), 'fine': ('#bd5538', 's', '--')}
    for row, profile in enumerate(summary['profiles']):
        for col, quantity in enumerate(('area', 'permittivity')):
            ax = panels[row, col]
            scores = []
            timeouts = 0
            sd = profile['scales']['fit'][quantity]
            x = np.linspace(-3.08, 3.08, 121)
            ax.plot(x, x*x, color='#8a92a0', lw=1.25, linestyle=':', zorder=1)
            ax.axhline(3.841, color='#646970', lw=.95, linestyle=(0, (5, 3)), zorder=1)
            for resolution, (color, marker, line) in styles.items():
                for side in profile['profiles'][quantity]['sides'][resolution].values():
                    continuous = profile['centres'][resolution]['status'] == 'converged'
                    series = [(0.,0.)] if continuous else []
                    for point in side['grid']:
                        offset, rise = point['offset']/sd, point['rise']
                        accepted = point['status'] == 'converged'
                        timeouts += point['status'].endswith('timeout')
                        if rise is not None:
                            scores.append(rise)
                        if continuous and accepted:
                            series.append((offset,rise))
                        else:
                            continuous = False
                            if rise is not None:
                                ax.plot(offset, rise, marker=marker if accepted else 'x',
                                        color=color, mfc='none', ms=5.7, linestyle='none', zorder=4)
                    if series:
                        xs, ys = zip(*series)
                        ax.plot(xs, ys, color=color, ls=line, marker=marker, ms=4.0, lw=1.5,
                                mfc=color if resolution=='fit' else 'white', zorder=2 if resolution=='fit' else 3)
            ax.set(xlim=(-3.2,3.2), xticks=(-3,-2,-1,0,1,2,3))
            name = 'FEW 124' if profile['case']=='few124' else 'MIDDLE 163'
            ax.set_title(f'{name} {profile["family"]}  ·  Log {quantity}', loc='left', weight='bold', fontsize=11, pad=15)
            ax.text(.99, 1.018, f'SD {sd:.4f}', ha='right', va='bottom', transform=ax.transAxes,
                    color='#49505b', fontsize=8.4)
            if profile['family'] == 'D':
                ax.set_yscale('symlog', linthresh=1)
                ax.set_ylim(min(-0.15, min(scores)), max(scores) * 1.6)
                ax.set_yticks([0, 1, 10, 100], labels=['0', '1', '10', '100'])
                ax.set_yticks([], minor=True)
                suffix = '' if timeouts == 1 else 's'
                ax.text(0, -.35, f'{timeouts} timeout{suffix} without scores', transform=ax.transAxes,
                        color='#49505b', fontsize=9)
            ax.spines[['top','right']].set_visible(False)
            ax.spines[['left','bottom']].set_color('#9299a1')
            ax.tick_params(labelsize=9)
            if col==0:
                ax.set_ylabel('Rise in S', fontsize=10)
            if row==2:
                ax.set_xlabel('Offset / saved working-resolution SD', fontsize=10)
    handles = [
        Line2D([],[],color=styles['fit'][0], marker='o', label='Working resolution'),
        Line2D([],[],color=styles['fine'][0], marker='s',mfc='white',linestyle='--',label='Fine resolution'),
        Line2D([],[],color='#8a92a0',linestyle=':',label='Saved quadratic'),
        Line2D([],[],color='#646970',linestyle=(0,(5,3)),label='Rise of 3.841'),
        Line2D([],[],color='#646970',marker='x',linestyle='none',label='Unresolved target with score'),
    ]
    fig.legend(handles=handles,loc='upper center',ncol=3,frameon=False,fontsize=9.4,bbox_to_anchor=(.5,.985))
    fig.subplots_adjust(top=.88, bottom=.135, left=.09, right=.98, hspace=.49, wspace=.22)
    output.mkdir(exist_ok=True)
    fig.savefig(output / 'profile_comparison.png', dpi=190)


if __name__ == "__main__":
    main()
