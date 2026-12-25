"""Development seeds only: is a stored end of the default fit stationary in the default method's own unknowns?

    PYTHONPATH=solvers:. nice -n 10 python -m experiments.refit_stuck_cases.development_checks.default_stationarity \\
        <out.jsonl.gz> <workers> <seed>...

The unknowns of the default method's last stage are the slider's 2M+1 normal-move harmonics at the stored outline
(M = 3; the outline is stored with 2M+2 modes) and log permittivity. At each stored end, one JSON line:

- ``predicted_drop``: how much S would still fall in the linear model of those unknowns (activity 01's
  ``predicted_drop``, whose limit for a minimum is 1e-6), and ``weakest``, the weakest singular value of J;
- ``trials``: S after the Gauss-Newton step in those unknowns, made 4 times shorter until S falls, at most 8 lengths.
  A trial outline is built as the default builds it (the slider's ``geometry_update``, with its own refusals), and the
  permittivity is multiplied by exp(step);
- ``family_drop``: the same predicted drop for moves of the stored outline's own c_0, c_1, c_-1 and c_-2 (family A's
  orders, at this outline and not at the family outline nearest to it) and log permittivity. No further factorisation;
- ``own_steps``: with no further solve, the steps that the default's own rule would propose at this point for its
  dampings 1e-3 to 10 (its loss scale, its Marquardt metric with floor 1, its coordinate limits), and whether its rule
  would skip each one as too small (1e-7).

Nothing under ``solvers/`` is changed; the solver's own functions are called. ``CASES`` and ``LAYOUT`` as in ``refit_ends``.
"""
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter
from types import SimpleNamespace

from experiments.refit_stuck_cases.development_checks import refit_ends as D          # first: limits the threads

import numpy as np

from bem_inverse import Observation
from bem_inverse.errors import UpdateRefused
from bem_inverse.forward_solvers import modal_muller
from bem_inverse.geometry_update_methods import control_step, slider
from bem_inverse.stage_types import BackendConfig

from experiments.fit_space_time_shapes.parallel import guarded_map
from experiments.quantify_shape_uncertainty import family as F
from experiments.quantify_shape_uncertainty import refit as R
from experiments.tell_missed_from_ambiguous import label as L
from experiments.tell_missed_from_ambiguous import line_fit as X
from experiments.tell_missed_from_ambiguous import line_scene as S
from experiments.tell_missed_from_ambiguous.failures import numerical_traceback

SHORTER, LENGTHS = 4., 8
CONFIG = BackendConfig()                          # the default's dampings, floor, limits and smallest step


def family_moves(curve):
    """Moves of the stored coefficients of family A's orders, real and imaginary part each, as the solver's velocities."""
    columns = []
    for order in F.A:
        unit = (curve.modes == order).astype(complex)/X.LENGTH
        columns += [unit, 1j*unit]
    return SimpleNamespace(curve=curve, derivatives=np.column_stack(columns))


def residual(curve, permittivity, case, context, spaces=()):
    """r in noise units at an outline of the solver, and one J for each of ``spaces``: its unknowns, then log permittivity."""
    antennas, contrast = X.acquisition(case.traces), permittivity/S.BACKGROUND_PERMITTIVITY
    token = context.resolution_profile(curve.band)['production']
    rows, blocks = [], [[] for _ in spaces]
    for f, data in zip(S.FREQUENCIES_HZ, case.data):
        observation = Observation(X.package_wavenumber(f), antennas, data, f, sigma_real_imag=case.eta)

        def solve(factor=1.):
            return modal_muller.forward_solve(curve, observation, contrast*factor, token, context=context)

        forward = solve()
        rows.append(forward.prediction-data)
        if spaces:
            up, down = solve(np.exp(R.LOG_STEP)).prediction, solve(np.exp(-R.LOG_STEP)).prediction
            for kept, space in zip(blocks, spaces):
                outline = context.derivative(forward, None, space)
                kept.append(np.column_stack((outline.reshape(len(data), -1), (up-down)/(2*R.LOG_STEP))))
    split = lambda parts: np.concatenate((np.concatenate(parts).real, np.concatenate(parts).imag))/case.eta
    return split(rows), [split(kept) for kept in blocks]


