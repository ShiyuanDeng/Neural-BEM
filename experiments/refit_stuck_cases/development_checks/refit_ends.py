"""Development seeds only (below 100): refit stored ends of the rate check's MANY cases in family A. Made for the plan.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.refit_stuck_cases.development_checks.refit_ends \\
        <arm> <out.jsonl.gz> <workers> <seed>...

Arms, one JSON line a stored start each:

- ``end``: activity 01's ``refit_end`` from the stored end, whatever its kind (failing, invalid, not checked, passing);
- ``start``: the same loop from the start circle of that fit, so without E2's fit;
- ``default``: the default method again from the stored end, with E2's own settings (``label.SETTINGS``);
- ``last_stage``: the default method's last stage alone from the stored end, with the discrepancy stop off;
- ``small``: as ``end``, in the family without its three-lobed part (centre, radius, ellipse part);
- ``truth``: the loop from the family outline nearest to the simulated object. One line a case. It reads the truth.
- ``wider``: for each case of a file of ``end`` lines, from its lowest minimum above the limit, one refit in the family
  with c_2. The file takes the place of the seeds.

``CASES`` and ``LAYOUT`` in the environment name another folder of cases and its layout (``fit_cases.py``).

A record without an end state (the fit raised) has no line. ``Case`` refuses seeds from 100 on.
"""
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads

from experiments.fit_space_time_shapes.parallel import guarded_map
from experiments.quantify_shape_uncertainty import family as F
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S

import os

RUN = os.environ.get('CASES', 'results/active_sensing/2026-12-23_check_strict_missed_rate')    # the folder that holds ``cases``
LAYOUT, STARTS = os.environ.get('LAYOUT', 'many'), 21
RESTART = X.FitSettings(noise_factor=0., stages='full_only', wall_limit=False, series_budget=X.SERIES_BUDGET)
SMALL = (0, 1, -1)                                # centre, radius and ellipse part: 5 outline numbers


def open_case(seed):
    """The data of a case of the rate check. Its fits ran before the series budget existed, so ``refit.open_case`` refuses
    its settings; the data and eta do not depend on them."""
    kept = L.load_case(str(L.case_folder(RUN, (seed, LAYOUT))/'case.json'))
    if (kept['seed'], kept['traces']) != (seed, S.LAYOUTS[LAYOUT]):
        raise ValueError('Another case.')
    return R.Case(seed, LAYOUT, kept['traces'], kept['data'], kept['eta'])


def stored(record):
    return dict(seed=record['seed'], index=record['index'], kind=C.end_kind(record), stored_stop=record.get('stop'),
                stored_problem=record.get('problem'), stored_S=record.get('misfit'), stored_S_fine=record.get('misfit_fine'),
                stored_area=record.get('area'))


def end_task(record):
    case = open_case(record['seed'])
    return dict(stored(record), **{k: v for k, v in R.refit_end(case, record, F.A).items() if k not in ('seed', 'index')})


def start_task(record):
    case, begin = open_case(record['seed']), S.State.from_record(record['start'])
    q = F.cut(S.State(_wide(begin), begin.permittivity), F.A)
    problem = F.problem(q, F.A)
    line = dict(stored(record), start_q=q.tolist(), start_problem=problem)
    return line if problem else dict(line, end=R.refit(q, F.A, case))


def _wide(state):
    """The coefficients c_-3..c_3 of a stored outline of a smaller band."""
    band = len(state.coefficients)//2
    return [0j]*(F.BAND-band)+list(state.coefficients)+[0j]*(F.BAND-band)


def default_task(record, settings=L.SETTINGS):
    case, clock = open_case(record['seed']), perf_counter()
    line = stored(record)
    try:
        result = X.fit_line(case.traces, case.data, case.eta, S.State.from_record(record['state']), settings=settings)
        line.update(stop=result.stop, outcome=result.outcome, problem=result.problem, S=result.misfit, area=result.state.area,
                    permittivity=result.state.permittivity, accepted=sum(s['accepted'] for s in result.stages),
                    factorisations=result.work['factorisations'])
        if result.problem is None:
            line['S_fine'] = X.misfit(result.state, case.traces, case.data, case.eta, settings, fine=True)
            line['check'] = C.end_kind(dict(valid=True, problem=None, count=case.count, misfit=line['S'], misfit_fine=line['S_fine']))
    except Exception as error:                                  # a check made for the plan: note it and go on
        line['error'] = repr(error)
    return dict(line, seconds=perf_counter()-clock)


def last_stage_task(record):
    return default_task(record, RESTART)


def family_task(record, family):
    case = open_case(record['seed'])
    return dict(stored(record), **{k: v for k, v in R.refit_end(case, record, family).items() if k not in ('seed', 'index')})


def small_task(record):
    return family_task(record, SMALL)


def wider_task(line):
    """From the end of a refit in A that is a minimum above the limit: one refit in the truth's own family, with c_2 = 0."""
    case, q = open_case(line['seed']), line['q']
    end = R.refit([*q[:-1], 0., 0., q[-1]], F.C, case)
    return dict(seed=line['seed'], index=line['index'], S_in_A=line['S'], area_in_A=line['area'], end=end)


def truth_task(seed):
    case, truth = open_case(seed), S.draw_truth(seed)[0]
    wide = S.State(_wide(truth), truth.permittivity)
    q, gap = F.nearest(wide, F.A)
    line = dict(seed=seed, true_area=truth.area, true_permittivity=truth.permittivity, radius=abs(truth.coefficients[3]),
                c2=abs(truth.coefficients[4]), ellipse=abs(truth.coefficients[1]), lobes=abs(truth.coefficients[0]),
                centre=[truth.coefficients[2].real, truth.coefficients[2].imag], gap=gap, start_problem=F.problem(q, F.A))
    true_point = X.misfit(truth, case.traces, case.data, case.eta, X.DEFAULT), X.misfit(truth, case.traces, case.data, case.eta, X.DEFAULT, fine=True)
    line.update(true_S=true_point[0], true_S_fine=true_point[1])
    return line if line['start_problem'] else dict(line, end=R.refit(q, F.A, case))


def main():
    arm, out, workers = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3])
    seeds = [] if arm == 'wider' else [int(s) for s in sys.argv[4:]]
    if arm == 'truth':
        task, items = truth_task, seeds
    elif arm == 'wider':                              # the seeds stand for a file of ``end`` lines: its last argument
        lines = [json.loads(line) for line in gzip.open(sys.argv[4], 'rt')]
        ends = [dict(seed=l['seed'], index=l['index'], **l['ends'][l['counts']]) for l in lines if l['outcome'] == R.FAILS_CHECK]
        best = {}
        for end in sorted(ends, key=lambda e: (e['S'], e['index'])):
            best.setdefault(end['seed'], end)
        task, items = wider_task, [dict(seed=e['seed'], index=e['index'], q=e['q'], S=e['S'], area=e['area']) for e in best.values()]
    else:
        task = dict(end=end_task, start=start_task, default=default_task, last_stage=last_stage_task, small=small_task)[arm]
        items = [r for seed in seeds for r in L.read_records(L.case_folder(RUN, (seed, LAYOUT)), STARTS) if 'state' in r]
    print(len(items), 'tasks', flush=True)
    clock = perf_counter()
    lines = guarded_map(task, items, workers, log=print)
    out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out, 'wt') as handle:
        handle.writelines(json.dumps(line)+'\n' for line in lines)
    print('wall seconds', perf_counter()-clock, flush=True)


if __name__ == '__main__':
    main()
