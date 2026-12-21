"""Settle the tables held by hand under the user's time limit (``claims_by_hand.json``). Not hashed.

A held table has a placeholder at its record path, so the running launcher skips it (see
``run_tables_helper.py``). The rule that picks the term count takes the smallest count whose misfit over
noise is at most ``methods.MISFIT_LIMIT``. So, for each held draw, with its counts in rising order:

- once a lower count has reached the limit, the higher held counts are never run; their placeholders are
  removed when the launcher that would have run them has ended (before that it would start them);
- if no lower count reached the limit, the next held count is run here, at once, by
  ``run_judged.table_record``. That is the launcher's copy of the pinned driver's table branch; the check
  of activity 04 (``check_launcher_table_branch_output.txt``) redid a saved setting A record with it, with
  no difference.

The run of 21 December 2026 used this file with sha256 ``b414632ddd73...``. The settler itself wrote no
record: every held draw had a lower count that reached the limit. ``run_held_now.py`` wrote nine records
through ``work`` below, and they carry that sha256 in their ``resolver`` field. Only this module text was
corrected afterwards (it had named ``run_judged.run_task`` for setting A; the code used ``table_record``
for both settings), so the file's sha256 is no longer the one in those records.

It ends when every held table is a result or is removed, and says which.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.resolve_held --run-date 2026-12-21 \
        --launchers A:603674 C_turns0:601559 C_turns1:601559 --workers 4
"""
import argparse
import hashlib
import json
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

from . import run_setting as R                      # sets one thread per process before NumPy is imported
from . import methods as M  # noqa: E402
from . import run_judged as J  # noqa: E402
from . import run_tables_helper as H  # noqa: E402
from .parallel import MINIMUM_FREE_GB, free_gb  # noqa: E402

RESOLVER = dict(file='experiments/fit_space_time_shapes/resolve_held.py',
                sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
COUNTS = dict(A=('leg', (2, 3, 4, 5)), C_turns0=('four', J.TWO_CYCLE_TERMS), C_turns1=('four', J.TWO_CYCLE_TERMS))
SOLVER = 'modal_muller'


def target(run_date, case, noise, draw, count):
    return R.folder(run_date, case, noise)/f'draw_{draw}'/f'table_{COUNTS[case][0]}_nt{count}.json'


def work(spec):
    """Run one held table. The placeholder stays until the record replaces it, so the launcher never starts the table."""
    record = dict(J.table_record(spec), resolver=RESOLVER)
    J.write(R.record_path(spec), record)
    return R.brief(record)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--launchers', nargs='+', required=True, help='case:pid of the launcher that runs the case')
    parser.add_argument('--workers', type=int, default=4)
    arguments = parser.parse_args()
    launcher = {text.split(':')[0]: int(text.split(':')[1]) for text in arguments.launchers}
    base = R.T.OUT/arguments.run_date
    claims = [claim for claim in json.loads((base/'claims_by_hand.json').read_text())['claims'] if claim['held']]
    groups = {}
    for claim in claims:
        groups.setdefault((claim['case'], claim.get('noise', H.NOISE), claim['draw']), []).append(claim['count'])
    started = time.perf_counter()

    def say(text):
        print(f'{time.perf_counter()-started:7.0f} s  {text}', flush=True)

    print(f"resolver {RESOLVER['sha256'][:12]}; {len(claims)} held tables in {len(groups)} draws; {arguments.workers} workers; "
          f"started {H.stamp()}", flush=True)
    running, outcome, settled, said = {}, [], set(), set()
    with ProcessPoolExecutor(max_workers=arguments.workers) as pool:
        while len(settled) < len(groups) or running:
            for key, held in groups.items():
                if key in settled:
                    continue
                case, noise, draw = key
                counts = COUNTS[case][1]
                label = f'{case} noise {noise:g} draw {draw}'
                records = {n: H.real(target(arguments.run_date, case, noise, draw, n)) for n in counts}
                met = [n for n in counts if R.usable(records[n]) and records[n]['misfit'] <= M.MISFIT_LIMIT]
                busy = {n for future, (k, n) in running.items() if k == key}
                if met:
                    spare = [n for n in held if records[n] is None and n not in busy]
                    if key not in said:
                        said.add(key)
                        say(f"{label}: {met[0]} terms reached the limit (misfit over noise {records[met[0]]['misfit']:.3f}); "
                            f"not run: {spare}")
                    if busy or Path(f'/proc/{launcher[case]}').exists():
                        continue                     # the launcher is alive: it would start a table whose placeholder goes
                    for n in spare:
                        H.release(target(arguments.run_date, case, noise, draw, n))
                    outcome.append(dict(case=case, noise=noise, draw=draw, reached_the_limit=met[0],
                                        misfit=records[met[0]]['misfit'], never_run=spare))
                    settled.add(key)
                    continue
                missing = [n for n in counts if records[n] is None]
                if not missing and not busy:
                    say(f'{label}: every count is a result and none reached the limit')
                    outcome.append(dict(case=case, noise=noise, draw=draw, reached_the_limit=None, never_run=[]))
                    settled.add(key)
                    continue
                if not missing or missing[0] not in held or missing[0] in busy:
                    continue                         # the next count is the launcher's, or is running here
                if len(running) >= arguments.workers or free_gb() < MINIMUM_FREE_GB:
                    continue
                spec = dict(setting=case, noise=noise, draw=draw, name=f'table_{COUNTS[case][0]}_nt{missing[0]}',
                            run_date=arguments.run_date, solver=SOLVER, retry_errors=False)
                running[pool.submit(work, spec)] = (key, missing[0])
                say(f'{label}: no lower count reached the limit; {missing[0]} terms started here')
            if running:
                done, _ = wait(running, timeout=5.0, return_when=FIRST_COMPLETED)
                for future in done:
                    key, count = running.pop(future)
                    result = future.result()
                    error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
                    say(f"{key[0]} noise {key[1]:g} draw {key[2]} {count} terms {result['status']}{error}  "
                        f"{result['seconds']:.0f} s, {result['solves']} solves")
            else:
                time.sleep(5.0)
    (base/'claims_by_hand_outcome.json').write_text(json.dumps(dict(resolver=RESOLVER, outcome=outcome, ended=H.stamp()), indent=1))
    print(f'ended {H.stamp()} after {time.perf_counter()-started:.0f} s; {len(outcome)} draws settled', flush=True)


if __name__ == '__main__':
    main()
