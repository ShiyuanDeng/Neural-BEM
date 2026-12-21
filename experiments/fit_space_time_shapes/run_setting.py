"""Run the five methods on one sensing setting with the project solver, one task per method and setting.

Plans: docs/iterations/assess_space_time_fourier_shapes/01_test_the_moving_antenna_pair_on_the_project_solver/plan.md
(setting B, E1) and 02_test_the_single_fixed_pair_control_on_the_project_solver/plan.md (setting D, E4). How a
method is fitted is the same for every setting; the fixed settings and the verdict are the setting's own.
The comparison is the toy's ``verify_settings.py`` and ``verify_poly.py``: the same grids, the same
start of the table (the change-penalty solve at mu = 1e4, projected on the time functions) and the
same rule for the number of time terms. Each task writes one JSON record; a record that exists is
never rerun, so the first draw's records stay the first draw's results.

Statuses of a record:
  ok             the method ran; its curves are scored
  start_refused  a start could not be evaluated (named frames and reasons); no fit ran
  no_start       a table candidate whose fixed change-penalty start is missing or unusable
  error          a code error, with its traceback; the solver did not refuse anything

Recovery after a code fault is one command, ``--draws <the draws> --retry-errors``. It reruns the tasks
recorded ``error``, and then the table tasks left ``no_start`` by a fixed change-penalty solve that is
usable now: those tables never ran. The old records are kept beside the new ones
(``<task>.error_<n>.json``, ``<task>.no_start_<n>.json``). Nothing else is rerun, and a start that the
solver refused stays a recorded failure. A summary withholds its verdict while such a stale record is left.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 \
        --run-date 2026-12-21 --draws 0 --workers 16
    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_setting --setting B --noise 0.05 \
        --run-date 2026-12-21 --project 5 --workers 16
"""
import argparse
import hashlib
import json
import os
import subprocess
import time
import traceback
from pathlib import Path

from .parallel import MINIMUM_FREE_GB, one_thread, run_tasks

one_thread()

import numpy as np  # noqa: E402

from . import methods as M  # noqa: E402
from . import scene as S  # noqa: E402
from . import scoring  # noqa: E402
from . import truth_data as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LEGENDRE_TERMS, COSINE_TERMS = (2, 3, 4, 5), (2, 3, 4, 5, 6)        # verify_poly.py and verify_settings.py
FIXED = {'B': dict(alone=(1.0, 4), sweep=(0.1, 2), penalty=M.MU_START),      # chosen before any fit of the setting,
         'D': dict(alone=(0.1, 4), sweep=(0.1, 4), penalty=M.MU_START)}      # from the toy's saved results; see the plans
PASS_FRACTION, PASS_ERROR = 0.5, 0.025                             # E1 (setting B): table <= half of static, and <= 0.025
CONTROL_LINE = 0.1                                                 # E4 (setting D): does a method do clearly better?
TOY_COSINE_TERMS = {'D': (2, 3, 4)}                                # the cosine counts the toy ran, where it ran fewer
SIX_DRAWS = [0, 1, 2, 3, 4, 5]
MODULES = tuple(f'experiments/fit_space_time_shapes/{name}.py' for name in
                ('scene', 'frame_forward', 'project_model', 'methods', 'toy_slider', 'scoring', 'truth_data',
                 'parallel', 'run_setting'))
_MODEL = {}


# ---------- the tasks of one draw ----------
def task_names(setting):
    """Method tasks of one draw and the task each one waits for."""
    names = ['static']
    names += [f'{method}_lam{lam:g}_nit{nit}' for method in ('alone', 'sweep') for lam in M.LAMS for nit in M.NITS]
    names += [f'penalty_mu{mu:g}' for mu in M.MUS]
    tables = [f'table_leg_nt{n}' for n in LEGENDRE_TERMS] + [f'table_cos_nt{n}' for n in COSINE_TERMS]
    if setting.startswith('C'):
        raise NotImplementedError('Setting C uses the two-cycle time functions; its activity adds them.')
    return names + tables, {name: f'penalty_mu{M.MU_START:g}' for name in tables}


