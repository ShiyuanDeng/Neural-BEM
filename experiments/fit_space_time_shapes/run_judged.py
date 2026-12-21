"""Run only the rows that a plan's rules judge, on the pinned driver. No hashed module is changed.

Why: the user's limit of 21 December 2026, 12:16 UTC ("aim to finish experiments in one hr, one and half
hour at max") and the coordinator's cut for it: only what the plans' rules judge; no truth-tuned grid and
no row that is only shown beside.

Tasks of one draw:

- setting A (E2, one noise level): normal processing, each frame alone and frame after frame at the
  level's fixed setting, the fixed change penalty, the Legendre table at 2 to 5 terms (8 tasks);
- settings C_turns0 and C_turns1 (E3): normal processing, the fixed change penalty, the two-cycle table
  at 4, 6 and 8 terms (5 tasks).

Every task but setting C's table is ``run_setting.run_task``, unchanged. Setting C's table needs the
two-cycle time functions, which the pinned driver does not name. Its task is ``table_task`` here: a copy of
the table branch of ``run_setting.fit`` and of ``run_setting.run_task``, with the time functions looked up
in ``TIME_FUNCTIONS`` (``M.four_time`` is in the hashed ``methods.py`` already). The copy also runs the
Legendre and cosine functions, so that it can be checked against a record the driver saved.

Each record written through this launcher gets a ``launcher`` field with this file's sha256; the nine
hashed modules are recorded by the driver's own ``code_state``.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_judged --cases A:1 A:0.6 \
        --run-date 2026-12-21 --draws 0 1 2 3 4 5 --workers 12
"""
import argparse
import hashlib
import json
import os
import time
import traceback
from pathlib import Path

from . import run_setting as R                      # sets one thread per process before NumPy is imported

import numpy as np  # noqa: E402

from . import methods as M  # noqa: E402
from . import scoring  # noqa: E402
from .parallel import MINIMUM_FREE_GB, run_tasks  # noqa: E402

