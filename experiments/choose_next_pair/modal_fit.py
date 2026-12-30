"""Activity 27. Modal paired fields and restricted slider steps for placement.

The stored state and information rule use 27 Cartesian entries in metres
and log permittivity. Only the optimiser uses normal coordinates. Retain
the ring likelihood, extra-order penalty and constrained damping policy.
"""
from dataclasses import dataclass
from functools import lru_cache
from time import perf_counter
from types import SimpleNamespace

import numpy as np

from bem_inverse import FourierCurve, Observation
from bem_inverse.errors import UpdateRefused
from bem_inverse.forward_solvers import modal_muller
from bem_inverse.geometry_update_methods import slider

from . import continuous_data as D, fitter as X, ladder_a as L, noise_ladder as N
from . import replay_wider_a as W, scene as S, table as T

SIZE = 28
CUTOFFS = (T.TRACE_CUTOFF, 2*T.TRACE_CUTOFF)
METHOD = dict(solver='modal_muller', geometry_update='slider', trace_cutoffs=CUTOFFS,
              coefficient_windows=tuple(2*k for k in CUTOFFS), log_step=T.LOG_STEP)


@lru_cache(None)
def basis():
    # The old model still defines storage, the prior and ring geometry tests.
    return L.stage_model(5).model(SIZE).shape_basis()[1]


def state(q):
    return S.State(basis() @ q[:-1], np.exp(q[-1]))


def curve(q):
    return FourierCurve(basis() @ q[:-1] / S.LENGTH)


def fields(q, pairs, fine=False, jacobian=False, *, count=5, space=None, physics=None):
    """A1–A4 on measured links. B7 uses slider velocities during a fit, Cartesian for design."""
    if not 1 <= count <= len(S.FREQUENCIES_HZ):
        raise ValueError('Expected a nonempty frequency prefix.')
    if physics is None:
        physics = D.context(CUTOFFS[fine])
    if space is None:
        space = SimpleNamespace(curve=curve(q), derivatives=basis()/S.LENGTH)
    token = physics.resolution_profile(space.curve.band)['production']
    antennas = D.acquisition(pairs)
    blank = np.ones(antennas.data_shape)
    contrast = np.exp(q[-1])/S.BACKGROUND_PERMITTIVITY
    values, columns = [], []
    for f in S.FREQUENCIES_HZ[:count]:
        obs = Observation(S.wavenumber(f)*S.LENGTH, antennas, blank, f)

        def solve(factor):
            return modal_muller.forward_solve(space.curve, obs, contrast*factor, token, context=physics)

        result = solve(1.)
        values.append(result.prediction)
        if jacobian:
            shape = physics.derivative(result, None, space)
            # Background is constant, so d log contrast = d log permittivity.
            up, down = (solve(np.exp(sign*T.LOG_STEP)).prediction for sign in (1, -1))
            columns.append(np.column_stack((shape, (up-down)/(2*T.LOG_STEP))))
    return np.stack(values), np.stack(columns) if jacobian else None


def jacobian_rows(physics, states, links):
    """Per state and ordered link, real then imaginary rows in stored units."""
    pairs = S.AnglePairs(links, repeated=True)
    jac = np.stack([fields(q, pairs, jacobian=True, physics=physics)[1] for q in np.atleast_2d(states)])
    return np.concatenate((jac.real, jac.imag), axis=1).transpose(0, 2, 1, 3)/T.ETA


def misfit(q, pairs, data, fine=False):
    value, _ = fields(q, pairs, fine=fine, count=len(data))
    return np.sum(np.abs((value-data)/T.ETA)**2)


