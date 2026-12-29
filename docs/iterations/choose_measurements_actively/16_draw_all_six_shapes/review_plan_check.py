"""Reviewer's check of the wider-outline plan before it runs (reviewer-fable, 29 December 2026).

Forward evaluations on saved readings only. No fit, no step, no search. Under a minute on one thread. From the root in EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/16_draw_all_six_shapes/review_plan_check.py

For each of the four shapes the ten-number family cannot draw, it takes the outline of the planned family (orders -7 to
+6, 27 shape numbers and the permittivity) that lies nearest to the true curve, with the true permittivity, and asks:

1. Is that outline allowed by the fit's own limits (speed floor, no crossing), and what does the planned penalty charge it?
2. Does it pass the data check on the saved paired readings at three to six pairs, at 48 and at 96 nodes?
3. How many of the 28 numbers do the readings fix, and how many does only the penalty fix?
4. How well does it predict the cross readings at the same sites, which the paired fit never used (activity 15, arm B)?
"""
import json, time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import chi2
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as benchmark
from experiments.choose_next_pair import (checked_fit as K, cross_pair as X, model as M, scene as S, score as E,
                                          table as T, compare_continuous as original)
from experiments.quantify_shape_uncertainty import family as F

t0 = time.time()
BAND = 7
EXTRA = (-3, 3, -4, 4, -5, 5, -6, 6, -7)                       # with the ten-number family: every order from -7 to +6
SCALES = np.repeat(.005*(3/np.abs(EXTRA))**2, 2)               # activity 07's rule: 5 mm at order 3, falling as 1/order^2
ORDERS = np.arange(-BAND, BAND+1)
OWN = np.arange(-7, 7)                                         # the family's orders
P = S.NUMBERS+len(SCALES)                                      # 28


class Wide(M.Model):
    def shape_basis(self):
        base = np.pad(F.directions(S.FAMILY), ((BAND-F.BAND, BAND-F.BAND), (0, 0)))
        more = np.column_stack([(ORDERS == k)*v for k in EXTRA for v in (1, 1j)])
        return ORDERS, np.column_stack((base, more))


MODELS = {False: Wide(M.NODES), True: Wide(2*M.NODES)}
BASIS = MODELS[False].shape_basis()[1]


def fields(q, pairs, fine=False, jacobian=False):
    m, n = MODELS[fine], len(pairs.degrees)
    solved = m.solve(m.tensor(q), pairs.positions().T.reshape(-1), derivative=jacobian)
    value, jac = m.rows(solved, np.arange(n), np.arange(n)+n, jacobian=jacobian)
    return value[0].numpy(), None if jac is None else jac[0].numpy()


def centred(c, band):
    own, out = len(c)//2, np.zeros(2*band+1, complex)
    low = min(own, band)
    out[band-low:band+low+1] = c[own-low:own+low+1]
    return out


def nearest(truth, rounds=40):
    """F.nearest for the wider family: closest points, then least squares, repeated."""
    band = len(truth.coefficients)//2
    orders, t = np.arange(-band, band+1), 2*np.pi*np.arange(F.NODES)/F.NODES
    waves = np.exp(1j*np.outer(t, orders))
    z, weight = waves@truth.coefficients, np.sqrt(np.abs(waves@(1j*orders*truth.coefficients)))
    table = np.exp(1j*np.outer(2*np.pi*np.arange(F.FINE_NODES)/F.FINE_NODES, OWN))
    a = centred(truth.coefficients, BAND)[:-1].copy()
    for _ in range(rounds):
        at = cKDTree(np.column_stack(((table@a).real, (table@a).imag))).query(np.column_stack((z.real, z.imag)))[1]
        a = np.linalg.lstsq(weight[:, None]*table[at], weight*z, rcond=None)[0]
    c = dict(zip(OWN, a*np.exp(-1j*OWN*np.angle(a[OWN == 1][0]))))       # the start point turned: order 1 real
    q = [c[0].real, c[0].imag, abs(c[1])]
    for k in F.C[2:]+EXTRA:
        q += [c[k].real, c[k].imag]
    q = np.array(q+[np.log(truth.permittivity)])
    assert np.allclose(BASIS@q[:-1], np.r_[[c[k] for k in OWN], 0.])
    return q


def state(q):
    return S.State(BASIS@q[:-1], np.exp(q[-1]))


def slowest(q):
    pace = np.abs(MODELS[False].check_speeds.numpy()@q[:-1])
    return pace.min()/pace.mean()


def numbers_fixed(jac, n):
    """Of the 28 numbers, how many the first n pairs fix against the planned penalty, and the plain sensitivities."""
    A = np.concatenate((jac[:, :n].real, jac[:, :n].imag), axis=0).reshape(-1, P)/T.ETA
    unit = np.r_[np.full(P-1, 1.e-3), .01]                     # 1 mm of a shape number, 1% of permittivity
    A = A*unit
    precision = np.zeros(P)
    precision[S.NUMBERS-1:-1] = (unit[S.NUMBERS-1:-1]/SCALES)**2
    share = np.diag(np.linalg.solve(A.T@A+np.diag(precision), A.T@A))
    values = np.linalg.svd(A, compute_uv=False)
    return share.sum(), share[S.NUMBERS-1:-1].sum(), int((values > 1).sum()), int((values > 10).sum()), values


OUT = Path('results/active_sensing/2026-12-29_ordered_readings')
run = json.loads((OUT/'state.json').read_text())
REF = Path(run['reference'])
shapes, draws = run['shapes'], run['draws']
rowA = lambda s, r, n: json.loads((REF/'fits'/f'{s}_{r}_{n}_A.json').read_text())
rowB = lambda s, r, n: json.loads((OUT/'fits'/f'{s}_{r}_{n}_B.json').read_text())

