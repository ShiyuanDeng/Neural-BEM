"""A plain stand-in fitter by the modal route, one start at a time, with the agreed fit records.

Owner: investigator-pairs. The fitter of the job is ``fitter.py`` of investigator-fits. This one exists so that the rules
do not wait for it; afterwards it is a second opinion on its end states and it does the refits behind the full gap.
It shares the data's route (modal_muller) at the data's own resolution, so its results are never the reported fits.

``minimise`` is damped Gauss-Newton on any residual, as ``quantify_shape_uncertainty.refit.minimise``: a step is tried
with more and more damping until its state is allowed and the sum of squares falls.
"""
from time import perf_counter

import numpy as np
from scipy.stats import chi2

from . import rules as R
from . import scene as S
from . import table as T

MOST_STEPS = 80
STOP_DROP, STATIONARY = 1e-8, 1e-6                        # predicted further drop of M: the loop stops; the end is stationary
FIRST_DAMPING, LEAST_DAMPING, MOST_DAMPING = 1e-3, 1e-12, 1e12
CONVERGED, STALLED, LONG, NO_START = 'predicted drop below 1e-8', 'no decreasing step', 'step limit', 'start not allowed'
FAILURES = (ValueError, FloatingPointError, np.linalg.LinAlgError, RuntimeError, ZeroDivisionError)


def limit(count):
    """E2's line: the 95% chi-square point of the count of real data."""
    return float(chi2.ppf(.95, count))


def predicted_drop(J, r):
    fitted = J@np.linalg.lstsq(J, r, rcond=None)[0]
    return float(fitted@fitted)


def data_residual(pairs, y, eta):
    """The residual of a fit to measured data: q -> (r, J) in noise units, or None where q is not allowed or the solve fails."""
    pairs, measured = S.check_pairs(pairs), np.moveaxis(np.asarray(y), 0, 1)     # (pair, frequency)
    target = np.concatenate((measured.real, measured.imag), axis=1).ravel()/eta

    def residual(q, jacobian=True):
        if S.problem(q) is not None:
            return None
        try:
            if jacobian:
                table, J = T.modal_jacobian(q)
                return R.stacked(table, pairs, eta)-target, R.stacked(J, pairs, eta)
            return R.stacked(T.modal_table(S.state(q)), pairs, eta)-target, None
        except FAILURES:
            return None
    return residual


def minimise(residual, q, most_steps=MOST_STEPS):
    """Damped Gauss-Newton from q. Returns (q, r, J, stop, steps, solves); r is None when the start is not allowed."""
    q, damping, solves = np.asarray(q, float), FIRST_DAMPING, 1
    now = residual(q)
    if now is None:
        return q, None, None, NO_START, 0, solves
    r, J = now
    stop, steps = LONG, 0
    while steps < most_steps:
        if predicted_drop(J, r) <= STOP_DROP:
            stop = CONVERGED
            break
        g, H, moved = J.T@r, J.T@J, None
        while damping < MOST_DAMPING:
            try:
                step = np.linalg.solve(H+damping*np.diag(np.diag(H)), -g)
            except np.linalg.LinAlgError:
                damping *= 10
                continue
            trial = residual(q+step, jacobian=False)
            solves += 1
            if trial is not None and trial[0]@trial[0] < r@r:
                moved = step
                break
            damping *= 10
        if moved is None:
            stop = STALLED
            break
        after = residual(q+moved)
        solves += 1
        if after is None:                                  # the trial's own solve held, its Jacobian did not
            stop = STALLED
            break
        q, (r, J), damping, steps = q+moved, after, max(.3*damping, LEAST_DAMPING), steps+1
    return q, r, J, stop, steps, solves


def fit_one(pairs, y, eta, start, index=0):
    """One fit record, with the keys agreed with investigator-fits."""
    started = perf_counter()
    q, r, J, stop, steps, solves = minimise(data_residual(pairs, y, eta), start)
    count = 2*np.asarray(y).size
    if r is None:
        return dict(q=np.asarray(start, float).tolist(), state=None, M=float('nan'), N=count, valid=False, problem=S.problem(np.asarray(start, float)),
                    passes=False, stationary=False, predicted_drop=None, gradient_norm=None, iterations=0, solves=solves,
                    seconds=perf_counter()-started, start=index, stop=stop)
    M, drop = float(r@r), predicted_drop(J, r)
    return dict(q=q.tolist(), state=S.state(q).record(), M=M, N=count, valid=True, problem=None, passes=bool(M <= limit(count)),
                stationary=bool(drop <= STATIONARY), predicted_drop=drop, gradient_norm=float(np.linalg.norm(J.T@r)), iterations=steps,
                solves=solves, seconds=perf_counter()-started, start=index, stop=stop)


def fit(pairs, y, eta, starts, settings=None):
    return [fit_one(pairs, y, eta, start, index) for index, start in enumerate(starts)]
