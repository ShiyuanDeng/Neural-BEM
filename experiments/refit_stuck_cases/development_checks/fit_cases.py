"""Development seeds only: E2's default fit from start 0 and the first 20 drawn label starts, for one layout.

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.refit_stuck_cases.development_checks.fit_cases <folder> <layout> <workers> <seed>...

The rate check has such cases for MANY only; this makes them for MIDDLE, with E2's own task (``label.fit_task``) and
settings. One JSON record a start under ``<folder>/cases``, as in E2. Seeds from 100 on are refused.
"""
import sys
from pathlib import Path
from time import perf_counter

from experiments.tell_missed_from_ambiguous import label as L         # first: limits the threads

from experiments.fit_space_time_shapes.parallel import guarded_map

STARTS = 21


def main():
    out, layout, workers, seeds = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), [int(s) for s in sys.argv[4:]]
    if any(seed >= L.FIRST_TEST_SEED for seed in seeds):
        raise SystemExit('development seeds only')
    clock = perf_counter()
    for seed in seeds:                               # start 0 first: it makes the case's data, so a case has one writer
        folder = L.case_folder(out, (seed, layout))
        if not (folder/'start_0000.json').exists():
            L.fit_task((str(folder), (seed, layout), 0))
    tasks = [(str(L.case_folder(out, (seed, layout))), (seed, layout), index) for seed in seeds for index in range(1, STARTS)
             if not (L.case_folder(out, (seed, layout))/f'start_{index:04d}.json').exists()]
    print(len(tasks), 'fits', flush=True)
    guarded_map(L.fit_task, tasks, workers, log=print)
    print('wall seconds', perf_counter()-clock, flush=True)


if __name__ == '__main__':
    main()
