"""The rules for the next pair: what a pool of fitted states says, and a score for every candidate pair.

Owner: investigator-pairs. Nothing here reads the truth or a pair that is not measured: the inputs are the measured
pairs, their data, the noise size and the fit records of the pool. No fit runs here.

Reading a pool (``judge``), all from the data:

- valid: the fit ended at an allowed state with a finite misfit M. Passes: valid and M at most the 95% chi-square
  point of the count N (E2's line; the fitter's own ``passes``).
- The answer, state 1: the valid state of lowest M (ties: the lower start index). The same in every arm.
- Two answers: the largest area among the passing states is 1.3 times the smallest or more.
- The rival, state 2: the passing state whose log area is farthest from state 1's. A gap rule is triggered when there
  are two answers and state 1 passes. ``first_has_rival`` says whether state 1 itself is 1.3 times from the rival.

Scores of a candidate pair a, in noise units (rows are real parts then imaginary parts, divided by eta):

    d_a = F_a(state 2) - F_a(state 1)
    A   = Jacobian of the measured rows,  J_a = Jacobian of the candidate's rows

- ``profiled``, the user's Profiled Gap as written: min over v of |A v|^2 + |J_a v - d_a|^2, A and J_a at state 1, every
  number free, no prior and no damping. Solved on the stacked system (A; J_a) v = (0; d_a) by its singular values, which
  is the least squares minimum also when H = A^T A has no inverse.
- ``held``, E1's version: the same with A and J_a at state 2 and v kept from changing the log area (the disputed quantity).
- ``raw``: |d_a|^2.
- ``information``: half the log determinant of I + J_a (A^T A + P)^-1 J_a^T at state 1; ``area_information``: the drop of
  the variance of log area; ``outline_information``: minus the area error that the linear model predicts after the
  candidate (the mean size of the outline's normal move, times the perimeter, over the area). These need an inverse,
  so they have the weak prior P of ``PRIOR``; the gap rules have none.

``mixture``, added after round 0: the information gain when the doubt is "state 1 or state 2, each with its own valley".
It is the information about which of the two (at most log 2, reached once the Profiled Gap is large) plus the mean of the
two states' own information gains. So the gap counts only until the two are told apart.

When the pool has one answer and no rival, the doubt is a valley around it and not a second state. ``valley_ends`` makes
two states for the gap rules there: from state 1, both ways along the direction that changes the map most for one
unit of misfit, as far as the misfit stays under the line in the linear model. The gap rules on these two states have
the names ``<rule>@valley``.
"""
import numpy as np
from scipy.linalg import eigh
from scipy.stats import chi2

from experiments.quantify_shape_uncertainty import family as F

from . import scene as S
from . import score as E

# Keep the prior width at half the original log span, independent of which fitted values are allowed.
PRIOR = np.r_[np.full(S.NUMBERS-1, 0.05), np.log(S.START_PERMITTIVITY[1]/S.START_PERMITTIVITY[0])/2]
GAP_RULES = ('profiled', 'held', 'raw', 'mixture')
IMAGE_LINE = 0.5                                          # image distance from which two maps differ
STATE_RULES = GAP_RULES+('information', 'area_information', 'outline_information')
SIMPLE_RULES = ('random', 'even', 'farthest', 'echo')
MANY_RULES = ('committee', 'committee_profiled', 'committee_mixture')   # the gap rules for more than two rivals
MOST_RIVALS = 6
MEAN_RULES = ('information', 'outline_information')        # as ``<rule>@valley``: the mean over the answer and the valley's two ends
CHEAP_RULES = ('aimed',)                                  # read the answer's centre and no table
CLOSE, UNSEEN = 2, 6                                      # a close pair is 10 degrees wide; a direction within 30 degrees of a measured pair's is seen


# --- the pool -------------------------------------------------------------------------------------

