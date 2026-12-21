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


def guarded_map(function, items, workers, minimum_free_gb=MINIMUM_FREE_GB, poll_seconds=2.0):
    """Results of ``function(item)`` in the order of ``items``.

    A task starts only while at least ``minimum_free_gb`` of memory is available; otherwise the
    guard waits for running tasks to finish. It never stops a task and has no time limit.
    """
    items = list(items)
    results, running, waiting = [None]*len(items), {}, list(enumerate(items))[::-1]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        while waiting or running:
            while waiting and len(running) < workers and (not running or free_gb() >= minimum_free_gb):
                index, item = waiting.pop()
                running[pool.submit(function, item)] = index
            done, _ = wait(running, timeout=poll_seconds, return_when=FIRST_COMPLETED)
            for future in done:
                results[running.pop(future)] = future.result()
            if waiting and not done and running and free_gb() < minimum_free_gb:
                time.sleep(poll_seconds)
    return results
