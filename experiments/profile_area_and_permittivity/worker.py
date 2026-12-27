"""One isolated CPU evaluation or constrained minimization."""

import json
import signal
import sys
import traceback
from collections import Counter
from pathlib import Path
from time import perf_counter

import numpy as np

from experiments.quantify_shape_uncertainty import family as F, refit as R
from experiments.tell_missed_from_ambiguous import checks as E2_CHECKS

from . import profile as P

RESULTS = Path('results/shape_uncertainty/2026-12-27_profile_area_and_permittivity')
E2 = Path('results/active_sensing/2026-12-23_tell_missed_from_ambiguous')
CASES = {'few124': (124, 'few'), 'middle163': (163, 'middle')}
SOFT_SECONDS, HARD_SECONDS = 120, 130

WORK_EVENTS = dict(evaluation_attempts=b'a', evaluations=b'f', failed_evaluations=b'x',
                   derivative_attempts=b'b', derivatives=b'r', failed_derivatives=b'y')


class TaskTimeout(BaseException):
    """Bypass the physics handler for ordinary numerical failures."""


def atomic_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, allow_nan=False, separators=(',', ':')) + '\n')
    temporary.replace(path)


def count_work(path, traces):
    counts = Counter(path.read_bytes()) if path.exists() else Counter()
    forward, reciprocal = counts[ord('f')], counts[ord('r')]
    failed_forward, failed_reciprocal = counts[ord('x')], counts[ord('y')]
    return dict(factorisations=forward, forward_right_hand_sides=forward * traces,
                reciprocal_solves=reciprocal, reciprocal_right_hand_sides=reciprocal * traces,
                failed_solves=failed_forward, failed_reciprocal_solves=failed_reciprocal,
                unfinished_forward=max(0, counts[ord('a')] - forward - failed_forward),
                unfinished_reciprocal=max(0, counts[ord('b')] - reciprocal - failed_reciprocal))


def assess(spec, case, evaluate, note):
    q = np.asarray(spec['q'], dtype=float)
    family = F.FAMILIES[spec['family']]
    mode = spec['mode']
    if mode == 'target':
        constraint = P.Constraint(family, spec['quantity'], spec['target'])
        end = P.minimize(constraint, q, evaluate, note)
        if end['status'] == 'converged' and P.possible_jump(q, end['q'], family):
            end['status'] = 'possible branch jump'
    else:
        point = evaluate(q, mode == 'centre')
        score = float(point.S) if point.solved and np.isfinite(point.S) else None
        status = 'invalid' if point.problem else 'solve failed'
        end = dict(status=status, q=q.tolist(), S=score, steps=0)
        if score is not None and mode == 'witness':
            end['status'] = 'feasible edge witness'
        elif score is not None:
            drop, weakest = P.diagnostics(point, np.eye(len(q)))
            good = (drop is not None and weakest > R.WEAKEST and drop <= R.MINIMUM_DROP
                    and abs(score - spec['saved_S']) <= 1e-6 and F.slowest(q, family) >= R.CUSP)
            end.update(status='converged' if good else 'centre check failed', drop=drop, weakest=weakest)
    if end['S'] is not None:
        state = F.state(end['q'], family)
        end.update(area=state.area, permittivity=state.permittivity,
                   passes_resolution=end['S'] <= E2_CHECKS.LIMITS['p95'](case.count))
    return end


def run_attempt(folder):
    spec = json.loads((folder / 'spec.json').read_text())
    case_key = CASES[spec['case']]
    started = perf_counter()

    def expire(*_):
        raise TaskTimeout()

    signal.signal(signal.SIGALRM, expire)
    signal.alarm(SOFT_SECONDS)
    try:
        case = R.open_case(E2, case_key, test_seeds=True)
        family = F.FAMILIES[spec['family']]
        fine = spec['resolution'] == 'fine'
        context = R.X.physics(R.X.DEFAULT, fine=fine)
        with (folder / 'work.bin').open('ab', buffering=0) as work, (folder / 'problems.jsonl').open('a', buffering=1) as problems:
            record = context.counters.record

            def recorded(kind, *args, **kwargs):
                event = WORK_EVENTS.get(kind)
                if event:
                    work.write(event)
                record(kind, *args, **kwargs)

            context.counters.record = recorded

            def note(kind, reason):
                problems.write(json.dumps(dict(kind=kind, reason=reason)) + '\n')

            def evaluate(q, jacobian):
                point = R.evaluate(q, family, case, fine=fine, jacobian=jacobian, context=context)
                if point.problem:
                    note('invalid', point.problem)
                elif not point.solved:
                    note('solve failed', point.traceback)
                elif not np.isfinite(point.S):
                    note('nonfinite score', None)
                return point

            end = assess(spec, case, evaluate, note)
    except TaskTimeout:
        end = dict(status='soft timeout', q=None, S=None)
    except Exception:
        end = dict(status='task error', q=None, S=None, traceback=traceback.format_exc())
    finally:
        signal.alarm(0)
    atomic_json(folder / 'outcome.json', dict(end, seconds=perf_counter() - started))


if __name__ == '__main__':
    attempt = Path(sys.argv[1]).resolve()
    root = RESULTS.resolve()
    if attempt.parents[2] != root or not (root / 'manifest.json').is_file():
        raise SystemExit('Expected an attempt prepared by the authorized launcher.')
    run_attempt(attempt)