def judge(pool, by='area'):
    """What the pool says. ``first`` and ``rival`` are indices into ``pool`` or None.

    ``by='area'``: two states differ when the areas are 1.3 times apart (E2's line); the rival is the passing state
    farthest from state 1 in log area. ``by='image'``: they differ when the image distance of the two maps is
    ``IMAGE_LINE`` or more (two concentric bodies of one permittivity and areas 1.3 times apart are 0.5 apart); the rival is
    the passing state farthest from state 1 as a map. ``two_answers`` asks the same of any two passing states by area,
    and of state 1 against the others by image.
    """
    valid = sorted((k for k, r in enumerate(pool) if r['valid'] and r['M'] is not None and np.isfinite(r['M'])),
                   key=lambda k: (pool[k]['M'], pool[k]['start']))
    passing = [k for k in valid if pool[k]['passes']]
    first = valid[0] if valid else None
    out = dict(first=first, rival=None, valid=len(valid), passing=len(passing), two_answers=False, triggered=False,
               first_passes=first in passing, first_has_rival=False, area_range=None)
    if not passing:
        return out
    states = {k: S.state(pool[k]['q']) for k in passing}
    areas = {k: states[k].area for k in passing}
    out['area_range'] = [min(areas.values()), max(areas.values())]
    if by == 'area':
        out['two_answers'] = bool(max(areas.values()) >= E.DIFFERENT*min(areas.values()))
        apart = lambda k: abs(np.log(areas[k]/areas[first]))
        differ = lambda k: max(areas[k], areas[first]) >= E.DIFFERENT*min(areas[k], areas[first])
    else:
        apart = lambda k: 0. if k == first else E.image_distance(states[first], states[k])
        differ = lambda k: apart(k) >= IMAGE_LINE
    if len(passing) > 1 and first in states:
        rival = max(passing, key=lambda k: (apart(k), -pool[k]['M'], -pool[k]['start']))
        own = bool(differ(rival))
        if by == 'image':
            out['two_answers'] = own
        if out['two_answers']:
            out.update(rival=rival, triggered=True, first_has_rival=own)
    return out


def separate(pool, most=MOST_RIVALS):
    """The separate answers of a pool, as indices: the passing states in the order of their misfit, each one kept when
    its map is ``IMAGE_LINE`` or more from every one kept before it. The first is the pool's answer when that passes."""
    passing = sorted((k for k, r in enumerate(pool) if r['valid'] and r['passes'] and r['M'] is not None and np.isfinite(r['M'])),
                     key=lambda k: (pool[k]['M'], pool[k]['start']))
    kept, states = [], []
    for k in passing:
        state = S.state(pool[k]['q'])
        if all(E.image_distance(state, other) >= IMAGE_LINE for other in states):
            kept.append(k)
            states.append(state)
            if len(kept) == most:
                break
    return kept


# --- rows -----------------------------------------------------------------------------------------

def pair_rows(table, pairs, eta):
    """Real rows of a table (frequency, i, j, ...) at the pairs, in noise units: (pairs, 2 x frequencies, ...)."""
    i, j = np.asarray(pairs).reshape(-1, 2).T
    block = np.moveaxis(table[:, i, j], 0, 1)/eta                                # (pairs, frequency, ...)
    return np.concatenate((block.real, block.imag), axis=1)


def stacked(table, pairs, eta):
    """The rows of all the pairs as one block: (pairs x 2 x frequencies, ...)."""
    block = pair_rows(table, pairs, eta)
    return block.reshape(-1, *block.shape[2:])


# --- the scores -----------------------------------------------------------------------------------

def profiled(A, J, d):
    """min over v of |A v|^2 + |J_a v - d_a|^2 for every candidate a: A (N, p), J (candidates, rows, p), d (candidates, rows).

    The columns are scaled first (metres and log permittivity differ in size); the minimum does not depend on it.
    """
    scale = np.sqrt((A**2).sum(0)+(J**2).sum((0, 1))/len(J))
    scale[scale == 0] = 1.
    R = np.linalg.qr(A/scale, mode='r')                                          # |A v| = |R v|
    whole = np.concatenate((np.broadcast_to(R, (len(J), *R.shape)), J/scale), axis=1)
    U, s, _ = np.linalg.svd(whole, full_matrices=False)                          # the stacked system itself, not its square
    kept = s > s[:, :1]*np.finfo(float).eps*max(whole.shape[1:])
    reached = np.einsum('crk,cr->ck', U[:, len(R):], d)                          # the right-hand side is (0, d_a)
    return np.einsum('cr,cr->c', d, d)-(kept*reached**2).sum(1)


