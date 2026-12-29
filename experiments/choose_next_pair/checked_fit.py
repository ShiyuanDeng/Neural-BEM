"""Continue the experimental ring fit at its bounds and optionally release three shape modes.

This stays outside the default inverse. The extra A1 coefficients are shared by every
pair. The ring model supplies B7. The C9 step includes the speed limit in its local
model, and every actual trial still has to pass the original checks at C11.
"""
from functools import lru_cache
from time import perf_counter

import numpy as np
from scipy.optimize import minimize

from experiments.quantify_shape_uncertainty import family as F

from . import fitter as X
from . import model as M
from . import rules as R
from . import scene as S

EXTRA = (-3, -4, -5)
SCALES = np.repeat(.005*(3/np.asarray(EXTRA))**2, 2)
SETTINGS = X.Settings(device='cpu')


class DetailedModel(M.Model):
    def shape_basis(self):
        band = max(map(abs, EXTRA))
        orders = np.arange(-band, band+1)
        base = np.pad(F.directions(S.FAMILY), ((band-F.BAND, band-F.BAND), (0, 0)))
        additional = np.column_stack([(orders == k)*value for k in EXTRA for value in (1, 1j)])
        return orders, np.column_stack((base, additional))


@lru_cache(None)
def model(size, fine=False):
    if size == S.NUMBERS:
        return X.model_of(SETTINGS, fine=fine)
    if size == S.NUMBERS+len(SCALES):
        return DetailedModel(SETTINGS.nodes*(2 if fine else 1))
    raise ValueError(f'Unknown ring state with {size} numbers.')


def extend(q):
    """Release extra modes at zero, keeping the material as the last entry."""
    return np.r_[q[:-1], np.zeros(len(SCALES)), q[-1]]


def prior(size):
    return R.PRIOR if size == S.NUMBERS else np.r_[R.PRIOR[:-1], SCALES, R.PRIOR[-1]]


def state(q):
    if len(q) == S.NUMBERS:
        return S.state(q)
    return S.State(model(len(q)).shape_basis()[1]@q[:-1], np.exp(q[-1]))


def problem(q):
    if not np.isfinite(q).all() or q[2] <= 0:
        return 'nonfinite or nonpositive radius'
    if q[-1] < X.LOW:
        return 'permittivity out of range'
    m = model(len(q))
    if not m.allowed(m.tensor(q)).item():
        return 'trial geometry'
    return S.state_problem(state(q))


def fields(q, pairs, fine=False, jacobian=False):
    """Field on exactly these transmitter and receiver coordinates and optional B7 columns."""
    m = model(len(q), fine)
    n = len(pairs.degrees)
    tx = np.arange(n)
    solved = m.solve(m.tensor(q), pairs.positions().T.reshape(-1), derivative=jacobian)
    value, jac = m.rows(solved, tx, tx+n, jacobian=jacobian)
    return value[0].numpy(), None if jac is None else jac[0].numpy()


def evaluate(q, pairs, data, eta, fine=False):
    """Measured misfit, penalised cost, gradient and Gauss–Newton matrix (half-cost convention)."""
    value, jac = fields(q, pairs, fine=fine, jacobian=True)
    if value.shape != data.shape or not np.isfinite(eta) or eta <= 0 or not np.isfinite(data).all():
        raise ValueError('Expected one measured column per pair and a positive finite noise size.')
    residual = S.rows(value-data)/eta
    A = np.concatenate((jac.real, jac.imag), axis=0).reshape(-1, len(q))/eta
    M0 = residual@residual
    precision = np.zeros(len(q))
    if len(q) > S.NUMBERS:
        precision[S.NUMBERS-1:-1] = 1/SCALES**2
    return M0, M0+q@(precision*q), A.T@residual+precision*q, A.T@A+np.diag(precision)


def speed_limits(q):
    """Slack and derivative of the 128 speed inequalities in the original trial check."""
    waves = model(len(q)).check_speeds.numpy()
    velocity = waves@q[:-1]
    speed = np.abs(velocity)
    slopes = ((velocity.conj()/speed)[:, None]*waves).real
    return speed-M.CUSP*speed.mean(), np.column_stack((slopes-M.CUSP*slopes.mean(0), np.zeros(len(speed))))


