"""The parts of the run (plan 02, Parts A to D): refits, pools settled in rounds, the list of cases that go on, the wider
family and the tables. No truth is read.

    PYTHONPATH=solvers:. python -m experiments.refit_stuck_cases.parts <part> --out <run> --e2 <run of E2> --workers 8

Parts, in this order; each waits for the ones before it:

- ``first_refits`` and ``settle_first``: the stored ends of starts 0 to 19 of the stuck cases in family A, then their pools of
  1, 2, 5, 10 and 20 starts. ``settle_first`` ends by writing ``goes_on.json``: the cases with no settled candidate group at
  20. If the file exists, it is compared and a difference is refused.
- ``extension_refits`` and ``settle_extension``: starts 20 to 199 of the listed cases alone, and their pools of 40, 100 and 200.
- ``cold_refits``, ``default_again``, ``small_refits``: the three other methods on starts 0 to 19. ``settle_arms`` settles the pools
  of the cold loop and of the smaller family.
- ``control_refits`` and ``settle_control``: the ends of the control cases that do not pass, one pool a case.
- ``wider``: the 9-number family from the lowest stationary point above the limit of the pools of 1, 20 and 200.
- ``tables``: the committed tables (``tables.py``).

Before anything is scheduled every part checks its inputs and the code (``inputs.check``). Every task is one local JSON file,
so a relaunch goes on where it stopped (``pool.run_part`` of E2: the stop file, the memory guard, parked tasks; there is no
stop on time). Outside a throwaway folder a part refuses uncommitted code. Seeds from 100 on are refused without
``--test-seeds``, and always in a throwaway folder. ``times.json`` keeps the wall time of every launch of a part.
"""
import argparse
import json
import time
from collections import Counter
from pathlib import Path

from . import tasks as T                          # first: limits the threads

from experiments.quantify_shape_uncertainty import pools as P
from experiments.tell_missed_from_ambiguous.pool import finish, run_part, write_json

from . import cases as K
from . import inputs as I
from . import outcomes as O

ALL = 'all'                                       # the one pool of a control case
REFITS = dict(first_refits=K.MAIN, extension_refits=K.MAIN, cold_refits=K.COLD, default_again=K.DEFAULT, small_refits=K.SMALLER, control_refits=K.CONTROL)
SETTLES = ('settle_first', 'settle_extension', 'settle_arms', 'settle_control')
PARTS = ('first_refits', 'settle_first', 'extension_refits', 'settle_extension', 'cold_refits', 'default_again', 'small_refits', 'settle_arms',
         'control_refits', 'settle_control', 'wider', 'tables')


# --- which pools there are ---------------------------------------------------------------------------------------

def names_to(count, start=0):
    return [K.name_of(i) for i in range(start, count)]


def pools_of(run, part):
    """{(method, case): {pool: names of its ends}} that a settling part reads."""
    if part == 'settle_first':
        return {(K.MAIN, case): {k: names_to(k) for k in run.sizes.budgets} for case in run.stuck}
    if part == 'settle_extension':
        return {(K.MAIN, case): {k: names_to(k) for k in run.sizes.after} for case in listed(run)}
    if part == 'settle_arms':
        return {(method, case): {k: names_to(k) for k in run.sizes.budgets} for method in (K.COLD, K.SMALLER) for case in run.stuck}
    return {(K.CONTROL, case): {ALL: run.control_names(case)} for case in run.control}


class Pools:
    """The pools of some cases with every record that they have so far. ``needs`` is what they still lack."""

    def __init__(self, run, wanted):
        self.run, self.names, self.lines, self.checks, self.retries = run, wanted, {}, {}, {}
        for key, pools in wanted.items():
            method, case = key
            self.lines[key] = {name: run.read(method, case, name) for name in dict.fromkeys(n for names in pools.values() for n in names)}
            self.checks[key], self.retries[key] = {}, {}
            for what in ('checks', 'retries'):
                for path in sorted(run.folder(f'{method}_{what}', case).glob('*.json')):
                    self._add(key, what, json.loads(path.read_text()))

    def _add(self, key, what, record):
        if what == 'checks':
            self.checks[key][record['name'], record['start']] = record
        else:
            self.retries[key][record['name']] = record

    def ended(self, key, file):
        """A task of this pool's case has written its file."""
        kind, name = file
        self._add(key, kind.split('_')[1], self.run.read(kind, key[1], name))

    def own(self, key, pool):
        return {name: self.lines[key][name] for name in self.names[key][pool]}

    def needs(self, key):
        """What the pools of a case need now, each once: (what, name, start)."""
        return list(dict.fromkeys(need for pool in self.names[key] for need in P.settle(self.own(key, pool), self.checks[key], self.retries[key])['needs']))

    def read(self, key, pool):
        return O.read_pool(self.own(key, pool), self.checks[key], self.retries[key], K.FAMILY_OF[key[0]])

    def read_all(self):
        """{(method, case): {pool: reading}}."""
        return {key: {pool: self.read(key, pool) for pool in pools} for key, pools in self.names.items()}


# --- the cases that go on ------------------------------------------------------------------------------------------

def cases_that_go_on(run):
    """From the settled pools of the first step, as they are on disk."""
    pools = Pools(run, pools_of(run, 'settle_first'))
    return [case for case in run.stuck if O.goes_on(pools.read((K.MAIN, case), run.sizes.first))]


