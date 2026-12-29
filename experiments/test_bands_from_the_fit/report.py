"""Separate decisions and within-shape noise quarters."""
import csv

import numpy as np
from scipy.stats import binomtest

COUNT, PASS_MARK = 100, 91


def stats(values):
    v = [x for x in values if x is not None]
    if not v:
        return dict(n=0)
    return dict(n=len(v), mean=float(np.mean(v)), median=float(np.median(v)),
                minimum=min(v), maximum=max(v))


def group(rows):
    result = dict(n=len(rows), needed_half_mm=stats(r['needed_half_mm'] for r in rows),
                  noise_ss=stats(r['noise_ss'] for r in rows))
    for key in ('local', 'fixed'):
        hits = sum(r[key]['hit'] for r in rows)
        result[key] = dict(hits=hits, width_mm=stats(r[key]['width_mm'] for r in rows),
                           beyond=sum(r[key].get('worst_mm', 0.) > .25 for r in rows),
                           failures=[r['draw'] for r in rows if 'worst_mm' not in r[key]],
                           wilson95=binomtest(hits, len(rows)).proportion_ci(method='wilson') if rows else None)
    return result


def summarize(rows):
    if len({r['shape'] for r in rows}) != 1 or sorted(r['draw'] for r in rows) != list(range(1, COUNT+1)):
        raise ValueError('need draws 1–100 of one shape')
    ordered = sorted(rows, key=lambda r: (r['noise_ss'], r['draw']))
    for i, r in enumerate(ordered):
        r['quarter'] = i//25 + 1
    all_rows = group(rows)
    return dict(overall=all_rows, pass_mark=PASS_MARK, passed=all_rows['local']['hits'] >= PASS_MARK,
                quarters=[group(ordered[i:i+25]) for i in range(0, COUNT, 25)],
                near_blind=group([r for r in rows if r.get('near_blind')]),
                speed_floor=group([r for r in rows if r.get('speed_floor')]),
                local_only=[r['draw'] for r in rows if r['local']['hit'] and not r['fixed']['hit']],
                fixed_only=[r['draw'] for r in rows if r['fixed']['hit'] and not r['local']['hit']],
                arc_width_mm=stats(r.get('arc_width_mm') for r in rows),
                max_width_mm=stats(r.get('max_width_mm') for r in rows))


def table(path, rows):
    def flatten(r):
        row = {k: r.get(k) for k in ('shape', 'draw', 'quarter', 'noise_ss', 'needed_half_mm',
                                     'fit_pass', 'stationary', 'speed_ratio', 'speed_floor',
                                     'singular_ratio', 'near_blind', 'arc_width_mm', 'max_width_mm',
                                     'fixed_radius_mm')}
        row['errors'] = ','.join(r['errors'])
        for key in ('local', 'fixed'):
            for field in ('width_mm', 'hit', 'covered', 'worst_mm'):
                row[key+'_'+field] = r[key].get(field)
        return row

    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(flatten(rows[0])), lineterminator='\n')
        writer.writeheader()
        writer.writerows(map(flatten, rows))
