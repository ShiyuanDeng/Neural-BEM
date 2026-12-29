"""A moving contact with a fixed physical point, using activity 04's reduced fit."""
from collections import Counter
from types import SimpleNamespace

import numpy as np

from experiments.choose_next_pair import checked_fit as K, scene as S, table as T
from experiments.profile_area_and_permittivity import profile as P
from experiments.quantify_shape_uncertainty import family as F, refit as R

BASIS = F.directions(F.C)
OFFSETS_MM = (.5, 1., 2., 4., 8.)
BISECTIONS = 3


def frame(t):
    row = np.exp(1j*t*F.STORED)
    return row @ BASIS, (1j*F.STORED*row) @ BASIS


def normal(velocity):
    return -1j*velocity/abs(velocity)


class Contact:
    family = F.C

    def __init__(self, centre, position, distance_mm, previous_angle):
        self.anchor = position*np.pi/4
        self.previous_angle = previous_angle
        z, velocity = frame(self.anchor)
        self.outward = normal(velocity @ centre[:-1])
        self.target = z @ centre[:-1] + .001*distance_mm*self.outward

    def start(self, q):
        free = np.r_[self.previous_angle, q[2:]]
        # A saved centre can satisfy the 128-point ring limit only.
        for n in range(11):
            free[2:-1] = q[3:-1]*(1-.001*n)
            if F.slowest(np.r_[q[:2], free[1:]], F.C) >= K.M.CUSP:
                self.seed_shrink = .001*n
                return free
        raise ValueError('cannot restore dense speed limit')

    def expand(self, free):
        angle = free[0]
        if abs(angle-self.anchor) > np.pi/4:
            raise ValueError('contact angle')
        z, dz = frame(angle)
        velocity = dz[2:] @ free[1:-1]
        if not abs(velocity) or (normal(velocity)*self.outward.conjugate()).real < .5:
            raise ValueError('contact normal')
        shift = self.target - z[2:] @ free[1:-1]
        q = np.r_[shift.real, shift.imag, free[1:]]
        tangent = np.eye(10, 9, k=-1)
        slopes = np.r_[-velocity, -z[2:], 0j]
        tangent[:2] = slopes.real, slopes.imag
        if abs(z @ q[:-1]-self.target) > 1e-12:
            raise ValueError('contact lost')
        self.angle = float(angle)
        return q, tangent

    def check(self, q):
        x = self.start(q)
        _, tangent = self.expand(x)
        h = 1.e-7
        numerical = np.column_stack([(self.expand(x+d)[0]-self.expand(x-d)[0])/(2*h)
                                     for d in np.eye(len(x))*h])
        np.testing.assert_allclose(tangent, numerical, rtol=1.e-7, atol=1.e-8)


class Budget(Exception):
    pass


class Readings:
    def __init__(self, row):
        self.pairs = S.AnglePairs(row['pairs'])
        self.data = np.array(row['real'])+1j*np.array(row['imag'])
        self.line = K.X.LINES[K.SETTINGS.line](2*self.data.size)
        self.calls = Counter()

    def point(self, q, derivative, fine=False, archived=False):
        problem = K.problem(q) or ('speed' if not archived and F.slowest(q, F.C) < K.M.CUSP else None)
        if problem:
            self.calls['refused'] += 1
            return SimpleNamespace(problem=problem, solved=False, S=np.inf)
        self.calls['fine' if fine else 'working'] += 1
        value, jac = K.fields(q, self.pairs, fine=fine, jacobian=derivative)
        r = S.rows(value-self.data)/T.ETA
        J = None
        if derivative:
            J = np.concatenate((jac.real, jac.imag), axis=0).reshape(-1, len(q))/T.ETA
        if not np.isfinite(r).all() or (derivative and not np.isfinite(J).all()):
            raise FloatingPointError('nonfinite field or derivative')
        return SimpleNamespace(problem=None, solved=True, S=float(r@r), r=r, J=J)

    def check_saved(self, states):
        for state in states:
            q = np.array(state['q'])
            for fine, key in enumerate(('M', 'M_fine')):
                point = self.point(q, False, fine, archived=True)
                if point.S > self.line or abs(point.S-state[key]) > 1.e-6:
                    raise ValueError('saved score mismatch')


