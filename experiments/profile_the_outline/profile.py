"""A moving contact with a fixed physical point, using activity 04's reduced fit."""
from collections import Counter
from time import perf_counter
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
        return np.r_[self.previous_angle, q[2:]]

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

    def point(self, q, derivative, fine=False):
        problem = K.problem(q) or ('speed' if F.slowest(q, F.C) < K.M.CUSP else None)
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
                point = self.point(q, False, fine)
                if point.S > self.line or abs(point.S-state[key]) > 1.e-6:
                    raise ValueError('saved score mismatch')


def target(readings, contact, previous):
    started = perf_counter()
    notes = Counter()
    calls = 0
    best = None

    def note(kind, reason):
        notes[reason] += 1

    def evaluate(q, derivative):
        nonlocal calls, best
        if calls >= 80 or perf_counter()-started >= 3:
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
        end = P.minimize(contact, previous, evaluate, note, max_steps=24)
    except Budget:
        end = dict(status='budget')
    record = dict(status=end['status'], working_calls=calls, notes=dict(notes), passes=False)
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
    if perf_counter()-started >= 3:
        record['status'] = 'budget'
    return record


def side(readings, centre, position, sign):
    angle, previous = position*np.pi/4, centre
    low, high = 0., None
    records = []
    result = 'open'
    for step in range(len(OFFSETS_MM)+BISECTIONS):
        if high is None:
            if step == len(OFFSETS_MM):
                break
            distance = OFFSETS_MM[step]
        else:
            distance = (low+high)/2
        contact = Contact(centre, position, sign*distance, angle)
        row = target(readings, contact, previous)
        records.append(dict(mm=sign*distance, **row))
        if row['status'] == 'pass':
            previous, angle, low = np.array(row['q']), row['angle'], distance
        elif row['status'] == 'over':
            if high is None:
                finish = step+BISECTIONS
            high = distance
        else:
            result = 'unresolved'
            break
        if high is not None and step == finish:
            result = 'bracket'
            break
    return dict(sign=sign, outcome=result, inner_mm=low, outer_mm=high, targets=records)
