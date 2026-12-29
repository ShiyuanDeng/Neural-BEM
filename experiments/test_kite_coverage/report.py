"""Paired counts from the single scoring pass, retaining every attempt."""
from collections import Counter
import csv

import numpy as np
from scipy.stats import binomtest

from .bands import TOLERANCE_MM

COUNT = 100
PASS_MARK = 91
METHODS = ('expanded', 'plain', 'fixed')


def widths(rows, method):
    values = [r[method]['width_mm'] for r in rows if r[method]['width_mm'] is not None]
    if not values:
        return dict(n=0)
    return dict(n=len(values), mean=float(np.mean(values)), median=float(np.median(values)),
                minimum=min(values), maximum=max(values), at_most_4=sum(w <= 4 for w in values))


def rates(rows, method):
    hits = sum(r[method]['hit'] for r in rows)
    n = len(rows)
    distances = [r[method]['worst_mm'] for r in rows if 'worst_mm' in r[method]]
    return dict(hits=hits, attempts=n, misses=n-hits, missing_distance=n-len(distances),
                beyond=sum(d > TOLERANCE_MM for d in distances), worst_mm=max(distances, default=None),
                wilson95=binomtest(hits, n).proportion_ci(method='wilson') if n else None,
                misses_wilson95=binomtest(n-hits, n).proportion_ci(method='wilson') if n else None,
                width_mm=widths(rows, method))


def diagnostic_counts(rows, key):
    groups = [r['standins'][key] for r in rows if key in r.get('standins', {})]
    checked = [g for g in groups if g['held'] is not None]
    passing = sum(g['passing'] for g in checked)
    return dict(draws=len(checked), passing=passing, held=sum(g['held'] for g in checked),
                beyond=sum(g['beyond'] for g in checked),
                unchecked=sum(g['passing'] for g in groups if g['held'] is None),
                worst_mm=max((g['worst_mm'] for g in checked if g['passing']), default=None),
                mean_width_mm=sum(g['width_mm']*g['passing'] for g in checked)/passing if passing else None)


def interpretation(hits):
    if hits < PASS_MARK:
        return 'below 95%'
    if hits < 96:
        return 'neither below 95% nor at least 90% shown'
    return 'at least 90%'


def summary(rows):
    if sorted(r['draw'] for r in rows) != list(range(1, COUNT + 1)):
        raise ValueError('expected the complete test roster')
    passing = [r for r in rows if r['truth_pass'] is True]
    predicted = [r for r in passing if r['forecast'] is not None]
    groups = dict(all_attempts=rows, truth_pass=passing,
                  truth_rejected=[r for r in rows if r['truth_pass'] is False],
                  returned=[r for r in rows if r['expanded']['width_mm'] is not None],
                  stopped_growing=[r for r in rows if r['stable']],
                  growing=[r for r in rows if r['stable'] is False])
    counts = {name: {method: rates(group, method) for method in METHODS} for name, group in groups.items()}
    wins = sum(r['expanded']['hit'] and not r['plain']['hit'] for r in rows)
    losses = sum(r['plain']['hit'] and not r['expanded']['hit'] for r in rows)
    p = binomtest(wins, wins + losses).pvalue if wins + losses else 1.
    incomplete = [r['draw'] for r in rows if r.get('score_error') or r.get('diagnostic_error')
                  or r.get('fixed_error')]
    hits = counts['all_attempts']['expanded']['hits']
    return dict(counts=counts, status=dict(Counter(r['status'] for r in rows)),
                passing_nonstationary=[r['draw'] for r in rows if r['fit_pass'] and not r['stationary']],
                incomplete=incomplete, pass_mark=PASS_MARK, tolerance_mm=TOLERANCE_MM,
                passed=hits >= PASS_MARK if not incomplete else None,
                conclusion=interpretation(hits) if not incomplete else None,
                forecast=dict(expected=sum(r['forecast'] for r in predicted),
                              actual=rates(predicted, 'expanded'),
                              unavailable=[r['draw'] for r in passing if r['forecast'] is None]),
                standins={k: diagnostic_counts(rows, k) for k in ('scatter', 'edge')},
                paired=dict(expanded_only=wins, plain_only=losses, exact_p=p,
                            advantage=wins > losses and p < .05 if not incomplete else None,
                            width_mm=widths(rows, 'expanded')))


def write_table(path, rows):
    def record(r):
        data = {k: r.get(k) for k in ('draw', 'status', 'fit_pass', 'stationary', 'truth_pass',
                                       'forecast', 'radius_mm', 'fixed_radius_mm', 'required_half_mm')}
        data['stopped_growing'] = r['stable']
        for method in METHODS:
            for field in ('hit', 'width_mm', 'worst_mm'):
                data[method+'_'+field] = r[method].get(field)
        for k in ('scatter', 'edge'):
            for field in ('passing', 'held', 'beyond'):
                data[k+'_'+field] = r.get('standins', {}).get(k, {}).get(field)
        return data

    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(record(rows[0])), lineterminator='\n')
        writer.writeheader()
        writer.writerows(map(record, rows))