def submission_order(setting, draws):
    """(draw, task) in the order the driver submits them: every draw's fixed change-penalty solve first,
    because the table tasks wait for it; then the other change-penalty solves; then the rest, draw by draw."""
    names, after = task_names(setting)
    first = sorted(set(after.values()))
    second = [name for name in names if name.startswith('penalty') and name not in first]
    rest = [name for name in names if name not in first and name not in second]
    return ([(draw, name) for name in first for draw in draws] + [(draw, name) for name in second for draw in draws]
            + [(draw, name) for draw in draws for name in rest])


def parse(name):
    method, *parts = name.split('_')
    options = {}
    for part in parts:
        for key in ('lam', 'nit', 'mu', 'nt'):
            if part.startswith(key):
                options[key] = float(part[len(key):]) if key in ('lam', 'mu') else int(part[len(key):])
        if part in ('leg', 'cos'):
            options['basis'] = part
    return method, options


def folder(run_date, setting, noise):
    return T.OUT/run_date/f'setting_{setting}'/f'noise_{noise:g}'


def record_path(spec):
    return folder(spec['run_date'], spec['setting'], spec['noise'])/f"draw_{spec['draw']}"/f"{spec['name']}.json"


def code_state():
    def git(*arguments):
        return subprocess.run(('git', *arguments), cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return dict(head=git('rev-parse', 'HEAD'), solvers_changed=bool(git('status', '--porcelain', '--', 'solvers')),
                sha256={name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in MODULES})


# ---------- one task ----------
def model(solver):
    """One forward model per worker process."""
    if solver not in _MODEL:
        from .project_model import ProjectModel
        _MODEL[solver] = ProjectModel(solver, 'cpu')
    return M.use(_MODEL[solver])


def problem(spec):
    """The frames, the noisy data of this draw and the start, exactly as every other task of the draw sees them."""
    setting = S.SETTINGS[spec['setting']]()
    clean, _ = T.load(spec['setting'], spec['run_date'])
    stacked = [np.concatenate((c.reshape(-1).real, c.reshape(-1).imag)) for c in clean]
    P = M.Problem(setting.frames, stacked, spec['noise'], spec['draw'], lambda fr: setting.truth(fr).values(2048))
    groups = ([[f for f, fr in enumerate(setting.frames) if S.pass_of(fr) == p] for p in range(4)]
              if spec['setting'] == 'B' else [list(range(P.W))])
    return P, M.circle_x(setting.start_radius), groups


def start_faults(P, X, idx=None):
    """Frames of a start that cannot be evaluated on every wavenumber, with the reason of each."""
    wts, faults = P.wts(len(M.MODEL.wavenumbers)), []
    for f in (range(P.W) if idx is None else idx):
        try:
            M.MODEL.forward(M.MODEL.check(X[f]), P.frames[f], wts[f])
        except M.MODEL.refusals as exc:
            faults.append(dict(frame=int(f), reason=str(exc)))
    return faults


def time_functions(P, basis, count):
    return (M.leg_time if basis == 'leg' else M.cos_time)(P.tt, count)


def fit(P, x0, groups, method, options, spec):
    """Curves of every frame, the misfit the method itself reports, and extra facts. Raises ``Refused`` by name."""
    extra = {}
    if method in ('static', 'alone', 'sweep', 'penalty'):
        faults = start_faults(P, np.tile(x0, (P.W, 1)))
        if faults:
            raise M.StartRefused(json.dumps(faults))
    if method == 'static':
        X = np.zeros((P.W, M.NX))
        for group in groups:
            X[group] = M.run_static(P, x0, group)
        return X, None, dict(groups=len(groups))
    if method in ('alone', 'sweep'):
        with np.errstate(all='ignore'):
            X = (M.run_alone if method == 'alone' else M.run_sweep)(P, x0, options['lam'], options['nit'])
        return X, None, extra
    if method == 'penalty':
        X, misfit = M.run_penalty(P, x0, options['mu'])
        return X, float(misfit), extra
    start = record_path(dict(spec, name=f'penalty_mu{M.MU_START:g}'))
    if not start.exists():
        raise NoStart('the fixed change-penalty record is missing')
    fixed = json.loads(start.read_text())
    if fixed['status'] != 'ok' or not np.isfinite(fixed['misfit']):
        raise NoStart(f"the fixed change-penalty solve is not usable: {fixed['status']}")
    Z = time_functions(P, options['basis'], options['nt'])
    X0 = M.proj(np.array(fixed['X']), Z)
    faults = start_faults(P, X0)                      # a valid penalty fit can project to an invalid curve
    if faults:
        raise M.StartRefused(json.dumps(faults))
    X, misfit = M.run_table(P, x0, Z, nit=(40,), stages=(len(M.MODEL.wavenumbers),), X0=X0)
    extra.update(time_terms=int(Z.shape[1]), start_error=P.errs(X0).tolist(),
                 compressed_error=scoring.compressed_error(P, X, Z))
    return X, float(misfit), extra


class NoStart(Exception):
    """A table candidate has no fixed change-penalty start to project. A tuned start is never used instead."""


def run_task(spec):
    """Run one method on one draw and write its record. Never raises: failures are recorded by kind."""
    target = record_path(spec)
    if target.exists():
        kept = json.loads(target.read_text())
        if not (spec.get('retry_errors') and (kept['status'] == 'error' or stale_start(spec, kept))):
            return dict(name=spec['name'], draw=spec['draw'], skipped=True, **brief(kept))
        number = len(list(target.parent.glob(f"{spec['name']}.{kept['status']}_*.json")))+1
        target.rename(target.with_name(f"{spec['name']}.{kept['status']}_{number}.json"))    # the old record is kept
    wall, cpu = time.perf_counter(), time.process_time()
    method, options = parse(spec['name'])
    forward = model(spec['solver'])
    forward.clear()                                   # each task's time and counts are its own
    record = dict(spec=spec, method=method, options=options, status='ok', reason=None)
    try:
        P, x0, groups = problem(spec)
        X, reported, extra = fit(P, x0, groups, method, options, spec)
        record.update(extra, X=X.tolist(), reported_misfit=reported, misfit=float(P.misfit(X)),
                      **scoring.frame_errors(P, X))
        record['mean_error'] = float(np.mean(record['error']))
        record['numbers_stored'] = scoring.complex_numbers_stored(method, P.W, len(groups), extra.get('time_terms'))
    except NoStart as exc:
        record.update(status='no_start', reason=str(exc))
    except M.Refused as exc:
        record.update(status='start_refused', reason=str(exc))
    except Exception:                                 # a code error: recorded apart from solver refusals
        record.update(status='error', reason=traceback.format_exc())
    record['spec'] = {key: value for key, value in spec.items() if key != 'retry_errors'}
    record.update(counts=forward.counts(), seconds=time.perf_counter()-wall, cpu_seconds=time.process_time()-cpu,
                  finished=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), code=code_state())
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch = target.with_suffix(f'.{os.getpid()}.tmp')
    scratch.write_text(json.dumps(record))
    scratch.replace(target)
    return dict(name=spec['name'], draw=spec['draw'], skipped=False, **brief(record))