def held_back(g):
    """An orthonormal basis of the changes of q that leave g.v = 0: (p, p-1)."""
    return np.linalg.svd(np.atleast_2d(g))[2][1:].T


def information(A, J, prior=PRIOR):
    """Half the log determinant of I + J_a (A^T A + P)^-1 J_a^T for every candidate."""
    C = np.linalg.inv(A.T@A+np.diag(1/prior**2))
    inner = np.eye(J.shape[1])+np.einsum('crp,pq,csq->crs', J, C, J)
    return .5*np.linalg.slogdet(inner)[1]


def area_information(A, J, g, prior=PRIOR):
    """The drop of the variance of g.q (log area) in the linear model for every candidate."""
    H = A.T@A+np.diag(1/prior**2)
    after = np.linalg.inv(H+np.einsum('crp,crq->cpq', J, J))
    return g@np.linalg.inv(H)@g-np.einsum('p,cpq,q->c', g, after, g)


_NODES, _WEIGHTS = np.polynomial.hermite_e.hermegauss(60)


def label_information(gap):
    """The information, in nats, that data give about which of two equally likely states is true, when the states' predictions
    are ``gap`` apart (a squared distance in noise units): 0 for no gap, log 2 for a large one."""
    d = np.sqrt(np.maximum(np.asarray(gap, float), 0))[..., None]
    lost = (np.logaddexp(0, -d**2/2-d*_NODES)*_WEIGHTS).sum(-1)/np.sqrt(2*np.pi)
    return np.log(2)-lost


def predicted_area_error(C, q):
    """The area error (missing plus excess over the area) that covariances C (..., p, p) of q predict in the linear model.

    A normal move of standard deviation s has the mean size s sqrt(2/pi); it is added up along the outline.
    """
    moves = F.normal_moves(q, S.FAMILY)[0]
    now = S.state(q)
    t = 2*np.pi*np.arange(F.NODES)/F.NODES
    speed = np.abs(np.exp(1j*np.outer(t, F.STORED))@(1j*F.STORED*now.coefficients))
    deviation = np.sqrt(np.maximum(np.einsum('sp,...pq,sq->...s', moves, C[..., :-1, :-1], moves), 0))
    return np.sqrt(2/np.pi)*(deviation*speed).sum(-1)*(2*np.pi/F.NODES)/now.area


def outline_information(A, J, q, prior=PRIOR):
    """Minus the predicted area error after each candidate."""
    H = A.T@A+np.diag(1/prior**2)
    return -predicted_area_error(np.linalg.inv(H+np.einsum('crp,crq->cpq', J, J)), q)


def map_change(q):
    """W with v^T W v = the squared relative change of the map for a small change v of q: the mean squared normal move of
    the outline over the squared mean radius, plus the squared relative change of the rise of the permittivity."""
    q = np.asarray(q, float)
    moves, now = F.normal_moves(q, S.FAMILY)[0], S.state(q)
    t = 2*np.pi*np.arange(F.NODES)/F.NODES
    speed = np.abs(np.exp(1j*np.outer(t, F.STORED))@(1j*F.STORED*now.coefficients))
    W = np.zeros((len(q), len(q)))
    W[:-1, :-1] = moves.T@(moves*(speed/speed.sum())[:, None])/(now.area/np.pi)
    W[-1, -1] = (now.permittivity/(now.permittivity-S.BACKGROUND_PERMITTIVITY))**2
    return W


def valley_direction(q, A, prior=PRIOR):
    """Direction of largest map change per unit rise in the local data and prior cost."""
    H = A.T@A+np.diag(1/prior**2)
    return eigh(map_change(q), H)[1][:, -1]


