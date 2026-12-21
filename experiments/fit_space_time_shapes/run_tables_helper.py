"""E3 under the user's time limit: a second pool for setting C's tables, beside the running launcher. Not hashed.

The launcher (``run_judged.py``, not edited while it runs) queues every table of every draw: 4, 6 and 8 time
terms. The coordinator asked on 21 December 2026 for fewer fits by the same rule, and for more workers on the
tables once other runs end, with no task run twice. This file does both without touching the launcher:

- **Holding a table.** The launcher keeps any record that exists and never reruns it. So this file writes a
  marked placeholder (``status: "claimed"``, not a result) at a table's record path **before** that draw's
  fixed change-penalty fit has ended. The launcher cannot have started the table yet, and skips it later
  (its log then shows the placeholder as kept). A real record is never overwritten: the placeholder is made
  with a hard link, which fails if the path exists.
- **Fewer fits, the same rule.** The count is the smallest whose misfit over noise is at most
  ``methods.MISFIT_LIMIT``; only if none reaches it does the lowest misfit decide. The 8-term table is held for
  every draw that can still be held, and runs only when neither 4 nor 6 terms reached the limit. Otherwise
  its placeholder is removed and the rule's choice is unchanged: the smallest count that fits.
- **A second pool.** For the draws named with ``--mine`` the 4- and 6-term tables are held too, and run here
  as soon as the draw's fixed change-penalty record exists.

Each table is fitted by ``run_judged.table_record``, the launcher's own table code; the record gets a
``helper`` field with this file's sha256 beside the ``launcher`` field. ``claims.json`` lists what was held.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_tables_helper --run-date 2026-12-21 \
        --main-pid 601559 --mine C_turns1:0 C_turns1:1 C_turns1:5 C_turns0:5 --workers 10
"""
import argparse
import hashlib
import json
import os
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

from . import run_setting as R                      # sets one thread per process before NumPy is imported
from . import methods as M  # noqa: E402
from . import run_judged as J  # noqa: E402
from .parallel import MINIMUM_FREE_GB, free_gb  # noqa: E402