def stale_start(spec, kept):
    """A table recorded ``no_start`` whose fixed change-penalty solve is usable now: the table never ran."""
    if kept['status'] != 'no_start':
        return False
    start = record_path(dict(spec, name=f'penalty_mu{M.MU_START:g}'))
    return start.exists() and usable(json.loads(start.read_text()))


def brief(record):
    return dict(status=record['status'], mean_error=record.get('mean_error'), misfit=record.get('misfit'),
                seconds=record['seconds'], solves=record['counts']['solves'])


# ---------- reading the records ----------
def usable(record):
    """A fit that ran and can be compared without looking at the truth: valid start, finite misfit."""
    return record is not None and record['status'] == 'ok' and np.isfinite(record['misfit'])


def read_draw(run_date, setting, noise, draw):
    names, _ = task_names(setting)
    base = folder(run_date, setting, noise)/f'draw_{draw}'
    return {name: json.loads((base/f'{name}.json').read_text()) if (base/f'{name}.json').exists() else None
            for name in names}


def row(record, **more):
    keys = ('mean_error', 'misfit', 'seconds', 'cpu_seconds', 'numbers_stored')
    values = {key: record[key] for key in keys}
    values['mean_error_without_floor'] = float(np.mean(record['error_without_floor']))
    for side in ('facing', 'far', 'facing_one_way', 'far_one_way'):
        values[side] = float(np.nanmean(record[side]))
    values['frames_with_an_empty_side'] = int(sum(bool(e) for e in record['empty_sides']))
    values['solves'] = record['counts']['solves']
    values['refused'] = record['counts']['refused']
    return dict(values, **more)