def prepare(q, held, update):
    """B6 and the map from normal and material steps to the 28 stored entries."""
    active = np.delete(basis(), held, axis=1)
    mask = np.vstack((active.real, active.imag)).any(axis=1)
    base = curve(q)
    free = SIZE-len(held)
    space = update.prepare(base, (free-2)//2, base.band, active_components=mask)
    mapping = np.zeros((SIZE, free))
    mapping[:-1, :-1] = (basis().conj().T @ space.derivatives).real*S.LENGTH
    mapping[-1, -1] = 1.
    return space, mapping


def trial(q, move, held, space, update):
    """Use the checked slider curve itself. Avoid rounding held entries through package units."""
    candidate, details = slider.geometry_update(move[:-1], prepared=space, settings=update)
    shape = (basis().conj().T @ candidate.coefficients).real*S.LENGTH
    shape[held] = q[held]
    return np.r_[shape, max(q[-1]+move[-1], X.LOW+X.INSIDE)], details


@dataclass
class Local:
    misfit: float
    penalty: float
    gradient: np.ndarray
    matrix: np.ndarray

    @property
    def cost(self):
        return self.misfit+self.penalty


def linearize(q, pairs, data, space, mapping, fine=False):
    """B5–B8 in noise units, with the original penalty in Cartesian metres."""
    value, jac = fields(q, pairs, fine=fine, jacobian=True, count=len(data), space=space)
    if value.shape != data.shape or not np.isfinite(data).all():
        raise ValueError('Expected one finite measured column per pair.')
    residual = S.rows(value-data)/T.ETA
    rows = np.vstack((jac.real, jac.imag)).reshape(-1, mapping.shape[1])/T.ETA
    extra = slice(S.NUMBERS-1, -1)
    scales = L.stage_model(5).SCALES
    penalty = q[extra]/scales
    slopes = mapping[extra]/scales[:, None]
    local = Local(residual@residual, penalty@penalty, rows.T@residual+slopes.T@penalty,
                  rows.T@rows+slopes.T@slopes)
    if not (np.isfinite(local.cost) and np.isfinite(local.gradient).all() and np.isfinite(local.matrix).all()):
        raise FloatingPointError('Nonfinite modal cost or derivatives.')
    return local


def step(q, local, mapping, damping):
    """C9. replay_wider_a.step with the same inequalities pulled back to slider coordinates."""
    g, H = local.gradient, local.matrix
    scale = np.sqrt(np.diag(H)).clip(min=1.e-15)
    matrix = H/scale[:, None]/scale[None, :] + max(damping, X.CUT)*np.eye(len(g))
    linear = g/scale
    speed_limits = L.stage_model(5).speed_limits
    slack, derivative = speed_limits(q)
    changes = np.vstack((derivative @ mapping, mapping[-1], mapping[2]))/scale
    norm = np.linalg.norm(changes, axis=1)
    norm[norm == 0] = 1.
    changes /= norm[:, None]
    room = np.r_[slack, q[-1]-X.LOW-X.INSIDE, q[2]].clip(min=0)
    free = np.linalg.solve(matrix, -linear)
    for attempt in range(4):
        b = room/norm
        x = free if (changes@free+b >= 0).all() else W.least_distance(matrix, linear, changes, b)
        if x is None:
            return None, np.inf
        move = x/scale
        if not damping or attempt == 3:
            break
        # Slider is linear for a fixed preparation. This only estimates the
        # tightening of the local constraints, never constructs a fit trial.
        actual = speed_limits(q+mapping@move)[0]
        if actual.min() > 0:
            break
        room[:len(slack)] -= np.maximum(1.e-12-actual, 0.)
    return move, max(0., -move@(2*g+H@move))


def stage(start, pairs, data, held):
    """C11–C12. Accept a lower penalised cost, then carry the actual slider state."""
    started = perf_counter()
    q = np.asarray(start, float)
    model = L.stage_model(5)
    if q.shape != (SIZE,) or model.problem(q):
        raise ValueError('Expected a valid 28-number starting state.')
    update = slider.SliderUpdate(S.LENGTH, device='cpu')
    space, mapping = prepare(q, held, update)
    local = linearize(q, pairs, data, space, mapping)
    count = 2*data.size
    limit = X.LINES['discrepancy'](count) if len(data) < len(S.FREQUENCIES_HZ) else None
    damping, stop = X.FIRST_DAMPING, X.LONG
    start_m = local.misfit
    trials = refused = local_failures = 0
    singular = dict(trials=0, checks=0)
    accepted, failed = [], []

    def proposal(values, amount):
        try:
            return step(q, values, mapping, amount)
        except np.linalg.LinAlgError:
            singular['trials' if amount else 'checks'] += 1
            return None, np.inf

    while len(accepted) < D.FIT.most_steps and trials < D.FIT.most_trials:
        if limit is not None and local.misfit <= limit:
            stop = N.NOISE_STOP
            break
        if proposal(local, 0.)[1] <= X.STOP_DROP:
            stop = X.CONVERGED
            break
        if damping >= X.MOST_DAMPING:
            stop = X.STALLED
            break
        attempted = damping
        move, _ = proposal(local, attempted)
        trials += 1
        damping = attempted*10.  # retry unless this trial is accepted
        if move is None:
            local_failures += 1
            continue
        try:
            candidate, details = trial(q, move, held, space, update)
        except UpdateRefused:
            refused += 1
            continue
        if model.problem(candidate):
            refused += 1
            continue
        new_space, new_mapping = prepare(candidate, held, update)
        try:
            new = linearize(candidate, pairs, data, new_space, new_mapping)
        except (ValueError, FloatingPointError, np.linalg.LinAlgError) as exc:
            failed.append(dict(q=candidate, error=str(exc)))
            continue
        if new.cost < local.cost:
            q, local, space, mapping = candidate, new, new_space, new_mapping
            accepted.append(dict(trial=trials, cost=local.cost, q=q, move=move,
                                 maximum_normal_m=details['maximum_normal_m']))
            damping = max(X.LEAST_DAMPING, attempted*.3)

    fine = linearize(q, pairs, data, space, mapping, fine=True)
    drops = [proposal(values, 0.)[1] for values in (local, fine)]
    np.testing.assert_array_equal(q[held], np.asarray(start)[held])
    result = dict(q=q.tolist(), state=state(q).record(), N=count, M=local.misfit, M_fine=fine.misfit,
                  objective=local.cost, penalty=local.penalty, steps=len(accepted), trials=trials,
                  refused=refused, local_failures=local_failures, stop=stop, valid=True,
                  start_M=start_m, predicted_drop=drops[0], predicted_drop_fine=drops[1],
                  passes=bool(max(local.misfit, fine.misfit) <= X.LINES['p95'](count)),
                  noise_limit=limit, singular=singular, free=SIZE-len(held), held=held,
                  update_modes=space.update_modes, slider=update.counts, accepted=accepted,
                  seconds=perf_counter()-started)
    result['stationary'] = W.settled(result)
    if failed:
        result['failed_field_trials'] = failed
    return result