def valley_ends(q, A, M, count, prior=PRIOR, least=1.0):
    """(q_minus, q_plus, steps halved): the ends of the valley around state 1 along the direction of largest map change.

    Linear model: the misfit rises by v^T (A^T A + P) v, and may rise to the 95% line of the count (by ``least`` at least,
    when state 1 itself is near or above the line). The direction is the top eigenvector of the map change against that
    rise. An end that is not an allowed state is moved halfway back, up to 12 times.
    """
    q = np.asarray(q, float)
    u = valley_direction(q, A, prior)
    reach, halved = np.sqrt(max(float(chi2.ppf(.95, count))-M, least)), 0
    while halved < 12 and (S.problem(q-reach*u) is not None or S.problem(q+reach*u) is not None):
        reach, halved = reach/2, halved+1
    return q-reach*u, q+reach*u, halved


def state_scores(pairs, candidates, eta, first, rival=None, rules=STATE_RULES, hold='area'):
    """The scores that need fitted states, one array a rule over the candidates.

    ``first`` and ``rival`` are (q, table, jacobian) of state 1 and state 2, tables (frequency, i, j) and Jacobians
    (frequency, i, j, numbers). Without a rival the gap rules have no score. What ``held`` holds: the rival's log area
    (``hold='area'``), or its place along the line to state 1, each number in its prior unit (``hold='line'``).
    """
    q1, table1, jacobian1 = first
    A, J = stacked(jacobian1, pairs, eta), pair_rows(jacobian1, candidates, eta)
    out = {}
    if 'information' in rules:
        out['information'] = information(A, J)
    if 'area_information' in rules:
        out['area_information'] = area_information(A, J, F.log_area_gradient(q1, S.FAMILY))
    if 'outline_information' in rules:
        out['outline_information'] = outline_information(A, J, np.asarray(q1, float))
    if rival is None:
        return out
    q2, table2, jacobian2 = rival
    d = pair_rows(table2-table1, candidates, eta)
    if 'raw' in rules:
        out['raw'] = np.einsum('cr,cr->c', d, d)
    if 'profiled' in rules:
        out['profiled'] = profiled(A, J, d)
    A2, J2 = stacked(jacobian2, pairs, eta), pair_rows(jacobian2, candidates, eta)
    if 'held' in rules:
        Z = held_back(F.log_area_gradient(q2, S.FAMILY) if hold == 'area' else (np.asarray(q2)-np.asarray(q1))/PRIOR**2)
        out['held'] = profiled(A2@Z, J2@Z, -d)
    if 'mixture' in rules:
        out['mixture'] = label_information(profiled(A, J, d))+(information(A, J)+information(A2, J2))/2
    return out


def told_apart(gaps):
    """How well a pair tells K equally likely states apart, from their gaps (K, K, candidates) in noise units squared:
    the pairwise lower bound of the information about which state is true, -mean_k log mean_l exp(-gap_kl / 8).
    It is 0 without gaps and log K once every two states are far apart, so a gap counts only until two states are told
    apart. For two states it orders the candidates as the gap itself does."""
    return -np.log(np.exp(-np.asarray(gaps)/8).mean(1)).mean(0)


def committee_scores(pairs, candidates, eta, states, rules=MANY_RULES):
    """The gap rules for several rivals. ``states``: (q, table, jacobian) of each separate answer of the pool.

    ``committee`` uses the raw gap of every two states, ``committee_profiled`` the user's Profiled Gap of state l seen
    from state k (J and H at state k, every number free), ``committee_mixture`` adds the mean information gain inside the
    states. With two states the first two pick as ``raw`` and as the two-sided ``profiled`` do.
    """
    rows = [pair_rows(table, candidates, eta) for _, table, _ in states]
    A = [stacked(jacobian, pairs, eta) for _, _, jacobian in states]
    J = [pair_rows(jacobian, candidates, eta) for _, _, jacobian in states]
    count = len(states)
    raw, gap = np.zeros((2, count, count, len(rows[0])))
    for k in range(count):
        for l in range(count):
            if k != l:
                d = rows[l]-rows[k]
                raw[k, l] = np.einsum('cr,cr->c', d, d)
                if 'committee_profiled' in rules or 'committee_mixture' in rules:
                    gap[k, l] = profiled(A[k], J[k], d)
    out = {}
    if 'committee' in rules:
        out['committee'] = told_apart(raw)
    if 'committee_profiled' in rules:
        out['committee_profiled'] = told_apart(gap)
    if 'committee_mixture' in rules:
        out['committee_mixture'] = told_apart(gap)+np.mean([information(A[k], J[k]) for k in range(count)], 0)
    return out