print('Family: orders -7 to +6,', P, 'numbers. Penalty sizes in mm by order:',
      {int(k): round(1000*s, 2) for k, s in zip(EXTRA, SCALES[::2])})
failed = [(s, r, n) for s in shapes for r in draws for n in range(3, 7) if not rowA(s, r, n)['fit']['passes']]
start = {k: rowA(*k)['fit'] for k in failed}
print(f"Saved A fits that fail the data check: {len(failed)} of 48, shapes {sorted({k[0] for k in failed})}; of these stationary "
      f"{sum(v['stationary'] for v in start.values())}, at the speed floor (slowest point under 0.101 of the mean) "
      f"{sum(F.slowest(np.array(v['q']), F.C) <= .101 for v in start.values())}, stopped with no decreasing step "
      f"{sum(v['stop'] == 'no decreasing step' for v in start.values())}, at the step limit {sum(v['stop'] == 'step limit' for v in start.values())}")

for s in shapes:
    if s in ('circle', 'kite'):
        continue
    curve = curve_from(read(benchmark.INPUTS/'inputs'/s/'truth.json'))
    truth = S.State(curve.coefficients*S.LENGTH, original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
    band = len(truth.coefficients)//2
    q = nearest(truth)
    now = state(q)
    size = {int(k): round(1000*float(np.hypot(*q[S.NUMBERS-1+2*i:S.NUMBERS+1+2*i])), 2) for i, k in enumerate(EXTRA)}
    charge = (q[S.NUMBERS-1:-1]/SCALES)**2
    by_order = {int(k): round(float(charge[2*i:2*i+2].sum()), 1) for i, k in enumerate(EXTRA)}
    t_pace = np.abs(np.exp(1j*np.outer(2*np.pi*np.arange(4096)/4096, np.arange(-band, band+1)))@(1j*np.arange(-band, band+1)*truth.coefficients))
    print(f"\n{s}: truth has orders up to {band}, its own slowest point {t_pace.min()/t_pace.mean():.3f} of the mean speed")
    print(f"  nearest outline of the wider family: area error {100*E.errors(now, truth)['area_error']:.2f}%, slowest point {slowest(q):.3f} "
          f"(floor 0.100), allowed by the fit {bool(MODELS[False].allowed(MODELS[False].tensor(q)).item())}, state problem {S.state_problem(now)}")
    print(f"  size of each extra order in mm {size}")
    print(f"  planned penalty charges it {charge.sum():.1f} noise units in all; by order {by_order}")
    for r in draws:
        six = rowA(s, r, 6)
        pairs6 = S.AnglePairs(six['pairs'], repeated=True)
        value, jac = fields(q, pairs6, jacobian=True)
        fine = fields(q, pairs6, fine=True)[0]
        q0 = K.extend(np.array(rowA(s, r, 3)['fit']['q']))      # activity 07's layout differs; only the ten numbers matter here
        q0 = np.r_[np.array(rowA(s, r, 3)['fit']['q'])[:-1], np.zeros(len(SCALES)), rowA(s, r, 3)['fit']['q'][-1]]
        jac0 = fields(q0, S.AnglePairs(rowA(s, r, 3)['pairs'], repeated=True), jacobian=True)[1]
        for n in range(3, 7):
            row = rowA(s, r, n)
            data = X.readings(row)
            assert np.array_equal(data, X.readings(six)[:, :n]) and row['pairs'] == six['pairs'][:n]
            N, own = 2*data.size, row['fit']
            M48 = float(np.sum(np.abs(value[:, :n]-data)**2)/T.ETA**2)
            M96 = float(np.sum(np.abs(fine[:, :n]-data)**2)/T.ETA**2)
            line = chi2.ppf(.95, N)
            fixed, extra_fixed, above1, above10, values = numbers_fixed(jac, n)
            text = (f"  draw {r}, {n} pairs, {N} values, limit {line:.1f}: saved ten-number fit {own['M']:.0f}; nearest wider outline "
                    f"{M48:.1f} at 48 nodes, {M96:.1f} at 96, passes {max(M48, M96) <= line}; readings fix {fixed:.1f} of 28 numbers "
                    f"({extra_fixed:.1f} of the 18 new ones); directions where 1 mm moves the readings by over 1 noise unit {above1}, over 10 units {above10}; "
                    f"values left over {N-fixed:.1f}")
            if n == 3:
                f0, e0, a1, a10, _ = numbers_fixed(jac0, 3)
                text += f"; at the fit's own start (saved answer, new numbers zero) {f0:.1f} of 28 ({e0:.1f} of 18), {a1} and {a10}"
            print(text)
        for n in (3, 6):
            cross = rowB(s, r, n)
            unused = [i for i, (a, b) in enumerate(cross['slots']) if a != b]
            links = S.AnglePairs(cross['pairs'], repeated=True)
            seen = X.readings(cross)[:, unused]
            wide = fields(q, links, fine=True)[0][:, unused]
            ten = K.fields(np.array(rowA(s, r, n)['fit']['q']), links, fine=True)[0][:, unused]
            error = lambda v: float(np.mean((S.rows(v-seen)/T.ETA)**2))
            print(f"  draw {r}, {n} pairs: {2*seen.size} cross values the paired fit never used: mean square error in noise units, "
                  f"saved ten-number fit {error(ten):.1f}, nearest wider outline {error(wide):.2f} (a perfect prediction gives about 1)")
print('\nseconds', round(time.time()-t0, 1))
