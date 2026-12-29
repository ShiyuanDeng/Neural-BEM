"""Select an unused pair at real angles on a reciprocal scattered-field ring.

Only the current fit, measured angles and known noise enter the score. Positions
are in degrees at the public interface. All candidates, including off-grid
refinements, are evaluated by the ring model at their actual coordinates.
"""
from time import perf_counter

import numpy as np
from scipy.optimize import minimize

from . import rules as R
from . import scene as S

ARMS = ('grid', 'rotate', 'free')
INITIAL = ((0., 0.), (120., 120.), (240., 240.))
INITIAL_10 = ((0., 10.), (120., 130.), (240., 250.))
GRID = S.all_pairs(2) * (360. / S.ANGLES)
SITES = np.arange(0., 360., 10.)


def gap(pair):
    delta = abs(pair[0] - pair[1]) % 360.
    return min(delta, 360. - delta)


def jacobian_rows(model, states, degrees, eta):
    """(states, pairs, real data per pair, parameters), using each antenna once per state."""
    angles, index = np.unique(S.canonical_degrees(degrees), return_inverse=True)
    tx, rx = index.reshape(-1, 2).T
    solution = model.solve(model.tensor(states), S.RING_RADIUS*np.exp(1j*np.deg2rad(angles)))
    _, J = model.rows(solution, tx, rx, jacobian=True)
    J = J.cpu().numpy()
    return np.concatenate((J.real, J.imag), axis=1).transpose(0, 2, 1, 3)/eta


class MeanGain:
    """Average the existing information gain over any nonempty set of retained states."""

    def __init__(self, model, states, past, eta):
        self.model, self.eta = model, eta
        self.states, self.past = np.stack(states), np.stack(past)
        if len(self.states) != len(self.past):
            raise ValueError('Each state needs its own measured Jacobian.')

    def __call__(self, degrees):
        blocks = jacobian_rows(self.model, self.states, degrees, self.eta)
        values = np.mean([R.information(A, J) for A, J in zip(self.past, blocks)], axis=0)
        if not np.isfinite(values).all():
            raise FloatingPointError('Nonfinite gain at a candidate pair.')
        return values


class Gain(MeanGain):
    """The original information@valley score, with real angles for both old and new pairs."""

    def __init__(self, model, measured, q, misfit, eta):
        if not np.isfinite(eta) or eta <= 0 or not np.isfinite(misfit) or misfit < 0:
            raise ValueError('A positive noise level and a finite nonnegative misfit are required.')
        self.measured = S.AnglePairs(measured, repeated=True).degrees
        first = jacobian_rows(model, q, self.measured, eta).reshape(-1, S.NUMBERS)
        minus, plus, self.halved = R.valley_ends(q, first, misfit, len(first))
        self.end_problems = [S.problem(end) for end in (minus, plus)]
        ends = jacobian_rows(model, [minus, plus], self.measured, eta)
        super().__init__(model, [q, minus, plus], [first, *ends.reshape(2, -1, S.NUMBERS)], eta)


def _refine(score, start, width=None):
    """Optimise one rotation or two independent angles. One model batch per value and gradient.

    The objective is periodic, so the variables in radians need no artificial
    bounds at the seam. Symmetric differences are taken on the fitted model.
    """
    # Across the seam (0, 350) is the positive-width rotation starting at 350.
    origin = start[1] if start[1] - start[0] > 180. else start[0]
    x = np.deg2rad(start if width is None else [origin])
    delta = 1.e-5 * np.eye(len(x))

    def pairs(values):
        points = np.rad2deg(values)
        if width is not None:
            points = np.column_stack((points[:, 0], points[:, 0] + width))
        return S.canonical_degrees(points)

    def value_gradient(at):
        base, *sides = score(pairs(np.vstack((at, at + delta, at - delta))))
        high, low = np.split(np.asarray(sides), 2)
        return -base, (low - high) / (2 * delta[0, 0])

    opt = minimize(value_gradient, x, method='BFGS', jac=True, options=dict(gtol=1.e-6, maxiter=20))
    return pairs(opt.x[None])[0], -float(opt.fun), opt


def search(score, measured, arm):
    """Select the best unused evaluated pair, retaining discrete winners as fallbacks."""
    if arm not in ARMS:
        raise ValueError(f'Unknown arm {arm!r}.')
    used = set(map(tuple, S.AnglePairs(measured).degrees))
    seen = 0
    refinements = []

    def evaluate(pairs):
        nonlocal seen
        seen += len(pairs)
        return score(pairs)

    def best(pairs):
        values = evaluate(pairs)
        where = R.pick(values, pairs, list(used))
        return pairs[where], float(values[where])

    def improve(seed, width=None):
        pair, value, result = _refine(evaluate, seed[0], width)
        refinements.append(dict(width=width, start=seed[0].tolist(), steps=int(result.nit),
                                status=int(result.status), end=pair.tolist(), score=value))
        if tuple(pair) in used or value <= seed[1]:
            return seed
        return pair, value

    choices = {}
    if arm in ('grid', 'free'):
        choices['grid'] = best(GRID)
    if arm in ('rotate', 'free'):
        ring = S.canonical_degrees(np.column_stack((SITES, SITES+10.)))
        choices['rotate'] = improve(best(ring), 10.)
    if arm == 'free':
        # At coincidence symmetry gives zero derivative for opening the gap.
        # Search that line explicitly and start the 2D searches off it.
        choices['same_site'] = improve(best(np.column_stack((SITES, SITES))), 0.)
        choices['joint'] = improve(choices['rotate'])
        if not np.array_equal(choices['grid'][0], choices['rotate'][0]):
            choices['joint_from_grid'] = improve(choices['grid'])

    winner = max(choices, key=lambda name: choices[name][1])
    pair, value = choices[winner]
    return dict(pair=pair.tolist(), gap_deg=gap(pair), gain=value, winner=winner, evaluations=seen,
                candidates={k: dict(pair=p.tolist(), gain=v) for k, (p, v) in choices.items()},
                refinements=refinements)


def choose(model, measured, q, misfit, eta, arm='free'):
    """Choose one pair from the fit alone. The returned angles are degrees, modulo 360."""
    started = perf_counter()
    score = Gain(model, measured, q, misfit, eta)
    pick = search(score, measured, arm)
    return dict(pick, halved=score.halved, end_problems=score.end_problems, seconds=perf_counter()-started)
