"""Paired counts. No removal of draws without a returned band."""
from collections import Counter

import numpy as np
from scipy.stats import binomtest

COUNT = 100
PASS_MARK = 91


def widths(rows, method):
    values = [r[method]['width_mm'] for r in rows if r[method]['width_mm'] is not None]
    if not values:
        return dict(n=0)
    return dict(n=len(values), mean=float(np.mean(values)), median=float(np.median(values)),
                minimum=min(values), maximum=max(values), at_most_4=sum(w <= 4 for w in values))


def rates(rows, method):
    hits = sum(r[method]['hit'] for r in rows)
    interval = binomtest(hits, len(rows)).proportion_ci(method='wilson') if rows else None
    return dict(hits=hits, attempts=len(rows), wilson95=interval, width_mm=widths(rows, method))


def summary(rows):
    if sorted(r['draw'] for r in rows) != list(range(1, COUNT + 1)):
        raise ValueError('expected the complete test roster')
    groups = dict(all_attempts=rows,
                  truth_pass=[r for r in rows if r['truth_pass'] is True],
                  truth_rejected=[r for r in rows if r['truth_pass'] is False],
                  returned=[r for r in rows if r['expanded']['width_mm'] is not None],
                  stable=[r for r in rows if r['stable']])
    counts = {name: {method: rates(group, method) for method in ('expanded', 'plain')}
              for name, group in groups.items()}
    wins = sum(r['expanded']['hit'] and not r['plain']['hit'] for r in rows)
    losses = sum(r['plain']['hit'] and not r['expanded']['hit'] for r in rows)
    p = binomtest(wins, wins + losses).pvalue if wins + losses else 1.
    incomplete = [r['draw'] for r in rows if r.get('score_error') or r.get('diagnostic_error')]
    hits = counts['all_attempts']['expanded']['hits']
    return dict(counts=counts, status=dict(Counter(r['status'] for r in rows)),
                incomplete=incomplete, pass_mark=PASS_MARK,
                passed=hits >= PASS_MARK if not incomplete else None,
                paired=dict(expanded_only=wins, plain_only=losses, exact_p=p,
                            advantage=wins > losses and p < .05 if not incomplete else None,
                            width_mm=widths(rows, 'expanded')))
