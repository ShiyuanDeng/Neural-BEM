"""Read frozen activity 20 evidence. Write one row per fit and a two-draw outline figure."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from bem_inverse.io import curve_from, read
from .mixed_circle import B, KEYS, S, W, circle, filename

DOC = Path('docs/iterations/choose_measurements_actively/20_fit_mixed_readings_from_the_circle')
NAMES = ('Circle', 'Kite', 'Peanut', 'Star', 'Asymmetric', 'C shape')


def measurements(out):
    assert read(out/'state.json')['status'] == 'complete'
    table, curves = [], {}
    for key in KEYS:
        name = filename(key)
        record, r = [read(out/folder/name) for folder in ('fits', 'scores')]
        assert tuple(record['case']) == tuple(r['case']) == key
        np.testing.assert_array_equal(record['start'], circle())
        stages, warm = record['stages'], record['warmup']
        assert len(stages) == 5 and not any(warm['q'][3:-1]) and not any(stages[0]['q'][3:-1])
        assert r['iterations'] == sum(x['steps'] for x in stages)+warm['iterations']
        assert r['seconds'] >= warm['seconds'] and r['seconds'] == record['seconds']
        for j, x in enumerate(stages, 1):
            assert x['free'] == (4 if j == 1 else 28) and x['N']*5 == j*r['values']
            assert (x['stop'].startswith('misfit')) == (j < 5 and x['M'] <= 1.21*x['N'])
        assert r['passed'] == (r['valid'] and max(r['misfit'], r['fine_misfit']) <= r['limit'])
        assert (r['comparison'] == 'matched') == (max(abs(r['cost_gap']), abs(r['fine_gap'])) <= 1.)
        assert r['values'] == 10*key[2]**(1 if key[3] == 'A' else 2)
        result = dict(zip(('shape', 'draw', 'pairs', 'setup'), key))
        result.update({k: v for k, v in r.items() if k not in ('case', 'errors', 'reference')})
        result.update(reference_cost=r['reference']['cost'], reference_fine_cost=r['reference']['cost_fine'])
        for j, stage in enumerate(stages, 1):
            result[f'iterations_{j}'] = stage['steps']
            result[f'stop_{j}'] = stage['stop']
        table.append(result)
        c = stages[-1]['state']
        curves[key] = S.State(np.array(c['real'])+1j*np.array(c['imag']), c['permittivity']).points(512)
    with (out/'measurements.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, list(table[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(table)
    return curves, {k: r['passed'] for k, r in zip(KEYS, table)}


def figure(curves, passed, target):
    ink, blue, orange = '#233448', '#007399', '#cf481c'
    fig = plt.figure(figsize=(18, 13.1), facecolor='white')
    fig.text(.097, .955, 'Fitted outlines from the centred circle', fontsize=23, color=ink, weight='bold')
    fig.text(.097, .925, 'Each row uses one scale across both pair counts. A cross marks a draw that failed the data check.',
             color=ink, fontsize=13)
    handles = [Line2D([], [], color=c, lw=2, ls=ls, label=text)
               for c, ls, text in [(ink, '-', 'Truth'), (blue, '-', 'Draw 2'), (orange, '--', 'Draw 3')]]
    fig.legend(handles=handles, frameon=False, loc='upper right', bbox_to_anchor=(.985, .98),
               ncol=3, fontsize=13, labelcolor=ink)
    for j, n in enumerate([3, 6]):
        left = .097+.456*j
        fig.text(left+.215, .886, f'{n} pairs', color=ink, fontsize=17, weight='bold', ha='center')
        for col, label in enumerate(['A   Ordinary', 'B   Mixed at A', 'C   Joint', 'R   Repeated']):
            fig.text(left+.108*col+.051, .859, label, color=ink, fontsize=12, ha='center')
    for i, (shape, label) in enumerate(zip(W.SHAPES, NAMES)):
        coeff = curve_from(read(B.INPUTS/'inputs'/shape/'truth.json')).coefficients*S.LENGTH
        truth = S.State(coeff, 16.).points(512)
        points = np.concatenate([truth]+[z for (s, d, n, a), z in curves.items() if s == shape and n in (3, 6)])
        x, y = points.real, points.imag
        cx, cy = (x.min()+x.max())/2, (y.min()+y.max())/2
        radius = .565*max(np.ptp(x), np.ptp(y))
        bottom = .723-.132*i
        fig.text(.087, bottom+.061, label, ha='right', va='center', fontsize=12, weight='bold', color=ink)
        for j, n in enumerate([3, 6]):
            for col, arm in enumerate('ABCR'):
                ax = fig.add_axes([.097+.456*j+.108*col, bottom, .102, .124])
                ax.set(xlim=(cx-radius, cx+radius), ylim=(cy-radius, cy+radius), xticks=[], yticks=[])
                ax.set_aspect('equal')
                ax.set_facecolor('#f5f7f9')
                for spine in ax.spines.values():
                    spine.set_visible(False)
                ax.fill(truth.real, truth.imag, color='#d8e0e7', ec=ink, lw=1.6)
                for draw, color, style in [(2, blue, '-'), (3, orange, '--')]:
                    key = (shape, draw, n, 'B' if n == 3 and arm == 'C' else arm)
                    z = np.r_[curves[key], curves[key][0]]
                    ax.plot(z.real, z.imag, color=color, ls=style, lw=1.45)
                    if not passed[key]:
                        ax.plot(.08 if draw == 2 else .92, .925, 'x', color=color, ms=7,
                                mew=2, transform=ax.transAxes)
    fig.text(.097, .027, 'B and C share the same three-pair fit. Every panel shows the full fit, including failed draws.',
             color=ink, fontsize=12)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    figure(*measurements(args.out), DOC/'figures'/'outlines.png')