HELPER = dict(file='experiments/fit_space_time_shapes/run_tables_helper.py',
              sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
CASES, NOISE, DRAWS, SOLVER = ('C_turns0', 'C_turns1'), 0.05, range(6), 'modal_muller'
LOW, HIGH = J.TWO_CYCLE_TERMS[:-1], J.TWO_CYCLE_TERMS[-1]
START = f'penalty_mu{M.MU_START:g}'


def stamp():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def path(run_date, case, draw, name):
    return R.folder(run_date, case, NOISE)/f'draw_{draw}'/f'{name}.json'


def real(target):
    """The record at ``target`` unless it is absent or a placeholder."""
    if not target.exists():
        return None
    record = json.loads(target.read_text())
    return None if record.get('status') == 'claimed' else record


def hold(target):
    """Put a placeholder at ``target``; False if anything is there already."""
    target.parent.mkdir(parents=True, exist_ok=True)
    scratch = target.with_suffix(f'.claim_{os.getpid()}.tmp')
    scratch.write_text(json.dumps(dict(
        status='claimed', reason='placeholder, not a result: this table is held for run_tables_helper.py',
        mean_error=None, misfit=None, seconds=0.0, counts=dict(solves=0, frame_evaluations=0, reused=0, refused={}),
        claimed=stamp(), helper=HELPER)))
    try:
        os.link(scratch, target)                     # fails if a record exists: never overwrites
        return True
    except FileExistsError:
        return False
    finally:
        scratch.unlink()


def release(target):
    """Remove a placeholder that is still a placeholder."""
    if target.exists() and json.loads(target.read_text()).get('status') == 'claimed':
        target.unlink()


def claim_all(run_date, mine):
    """Hold the 8-term table of every draw whose start has not ended, and the lower counts of the draws in ``mine``."""
    claims = []
    for case in CASES:
        for draw in DRAWS:
            start = path(run_date, case, draw, START)
            if start.exists():
                continue                             # the launcher may have started this draw's tables
            counts = (HIGH,) + (LOW if (case, draw) in mine else ())
            for count in counts:
                target = path(run_date, case, draw, f'table_four_nt{count}')
                held = hold(target)
                clean = held and not start.exists()  # the start ended meanwhile: the launcher may hold this table
                claims.append(dict(case=case, draw=draw, count=count, held=held, clean=clean, at=stamp()))
    return claims


def work(spec):
    record = dict(J.table_record(spec), helper=HELPER)
    J.write(R.record_path(spec), record)
    return R.brief(record)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--main-pid', type=int, required=True, help='the running launcher')
    parser.add_argument('--mine', nargs='*', default=[], help='case:draw whose 4- and 6-term tables run here')
    parser.add_argument('--workers', type=int, required=True)
    parser.add_argument('--resume', action='store_true', help='read claims.json; hold nothing new')
    arguments = parser.parse_args()
    listing = R.T.OUT/arguments.run_date/'claims.json'
    if arguments.resume:
        claims = json.loads(listing.read_text())['claims']
    else:
        mine = {(text.split(':')[0], int(text.split(':')[1])) for text in arguments.mine}
        claims = claim_all(arguments.run_date, mine)
        listing.write_text(json.dumps(dict(helper=HELPER, main_pid=arguments.main_pid, claims=claims), indent=1))
    started = time.perf_counter()

    def say(text):
        print(f'{time.perf_counter()-started:7.0f} s  {text}', flush=True)

    print(f"helper {HELPER['sha256'][:12]}; launcher code {J.LAUNCHER['sha256'][:12]}; {arguments.workers} workers; started {stamp()}",
          flush=True)
    for claim in claims:
        say(f"held {claim['case']} draw {claim['draw']} table_four_nt{claim['count']}: {claim['held']}, clean {claim['clean']}")
    pending = [claim for claim in claims if claim['held']]
    running, outcome = {}, []
    with ProcessPoolExecutor(max_workers=arguments.workers) as pool:
        while pending or running:
            main_alive = Path(f'/proc/{arguments.main_pid}').exists()
            for claim in list(pending):
                case, draw, count = claim['case'], claim['draw'], claim['count']
                name = f'table_four_nt{count}'
                label = f'{case} draw {draw} {name}'
                target = path(arguments.run_date, case, draw, name)
                if real(target) is not None:         # the launcher ran it after all (a claim that was not clean)
                    say(f'{label}: a record exists, left to the launcher')
                    pending.remove(claim); outcome.append(dict(claim, result='run by the launcher'))
                    continue
                if not claim['clean'] and main_alive:
                    continue                         # the launcher may be running it: wait until it has ended
                if not target.exists() and not hold(target):
                    continue
                if count == HIGH:
                    low = [real(path(arguments.run_date, case, draw, f'table_four_nt{n}')) for n in LOW]
                    if any(record is None for record in low):
                        continue
                    met = [n for n, record in zip(LOW, low) if R.usable(record) and record['misfit'] <= M.MISFIT_LIMIT]
                    if met:
                        release(target)
                        say(f"{label}: not run, {met[0]} terms reached the limit (misfit over noise "
                            f"{low[LOW.index(met[0])]['misfit']:.3f})")
                        pending.remove(claim); outcome.append(dict(claim, result=f'not needed: {met[0]} terms reached the limit'))
                        continue
                elif real(path(arguments.run_date, case, draw, START)) is None:
                    continue                         # the draw's fixed change-penalty fit has not ended
                if len(running) >= arguments.workers or free_gb() < MINIMUM_FREE_GB:
                    break
                spec = dict(setting=case, noise=NOISE, draw=draw, name=name, run_date=arguments.run_date, solver=SOLVER,
                            retry_errors=False)
                running[pool.submit(work, spec)] = (claim, label)
                pending.remove(claim)
                say(f'{label}: started')
            if not running:
                time.sleep(2.0)
                continue
            done, _ = wait(running, timeout=2.0, return_when=FIRST_COMPLETED)
            for future in done:
                claim, label = running.pop(future)
                result = future.result()
                error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
                say(f"{label} {result['status']}{error}  {result['seconds']:.0f} s, {result['solves']} solves")
                outcome.append(dict(claim, result=result))
            listing.write_text(json.dumps(dict(helper=HELPER, main_pid=arguments.main_pid, claims=claims, outcome=outcome), indent=1))
    listing.write_text(json.dumps(dict(helper=HELPER, main_pid=arguments.main_pid, claims=claims, outcome=outcome,
                                       ended=stamp()), indent=1))
    print(f'ended {stamp()} after {time.perf_counter()-started:.0f} s', flush=True)


if __name__ == '__main__':
    main()
