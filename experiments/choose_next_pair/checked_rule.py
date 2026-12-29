"""Choose a ring pair from measured data after checking the fit and each nearby state."""
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from . import checked_fit as K
from . import continuous as C
from . import fitter as X
from . import rules as R
from . import scene as S

LAYOUT = Path(__file__).with_name('fixed_layouts.json')
FIXED_10 = S.canonical_degrees(np.asarray(json.loads(LAYOUT.read_text())['sequences']['kept'])*(360./S.ANGLES))
FIXED = np.vstack((C.INITIAL, FIXED_10[3:]))
HALVINGS, DUPLICATE = 12, 1.e-6


def fixed_pair(measured):
    """The first unused reciprocal pair in the previously saved sequential design."""
    pairs = S.AnglePairs(measured).degrees
    used = set(map(tuple, pairs))
    for pair in (FIXED_10 if np.array_equal(pairs[:3], C.INITIAL_10) else FIXED):
        if tuple(pair) not in used:
            return pair.tolist()
    raise ValueError('The saved sequence is exhausted.')


def fixed_pick(measured, reason='fixed'):
    pair = fixed_pair(measured)
    return dict(pair=pair, gap_deg=C.gap(pair), winner='fixed', reason=reason, gain=None,
                states=[], evaluations=0, refinements=[])


def _check(q, pairs, data, eta, line):
    """Return a rejected reason or the state and its measured Jacobian. No candidate data."""
    why = K.problem(q)
    if why:
        return why, None, None
    value, jac = K.fields(q, pairs, jacobian=True)
    coarse = np.sum(np.abs((value-data)/eta)**2)
    if not np.isfinite(coarse) or coarse > line:
        return 'misfit', None, None
    refined = K.fields(q, pairs, fine=True)[0]
    fine = np.sum(np.abs((refined-data)/eta)**2)
    if not np.isfinite(fine) or fine > line:
        return 'fine misfit', None, None
    A = np.concatenate((jac.real, jac.imag), axis=0).reshape(-1, len(q))/eta
    return None, dict(q=q.tolist(), M=float(coarse), M_fine=float(fine)), A


def _side(q, displacement, retained, check):
    """Shorten just this side. Never count the centre or another state twice."""
    rejected = []
    for attempt in range(HALVINGS+1):
        proposal = q+displacement/(2**attempt)
        if any(np.all(np.abs(proposal-other) <= DUPLICATE*R.PRIOR) for other in retained):
            rejected.append('duplicate')
            break
        why, state, A = check(proposal)
        if why is None:
            return rejected, state, A
        rejected.append(why)
    return rejected, None, None


def choose(fit, measured, data, eta, arm='grid'):
    """Use only the measured prefix. Default to the grid, with independent Tx and Rx in 'free'."""
    started = perf_counter()
    if arm not in ('grid', 'free'):
        raise ValueError('Checked placement must be grid or free.')
    pairs = S.AnglePairs(measured)
    data = np.asarray(data, complex)
    if (data.shape != (len(S.FREQUENCIES_HZ), len(pairs.degrees)) or not np.isfinite(data).all()
            or not np.isfinite(eta) or eta <= 0):
        raise ValueError('Expected all measured frequencies and a finite positive noise scale.')

    def fallback(reason):
        return dict(fixed_pick(pairs.degrees, reason), seconds=perf_counter()-started)

    if not fit['valid']:
        return fallback('invalid fit')
    if not fit['passes']:
        return fallback('data check failed')
    if not fit['stationary']:
        return fallback('fit stalled')
    q = np.asarray(fit['q'], float)
    if q.shape != (S.NUMBERS,) or fit['N'] != 2*data.size:
        raise ValueError('The fit must describe this measured prefix in ten numbers.')
    line = X.LINES[K.SETTINGS.line](2*data.size)

    def check(candidate):
        return _check(candidate, pairs, data, eta, line)

    why, centre, first = check(q)
    if why:
        return fallback('centre: '+why)
    direction = R.valley_direction(q, first)
    reach = np.sqrt(max(0., line-max(centre['M'], centre['M_fine'])))
    states, past, records, attempts = [q], [first], [dict(centre, side=0)], []
    for side in (-1, 1):
        rejected, candidate, A = _side(q, side*reach*direction, states, check)
        attempts.append(dict(side=side, rejected=rejected, kept=candidate is not None))
        if candidate is not None:
            states.append(np.array(candidate['q']))
            past.append(A)
            records.append(dict(candidate, side=side))
    score = C.MeanGain(K.model(len(q)), states, past, eta)
    pick = C.search(score, pairs.degrees, arm)
    return dict(pick, reason='checked', line=line, states=records, attempts=attempts,
                seconds=perf_counter()-started)