def tuned(records, method, grid):
    """The toy's choice with the truth: the smallest 48-frame mean error of the draw, first in grid order."""
    names = [name for name in grid if records[name] is not None and records[name]['status'] == 'ok']
    if not names:
        return None
    best = M.best_against_truth([records[name]['error'] for name in names], need_finite=method != 'penalty')
    return None if best is None else names[best]


def table_choice(records, basis, counts):
    """Every term count tried, and the truth-free choice among the usable ones."""
    tried = []
    for n in counts:
        record = records[f'table_{basis}_nt{n}']
        tried.append(dict(time_terms=n, status='missing' if record is None else record['status'],
                          reason=None if record is None else record['reason'],
                          misfit=None if not usable(record) else record['misfit'],
                          mean_error=None if not usable(record) else record['mean_error'],
                          compressed_error=None if not usable(record) else float(np.mean(record['compressed_error'])),
                          seconds=None if record is None else record['seconds']))
    good = [t for t in tried if t['misfit'] is not None]
    if not good:
        return dict(tried=tried, chosen=None, fallback=False, flag='no usable fit')
    pick = good[M.pick_time_terms([t['misfit'] for t in good])]
    fallback = pick['misfit'] > M.MISFIT_LIMIT
    return dict(tried=tried, chosen=pick['time_terms'], fallback=fallback,
                flag='no term count reached the misfit limit; the smallest misfit was taken' if fallback else None)


def summarise_draw(run_date, setting, noise, draw):
    records = read_draw(run_date, setting, noise, draw)
    _, after = task_names(setting)
    out = dict(draw=draw, missing=[name for name, record in records.items() if record is None],
               errors=[name for name, record in records.items() if record is not None and record['status'] == 'error'],
               stale_no_start=[name for name, first in after.items() if records[name] is not None
                               and records[name]['status'] == 'no_start' and usable(records[first])])
    out['static'] = row(records['static']) if usable(records['static']) else None
    for method in ('alone', 'sweep'):
        grid = [f'{method}_lam{lam:g}_nit{nit}' for lam in M.LAMS for nit in M.NITS]
        best, fixed = tuned(records, method, grid), '{}_lam{:g}_nit{}'.format(method, *FIXED[setting][method])
        out[method] = dict(tuned=None if best is None else row(records[best], **records[best]['options']),
                           fixed=row(records[fixed], **records[fixed]['options']) if usable(records[fixed]) else None,
                           grid={name: None if not usable(records[name]) else records[name]['mean_error'] for name in grid})
    grid = [f'penalty_mu{mu:g}' for mu in M.MUS]
    best, fixed = tuned(records, 'penalty', grid), f"penalty_mu{FIXED[setting]['penalty']:g}"
    out['penalty'] = dict(tuned=None if best is None else row(records[best], **records[best]['options']),
                          fixed=row(records[fixed], **records[fixed]['options']) if usable(records[fixed]) else None,
                          grid={name: None if not usable(records[name]) else records[name]['mean_error'] for name in grid})
    start_seconds = None if records[fixed] is None else records[fixed]['seconds']
    tables = [('table_leg', 'leg', LEGENDRE_TERMS), ('table_cos', 'cos', COSINE_TERMS)]
    if setting in TOY_COSINE_TERMS:                   # the same cosine fits, chosen among the counts the toy ran
        tables.append(('table_cos_toy_terms', 'cos', TOY_COSINE_TERMS[setting]))
    for key, basis, counts in tables:
        choice = table_choice(records, basis, counts)
        chosen = None if choice['chosen'] is None else records[f"table_{basis}_nt{choice['chosen']}"]
        # The start's error is read only here, after the misfit rule has chosen the term count.
        choice['result'] = None if chosen is None else row(chosen, time_terms=choice['chosen'],
                                                           start_error=float(np.mean(chosen['start_error'])))
        # Runtime: the fixed penalty start once, every term count tried to select one, and the selected fit alone.
        choice['seconds'] = dict(fixed_penalty_start=start_seconds,
                                 all_term_counts=float(sum(t['seconds'] or 0. for t in choice['tried'])),
                                 selected_fit=None if chosen is None else chosen['seconds'])
        out[key] = choice
    return out


