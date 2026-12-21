"""Take tables from the back of the running launcher's queue and run them now, in another pool. Not hashed.

Under the user's time limit of 21 December 2026 the launcher's 12 workers were all on long fits while tables
of other draws waited unstarted. A table named here gets a placeholder first (``run_tables_helper.hold``; it
fails if a record exists, so nothing is overwritten and nothing the launcher has finished is rerun). The
launcher then skips it, and ``resolve_held.work`` fits it here with the launcher's own table code and writes
the record over the placeholder. Only name tables that the launcher cannot reach for several task ends.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_held_now --run-date 2026-12-21 \
        --tables C_turns1:4:6 C_turns1:4:4 --workers 2
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from . import run_setting as R                      # sets one thread per process before NumPy is imported
from . import resolve_held as Q  # noqa: E402
from . import run_tables_helper as H  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--tables', nargs='+', required=True, help='case:draw:count, the last in the launcher\'s order first')
    parser.add_argument('--noise', type=float, default=H.NOISE)
    parser.add_argument('--workers', type=int, required=True)
    arguments = parser.parse_args()
    started, specs, listing = time.perf_counter(), [], []
    for text in arguments.tables:
        case, draw, count = text.split(':')
        spec = dict(setting=case, noise=arguments.noise, draw=int(draw), name=f'table_{Q.COUNTS[case][0]}_nt{count}',
                    run_date=arguments.run_date, solver=Q.SOLVER, retry_errors=False)
        held = H.hold(R.record_path(spec))
        listing.append(dict(case=case, noise=arguments.noise, draw=int(draw), count=int(count), held=held, at=H.stamp()))
        print(f"{text}: {'held, runs here' if held else 'a record exists, left alone'}", flush=True)
        if held:
            specs.append(spec)
    target = R.T.OUT/arguments.run_date/'claims_run_now.json'
    earlier = json.loads(target.read_text())['claims'] if target.exists() else []
    target.write_text(json.dumps(dict(resolver=Q.RESOLVER, claims=earlier+listing), indent=1))
    with ProcessPoolExecutor(max_workers=arguments.workers) as pool:
        futures = {pool.submit(Q.work, spec): spec for spec in specs}
        for future in as_completed(futures):
            spec, result = futures[future], future.result()
            error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
            print(f"{time.perf_counter()-started:7.0f} s  {spec['setting']} draw {spec['draw']} {spec['name']} {result['status']}{error}  "
                  f"{result['seconds']:.0f} s, {result['solves']} solves", flush=True)
    print(f'ended {H.stamp()} after {time.perf_counter()-started:.0f} s', flush=True)


if __name__ == '__main__':
    main()
