"""Activity 29 R. Local compatible states and compensated predictions on the TG-002 ring.

Adapted from active-em-sensing d7ce3e8, uncertainty/compatible.py and examples/rank_pairs.py.
No truth, candidate observations or previous decisions are inputs to the score.
"""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.optimize import minimize
import shapely

from bem_inverse.io import write
from . import adaptive_pairs as A, compare_reception as campaign, continuous as C
from . import continuous_data as D, mixed_circle as M, modal_fit as MF, scene as S, table as T
from .replay_fits import readings

SETTINGS = dict(directions=12, samples=24, seed=20261221, cap=1., max_attempts=3,
                distinct_above_mm2=1.e-6, polygon_nodes=512, check_nodes=16384,
                reference='active-em-sensing d7ce3e8', distance_unit='mm^2')


def traces(value):
    """Real/imag parts of all frequencies, one row per acquired link."""
    return np.concatenate((value.real, value.imag), axis=0).swapaxes(0, 1)/T.ETA


def energies(rows):
    return (rows**2).sum(axis=1)


def radius(r, b, budget):
    """Positive boundary of each linearized trace constraint."""
    norms = energies(b)
    products = (r*b).sum(1)
    root = np.sqrt(products**2+norms*budget)
    radii = np.ones_like(root)
    plus = products >= 0
    radii[plus] = budget/(root[plus]+products[plus]).clip(min=1.e-200)
    radii[~plus] = (root[~plus]-products[~plus])/norms[~plus]
    return min(1., radii.min())


def shrink(r, b, error, upper, budget):
    """Sibling's outermost feasible quadratic prediction with a ten percent margin."""
    base = energies(r)

    def ok(t):
        return np.max(energies(r+t*(b+t*error))-base) <= .9*budget

    if ok(upper):
        return upper
    hi = upper
    for j in range(1, 129):
        lo = upper*(128-j)/128
        if ok(lo):
            for _ in range(27):
                mid = (lo+hi)/2
                if ok(mid):
                    lo = mid
                else:
                    hi = mid
            return lo
        hi = lo
    raise ArithmeticError('Failed to recover the feasible origin')


def polygon(q, count):
    points = MF.state(q).points(count)*1000
    return shapely.Polygon(np.column_stack((points.real, points.imag)))


def legal(q):
    return (M.L.stage_model(5).problem(q) is None
            and polygon(q, SETTINGS['check_nodes']).is_valid)


def directions(q, old):
    transform = np.linalg.inv(np.linalg.cholesky(old.T@old).T)
    rng = np.random.default_rng(SETTINGS['seed'])
    for vec in rng.standard_normal((SETTINGS['directions'], len(q))) @ transform.T:
        scale = 1.
        while not (legal(q+scale*vec) and legal(q-scale*vec)):
            scale *= .5
            if scale < 1.e-9:
                raise ValueError('Cannot form a legal signed direction')
        yield scale*vec, scale
        yield -scale*vec, scale


def proposals(q, pairs, data, old, residual):
    """Only direct nonlinear checks can admit a sample. Trials never change the fit."""
    base = energies(residual)
    budget = base.mean()*SETTINGS['cap']
    if not np.isfinite(budget) or budget <= 0.:
        raise ValueError('No positive trace budget')
    limit = A.X.fitter.LINES['p95'](residual.size)
    centre = polygon(q, SETTINGS['polygon_nodes'])
    J = old[:residual.size]
    pool = []
    for i, (v, scale) in enumerate(directions(q, old)):
        b = (J@v).reshape(residual.shape)
        t = radius(residual, b, budget)
        attempts = []
        for attempt in range(SETTINGS['max_attempts']):
            while not legal(q+t*v):
                t *= .5
                if t < 1.e-12:
                    raise ValueError('No feasible local step')
            v = t*v
            x = q+v
            actual = traces(MF.fields(x, pairs)[0]-data)
            per_link = energies(actual)
            gamma = np.max(per_link-base)/base.mean()
            m, fine = per_link.sum(), MF.misfit(x, pairs, data, fine=True)
            compatible = gamma <= SETTINGS['cap'] and not np.array_equal(q, x)
            passed = compatible and max(m, fine) <= limit
            distance = centre.symmetric_difference(polygon(x, SETTINGS['polygon_nodes'])).area
            attempts.append(dict(q=x, scale=t, misfit=m, fine_misfit=fine, trace_energy=per_link,
                                 gamma=gamma, compatible=compatible, passed=passed, distance=distance))
            # The sibling stops on trace compatibility. The extra absolute check
            # filters the accepted pool without steering the ray to a new sample.
            if compatible or attempt+1 == SETTINGS['max_attempts']:
                break
            b = (J@v).reshape(residual.shape)
            t = shrink(residual, b, actual-residual-b, 1. if attempt == 0 else .5, budget)
        pool.append(dict(**attempts[-1], source=f'direction {i//2+1} sign {1 if i%2 == 0 else -1}',
                         initial_scale=scale, valid=True, simple=True, limit=limit,
                         distinct=bool(distance > SETTINGS['distinct_above_mm2']), attempts=attempts))
    return pool


