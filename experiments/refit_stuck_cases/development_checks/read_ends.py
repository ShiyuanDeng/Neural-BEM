"""Read the lines of ``refit_ends.py end`` beside the truth (development seeds only). Prints one block a case.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.development_checks.read_ends <lines.jsonl.gz>...
"""
import gzip
import json
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.stats import chi2

from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import line_scene as S

from .beside_truth import beside


def read(paths):
    return [json.loads(line) for path in paths for line in gzip.open(path, 'rt')]


def main():
    lines = read(sys.argv[1:])
    cases = defaultdict(list)
    for line in lines:
        cases[line['seed']].append(line)
    limit = chi2.ppf(.95, lines[0]['count'])
    print('ends', len(lines), dict(Counter(line['outcome'] for line in lines)))
    print('by stored kind', dict(Counter((line['kind'], line['outcome']) for line in lines)))
    seconds = np.array([line['seconds'] for line in lines])
    solves = np.array([line['work']['factorisations']+line['work_fine']['factorisations'] for line in lines])
    print('seconds: mean %.1f median %.1f 90%% %.1f most %.1f sum %.0f' % (seconds.mean(), np.median(seconds), np.percentile(seconds, 90), seconds.max(), seconds.sum()))
    print('factorisations: mean %.0f median %.0f most %d sum %d' % (solves.mean(), np.median(solves), solves.max(), solves.sum()))
    for outcome in sorted({line['outcome'] for line in lines}):
        part = [line for line in lines if line['outcome'] == outcome]
        s, f = np.array([p['seconds'] for p in part]), np.array([p['work']['factorisations']+p['work_fine']['factorisations'] for p in part])
        print('  %-30s %4d ends, seconds mean %.1f most %.1f, factorisations mean %.0f most %d, both starts %d' % (
            outcome, len(part), s.mean(), s.max(), f.mean(), f.max(), sum(len(p['ends']) == 2 for p in part)))
    solved, rows = 0, []
    for seed, part in sorted(cases.items()):
        truth = S.draw_truth(seed)[0]
        part.sort(key=lambda line: line['index'])
        ends = [(line['index'], line['ends'][line['counts']]) for line in part if line['counts']]
        good = [(i, e) for i, e in ends if e['outcome'] == 'candidate']
        solved += bool(good)
        first = good[0][0] if good else None
        print(f"seed {seed}: true area {1e4*truth.area:.2f} cm2, eps {truth.permittivity:.2f}, c2/r {abs(truth.coefficients[4])/abs(truth.coefficients[3]):.3f}; "
              f"outcomes {dict(Counter(line['outcome'] for line in part))}; first candidate at start {first}")
        if good:
            S_ = np.array([e['S'] for _, e in good])
            area = np.array([e['area'] for _, e in good])
            best = min((e for _, e in good), key=lambda e: e['S'])
            b = beside(F.state(best['q'], F.A), truth)
            print(f"   candidates: S {S_.min():.3f} to {S_.max():.3f} (limit {limit:.2f}), area over truth {area.min()/truth.area:.3f} to {area.max()/truth.area:.3f}, "
                  f"eps {min(e['permittivity'] for _, e in good):.2f} to {max(e['permittivity'] for _, e in good):.2f}; "
                  f"best: area error {b['area_error']:.3f}, image error {b['image_error']:.3f}")
            rows.append(dict(seed=seed, first=first, c2=abs(truth.coefficients[4])/abs(truth.coefficients[3]), S=best['S'], **b))
        other = Counter()
        for i, e in ends:
            if e['outcome'] != 'candidate':
                other[(e['outcome'], e['stop'], round(e['S'], 1) if e['S'] is not None else None, round(1e4*e['area'], 1))] += 1
        for key, count in sorted(other.items(), key=lambda item: -item[1])[:6]:
            print('   ', count, key)
    print('cases with a candidate:', solved, 'of', len(cases))
    for name in ('first', 'c2', 'area_ratio', 'area_error', 'image_error', 'permittivity_ratio'):
        values = np.array([row[name] for row in rows])
        print('  %-20s smallest %.3f median %.3f largest %.3f' % (name, values.min(), np.median(values), values.max()))
    for budget in (1, 2, 5, 10, 21):
        print('  a candidate within the first', budget, 'starts:', sum(row['first'] < budget for row in rows), 'of', len(cases))


if __name__ == '__main__':
    main()
