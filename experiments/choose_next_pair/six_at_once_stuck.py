"""Why the rule's fit hardly moves when it goes on from the three-pair shape: a saved look, made after the run.

Owner: investigator-pairs. It reads ``six_at_once/paths_<seed>.json``, fits a few times on the CPU and changes nothing
of the run. Nothing here chooses anything: it only says how each fit stopped.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.choose_next_pair.six_at_once_stuck

For each of the rule's pair lists at 4, 5 and 6 pairs, from the shape the fit had:
  the fit that went on (all ten numbers free): how it stopped, its last trials, the drop it still predicted;
  the frozen two stages from the same shape (the circle's three numbers first, then all ten);
  the same fit from the shape pushed by a small random amount (16 pushes of each size).
"""
import json
from dataclasses import replace

import numpy as np

from . import fitter as X
from . import scene as S
from . import score as E
from . import table as T
from .even_ring import SEED
from .run_round import OUT
from .six_at_once import ON, SETTINGS

PUSHES, SIZES = 16, (1e-5, 1e-4, 1e-3)


def told(record, truth):
    """What a fit's record says about its stop."""
    out = {name: record.get(name) for name in ('M', 'start_M', 'steps', 'stop', 'valid', 'passes', 'stationary', 'at_limit', 'predicted_drop', 'gradient_norm', 'last_trials')}
    out = {name: (value.tolist() if isinstance(value, np.ndarray) else bool(value) if isinstance(value, np.bool_) else value) for name, value in out.items()}
    if record.get('valid') and record.get('q') is not None:
        out['area_error'] = E.errors(S.state(record['q']), truth)['area_error']
    return out


def main(seed=SEED):
    note, case = json.loads((OUT/'six_at_once'/f'paths_{seed:04d}.json').read_text()), T.make_case(seed)
    cpu = lambda settings: replace(settings, device='cpu')
    rows, before = [], note['rule'][0]
    for stage in note['rule'][1:]:
        pairs, start = np.array(stage['pairs']), np.array(before['end']['q'])
        job = lambda q: (pairs, case.measure([tuple(p) for p in pairs]), case.eta, np.atleast_2d(q), None)
        row = dict(n=stage['n'], pairs=stage['pairs'], start_allowed=S.problem(start) is None, start_problem=S.problem(start),
                   on=told(X.fit_many([job(start)], cpu(ON))[0][0], case.truth),
                   two_stages=told(X.fit_many([job(start)], cpu(SETTINGS))[0][0], case.truth), pushed=[])
        for size in SIZES:
            rng = np.random.default_rng([20261226, 13, seed, stage['n'], int(round(-np.log10(size)))])
            starts = start+size*rng.standard_normal((PUSHES, S.NUMBERS))
            ends = [told(r, case.truth) for r in X.fit_many([job(starts)], cpu(ON))[0]]
            ran = [e for e in ends if e['stop'] != 'start not allowed' and e['M'] is not None]
            row['pushed'].append(dict(size=size, not_allowed=sum(e['stop'] == 'start not allowed' for e in ends), ran=len(ran),
                                      M=sorted(round(e['M'], 2) for e in ran), area_error=sorted(round(e['area_error'], 4) for e in ran if 'area_error' in e),
                                      lowest_M_area_error=min(ran, key=lambda e: e['M']).get('area_error') if ran else None))
        rows.append(row)
        print(json.dumps(row), flush=True)
        before = stage
    (OUT/'six_at_once'/f'stuck_{seed:04d}.json').write_text(json.dumps(dict(seed=seed, pushes=PUSHES, sizes=SIZES, rows=rows), indent=1))


if __name__ == '__main__':
    main()