# --- rules without states ---------------------------------------------------------------------------

def apart(a, b):
    """The distance of pairs in grid steps: both antennas move, and (i, j) is the same pair as (j, i)."""
    a, b = np.asarray(a)[:, None, :], np.asarray(b)[None, :, :]
    turn = lambda x: np.minimum(x % S.ANGLES, -x % S.ANGLES)
    straight = np.hypot(turn(a[..., 0]-b[..., 0]), turn(a[..., 1]-b[..., 1]))
    crossed = np.hypot(turn(a[..., 0]-b[..., 1]), turn(a[..., 1]-b[..., 0]))
    return np.minimum(straight, crossed)


def simple_scores(rule, pairs, y, candidates, generator=None):
    """The score of every candidate for a rule that reads no fitted state. The highest is picked."""
    if rule == 'random':
        return generator.uniform(size=len(candidates))
    distance = apart(candidates, pairs)
    if rule == 'farthest':
        return distance.min(1)
    if rule == 'echo':                                    # return to the strongest echo: the nearest new pair to it
        return -distance[:, int(np.argmax(np.abs(y).sum(0)))]
    raise ValueError(f'No rule {rule}.')


def direction(pairs):
    """The direction of each pair's middle as a unit complex number (0 for two opposite antennas)."""
    pairs = np.asarray(pairs).reshape(-1, 2)
    middle = np.exp(1j*S.angle(pairs[:, 0]))+np.exp(1j*S.angle(pairs[:, 1]))
    size = np.abs(middle)
    return np.where(size > 1e-9, middle/np.maximum(size, 1e-9), 0)


def aimed_scores(q, pairs, candidates, unseen=UNSEEN):
    """The cheap rule: the close pair nearest to the fitted centre, in a direction not yet seen.

    Only pairs ``CLOSE`` grid steps wide have a score. A direction counts as seen within ``unseen`` grid steps of the
    middle of a measured pair; if that leaves no close pair, the width of "seen" is halved. The score is minus the
    distance from the pair's middle on the ring to the centre of the answer (never the true centre).
    """
    q, candidates = np.asarray(q, float), np.asarray(candidates)
    own, seen = direction(candidates), direction(pairs)
    close = S.separation(candidates) == CLOSE
    turn = np.abs(np.angle(own[:, None]/np.where(seen == 0, 1, seen)[None, :]))*S.ANGLES/(2*np.pi)
    turn[:, seen == 0] = np.inf
    distance = np.abs(S.RING_RADIUS*own-complex(q[0], q[1]))
    while True:
        free = close & (turn.min(1) >= unseen-1e-6)
        if free.any() or unseen < 1:
            return np.where(free, -distance, -np.inf)
        unseen /= 2


def pick(scores, candidates, pairs):
    """The index of the candidate of highest score that is not measured yet (ties: the first)."""
    used = {tuple(p) for p in np.asarray(pairs).reshape(-1, 2).tolist()}
    free = np.array([tuple(c) not in used for c in np.asarray(candidates).tolist()])
    if not free.any():
        raise ValueError('Every candidate is measured.')
    scores = np.where(free, scores, -np.inf)
    if not np.isfinite(scores).any():                     # a rule that scores no free candidate: the first free one
        return int(np.argmax(free))
    return int(np.argmax(scores))
