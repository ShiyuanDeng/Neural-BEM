"""One open pool: every finished task may add new ones, so no slow fit holds the others back.

The guard is that of ``fit_space_time_shapes.parallel``: nothing starts while less than 8 GB is free. There
is no limit on time. Once the stop file exists nothing new starts, and the running tasks finish first.

An infrastructure error (no memory, a file system error) says nothing about a fit. A task that ends so writes no
record and goes back to the end of the queue, twice at most; a third time ends the run, and a relaunch tries again.
"""
import json
import os
import time
from collections import Counter, deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool

from experiments.fit_space_time_shapes.parallel import MINIMUM_FREE_GB, free_gb


INFRASTRUCTURE = (MemoryError, OSError)          # run again, never recorded
RETRIES = 2


class InfrastructureError(RuntimeError):
    """A task met an infrastructure error once more after its retries, or a worker process was killed."""


def write_json(path, value, **options):
    partial = path.with_name(path.name+'.partial')
    partial.write_text(json.dumps(value, **options))
    os.replace(partial, path)


def run_part(function, react, workers, out, part, describe, *, status=dict, filler=lambda name: False):
    """``run_open`` with the run folder's stop file and a state file ``<part>.state.json``, renewed every 15 s."""
    last, done, state = [0.], [0], out/f'{part}.state.json'

    def counted(name, result):
        done[0] += name is not None
        return react(name, result)

    def progress(running, waiting):
        if time.time()-last[0] >= 15:
            last[0] = time.time()
            write_json(state, dict(process=os.getpid(), time=time.strftime('%FT%TZ', time.gmtime()), workers=workers,
                                   ended_since_launch=done[0], waiting=waiting, running=[describe(n) for n in running], **status()),
                       indent=1)

    try:
        finished = run_open(function, counted, workers, stopped=(out/'stop').exists, progress=progress, filler=filler,
                            describe=describe)
    except InfrastructureError as exc:
        write_json(state, dict(ended=f'infrastructure error: {exc}. No record was written; a relaunch runs the fit again.',
                               ended_since_launch=done[0], time=time.strftime('%FT%TZ', time.gmtime()), **status()), indent=1)
        raise
    write_json(state, dict(ended='all fits ended' if finished else 'stopped by the stop file', ended_since_launch=done[0],
                           time=time.strftime('%FT%TZ', time.gmtime()), **status()), indent=1)
    return finished


def run_open(function, react, workers, *, stopped=lambda: False, progress=None, filler=lambda name: False, minimum_free_gb=MINIMUM_FREE_GB,
             free=free_gb, poll_seconds=2.0, describe=str):
    """Run tasks until none is left. True if all ran, False if the stop file ended it.

    ``react(None, None)`` gives the first tasks and ``react(name, result)`` those that a result adds, each as
    {name: argument}; they start in that order. Tasks record their own failures: one that raises ends the run,
    except that an infrastructure error is tried again (see above). A task whose name is ``filler`` starts only while no other task waits. ``progress(running, waiting)`` is called after each round of results.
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
            while (first or last) and not halted and len(running) < workers and free() >= minimum_free_gb:
                name, argument = (first or last).popleft()
                try:
                    running[pool.submit(function, argument)] = name, argument
                except BrokenProcessPool as exc:
                    raise InfrastructureError('a worker process was killed') from exc
            if progress:
                progress([name for name, _ in running.values()], len(first)+len(last))
            if not running:
                time.sleep(poll_seconds)                 # held by the memory guard
                continue
            done, _ = wait(running, timeout=poll_seconds, return_when=FIRST_COMPLETED)
            for future in done:
                name, argument = running.pop(future)
                try:
                    result = future.result()
                except INFRASTRUCTURE as exc:
                    tries[name] += 1
                    if tries[name] > RETRIES:
                        raise InfrastructureError(f'{describe(name)} failed {tries[name]} times, last with '
                                                  f'{type(exc).__name__}: {exc}') from exc
                    add({name: argument})
                    continue
                except BrokenProcessPool as exc:
                    raise InfrastructureError(f'a worker process was killed while {describe(name)} was running or waiting') from exc
                add(react(name, result))
    return True