CYCLES = 2                                          # plan 04: {1, t, cos and sin of 2 pi 2 m t}
TWO_CYCLE_TERMS = (4, 6, 8)                         # m up to 1, 2 and 3, the counts the toy ran
TIME_FUNCTIONS = dict(leg=lambda tt, count: M.leg_time(tt, count), cos=lambda tt, count: M.cos_time(tt, count),
                      four=lambda tt, count: M.four_time(tt, (count-2)//2, CYCLES))
LAUNCHER = dict(file='experiments/fit_space_time_shapes/run_judged.py',
                sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


def judged_names(setting, noise):
    """The judged tasks of one draw, the fixed change-penalty solve first, and the task each table waits for."""
    start = f'penalty_mu{M.MU_START:g}'
    if setting == 'A':
        fixed = R.fixed_settings(setting, noise)
        rows = ['static'] + ['{}_lam{:g}_nit{}'.format(method, *fixed[method]) for method in ('alone', 'sweep')]
        tables = [f'table_leg_nt{count}' for count in R.LEGENDRE_TERMS]
    elif setting.startswith('C'):
        rows, tables = ['static'], [f'table_four_nt{count}' for count in TWO_CYCLE_TERMS]
    else:
        raise ValueError(f'No judged task list for setting {setting}.')
    return [start] + rows + tables, {name: start for name in tables}


def table_record(spec):
    """The record of one table task, not written. A copy of the driver's table branch; see the module text."""
    wall, cpu = time.perf_counter(), time.process_time()
    _, basis, count = spec['name'].split('_')
    count = int(count[2:])
    forward = R.model(spec['solver'])
    forward.clear()                                   # each task's time and counts are its own
    record = dict(spec=spec, method='table', options=dict(nt=count, basis=basis), status='ok', reason=None)
    try:
        P, x0, groups = R.problem(spec)
        start = R.record_path(dict(spec, name=f'penalty_mu{M.MU_START:g}'))
        if not start.exists():
            raise R.NoStart('the fixed change-penalty record is missing')
        fixed = json.loads(start.read_text())
        if fixed['status'] != 'ok' or not np.isfinite(fixed['misfit']):
            raise R.NoStart(f"the fixed change-penalty solve is not usable: {fixed['status']}")
        Z = TIME_FUNCTIONS[basis](P.tt, count)
        X0 = M.proj(np.array(fixed['X']), Z)
        faults = R.start_faults(P, X0)                # a valid penalty fit can project to an invalid curve
        if faults:
            raise M.StartRefused(json.dumps(faults))
        X, misfit = M.run_table(P, x0, Z, nit=(40,), stages=(len(M.MODEL.wavenumbers),), X0=X0)
        record.update(time_terms=int(Z.shape[1]), start_error=P.errs(X0).tolist(),
                      compressed_error=scoring.compressed_error(P, X, Z))
        record.update(X=X.tolist(), reported_misfit=float(misfit), misfit=float(P.misfit(X)), **scoring.frame_errors(P, X))
        record['mean_error'] = float(np.mean(record['error']))
        record['numbers_stored'] = scoring.complex_numbers_stored('table', P.W, len(groups), record['time_terms'])
    except R.NoStart as exc:
        record.update(status='no_start', reason=str(exc))
    except M.Refused as exc:
        record.update(status='start_refused', reason=str(exc))
    except Exception:                                 # a code error: recorded apart from solver refusals
        record.update(status='error', reason=traceback.format_exc())
    record['spec'] = {key: value for key, value in spec.items() if key != 'retry_errors'}
    record.update(counts=forward.counts(), seconds=time.perf_counter()-wall, cpu_seconds=time.process_time()-cpu,
                  finished=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), code=R.code_state(), launcher=LAUNCHER)
    return record


def write(target, record):
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch = target.with_suffix(f'.{os.getpid()}.tmp')
    scratch.write_text(json.dumps(record))
    scratch.replace(target)


def table_task(spec):
    """Setting C's table: run it and write its record. A record that exists is kept, never rerun."""
    target = R.record_path(spec)
    if target.exists():
        return dict(name=spec['name'], draw=spec['draw'], skipped=True, **R.brief(json.loads(target.read_text())))
    record = table_record(spec)
    write(target, record)
    return dict(name=spec['name'], draw=spec['draw'], skipped=False, **R.brief(record))


def run_task(spec):
    if spec['name'].startswith('table_four'):
        return table_task(spec)
    result = R.run_task(spec)                         # the pinned driver, unchanged
    if not result['skipped']:
        target = R.record_path(spec)
        write(target, dict(json.loads(target.read_text()), launcher=LAUNCHER))
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--cases', nargs='+', required=True, help='setting:noise, for example A:0.6 or C_turns1:0.05')
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='+', required=True)
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--solver', default='modal_muller')
    arguments = parser.parse_args()
    cases = [(text.split(':')[0], float(text.split(':')[1])) for text in arguments.cases]
    locks = []
    for setting, noise in cases:
        base = R.folder(arguments.run_date, setting, noise)
        base.mkdir(parents=True, exist_ok=True)
        lock = base/'run.lock'
        if lock.exists() and Path(f'/proc/{int(lock.read_text().split()[0])}').exists():
            raise SystemExit(f'A run of {setting} at noise {noise:g} is going; not starting a second one.')
        lock.write_text(f'{os.getpid()} {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}')
        locks.append(lock)
    tasks, waits, later = {}, {}, {}
    for setting, noise in cases:                      # every fixed change-penalty solve first: the tables wait for it
        names, after = judged_names(setting, noise)
        for draw in arguments.draws:
            for name in names:
                key = (f'{setting}:{noise:g}', draw, name)
                spec = dict(setting=setting, noise=noise, draw=draw, name=name, run_date=arguments.run_date,
                            solver=arguments.solver, retry_errors=False)
                (tasks if name.startswith('penalty') else later)[key] = spec
                if name in after:
                    waits[key] = (key[0], draw, after[name])
    tasks.update({key: spec for key, spec in later.items() if not key[2].startswith('table')})
    tasks.update({key: spec for key, spec in later.items() if key[2].startswith('table')})
    started = time.perf_counter()
    print(f"launcher {LAUNCHER['sha256'][:12]}; {len(tasks)} tasks; cases {arguments.cases}; draws {arguments.draws}; "
          f"{arguments.workers} workers; started {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)

    def report(key, result):
        error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
        print(f"{time.perf_counter()-started:7.0f} s  {key[0]:14s} draw {key[1]} {key[2]:18s} {result['status']}{error}"
              f"  {result['seconds']:.0f} s, {result['solves']} solves{' (kept)' if result['skipped'] else ''}", flush=True)

    try:
        run_tasks(run_task, tasks, arguments.workers, after=waits, minimum_free_gb=MINIMUM_FREE_GB,
                  on_done=report, log=lambda text: print(text, flush=True))
    finally:
        for lock in locks:
            lock.unlink(missing_ok=True)
    print(f"{len(tasks)} tasks in {time.perf_counter()-started:.0f} s on {arguments.workers} workers; "
          f"ended {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}", flush=True)


if __name__ == '__main__':
    main()
