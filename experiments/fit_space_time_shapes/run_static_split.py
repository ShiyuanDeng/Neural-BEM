"""Row 1 (normal processing) for a case whose frames cannot be stacked into one solve. Not hashed.

Why. The rigid fit holds one shape for all frames, so the pinned model stacks the frames of a paired
setting into one solve, in the body's own frame (``project_model.ProjectModel._evaluate``). In setting C
without turning the antennas move 0.3 radii per frame in that frame, which is the transmitter-receiver
spacing: the transmitter of one frame lands on the receiver of the next. The solver's acquisition class
refuses a paired acquisition in which any source sits on any receiver, measured together or not
(``solvers/bem_inverse/continuation/forward.py``, the check in ``__post_init__``). All six rigid fits of
that case ended with a code error on 21 December 2026. A solver limit found, not fixed here.

What changes. Only the number of solves behind one evaluation. The frames of a stack are put into as few
sets as needed so that no set holds a source of one frame on a receiver of another; each set is one solve
(two for setting C without turning; one, the pinned path, where nothing clashes). The method
(``methods.run_static``), the data, the start, the scoring and the record are the pinned driver's: this
file calls ``run_setting.run_task`` with ``retry_errors``, which keeps each error record beside under
``static.error_<n>.json``, and only reruns a record whose status is ``error``.

No hashed module, no file under ``solvers/`` and not ``run_judged.py`` is changed. Each record gets a
``launcher`` field with this file's sha256 and the sets used.

    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_static_split --check \
        --case C_turns1 --run-date 2026-12-21 --draws 0
    PYTHONPATH=solvers:. python -m experiments.fit_space_time_shapes.run_static_split \
        --case C_turns0 --run-date 2026-12-21 --draws 0 1 2 3 4 5 --workers 2
"""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

from . import run_setting as R                      # sets one thread per process before NumPy is imported

import numpy as np  # noqa: E402

from . import methods as M  # noqa: E402
from . import scoring  # noqa: E402
from .parallel import MINIMUM_FREE_GB, run_tasks  # noqa: E402
from .project_model import ProjectModel  # noqa: E402

