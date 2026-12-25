"""Read the comparison arms of ``refit_ends.py`` on development seeds: one line an arm, then one a case.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.development_checks.read_arms <folder> <suffix>

``<folder>/<arm>_<suffix>.jsonl.gz`` for the arms end, start, small, default and last_stage; those that are missing are left out.
"""
import gzip
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from experiments.tell_missed_from_ambiguous import line_scene as S

BUDGETS = (1, 2, 5, 10, 21)


def lines_of(path):
    return [json.loads(line) for line in gzip.open(path, 'rt')] if path.exists() else None


def reading(arm, line):
    """(outcome, S, area, seconds, factorisations) of one line of an arm."""
    if arm in ('end', 'small'):
        end = line['ends'].get(line['counts']) if line['counts'] else None
        return (line['outcome'], end and end['S'], end and end['area'], line['seconds'],
                line['work']['factorisations']+line['work_fine']['factorisations'])
    if arm == 'start':
        end = line.get('end')
        if end is None:
            return 'no allowed start', None, None, 0., 0
        return end['outcome'], end['S'], end['area'], end['seconds']+end['fine_seconds'], end['work']['factorisations']+end['work_fine']['factorisations']
    if 'error' in line:
        return 'raised', None, None, line['seconds'], 0
    return line.get('check', 'invalid end state'), line.get('S'), line.get('area'), line['seconds'], line.get('factorisations', 0)


def main():
    folder, suffix = Path(sys.argv[1]), sys.argv[2]
    good = dict(end='candidate', small='candidate', start='candidate', default='passes', last_stage='passes')
    for arm in good:
        lines = lines_of(folder/f'{arm}_{suffix}.jsonl.gz')
        if lines is None:
            continue
        read = [(line['seed'], line['index'], *reading(arm, line)) for line in lines]
        seconds, solves = np.array([r[5] for r in read]), np.array([r[6] for r in read])
        cases = defaultdict(list)
        for r in read:
            cases[r[0]].append(r)
        first = {seed: min((r[1] for r in part if r[2] == good[arm]), default=None) for seed, part in cases.items()}
        print(f"{arm}: {len(read)} lines, {dict(Counter(r[2] for r in read))}")
        print(f"   seconds a line: mean {seconds.mean():.1f}, median {np.median(seconds):.1f}, most {seconds.max():.1f}, sum {seconds.sum():.0f}; "
              f"factorisations: mean {solves.mean():.0f}, sum {solves.sum()}")
        print('   cases with a passing end within the first k starts:',
              ', '.join(f"{k}: {sum(v is not None and v < k for v in first.values())}" for k in BUDGETS), 'of', len(cases))
        for seed, part in sorted(cases.items()):
            truth = S.draw_truth(seed)[0]
            passing = [r for r in part if r[2] == good[arm]]
            areas = sorted({round(r[4]/truth.area, 3) for r in passing})
            values = sorted({round(r[3], 2) for r in passing})
            print(f"      seed {seed}: {dict(Counter(r[2] for r in part))}; first {first[seed]}; area over truth {areas[:1]+areas[-1:] if areas else None}; S {values[:1]+values[-1:] if values else None}")


if __name__ == '__main__':
    main()
