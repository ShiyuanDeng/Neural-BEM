"""The solves of the run, one small task and one local JSON file each (plan 02, Parts A to D). No truth is read here.

- ``method_task``: one label start by one method. ``main`` and ``control`` are activity 01's ``refit_end`` in family A,
  ``small`` the same in the family without the three-lobed part. ``cold`` is the family's loop from the start circle in E2's
  record: one start, so a failed local check has no retry. ``default`` is E2's own fit again, begun at the stored end.
- ``settle_task``: what a pool still needs, a local check or the retry of an end from its other start.
- ``wider_task``: from a stationary point of A above the limit, its local check, one refit with c_2 = 0 at the start, and the
  local check of that end if it is a candidate.

Each line of a family is shaped like ``refit_end``'s, so that ``pools.settle`` reads it. A stored record without a state has
no fit: its line has no end, no work and ``no_state``, and it keeps its place among the starts.
"""
from time import perf_counter

from experiments.quantify_shape_uncertainty import refit as R          # first: limits the threads

from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty.local import local_check
from experiments.tell_missed_from_ambiguous import checks as C
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous import many_starts as MS
from experiments.tell_missed_from_ambiguous.pool import write_json

from . import cases as K

CIRCLE = 'circle'                                 # the one start of the cold loop


def write(out, kind, case, name, result, outcome):
    """Write one task's file. Returns what the pool runner keeps of it."""
    folder = K.folder_of(out, kind, case)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder/f'{name}.json', result)
    return dict(outcome=outcome, file=[kind, name])


def without_end(case, record, family, problems, **more):
    """The line of a start from which nothing was run."""
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count, start_problems=problems, counts=None,
                outcome=R.NO_START, ends={}, work=dict(R.NO_WORK), work_fine=dict(R.NO_WORK), seconds=0., **more)


def from_end(case, record, family):
    if 'state' not in record:
        return without_end(case, record, family, {}, no_state=True)
    return R.refit_end(case, record, family)


def from_circle(case, record, family=F.A):
    """The family's loop from the start circle of a label start. No stored end is used."""
    if 'start' not in record:
        return without_end(case, record, family, {}, no_state=True)
    q = F.cut(S.State.from_record(record['start']), family)
    problem = F.problem(q, family)
    if problem:
        return without_end(case, record, family, {CIRCLE: problem})
    end = R.refit(q, family, case)
    return dict(seed=case.seed, layout=case.layout, index=record['index'], family=list(family), count=case.count, start_problems={CIRCLE: None}, counts=CIRCLE,
                outcome=end['outcome'], ends={CIRCLE: end}, work=end['work'], work_fine=end['work_fine'], seconds=end['seconds']+end['fine_seconds'])


def default_again(case, record, folder, name):
    """E2's own task from the stored end. It writes its record into our folder; ours takes its place, with the task's time."""
    if 'state' not in record:
        return dict(seed=case.seed, index=record['index'], count=case.count, valid=False, problem='no stored state', no_state=True)
    folder.mkdir(parents=True, exist_ok=True)
    started, draft = perf_counter(), f'{name}.fit'
    made = MS.fit_start(dict(folder=str(folder), name=draft, index=record['index'], seed=case.seed, traces=case.traces, data=case.data, eta=case.eta,
                             settings=L.SETTINGS.described(), begin=record['state']))
    (folder/f'{draft}.json').unlink()
    return dict(made, task_seconds=perf_counter()-started)


def method_task(task):
    (out, e2, test_seeds), method, case, name = task
    data, record = R.open_case(e2, case, test_seeds), K.stored(e2, case, name)
    if method == K.DEFAULT:
        line = default_again(data, record, K.folder_of(out, method, case), name)
        return write(out, method, case, name, line, C.end_kind(line))
    line = from_circle(data, record) if method == K.COLD else from_end(data, record, K.FAMILY_OF[method])
    return write(out, method, case, name, dict(line, name=name), line['outcome'])


def start_file(name, start):
    return f'{name}_{start}'


def end_from(read, kind, case, name, start):
    """The end of a refit from one start: in the first line, or in the retry. ``read(kind, case, name)`` gives a file."""
    line = read(kind, case, name)
    return line['ends'][start] if start in line['ends'] else read(f'{kind}_retries', case, name)['end']


def settle_task(task):
    """What a pool still needs: the local check of an end from one start, or its retry from the start that was left out."""
    (out, e2, test_seeds), kind, case, what, name, start = task
    data, family = R.open_case(e2, case, test_seeds), K.FAMILY_OF[kind]
    if what == 'retry':
        line = R.retry_end(data, K.stored(e2, case, name), family, start)
        return write(out, f'{kind}_retries', case, name, dict(line, name=name), line['outcome'])
    check = local_check(end_from(reader(out), kind, case, name, start)['q'], family, data)
    return write(out, f'{kind}_checks', case, start_file(name, start), dict(check, name=name, start=start), 'minimum' if check['minimum'] else 'no minimum')


def reader(out):
    return K.Files(out).read


def wider_task(task):
    """From a stationary point of A above the limit: its local check, one refit in A with c_2, and that end's local check."""
    (out, e2, test_seeds), case, name, start = task
    data, q = R.open_case(e2, case, test_seeds), end_from(reader(out), K.MAIN, case, name, start)['q']
    point = local_check(q, F.A, data)
    end = R.refit([*q[:-1], 0., 0., q[-1]], F.C, data)
    check = local_check(end['q'], F.C, data) if end['outcome'] == R.CANDIDATE else None
    return write(out, K.WIDER, case, start_file(name, start), dict(name=name, start=start, point=point, end=end, check=check), end['outcome'])