LAUNCHER = dict(file='experiments/fit_space_time_shapes/run_static_split.py',
                sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
CLASH = 1e-9                                         # radii; the clashes of setting C are 0 to 1e-15 apart
NAME = 'static'


def clash_free_sets(frames, forced=None):
    """Indices of ``frames`` in sets with no source of one frame on a receiver of another. ``forced``: by index modulo."""
    if forced:
        return [list(range(first, len(frames), forced)) for first in range(forced)]
    acquisitions = [frame.acquisition() for frame in frames]

    def clash(a, b):
        return min(np.linalg.norm(a.sources[:, None]-b.receivers[None], axis=-1).min(),
                   np.linalg.norm(b.sources[:, None]-a.receivers[None], axis=-1).min()) < CLASH

    sets = []
    for index, acquisition in enumerate(acquisitions):
        for members in sets:
            if not any(clash(acquisition, acquisitions[other]) for other in members):
                members.append(index)
                break
        else:
            sets.append([index])
    return sets


class SplitFrames(ProjectModel):
    """The pinned project model; a stack of frames is solved in sets that do not clash."""

    forced = None                                    # the check sets 2, to split a stack that does not clash

    def sets_of(self, frames):
        key = tuple(id(frame) for frame in frames)
        if getattr(self, '_sets_key', None) != key:
            self._sets_key, self._sets = key, clash_free_sets(frames, self.forced)
        return self._sets

    def _evaluate(self, x, fr, count):
        whole = self._group
        if len(whole) > 1 and any(other is fr for other in whole) and all(other.paired for other in whole):
            mine = next(members for members in self.sets_of(whole) if any(whole[i] is fr for i in members))
            self._group = tuple(whole[i] for i in mine)
        try:
            return super()._evaluate(x, fr, count)
        finally:
            self._group = whole


def split_model(solver, forced=None):
    """Make this process's model of ``solver`` the split one."""
    if not isinstance(R._MODEL.get(solver), SplitFrames):
        R._MODEL[solver] = SplitFrames(solver, 'cpu')
    R._MODEL[solver].forced = forced
    return R.model(solver)


def run_task(spec):
    forward = split_model(spec['solver'])
    result = R.run_task(dict(spec, retry_errors=True))            # the pinned driver; only an error record is rerun
    if not result['skipped']:
        target = R.record_path(spec)
        frames = R.S.SETTINGS[spec['setting']]().frames
        record = dict(json.loads(target.read_text()), launcher=dict(LAUNCHER, frame_sets=forward.sets_of(frames)))
        scratch = target.with_suffix(f'.{os.getpid()}.tmp')
        scratch.write_text(json.dumps(record))
        scratch.replace(target)
    return result


def check(case, noise, draw, run_date, solver):
    """On a case where one solve works: both ways at the same shapes, then one saved rigid fit redone in two solves."""
    spec = dict(setting=case, noise=noise, draw=draw, name=NAME, run_date=run_date, solver=solver)
    saved = json.loads(R.record_path(spec).read_text())
    found = sorted(R.folder(run_date, case, noise).glob(f'draw_*/penalty_mu{M.MU_START:g}.json'))   # a shape only; any draw
    one = ProjectModel(solver, 'cpu')
    two = split_model(solver, forced=2)
    P, x0, groups = R.problem(spec)
    frames = list(P.frames)
    print(f"check on {case}, noise {noise:g}, draw {draw}; launcher {LAUNCHER['sha256'][:12]}")
    print(f"sets without forcing: {len(clash_free_sets(frames))}; forced for this check: "
          f"{[len(members) for members in two.sets_of(tuple(frames))]} frames")
    shapes = [('the start circle', x0), ('the saved rigid fit', np.array(saved['X'])[0])]
    if found:
        shapes.append((f'the saved change-penalty fit of {found[0].parent.name}, frame 20',
                       np.array(json.loads(found[0].read_text())['X'])[20]))
    for label, x in shapes:
        for count in sorted({one.stages[0], len(one.wavenumbers)}):
            got = []
            for model in (one, two):
                model.clear()
                with model.group(frames):
                    got.append([model._evaluate(x, frame, count) for frame in frames])
            data = max(np.abs(a[0]-b[0]).max() for a, b in zip(*got))
            change = max(np.abs(a[1]-b[1]).max() for a, b in zip(*got))
            scale = max(np.abs(a[0]).max() for a in got[0]), max(np.abs(a[1]).max() for a in got[0])
            print(f"  {label}, {count} wavenumbers: largest difference in the data {data:.3e} (largest value {scale[0]:.3e}), "
                  f"in the sensitivity {change:.3e} (largest value {scale[1]:.3e}); solves {one.solves} against {two.solves}")
    two.clear()
    started = time.perf_counter()
    X, _, _ = R.fit(P, x0, groups, NAME, {}, spec)
    errors = scoring.frame_errors(P, X)
    print(f"the saved rigid fit redone in two solves: {time.perf_counter()-started:.0f} s against {saved['seconds']:.0f} s saved; "
          f"solves {two.solves} against {saved['counts']['solves']}")
    print(f"  largest difference in the curve numbers {np.abs(X-np.array(saved['X'])).max():.3e}; "
          f"in the frame errors {np.abs(np.array(errors['error'])-np.array(saved['error'])).max():.3e}")
    print(f"  mean error {float(np.mean(errors['error'])):.10f} against {saved['mean_error']:.10f}; "
          f"misfit {float(P.misfit(X)):.10f} against {saved['misfit']:.10f}")
    print(f"  module hashes equal to the saved record's: {R.code_state() == saved['code']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', required=True)
    parser.add_argument('--noise', type=float, default=0.05)
    parser.add_argument('--run-date', required=True)
    parser.add_argument('--draws', type=int, nargs='+', required=True)
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--solver', default='modal_muller')
    parser.add_argument('--check', action='store_true')
    arguments = parser.parse_args()
    if arguments.check:
        check(arguments.case, arguments.noise, arguments.draws[0], arguments.run_date, arguments.solver)
        return
    tasks = {draw: dict(setting=arguments.case, noise=arguments.noise, draw=draw, name=NAME, run_date=arguments.run_date,
                        solver=arguments.solver) for draw in arguments.draws}
    started = time.perf_counter()
    print(f"launcher {LAUNCHER['sha256'][:12]}; {len(tasks)} rigid fits of {arguments.case} at noise {arguments.noise:g}; "
          f"draws {arguments.draws}; {arguments.workers} workers; started {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
          flush=True)

    def report(draw, result):
        error = '' if result['mean_error'] is None else f" error {result['mean_error']:.4f} misfit {result['misfit']:.3f}"
        print(f"{time.perf_counter()-started:7.0f} s  draw {draw} {NAME} {result['status']}{error}  {result['seconds']:.0f} s, "
              f"{result['solves']} solves{' (kept, not rerun)' if result['skipped'] else ''}", flush=True)

    run_tasks(run_task, tasks, arguments.workers, minimum_free_gb=MINIMUM_FREE_GB, on_done=report,
              log=lambda text: print(text, flush=True))
    print(f"{len(tasks)} fits in {time.perf_counter()-started:.0f} s; ended {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}",
          flush=True)


if __name__ == '__main__':
    main()
