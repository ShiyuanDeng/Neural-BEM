"""The timing on the six development cases: every passing end in A and in D, then one local check a distinct candidate of A.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.quantify_shape_uncertainty.time_development --out <folder> --workers 8

Development seeds only: there is no flag for test seeds here. Writes ``refits.jsonl.gz`` (one line an end and family),
``local.jsonl.gz`` (one line a candidate) and ``timing.json``. It weighs nothing.
"""
import argparse
import gzip
import json
from collections import Counter
from pathlib import Path
from time import perf_counter

from . import refit as R                          # first: limits the threads

import numpy as np

from experiments.fit_space_time_shapes.parallel import guarded_map

from . import family as F
from .local import local_check

RUN = 'results/active_sensing/2026-12-23_dry_run_series_budget_throwaway'
CASES = ((0, 'few'), (1, 'few'), (0, 'middle'), (1, 'middle'), (1, 'many'), (2, 'many'))
SAME = 0.1                                        # standard deviations: the plan's "same candidate"


def refit_task(task):
    run, key, record, name = task
    return dict(R.refit_end(R.open_case(run, key), record, F.FAMILIES[name]), name=name)


def local_task(task):
    run, key, q, reached = task
    return dict(local_check(q, F.A, R.open_case(run, key)), reached=reached)


def distinct(lines):
    """The distinct candidates of one case and family, lowest S first: [q, ends that reached it, largest distance inside].
    The distance is measured in the lower one's own H."""
    found = []
    for end in sorted((line['ends'][line['counts']] for line in lines if line['outcome'] == R.CANDIDATE), key=lambda e: e['S']):
        q = np.array(end['q'])
        for one in found:
            step = q-one['q']
            distance = float(np.sqrt(step@one['H']@step))
            if distance <= SAME:
                one['ends'], one['widest'] = one['ends']+1, max(one['widest'], distance)
                break
        else:
            found.append(dict(q=q, S=end['S'], ends=1, widest=0., H=np.array(end['H'])))
    return found


def summary(lines):
    seconds = np.array([line['seconds'] for line in lines])
    solves = np.array([line['work']['factorisations']+line['work_fine']['factorisations'] for line in lines])
    return dict(ends=len(lines), outcomes=dict(Counter(line['outcome'] for line in lines)),
                counted_start=dict(Counter(str(line['counts']) for line in lines)),
                both_starts=sum(len(line['ends']) == 2 for line in lines),
                seconds=dict(mean=seconds.mean(), median=np.median(seconds), most=seconds.max(), total=seconds.sum()),
                factorisations=dict(mean=solves.mean(), median=float(np.median(solves)), most=int(solves.max()), total=int(solves.sum())),
                failed_solves=sum(line['work']['failed_solves'] for line in lines))


def write_lines(path, lines):
    with gzip.open(path, 'wt') as handle:
        handle.writelines(json.dumps(line, allow_nan=False)+'\n' for line in lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=8)
    a = parser.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    tasks = [(RUN, key, record, name) for key in CASES for record in R.passing_ends(RUN, key) for name in 'DA']
    tasks.sort(key=lambda task: (task[3] != 'D', task[1][1] != 'few'))          # the slow ones first
    clock = perf_counter()
    lines = guarded_map(refit_task, tasks, a.workers, log=print)
    wall = perf_counter()-clock
    write_lines(a.out/'refits.jsonl.gz', lines)
    of = lambda key, name: [line for line in lines if (line['seed'], line['layout'], line['name']) == (*key, name)]
    found = {(key, name): distinct(of(key, name)) for key in CASES for name in 'AD'}
    clock = perf_counter()
    checks = guarded_map(local_task, [(RUN, key, one['q'], one['ends']) for key in CASES for one in found[key, 'A']], a.workers, log=print)
    write_lines(a.out/'local.jsonl.gz', checks)
    result = dict(workers=a.workers, wall_seconds_refits=wall, wall_seconds_local=perf_counter()-clock,
                  by_layout={name: {layout: summary([line for line in lines if (line['name'], line['layout']) == (name, layout)])
                                    for layout in ('few', 'middle', 'many')} for name in 'AD'},
                  by_case={f'{name} {key[1]} {key[0]}': dict(summary(of(key, name)), candidates=[
                      {k: one[k] for k in ('S', 'ends', 'widest')} for one in found[key, name]])
                           for name in 'AD' for key in CASES},
                  local=[dict(seed=c['seed'], layout=c['layout'], seconds=c['seconds'], factorisations=c['work']['factorisations']+c['work_fine']['factorisations'],
                              minimum=c['minimum'],
                              worst_J=max((e for e in c['J_errors'] if e is not None), default=None)) for c in checks])
    (a.out/'timing.json').write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