def step(q, values, damping):
    """Constrained step and predicted decrease. An unsuccessful local solve cannot certify stationarity."""
    _, _, g, H = values
    scale = np.sqrt(np.diag(H)).clip(min=1.e-15)
    matrix = H/scale[:, None]/scale[None, :] + max(damping, X.CUT)*np.eye(len(q))
    linear = g/scale
    slack, derivative = speed_limits(q)
    # Material, radius and speed in the same scaled coordinates as the quadratic.
    eye = np.eye(len(q))
    changes = np.vstack((derivative, eye[-1], eye[2]))/scale
    room = np.r_[slack, q[-1]-X.LOW-X.INSIDE, q[2]]
    norm = np.linalg.norm(changes, axis=1)
    changes, room = changes/norm[:, None], room.clip(min=0)/norm
    free = np.linalg.solve(matrix, -linear)

    def proposal(margin):
        b = room-margin/norm
        if (changes@free+b >= 0).all():
            return free/scale
        result = minimize(lambda x: (.5*x@matrix@x+linear@x, matrix@x+linear),
                          np.zeros_like(q), method='SLSQP', jac=True,
                          constraints=dict(type='ineq', fun=lambda x: changes@x+b, jac=lambda x: changes),
                          options=dict(ftol=1.e-12, maxiter=100))
        if not result.success or np.min(changes@result.x+b) < -1.e-7:
            return None
        return result.x/scale

    margin = np.zeros_like(room)
    move = proposal(margin)
    if damping:
        # Tangency to the linearised limit can put the curved trial just outside it.
        # Move that bound inward by the actual shortfall before trying more damping.
        for _ in range(3):
            if move is None:
                break
            actual = speed_limits(q+move)[0]
            if actual.min() > 0:
                break
            margin[:len(slack)] += np.maximum(1.e-12-actual, 0.)
            move = proposal(margin)
    if move is None:
        return None, np.inf
    return move, max(0., -move@(2*g+H@move))


def continue_fit(record, pairs, data, eta, detail=False):
    """Keep the current answer and start. No fresh initial guess or change of measured data."""
    if not record['valid'] or record.get('M') is None:
        raise ValueError('A continued fit needs a valid starting state.')
    q = np.asarray(record['q'], float)
    # Older fits could report stationarity while holding permittivity at the former ceiling.
    released = record.get('at_limit', False) and q[-1] > X.LOW+2*X.INSIDE
    if not detail and record['stationary'] and not released:
        return record
    started = perf_counter()
    if detail:
        q = extend(q)
    if problem(q):
        raise ValueError('Cannot continue from a state outside the ring limits.')
    values = evaluate(q, pairs, data, eta)
    if not np.isclose(values[0], record['M'], rtol=1.e-8, atol=1.e-7):
        raise ValueError('The measured prefix does not match its starting fit.')
    damping, steps, trials, refused, local_failures = X.FIRST_DAMPING, 0, 0, 0, 0
    stop = X.LONG
    while steps < SETTINGS.most_steps and trials < SETTINGS.most_trials:
        if step(q, values, 0.)[1] <= X.STOP_DROP:
            stop = X.CONVERGED
            break
        if damping >= X.MOST_DAMPING:
            stop = X.STALLED
            break
        move, _ = step(q, values, damping)
        trials += 1
        if move is None:
            local_failures += 1
        else:
            trial = q+move
            trial[-1] = max(trial[-1], X.LOW+X.INSIDE)
            if problem(trial):
                refused += 1
            else:
                next_values = evaluate(trial, pairs, data, eta)
                if next_values[1] < values[1]:
                    q, values = trial, next_values
                    steps += 1
                    damping = max(X.LEAST_DAMPING, damping*.3)
                    continue
        damping *= 10.
    fine = evaluate(q, pairs, data, eta, fine=True)
    drops = [step(q, v, 0.)[1] for v in (values, fine)]
    count = 2*data.size
    return dict(q=q.tolist(), state=state(q).record(), N=count, M=values[0], M_fine=fine[0],
                objective=values[1], penalty=values[1]-values[0], steps=steps, trials=trials,
                refused=refused, local_failures=local_failures, stop=stop, valid=True,
                start_M=record['M'], predicted_drop=drops[0], predicted_drop_fine=drops[1],
                passes=bool(max(values[0], fine[0]) <= X.LINES[SETTINGS.line](count)),
                stationary=bool(max(drops) <= X.MINIMUM_DROP), seconds=perf_counter()-started)


def adopt(base, detail):
    """Decide from measured data alone whether the additional detail is usable."""
    if (not base['passes'] and detail['valid'] and detail['stationary']
            and detail['M'] <= base['M'] and detail['M_fine'] <= base['M_fine']):
        return detail
    return base