def profiled(old, new, diff):
    """Solve the sibling's stacked least-squares problem for every candidate."""
    result = []
    before = np.zeros(len(old))
    for rows, d in zip(new, diff, strict=True):
        matrix = np.vstack((old, rows))
        target = np.concatenate((before, d))
        adjustment = np.linalg.lstsq(matrix, target, rcond=None)[0]
        gap = matrix@adjustment-target
        result.append(gap@gap)
    return np.array(result)


class Gap:
    def __init__(self, q, other, old):
        self.q, self.other, self.old = q, other, old
        self.physics = D.context(MF.CUTOFFS[0])

    def rows(self, degrees):
        pairs = S.AnglePairs(degrees, repeated=True)
        first, J = MF.fields(self.q, pairs, jacobian=True, physics=self.physics)
        second = MF.fields(self.other, pairs, physics=self.physics)[0]
        return traces(J), traces(second-first)

    def __call__(self, candidates):
        unique, index = np.unique(S.canonical_degrees(candidates), axis=0, return_inverse=True)
        new, diff = self.rows(unique)
        return profiled(self.old, new, diff)[index.ravel()]


def search(score):
    """Identical grid, seeds, ordered angle coordinates and tolerances to adaptive_pairs.choose."""
    grid = A.X.GRID
    gains = score(grid)
    if not np.isfinite(gains).all():
        raise ArithmeticError('Nonfinite grid score')
    gaps = np.array([C.gap(point) for point in grid])
    seeds = {}
    for name, mask in [('grid', gaps >= 0), ('close', gaps == 10), ('same', gaps == 0)]:
        seeds.setdefault(int(np.argmax(np.where(mask, gains, -np.inf))), name)
    best = int(gains.argmax())
    pair, value = grid[best], gains[best]
    step = 1.e-5*np.eye(2)
    refinements = []

    def objective(x):
        angles = np.rad2deg(np.vstack((x, x+step, x-step))) % 360.
        values = score(angles)
        trace.append(dict(angles=angles, gains=values))
        high, low = np.split(values[1:], 2)
        return -values[0], (low-high)/(2*step[0, 0])

    for index, seed in seeds.items():
        trace = []
        opt = minimize(objective, np.deg2rad(grid[index]), jac=True, method='BFGS',
                       options=dict(gtol=1.e-6, maxiter=20))
        angle = np.rad2deg(opt.x) % 360.
        refinements.append(dict(seed=seed, start=grid[index], start_gain=gains[index],
                                end=angle, gain=-opt.fun, status=opt.status, steps=opt.nit, trace=trace))
        if -opt.fun > value:
            pair, value = angle, -opt.fun
    if not np.isfinite(value) or value <= 0:
        raise ArithmeticError('No positive profiled gap')
    new, diff = score.rows([pair])
    # Independent calculation in observation space via a triangular solve.
    lower = np.linalg.cholesky(score.old.T@score.old)
    projection = np.linalg.solve(lower, new[0].T)
    direct = diff[0] @ np.linalg.solve(np.eye(len(diff[0]))+projection.T@projection, diff[0])
    np.testing.assert_allclose(value, direct, rtol=1.e-7, atol=1.e-10)
    return dict(pair=pair.tolist(), gain=value, raw_gap=diff[0]@diff[0], direct_gain=direct,
                gap_deg=C.gap(pair), grid_sites=C.SITES, grid_gains=gains.reshape(len(C.SITES), -1),
                links_added=[pair], refinements=refinements)


def choose(links, end, data):
    started = perf_counter()
    q = np.asarray(end['q'])
    pairs = S.AnglePairs(links, repeated=True)
    centre_ok = end['passes'] and legal(q)
    prior = M.L.stage_model(5).prior(len(q))
    result = dict(rule='profiled_gap', settings=SETTINGS, main_passed=centre_ok, main_q=q, prior=prior,
                  decision='stop', rival=None, rival_q=None, grid_sites=None, grid_gains=None,
                  pair=None, gain=None, links_added=[], refinements=[])
    pool = []
    if centre_ok:
        value, jac = MF.fields(q, pairs, jacobian=True)
        residual = traces(value-data)
        np.testing.assert_allclose(energies(residual).sum(), end['M'], rtol=1.e-8)
        old = np.vstack((traces(jac).reshape(-1, len(q)), np.diag(1/prior)))
        pool = proposals(q, pairs, data, old, residual)
        result.update(main_trace_energy=energies(residual))
    eligible = [i for i, row in enumerate(pool) if row['passed'] and row['distinct']]
    result.update(pool=pool, counts=dict(run=len(pool), passing=sum(r['passed'] for r in pool),
                                         distinct=len(eligible)))
    if not eligible:
        result.update(reason='No distinct compatible sample' if centre_ok else 'Main fit failed data or geometry check')
    else:
        index = max(eligible, key=lambda i: pool[i]['distance'])
        other = pool[index]['q']
        result.update(decision='rival', reason='Verified local sample of largest symmetric area difference',
                      rival=index, rival_q=other, **search(Gap(q, other, old)))
    return dict(result, seconds=perf_counter()-started)


def decision(out, key, links, previous, past):
    pick = choose(links, previous['stages'][-1], readings(past))
    if pick['decision'] == 'stop':
        write(out/'failures'/M.filename(key), dict(case=key, reason=pick['reason'], incoming=key[2]))
    return pick


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    campaign.run(parser.parse_args().out, ['R'], decision, [Path(__file__)])
