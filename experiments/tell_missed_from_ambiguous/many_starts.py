"""Fit one case from many seeded starts, one JSON record per start.

Start distribution (it reads the measured data at most, never the truth):

- start 0 is the default start: the project's usual centred 65 mm circle, here at the middle of the
  scene ranges, x = 0 and y = 0.12 m, with the project's weak-scatterer permittivity
  (experiments/comparison/bem.py): solve that circle once at contrast 1.001 on the lowest frequency,
  scale the field linearly to the data, floor the contrast at 0.05;
- start i > 0 is a circle with centre, radius and permittivity uniform over the ranges of
  ``line_scene.draw_circle``, fixed by (case seed, i) alone, so a longer search extends a shorter one.

    PYTHONPATH=solvers:. python -m experiments.tell_missed_from_ambiguous.many_starts \\
        --seed 0 --layout many --starts 200 --workers 8 --out <folder>
"""
import argparse
import json
import os
import resource
from dataclasses import asdict, replace
from pathlib import Path
from time import perf_counter

from experiments.fit_space_time_shapes.parallel import one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from bem_inverse import Observation  # noqa: E402
from bem_inverse.forward_solvers import modal_muller  # noqa: E402

from . import line_fit as X  # noqa: E402
from . import line_scene as S  # noqa: E402
from .failures import numerical_traceback  # noqa: E402
from .line_data import make_case  # noqa: E402

DEFAULT_CENTRE, DEFAULT_RADIUS = 0.12j, 0.065
WEAK_STEP, WEAK_FLOOR = 1e-3, 0.05


def default_start(traces, data, settings=X.DEFAULT):
    circle, frequency = S.State.circle(DEFAULT_CENTRE, DEFAULT_RADIUS, 1.), S.FREQUENCIES_HZ[0]
    context, curve, antennas = X.physics(settings), X.package_curve(circle), X.acquisition(traces)
    observation = Observation(X.package_wavenumber(frequency), antennas, data[0], frequency)
    p = modal_muller.forward_solve(curve, observation, 1+WEAK_STEP, context.resolution_profile(curve.band)['production'],
                                   context=context).prediction
    contrast = max(1+WEAK_STEP*float(np.vdot(p, data[0]).real/np.vdot(p, p).real), WEAK_FLOOR)
    return S.State.circle(DEFAULT_CENTRE, DEFAULT_RADIUS, contrast*S.BACKGROUND_PERMITTIVITY)


LABEL_STREAM, RULE_STREAM = 3, 4         # the drawn starts of the labels, and those of the rule (rule.py)


def start(seed, index, traces, data, settings=X.DEFAULT, stream=LABEL_STREAM):
    if index == 0:
        return default_start(traces, data, settings)
    return S.State.circle(*S.draw_circle(np.random.default_rng([20261223, stream, seed, index])))


def fit_start(task):
    """Fit one start and write its record. The task holds no truth. ``begin`` is a given state in place of a drawn one.

    A known numerical failure is recorded: in the fit as ``problem='exception'`` without a state, in the check at twice
    the resolution as ``fine_problem='exception'`` beside the end state's own validity. Any other error is raised and
    writes no record (``failures.py``). The work holds the solves that ended: ``start_solves`` and ``start_seconds``
    are those of the default start, kept also when the fit then fails; ``fine_solves`` are those of the check.
    """
    target = Path(task['folder'])/f"{task.get('name', 'start_%04d' % task['index'])}.json"
    record = dict(seed=task['seed'], index=task['index'], given_start='begin' in task, count=2*np.size(task['data']))
    try:
        clock = perf_counter()
        settings, data = X.FitSettings(**task['settings']), task['data']
        begin = S.State.from_record(task['begin']) if 'begin' in task else start(
            task['seed'], task['index'], task['traces'], data, settings, task.get('stream', LABEL_STREAM))
        record.update(start=begin.record(), start_seconds=perf_counter()-clock,
                      start_solves=int(task['index'] == 0 and 'begin' not in task))
        result = X.fit_line(task['traces'], data, task['eta'], begin, settings=settings)
        record.update(result.record())
    except Exception:
        record.update(valid=False, problem='exception', traceback=numerical_traceback())
    else:
        if result.problem is None:
            clock, solved = perf_counter(), []
            try:
                record.update(misfit_fine=X.misfit(result.state, task['traces'], data, task['eta'], settings, fine=True, solved=solved))
            except Exception:
                record.update(fine_problem='exception', fine_traceback=numerical_traceback())
            record.update(fine_seconds=perf_counter()-clock, fine_solves=len(solved))
    record['peak_memory_mb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
    partial = target.with_suffix('.partial')
    partial.write_text(json.dumps(record))
    os.replace(partial, target)
    return record


def case_settings(case, settings):
    return dict(seed=case.seed, traces=[list(t) for t in case.traces], eta=case.eta, data_real=case.data.real.tolist(),
                data_imag=case.data.imag.tolist(), settings=settings.described())


def search(case, n, workers, folder, settings=X.DEFAULT, log=print):
    """Records of starts 0..n-1, in order. Starts already on disk under the same settings are kept."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    described, manifest = case_settings(case, settings), folder/'search.json'
    if not manifest.exists():
        manifest.write_text(json.dumps(described))
    elif json.loads(manifest.read_text()) != json.loads(json.dumps(described)):
        raise ValueError(f'{folder} holds a search with other data or settings; use a fresh folder.')
    paths = {i: folder/f'start_{i:04d}.json' for i in range(n)}
    tasks = {i: dict(folder=str(folder), index=i, seed=case.seed, traces=case.traces, data=case.data, eta=case.eta,
                     settings=asdict(settings)) for i in paths if not paths[i].exists()}
    run_tasks(fit_start, tasks, workers, log=log)
    return [json.loads(path.read_text()) for path in paths.values()]


def summary(records):
    """Truth-free summary of a search: valid ends, spread of M and areas, the default start's end."""
    ends = [r for r in records if r['valid'] and np.isfinite(r['misfit'])]
    spread = lambda values: [float(v) for v in np.percentile(values, (0, 10, 50, 90, 100))] if len(values) else None
    pick = lambda r: {k: r.get(k) for k in ('index', 'misfit', 'misfit_fine', 'area', 'valid', 'problem')} | dict(
        permittivity=r['state']['permittivity']) if 'state' in r else {k: r.get(k) for k in ('index', 'problem')}
    return dict(starts=len(records), valid=len(ends), stopped_by_log_cap=sum(r.get('cap_hits', 0) > 0 for r in records), problems=sorted({r['problem'] for r in records if r['problem']}),
                misfit_percentiles=spread([r['misfit'] for r in ends]),
                area_cm2_percentiles=spread([1e4*r['area'] for r in ends]),
                seconds_percentiles=spread([r['seconds'] for r in records if 'seconds' in r]),
                peak_memory_mb=max(r['peak_memory_mb'] for r in records),
                best=pick(min(ends, key=lambda r: r['misfit'])) if ends else None, default=pick(records[0]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--layout', choices=sorted(S.LAYOUTS), required=True)
    parser.add_argument('--starts', type=int, required=True)
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--log-degree-cap', type=int, default=X.DEFAULT.log_degree_cap)
    a = parser.parse_args()
    started = perf_counter()
    records = search(make_case(a.seed, S.LAYOUTS[a.layout]), a.starts, a.workers, a.out,
                     replace(X.DEFAULT, log_degree_cap=a.log_degree_cap))
    result = dict(summary(records), wall_seconds=perf_counter()-started, workers=a.workers)
    (a.out/'summary.json').write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))


if __name__ == '__main__':
    main()