def own_steps(J, r, space, update, case):
    """The default's proposals at this point, by its own rule, for each damping of a stage that starts here."""
    scale = sum(float(np.linalg.norm(row)/case.eta)**2 for row in case.data)       # its loss is S over twice this
    H, g, steps = J.T@J/scale, J.T@r/scale, []
    metric = np.diag(np.maximum(np.diag(H), CONFIG.scaling_floor))
    for retry in range(CONFIG.max_damping_trials):
        damping = CONFIG.initial_damping*CONFIG.damping_increase**retry
        raw = np.linalg.solve(H+damping*metric, -g)
        bounded = np.append(control_step(raw[:-1], space, update, CONFIG), np.clip(raw[-1], -.25, .25))
        steps.append(dict(damping=damping, outline_m=float(np.linalg.norm(bounded[:-1])), log_permittivity=float(bounded[-1]),
                          too_small=bool(np.linalg.norm(bounded[:-1]) <= CONFIG.relative_step_tolerance
                                         and abs(bounded[-1]) <= CONFIG.relative_step_tolerance)))
    return dict(gradient_inf=float(np.linalg.norm(g, ord=np.inf)), gradient_limit=CONFIG.gradient_tolerance,
                floor_binds=int((np.diag(H) < CONFIG.scaling_floor).sum()), steps=steps)


def task(record):
    case, clock = D.open_case(record['seed']), perf_counter()
    last = record['stages'][-1] if record.get('stages') else {}
    line = dict(D.stored(record), last_stage={k: last.get(k) for k in ('stage', 'stop', 'accepted', 'rejected')})
    context = X.physics(X.DEFAULT)
    before = dict(context.counters.counts)
    try:
        state = S.State.from_record(record['state'])
        curve, modes = X.package_curve(state), L.SETTINGS.update_modes
        if curve.band != 2*modes+2:
            raise ValueError(f'The outline has {curve.band} modes, not the last stage\'s {2*modes+2}.')
        update = slider.SliderUpdate(X.LENGTH, device='cpu')
        space = update.prepare(curve, modes, curve.band)
        r, (J, J_family) = residual(curve, state.permittivity, case, context, (space, family_moves(curve)))
        here, drop = float(r@r), R.predicted_drop(J, r)
        line['family_drop'] = R.predicted_drop(J_family, r)
        step = -np.linalg.lstsq(J, r, rcond=None)[0]
        line.update(S=here, predicted_drop=drop, weakest=R.weakest(J), step_outline_m=float(np.linalg.norm(step[:-1])),
                    step_log_permittivity=float(step[-1]), own_steps=own_steps(J, r, space, update, case), trials=[])
        for k in range(LENGTHS):
            t = SHORTER**-k
            trial = dict(t=t, predicted=here-(2*t-t*t)*drop)
            line['trials'].append(trial)
            try:
                moved, _ = slider.geometry_update(t*step[:-1], prepared=space, settings=update)
            except UpdateRefused as refusal:
                trial['refused'] = str(refusal.reason)
                continue
            try:
                there = residual(moved, state.permittivity*np.exp(t*step[-1]), case, context)[0]
            except Exception:
                trial['failed'] = numerical_traceback().splitlines()[-1]
                continue
            trial['S'] = float(there@there)
            if trial['S'] < here:
                break
        line['lower'] = next((t for t in line['trials'] if t.get('S', np.inf) < here), None)
    except Exception as error:                                  # a check made for the plan: note it and go on
        line['error'] = repr(error)
    return dict(line, work=R.work_since(context, before, case.traces), seconds=perf_counter()-clock)


def main():
    out, workers, seeds = Path(sys.argv[1]), int(sys.argv[2]), [int(s) for s in sys.argv[3:]]
    items = [r for seed in seeds for r in L.read_records(L.case_folder(D.RUN, (seed, D.LAYOUT)), D.STARTS) if 'state' in r]
    print(len(items), 'ends', flush=True)
    clock = perf_counter()
    lines = guarded_map(task, items, workers, log=print)
    out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out, 'wt') as handle:
        handle.writelines(json.dumps(line)+'\n' for line in lines)
    print('wall seconds', perf_counter()-clock, flush=True)


if __name__ == '__main__':
    main()
