"""Run independent CPU tasks in worker processes, one thread each, under a memory guard."""
import os
import time
from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait

THREAD_VARIABLES = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS")
MINIMUM_FREE_GB = 8.0


def one_thread():
    """Call before NumPy is imported: every worker process inherits the limits."""
    for name in THREAD_VARIABLES:
        os.environ[name] = "1"


def free_gb():
    with open('/proc/meminfo') as lines:
        for line in lines:
            if line.startswith('MemAvailable:'):
                return int(line.split()[1])/1024**2
    raise RuntimeError('MemAvailable not found')


def run_tasks(function, tasks, workers, *, after=None, minimum_free_gb=MINIMUM_FREE_GB, poll_seconds=2.0,
              free=free_gb, on_done=None, log=None):
    """Run ``function(argument)`` for every ``name: argument`` of ``tasks``; return ``name: result``.

    ``after[name]`` names a task that must finish before ``name`` starts. The memory guard holds
    every submission, the first one and those after an idle period included: no task starts while
    less than ``minimum_free_gb`` is available. The guard only waits; it never stops a task and has
    no time limit. A task that raises stops the run, so task functions record their own failures.
    """
    after = dict(after or {})
    missing = {name: first for name, first in after.items() if name in tasks and first not in tasks}
    if missing:
        raise ValueError(f'Tasks wait for tasks that are not in the run: {missing}')
    pending, running, results, held = dict(tasks), {}, {}, False
    with ProcessPoolExecutor(max_workers=workers) as pool:
        while pending or running:
            ready = [name for name in pending if after.get(name) is None or after[name] in results]
            if not ready and not running:
                raise RuntimeError(f'Tasks wait for each other: {sorted(pending)}')
            for name in ready:
                if len(running) >= workers:
                    break
                if free() < minimum_free_gb:
                    if log and not held:
                        log(f'memory guard: less than {minimum_free_gb:g} GB free, holding {len(pending)} tasks')
                    held = True
                    break
                held = False
                running[pool.submit(function, pending.pop(name))] = name
            if not running:
                time.sleep(poll_seconds)        # held by the guard with nothing running: wait for memory
                continue
            done, _ = wait(running, timeout=poll_seconds, return_when=FIRST_COMPLETED)
            for future in done:
                name = running.pop(future)
                results[name] = future.result()
                if on_done:
                    on_done(name, results[name])
    return results


def guarded_map(function, items, workers, **options):
    """Results of ``function(item)`` in the order of ``items``, under the same guard."""
    items = list(items)
    results = run_tasks(function, dict(enumerate(items)), workers, **options)
    return [results[index] for index in range(len(items))]