def verdict_e1(rows, draws):
    """E1, setting B: is the Legendre table at most half of normal processing, and at most 0.025?"""
    flags = []
    for r in rows:
        if r['static'] is None:
            flags.append(f"draw {r['draw']}: no static comparator")
        if r['table_leg']['result'] is None:
            flags.append(f"draw {r['draw']}: no usable Legendre table")
        elif r['table_leg']['fallback']:
            flags.append(f"draw {r['draw']}: Legendre table chosen by the smallest misfit, above the limit")
    stale = [f"draw {r['draw']}: {name} never ran after its start was repaired" for r in rows for name in r['stale_no_start']]
    complete = all(r['static'] is not None and r['table_leg']['result'] is not None for r in rows)
    verdict = dict(rule=f'six-draw mean of the Legendre table <= {PASS_FRACTION} x six-draw mean of static, and <= {PASS_ERROR}; '
                        'both limits inclusive', draws=draws, flags=flags+stale)
    if complete and len(rows) == 6 and not stale:
        table = float(np.mean([r['table_leg']['result']['mean_error'] for r in rows]))
        static = float(np.mean([r['static']['mean_error'] for r in rows]))
        verdict.update(table_mean=table, static_mean=static, ratio=table/static,
                       passed=bool(table <= PASS_FRACTION*static and table <= PASS_ERROR))
    else:
        verdict.update(passed=None, withheld='a table never ran after its start was repaired' if stale
                       else 'a draw lacks a comparison' if not complete else 'fewer than six draws')
    return verdict


JUDGED = dict(static=lambda r: r['static'], alone=lambda r: r['alone']['fixed'], sweep=lambda r: r['sweep']['fixed'],
              penalty=lambda r: r['penalty']['fixed'], table_leg=lambda r: r['table_leg']['result'])
BESIDE = dict(alone_tuned=lambda r: r['alone']['tuned'], sweep_tuned=lambda r: r['sweep']['tuned'],
              penalty_tuned=lambda r: r['penalty']['tuned'], table_cos=lambda r: r['table_cos']['result'],
              table_cos_toy_terms=lambda r: r['table_cos_toy_terms']['result'])


