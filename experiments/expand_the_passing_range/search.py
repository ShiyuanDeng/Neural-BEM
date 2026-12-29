"""Seek feasible motion on either side of a fixed point. No truth inputs."""
from collections import Counter

import numpy as np
from scipy.spatial import cKDTree

from experiments.profile_the_outline.profile import F, frame, normal, Readings

WORK, FINE = 48, 3
SCALE = np.r_[np.full(9, .001), .02]
GRID = np.arange(1024)*2*np.pi/1024
WAVES = np.exp(1j*np.outer(GRID, F.STORED))
BASIS = F.directions(F.C)


def seeds(states):
    candidates = []
    for i, r in enumerate(states):
        if r.get('status') != 'pass':
            continue
        q = np.array(r['q'])
        candidates.append((i, q, F.slowest(q, F.C), max(r['M'], r['M_fine'])))
    floor = max(.2, max(x[2] for x in candidates)/2)
    pool = [x for x in candidates if x[2] >= floor]
    chosen = []
    for step in range(4):
        def distance(x):
            return min(np.linalg.norm(x[1][:-1]-prev[1][:-1]) for prev in chosen)

        options = [x for x in pool if x[0] not in {p[0] for p in chosen}]
        if chosen:
            options = [x for x in options if distance(x) > .0001] or options
        criterion = (lambda x: x[2], distance, lambda x: -x[3], distance)[step]
        chosen.append(max(options, key=criterion))
    return chosen


def anchors(q):
    z = F.state(q, F.C).points(8192)
    points = []
    for arc in np.split(np.arange(len(z)), 8):
        ids = np.r_[arc, arc[-1]+1]
        length = np.r_[0, np.cumsum(np.abs(np.diff(z[ids % len(z)])))]
        for t in np.interp(length[-1]*np.arange(4)/4, length, ids):
            points.append(frame(t*2*np.pi/len(z))[0] @ q[:-1])
    return np.asarray(points)


def distance(q, point):
    """Signed clearance in metres and its derivative at the nearest smooth contact."""
    coeff = BASIS @ q[:-1]
    t = GRID[np.argmin(np.abs(WAVES @ coeff-point))]
    for _ in range(5):
        w = np.exp(1j*t*F.STORED)*coeff
        delta, v, acc = w.sum()-point, w @ (1j*F.STORED), w @ (-F.STORED**2)
        denom = abs(v)**2+(delta.conjugate()*acc).real
        if denom <= 0:
            break
        step = (delta.conjugate()*v).real/denom
        t -= np.clip(step, -.004, .004)
        if abs(step) < 1.e-12:
            break
    z, dz = frame(t)
    n = normal(dz @ q[:-1])
    delta = z @ q[:-1]-point
    if abs((delta*n.conjugate()).imag) > 1.e-8:
        raise ArithmeticError('nearest contact did not settle')
    return float((delta*n.conjugate()).real), np.r_[(z*n.conjugate()).real, 0.]


def step(p, direction, damping, line):
    """Maximum linear motion within the damped, linearised absolute check."""
    J = p.J*SCALE
    H = J.T @ J + damping*np.eye(len(SCALE))
    g, u = J.T @ p.r, direction*SCALE
    centre, v = np.linalg.solve(H, np.column_stack((-g, u))).T
    room = max(0., line-p.S-g @ centre)
    return SCALE*(centre+np.sqrt(room/(u @ v))*v)


def push(readings, seed, point, sign):
    q, p, fine = seed
    d, grad = distance(q, point)
    history = []
    refused = Counter()
    damping = 1.
    stop = 'budget'
    for calls in range(1, WORK+1):
        dq = step(p, sign*grad, damping, readings.line)
        trial = q+dq
        candidate = readings.point(trial, True)
        why = candidate.problem
        if not why and candidate.S > readings.line:
            why = 'data'
        if not why:
            new, slope = distance(trial, point)
            gain = sign*(new-d)
            if gain <= 0:
                why = 'no gain'
        if why:
            refused[why] += 1
            damping *= 4
            if damping > 1.e10:
                stop = 'short step'
                break
        else:
            q, p, d, grad = trial, candidate, new, slope
            history.append((q, p, d))
            damping = max(.0001, damping*.5)
            if gain < 1.e-7:
                stop = 'small gain'
                break
    checked = 0
    for q, p, d in reversed(history[-FINE:]):
        checked += 1
        fine = readings.point(q, False, fine=True)
        if fine.S <= readings.line:
            break
    else:
        q, p, fine = seed
        d = distance(q, point)[0]
    return dict(sign=sign, mm=1000*sign*d, q=q.tolist(), M=p.S, M_fine=fine.S,
                speed=F.slowest(q, F.C), stop=stop, working=calls, fine=checked,
                moves=len(history), refused=dict(refused))


def probe_distances(poly, probes):
    """Nearest segment and interior sign, for measuring range changes only."""
    import shapely
    z = np.asarray(poly.exterior.coords)[:-1]
    closest = cKDTree(z).query(probes)[1]
    i = np.column_stack((closest-1, closest))
    a, b = z[i], z[(i+1) % len(z)]
    ab, ap = b-a, probes[:, None, :]-a
    t = ((ap*ab).sum(2)/(ab*ab).sum(2)).clip(0, 1)
    dist = np.linalg.norm(ap-t[:, :, None]*ab, axis=-1).min(1)
    return np.where(shapely.contains_xy(poly, *probes.T), dist, -dist)