def write_list(run):
    """``goes_on.json``, once. A file that is there is compared, and another list is refused."""
    path, now = run.out/'goes_on.json', dict(first_step=run.sizes.first, last_start=run.sizes.last, cases=[list(c) for c in cases_that_go_on(run)])
    if not path.exists():
        write_json(path, now)
    elif json.loads(path.read_text()) != now:
        raise ValueError(f'{path} is not the list that the settled pools give.')


def listed(run):
    """The cases that go on. A list that the settled pools do not give is refused."""
    path = run.out/'goes_on.json'
    if not path.exists():
        raise ValueError(f'{path} is missing: settle_first has not ended.')
    write_list(run)
    return [tuple(c) for c in json.loads(path.read_text())['cases']]


def wider_wanted(run):
    """{(case, name, start): [budgets]}: the lowest point above the limit of each pool that asks for the wider family."""
    found, first, after = {}, Pools(run, pools_of(run, 'settle_first')), Pools(run, pools_of(run, 'settle_extension'))
    for pools in (first, after):
        for (method, case), names in pools.names.items():
            for budget in names:
                if budget in run.sizes.wider:
                    reading = pools.read((method, case), budget)
                    if reading['outcome'] == O.ABOVE:                  # no data pass, and such a point
                        point = reading['lowest_above']
                        found.setdefault((case, point['name'], point['start']), []).append(budget)
    return found


# --- the tasks of a part ---------------------------------------------------------------------------------------------

def refits_of(run, part):
    """[(case, name)] that a part refits."""
    if part == 'control_refits':
        return [(case, name) for case in run.control for name in run.control_names(case)]
    if part == 'extension_refits':
        cases, names = listed(run), names_to(run.sizes.last, run.sizes.first)
    else:
        cases, names = run.stuck, names_to(run.sizes.first)
    return [(case, name) for name in names for case in cases]


def tasks_of(run, part):
    """{name: argument} of a part whose tasks are known at once, without those that have their file."""
    if part == 'wider':
        found = [((case, T.start_file(name, start)), K.WIDER, (run.given, case, name, start)) for case, name, start in wider_wanted(run)]
    else:
        found = [((case, name), REFITS[part], (run.given, REFITS[part], case, name)) for case, name in refits_of(run, part)]
    return {name: task for name, kind, task in found if not (run.folder(kind, name[0])/f'{name[1]}.json').exists()}


def rounds(run, part):
    """``react`` of the pool runner: the needs of all pools, then those that each result opens in its case."""
    pools, issued = Pools(run, pools_of(run, part)), set()

    def react(name, result):
        if name is not None:
            pools.ended((name[2], name[0]), result['file'])
        new = {}
        for method, case in pools.names if name is None else [(name[2], name[0])]:
            for what, end, start in pools.needs((method, case)):
                task = case, f'{what} {end} {start}', method
                if task not in issued:
                    issued.add(task)
                    new[task] = (run.given, method, case, what, end, start)
        return new
    return react


def function_of(part):
    return T.wider_task if part == 'wider' else T.settle_task if part in SETTLES else T.method_task


def run_tasks(run, part, workers):
    """Run a part to its end. False if the stop file ended it."""
    ended, begun = Counter(), [0]
    react = rounds(run, part) if part in SETTLES else lambda name, result: tasks_of(run, part) if name is None else {}

    def counted(name, result):
        if name is not None:
            ended[result['outcome']] += 1
        new = react(name, result)
        begun[0] += len(new)
        return new
    finished = run_part(function_of(part), counted, workers, run.out, part, lambda name: f"seed {name[0][0]} {name[0][1]} {' '.join(name[1:])}",
                        status=lambda: dict(tasks=begun[0], outcomes=dict(ended)))
    if finished and part == 'settle_first':
        write_list(run)
    return finished


def timed(run, part, workers, function):
    """Run ``function`` and add its wall time to ``times.json``, also when it stops or fails."""
    path, began, clock = run.out/'times.json', time.strftime('%FT%TZ', time.gmtime()), time.perf_counter()
    ended = 'failed'
    try:
        finished = function()
        ended = 'all ended' if finished else 'stopped'
        return finished
    finally:
        kept = json.loads(path.read_text()) if path.exists() else []
        write_json(path, [*kept, dict(part=part, began=began, seconds=time.perf_counter()-clock, workers=workers, ended=ended)], indent=1)


# --- the program --------------------------------------------------------------------------------------------------------

def arguments(parser):
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--e2', type=Path, required=True, help='the run of E2 whose stored ends are read')
    parser.add_argument('--workers', type=int, default=1)
    parser.add_argument('--development', type=Path, help='lists, sizes and reference of a run in a throwaway folder (cases.py)')
    parser.add_argument('--test-seeds', action='store_true', help='allow seeds from 100 on: only after the go')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('part', choices=PARTS)
    arguments(parser)
    a = parser.parse_args()
    try:
        run = K.Run(a.out, a.e2, a.test_seeds, json.loads(a.development.read_text()) if a.development else None)
        if not K.is_throwaway(a.out) and I.uncommitted():
            raise ValueError(f'uncommitted code: commit it first\n{I.uncommitted()}')
        a.out.mkdir(parents=True, exist_ok=True)
        I.check(run)
    except ValueError as wrong:
        parser.error(f'nothing is started: {wrong}')
    if a.part == 'tables':
        from .tables import write_tables
        finish(lambda: timed(run, a.part, 1, lambda: write_tables(run)))
    finish(lambda: timed(run, a.part, a.workers, lambda: run_tasks(run, a.part, a.workers)))


if __name__ == '__main__':
    main()