def verdict_control(rows, draws):
    """E4, setting D: does a row at a setting chosen without the truth do clearly better than 0.1?

    The five judged rows are preselected: normal processing, the two frame-wise methods and the change
    penalty at their fixed settings, and the Legendre table at the term count of the misfit rule. Each
    draw's score is its unrounded mean over the frames. A row without a usable result in a draw has no
    score there: it is incomplete, and its mean is partial, over the draws it has.

      withheld       a record is missing, a code error or a stale no_start is left, or the draws are not 0 to 5, each once
      finding        one judged row has six usable scores, all strictly below the line (whatever the other rows did)
      control holds  all five judged rows have six usable scores and every six-draw mean is above the line
      unclear        anything else: a mean on the line, a mean below it with a draw on or above it, an incomplete row

    The rows beside (tuned with the truth, or the comparison time functions) are read the same way and
    never judged; ``beside_below_line`` names those with a mean below the line, to qualify the headline.
    """
    def read(pick):
        scores = [None if pick(r) is None else pick(r)['mean_error'] for r in rows]
        usable_scores = [score for score in scores if score is not None]
        complete = bool(rows) and len(usable_scores) == len(rows)
        mean = float(np.mean(usable_scores)) if usable_scores else None
        return dict(by_draw=scores, usable_draws=len(usable_scores), complete=complete, mean=mean,
                    lowest=min(usable_scores, default=None), highest=max(usable_scores, default=None),
                    mean_minus_line=None if mean is None else mean-CONTROL_LINE,
                    draws_below_line=[r['draw'] for r, score in zip(rows, scores) if score is not None and score < CONTROL_LINE],
                    all_below_line=complete and all(score < CONTROL_LINE for score in usable_scores),
                    mean_above_line=complete and mean > CONTROL_LINE)

    judged = {name: read(pick) for name, pick in JUDGED.items()}
    beside = {name: read(pick) for name, pick in BESIDE.items()}
    tables = [r for r in rows if r['table_leg']['result'] is not None]
    flags = [f"draw {r['draw']}: {name} has no usable result" for r in rows for name, pick in JUDGED.items() if pick(r) is None]
    flags += [f"draw {r['draw']}: Legendre table chosen by the smallest misfit, above the limit" for r in tables
              if r['table_leg']['fallback']]
    faults = ([f"draw {r['draw']}: no record of {name}" for r in rows for name in r['missing']]
              + [f"draw {r['draw']}: code error in {name}" for r in rows for name in r['errors']]
              + [f"draw {r['draw']}: {name} never ran after its start was repaired" for r in rows for name in r['stale_no_start']])
    if sorted(draws) != SIX_DRAWS:
        faults.append('the draws are not 0 to 5, each once')
    verdict = dict(rule=f'finding: one judged row has six usable scores, all strictly below {CONTROL_LINE}; control holds: all '
                        f'five judged rows have six usable scores and every six-draw mean is above {CONTROL_LINE}; unclear: '
                        'anything else; withheld while a record is missing, a code error or a stale no_start is left, or the '
                        'draws are not 0 to 5', line=CONTROL_LINE, draws=draws, judged=judged, beside=beside,
                   beside_below_line=[name for name, value in beside.items() if value['mean'] is not None
                                      and value['mean'] < CONTROL_LINE],
                   table_ended_worse_than_its_start=dict(
                       draws=[r['draw'] for r in tables
                              if r['table_leg']['result']['mean_error'] > r['table_leg']['result']['start_error']],
                       of=len(tables)),
                   flags=flags, faults=faults)
    if faults:
        verdict.update(outcome=None, withheld=faults[0])
    elif any(value['all_below_line'] for value in judged.values()):
        verdict.update(outcome='finding', rows=[name for name, value in judged.items() if value['all_below_line']])
    elif all(value['mean_above_line'] for value in judged.values()):
        verdict.update(outcome='control holds', rows=[name for name, value in judged.items() if value['draws_below_line']])
    else:
        verdict.update(outcome='unclear', rows=[name for name, value in judged.items() if not value['mean_above_line']])
    return verdict


VERDICT = {'B': verdict_e1, 'D': verdict_control}


def summarise(run_date, setting, noise, draws, write=True):
    rows = [summarise_draw(run_date, setting, noise, draw) for draw in draws]
    summary = dict(setting=setting, noise=noise, run_date=run_date,
                   fixed_settings={k: list(np.atleast_1d(v)) for k, v in FIXED[setting].items()},
                   verdict=VERDICT[setting](rows, list(draws)), draws=rows)
    if write:
        (folder(run_date, setting, noise)/'summary.json').write_text(json.dumps(summary, indent=1))
    return summary


