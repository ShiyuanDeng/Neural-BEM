"""One open pool: every finished task may add new ones, so no slow fit holds the others back.

The guard is that of ``fit_space_time_shapes.parallel``: nothing starts while less than 8 GB is free. There
is no limit on time. Once the stop file exists nothing new starts, and the running tasks finish first.

Tasks record their own numerical failures (``failures.py``). A task that raises writes no record and goes back to the end
of the queue, twice at most. After the third time it is parked: its error goes to ``<run>/errors/<part>_<task>.json``, all
other tasks go on, and the part ends with ``Parked``, which names them. A relaunch runs parked tasks again; when one then
ends, its error file is renamed to ``*.resolved.json``. A killed worker process ends the part at once with ``WorkerKilled``.

As a program (``finish``) a part exits with 0 when all tasks ended, 3 after the stop file, 7 after a killed worker (the
launcher goes on by itself, at most twice) and 8 when tasks are parked.
"""
import json
import os
import re
import sys
import time
import traceback
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool

from experiments.fit_space_time_shapes.parallel import MINIMUM_FREE_GB, free_gb

from .failures import kind_of

RETRIES = 2
STOPPED, KILLED, PARKED = 3, 7, 8                # exit codes


class WorkerKilled(RuntimeError):
    """A worker process died, for example at the hands of the system when memory ran out. No record was written."""


class Parked(RuntimeError):
    """Tasks that raised in every try. All other tasks have ended."""


def write_json(path, value, **options):
    partial = path.with_name(path.name+'.partial')
    partial.write_text(json.dumps(value, **options))
    os.replace(partial, path)


def finish(run):
    """Run a part as a program and leave with its exit code."""
    try:
        sys.exit(0 if run() else STOPPED)
    except WorkerKilled as exc:
        print(f'worker killed: {exc}', flush=True)
        sys.exit(KILLED)
    except Parked as exc:
        print(f'parked: {exc}', flush=True)
        sys.exit(PARKED)


def run_part(function, react, workers, out, part, describe, *, status=dict, filler=lambda name: False, parked=lambda name: {}):
    """``run_open`` with the run folder's stop file and a state file ``<part>.state.json``, renewed every 15 s.

    ``parked(name)`` is told of a parked task and gives the tasks that may start without it.
    """
    last, done, state, held = [0.], [0], out/f'{part}.state.json', []
    now = lambda: time.strftime('%FT%TZ', time.gmtime())
    error_file = lambda name: out/'errors'/(re.sub(r'\W+', '_', f'{part} {describe(name)}')+'.json')

    def counted(name, result):
        if name is not None:
            done[0] += 1
            if error_file(name).exists():
                os.replace(error_file(name), error_file(name).with_suffix('.resolved.json'))
        return react(name, result)

    def park(name, text):
        error_file(name).parent.mkdir(exist_ok=True)
        write_json(error_file(name), dict(task=describe(name), kind=kind_of(text), tries=RETRIES+1, time=now(), traceback=text), indent=1)
        held.append(describe(name))
        return parked(name)

    def progress(running, waiting):
        if time.time()-last[0] >= 15:
            last[0] = time.time()
            write_json(state, dict(process=os.getpid(), time=now(), workers=workers, ended_since_launch=done[0], waiting=waiting,
                                   parked=held, running=[describe(n) for n in running], **status()), indent=1)

    def end(text):
        write_json(state, dict(ended=text, ended_since_launch=done[0], parked=held, time=now(), **status()), indent=1)

    try:
        finished = run_open(function, counted, workers, stopped=(out/'stop').exists, progress=progress, filler=filler, park=park)
    except WorkerKilled as exc:
        end(f'{exc}. The fits that ran wrote no record; a relaunch runs them again.')
        raise
    end('stopped by the stop file' if not finished else 'all fits ended but the parked ones' if held else 'all fits ended')
    if finished and held:
        raise Parked(f"{len(held)} raised {RETRIES+1} times, see {out/'errors'}: {'; '.join(held)}")
    return finished


def guarded(function, argument):
    """(it ended, its result or its traceback). Errors cross to the parent as text: not every one can be pickled."""
    try:
        return True, function(argument)
    except Exception:
        return False, traceback.format_exc()


def no_parking(name, text):
    raise RuntimeError(f'{name} raised {RETRIES+1} times, last with\n{text}')


def run_open(function, react, workers, *, stopped=lambda: False, progress=None, filler=lambda name: False, park=no_parking,
             minimum_free_gb=MINIMUM_FREE_GB, free=free_gb, poll_seconds=2.0):
    """Run tasks until none is left. True if all ran or are parked, False if the stop file ended it.

    ``react(None, None)`` gives the first tasks and ``react(name, result)`` those that a result adds, each as
    {name: argument}; they start in that order. A task that raises is tried again (see above) and then given to
    ``park(name, traceback)``, which returns new tasks as ``react`` does. A task whose name is ``filler`` starts only
    while no other task waits. ``progress(running, waiting)`` is called after each round of results.
    """
    first, last, running, tries = deque(), deque(), {}, Counter()

    def add(tasks):
        for item in tasks.items():
            (last if filler(item[0]) else first).append(item)

    add(react(None, None))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        while first or last or running:
            halted = stopped()
            if halted and not running:
                return False
            try:
                while (first or last) and not halted and len(running) < workers and free() >= minimum_free_gb:
                    name, argument = (first or last).popleft()
                    running[pool.submit(guarded, function, argument)] = name, argument
                if progress:
                    progress([name for name, _ in running.values()], len(first)+len(last))
                if not running:
                    time.sleep(poll_seconds)             # held by the memory guard
                    continue
                done, _ = wait(running, timeout=poll_seconds, return_when=FIRST_COMPLETED)
                for future in done:
                    ended, result = future.result()
                    name, argument = running.pop(future)
                    if ended:
                        add(react(name, result))
                    elif tries[name] < RETRIES:
                        tries[name] += 1
                        add({name: argument})
                    else:
                        add(park(name, result))
            except BrokenProcessPool as exc:
                raise WorkerKilled('a worker process was killed') from exc
    return True