def target(readings, contact, previous):
    notes = Counter()
    calls = 0
    best = None

    def note(kind, reason):
        notes[reason] += 1

    def evaluate(q, derivative):
        nonlocal calls, best
        if calls >= 400:
            raise Budget
        calls += 1
        p = readings.point(q, derivative)
        if p.problem:
            notes[p.problem] += 1
        if p.solved and derivative and (best is None or p.S < best[1].S):
            # The reduced fitter asks for derivatives only on accepted iterates.
            best = q.copy(), p, contact.angle
        return p

    try:
        end = P.minimize(contact, previous, evaluate, note, max_steps=120)
    except Budget:
        end = dict(status='budget')
    record = dict(status=end['status'], working_calls=calls, notes=dict(notes), passes=False,
                  seed_shrink=contact.seed_shrink)
    if best is None:
        return record
    q, point, angle = best
    restored, tangent = contact.expand(np.r_[angle, q[2:]])
    np.testing.assert_allclose(restored, q, rtol=0, atol=1.e-11)
    fine = readings.point(q, True, fine=True)
    drop, weakest = P.diagnostics(fine, tangent)
    passed = max(point.S, fine.S) <= readings.line
    record.update(q=q.tolist(), angle=float(angle), M=point.S, M_fine=fine.S, passes=passed,
                  drop=end.get('drop'), weakest=end.get('weakest'), fine_drop=drop, fine_weakest=weakest)
    if end['status'] == 'converged':
        if P.possible_jump(previous, q, F.C):
            record['status'] = 'possible jump'
        elif drop > R.MINIMUM_DROP or weakest <= R.WEAKEST:
            record['status'] = 'fine unsettled'
        elif (point.S <= readings.line) != (fine.S <= readings.line):
            record['status'] = 'resolution mismatch'
        else:
            record['status'] = 'pass' if passed else 'over'
    record['speed'] = F.slowest(q, F.C)
    return record


def edge(row):
    return (row['passes'] and row['speed'] <= .101 and
            any(row['notes'].get(k) for k in ('speed', 'trial geometry')))


def classify_rise(row, centre):
    if row['status'] not in ('pass', 'over'):
        return None
    rises = [row[k]-centre[k] for k in ('M', 'M_fine')]
    if max(rises) < 3.84:
        return 'pass'
    if min(rises) >= 3.84:
        return 'over'
    return None


def trace(readings, centre, position, sign, inner, outer=None):
    """Advance to the absolute threshold or refine a previously located rise."""
    rise = outer is not None
    records = []
    cuts, retreats = 0, 0
    result = 'solver stop'
    distance = (abs(inner['mm'])+abs(outer['mm']))/2 if rise else OFFSETS_MM[0]
    for _ in range(8 if rise else 16):
        anchor = Contact(np.asarray(centre['q']), position, sign*distance, inner['angle'])
        row = target(readings, anchor, np.asarray(inner['q']))
        row['mm'] = sign*distance
        records.append(row)
        status = classify_rise(row, centre) if rise else row['status']
        if status not in ('pass', 'over'):
            if retreats == 4:
                break
            retreats += 1
            distance = (abs(inner['mm'])+distance)/2
            continue
        if outer is not None:
            cuts += 1
        if status == 'pass':
            inner = row
        else:
            outer = row
        low = abs(inner['mm'])
        if outer is not None:
            if cuts == BISECTIONS:
                result = 'bracket'
                break
            distance = (low+abs(outer['mm']))/2
        elif low >= OFFSETS_MM[-1]:
            result = 'open'
            break
        else:
            distance = next(d for d in OFFSETS_MM if d > low)
            if retreats:
                distance = min(distance, low+max(.125, low/2))
    if result == 'solver stop' and edge(records[-1]):
        result = 'geometry edge while passing'
    return dict(outcome=result, inner_mm=abs(inner['mm']), retreats=retreats,
                outer_mm=None if outer is None else abs(outer['mm']), targets=records)


def side(readings, saved, position, sign):
    centre = dict(saved, mm=0., angle=position*np.pi/4, status='pass')
    primary = trace(readings, centre, position, sign, centre)
    inner = centre
    secondary = dict(outcome='no crossing found', targets=[])
    for row in sorted(primary['targets'], key=lambda r: abs(r['mm'])):
        status = classify_rise(row, centre)
        if status == 'pass':
            inner = row
        elif status == 'over':
            secondary = trace(readings, centre, position, sign, inner, row)
            break
    return dict(sign=sign, rise=secondary, **primary)