# ---------- the time of the remaining draws, from measured task times ----------
def project_seconds(run_date, setting, noise, measured_draw, draws_left, workers):
    """Elapsed seconds for ``draws_left`` more draws on ``workers`` workers, if each draw's tasks take what
    the measured draw's took (failed and refused tasks included). Table tasks wait for their draw's fixed
    change-penalty solve. Tasks start in the driver's order, each on the first free worker."""
    records = read_draw(run_date, setting, noise, measured_draw)
    names, after = task_names(setting)
    if any(records[name] is None for name in names):
        raise ValueError('The measured draw is not complete.')
    seconds = {name: records[name]['seconds'] for name in names}
    free, finish, waiting = [0.0]*workers, {}, submission_order(setting, list(range(draws_left)))
    while waiting:
        ready = [(draw, name) for draw, name in waiting if name not in after or (draw, after[name]) in finish]
        clock = min(free)
        startable = [(max(clock, finish[(d, after[n])]) if n in after else clock, i, d, n) for i, (d, n) in enumerate(ready)]
        begin, _, draw, name = min(startable)
        slot = free.index(clock)
        free[slot] = finish[(draw, name)] = begin+seconds[name]
        waiting.remove((draw, name))
    return dict(draws_left=draws_left, workers=workers, elapsed_seconds=max(finish.values()) if finish else 0.,
                cpu_seconds=draws_left*sum(seconds.values()),
                measured=dict(draw=measured_draw, task_seconds=sum(seconds.values()),
                              slowest={name: seconds[name] for name in sorted(seconds, key=seconds.get)[-3:]},
                              fixed_penalty_start=seconds[f'penalty_mu{M.MU_START:g}']))


# ---------- the driver ----------
def launch(arguments):
    base = folder(arguments.run_date, arguments.setting, arguments.noise)
    base.mkdir(parents=True, exist_ok=True)
    lock = base/'run.lock'
    if lock.exists():
        pid = int(lock.read_text().split()[0])
        if Path(f'/proc/{pid}').exists():
            raise SystemExit(f'A run of this setting is going (pid {pid}); not starting a second one.')
    lock.write_text(f'{os.getpid()} {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}')
    _, after = task_names(arguments.setting)
    tasks, waits = {}, {}
    for draw, name in submission_order(arguments.setting, arguments.draws):
        tasks[(draw, name)] = dict(setting=arguments.setting, noise=arguments.noise, draw=draw, name=name,
                                   run_date=arguments.run_date, solver=arguments.solver,
                                   retry_errors=arguments.retry_errors)
        if name in after:
            waits[(draw, name)] = (draw, after[name])
    started = time.perf_counter()

    def report(key, result):
        error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
        print(f"{time.perf_counter()-started:7.0f} s  draw {key[0]} {key[1]:22s} {result['status']}{error}"
              f"  {result['seconds']:.0f} s, {result['solves']} solves{' (kept)' if result['skipped'] else ''}", flush=True)

    try:
        run_tasks(run_task, tasks, arguments.workers, after=waits, minimum_free_gb=MINIMUM_FREE_GB,
                  on_done=report, log=lambda text: print(text, flush=True))
    finally:
        lock.unlink(missing_ok=True)
    print(f'{len(tasks)} tasks in {time.perf_counter()-started:.0f} s on {arguments.workers} workers', flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--setting', required=True, choices=sorted(S.SETTINGS))
    parser.add_argument('--noise', type=float, required=True)
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='*', default=[])
    parser.add_argument('--workers', type=int, default=16)
    parser.add_argument('--solver', default='modal_muller')
    parser.add_argument('--retry-errors', action='store_true',
                        help='rerun tasks whose record is a code error, then tables left no_start by a fixed-penalty '
                             'solve that is usable now; the old records are kept beside the new ones')
    parser.add_argument('--project', type=int, help='project the time of this many more draws from draw 0')
    parser.add_argument('--summarise', type=int, nargs='*', help='write summary.json for these draws')
    arguments = parser.parse_args()
    if arguments.draws:
        launch(arguments)
    if arguments.project is not None:
        print(json.dumps(project_seconds(arguments.run_date, arguments.setting, arguments.noise, 0,
                                         arguments.project, arguments.workers), indent=1))
    if arguments.summarise is not None:
        summary = summarise(arguments.run_date, arguments.setting, arguments.noise, arguments.summarise)
        print(json.dumps(summary['verdict'], indent=1))


if __name__ == '__main__':
    main()
