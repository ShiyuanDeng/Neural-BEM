"""How much the family matters: checks C (with c_2) and D (with c_-3) (plan 01, "Part A"). Pure functions of records.

Neither check bounds a model error. A case sampled in D is never complete there.

The list of sampled FEW ends is made from E2's table of fits alone, before D runs:

    PYTHONPATH=solvers:. python -m experiments.quantify_shape_uncertainty.family_checks list --run <run of E2> --out <list.json>
"""
import argparse
import csv
import gzip
import json
from pathlib import Path

from .pools import COMPLETE, FLAT, NO_PAIR, NONE_FOUND, read_pool          # first: limits the threads

import numpy as np

from experiments.tell_missed_from_ambiguous import checks as C

from . import family as F
from .refit import refuse_test_seed

SAMPLE = 8
A_ONLY, D_ONLY, BOTH, NEITHER = PAIRS = ('in A only', 'in D only', 'in both', 'in neither')


# --- the sample of D on FEW ---------------------------------------------------------------------------

def sample(ends):
    """The start numbers that D refits in one FEW case, from its passing ends as (start number, area, S).

    All of them up to eight. Else the ends of the lowest and of the highest area and of the lowest S, ties by the lower
    start number; then filled to eight at evenly spaced ranks among the rest, sorted by area and then start number.
    """
    ends = [(int(start), float(area), float(S_)) for start, area, S_ in ends]
    if len({start for start, _, _ in ends}) != len(ends):
        raise ValueError('A start appears twice.')
    if len(ends) <= SAMPLE:
        return sorted(start for start, _, _ in ends)
    chosen = {min(ends, key=lambda e: (e[1], e[0]))[0], min(ends, key=lambda e: (-e[1], e[0]))[0], min(ends, key=lambda e: (e[2], e[0]))[0]}
    rest = sorted((area, start) for start, area, _ in ends if start not in chosen)
    k = SAMPLE-len(chosen)
    return sorted(chosen | {rest[int(np.floor(j*(len(rest)-1)/(k-1)+0.5))][1] for j in range(k)})


def passing_table(path):
    """{case: [(start number, area, S)]} of the passing ends in E2's ``fits.csv.gz``."""
    found = {}
    with gzip.open(path, 'rt') as lines:
        for row in csv.DictReader(lines):
            if row['kind'] == C.PASSES:
                found.setdefault((int(row['seed']), row['layout']), []).append((int(row['index']), float(row['area_cm2']), float(row['misfit'])))
    return found


def ends_of_D(run, test_seeds=False, named=()):
    """The ends that D refits, for each ambiguous case: every passing end on MIDDLE and MANY, the sample on FEW.
    Read from E2's committed tables, not from its local records.

    ``named`` adds cases of a development run that are not ambiguous. With test seeds only the labels decide.
    """
    if named and test_seeds:
        raise ValueError("Cases are named in development runs only; with test seeds D's cases come from E2's labels.")
    ambiguous = [(c['seed'], c['layout']) for c in json.loads((Path(run)/'labels.json').read_text())['cases'] if c.get('outcome') == 'ambiguous']
    ambiguous = list(dict.fromkeys([*ambiguous, *map(tuple, named)]))
    for seed, _ in ambiguous:
        refuse_test_seed(seed, test_seeds)
    passing = passing_table(Path(run)/'fits.csv.gz')
    return [dict(seed=case[0], layout=case[1], passing_ends=len(passing[case]), sampled=case[1] == 'few',
                 starts=sample(passing[case]) if case[1] == 'few' else sorted(start for start, _, _ in passing[case]))
            for case in sorted(ambiguous, key=lambda c: (('few', 'middle', 'many').index(c[1]), c[0]))]


# --- A beside another family ----------------------------------------------------------------------------

def read_D(lines, checks, sampled, retries={}):
    """D's pool, read as A's is, under the flat density. A sample says nothing about the ends left out: it is never
    complete, and it has a row only through a pair that was found."""
    reading = read_pool(lines, checks, F.D, densities=(FLAT,), retries=retries)
    reading['sampled'] = sampled
    if sampled:
        reading['all_sampled_ends_are_candidates'] = reading['status'] == COMPLETE
        reading['status'] = 'sampled'
        for one in reading['readings'].values():
            flat = one['densities'][FLAT]
            flat['row'] = flat['row'] if flat['row'] in (1, 2) else None
            flat['class'] = NONE_FOUND if flat['class'] == NO_PAIR else flat['class']
    return reading


def beside(a, d):
    """A's reading of a case beside D's, both ways. The row agrees only where D read every end and has the same row."""
    pair = {(True, False): A_ONLY, (False, True): D_ONLY, (True, True): BOTH, (False, False): NEITHER}[bool(a['pairs']), bool(d['pairs'])]
    def short(reading):
        fit = reading['readings']['fit']
        flat = fit['densities'][FLAT]
        best = next((g for g in reading['groups'] if g['first'] == fit['best']), None)
        return dict(status=reading['status'], outcomes=reading['outcomes'], groups=len(reading['groups']), pairs=len(reading['pairs']),
                    row=flat['row'], weights=flat['weights'], w2=flat['w2'], width=fit['width'], trusted=reading['trusted'],
                    S=best and best['S'], area=best and best['area'])
    return dict(pair=pair, sampled=d['sampled'], A=short(a), D=short(d),
                row_agrees=None if d['sampled'] else short(a)['row'] == short(d)['row'])


def beside_C(a, line, check, width):
    """Check C at the best candidate of A: C's outcome, S, area and width beside A's. ``check`` is C's local check."""
    best = next(g for g in a['groups'] if g['first'] == a['readings']['fit']['best'])
    end = line['ends'][line['counts']] if line['counts'] else None
    outcome = line['outcome'] if check is None or check['minimum'] else 'no minimum'
    return dict(first=best['first'], outcome=outcome, reason=None if check is None else check['reason'],
                A=dict(S=best['S'], area=best['area'], width=a['readings']['fit']['width']),
                C=None if end is None else dict(S=end['S'], area=end['area'], slowest=end['slowest'], width=width))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('list',))
    parser.add_argument('--run', type=Path, required=True, help="a run of E2, with labels.json and fits.csv.gz")
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--test-seeds', action='store_true', help='allow seeds from 100 on: only after the go')
    parser.add_argument('--cases', nargs='+', default=[], metavar='SEED:LAYOUT', help='development runs only: further cases, also those that are not ambiguous')
    a = parser.parse_args()
    if a.cases and a.test_seeds:
        parser.error('--cases is for development runs and is refused with --test-seeds')
    named = [[int(seed), layout] for seed, layout in (item.split(':') for item in a.cases)]
    listed = ends_of_D(a.run, a.test_seeds, named)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(dict(run=str(a.run), named=named, cases=listed), indent=1)+'\n')
    print(f"{len(listed)} cases, {sum(len(c['starts']) for c in listed)} ends")


if __name__ == '__main__':
    main()
