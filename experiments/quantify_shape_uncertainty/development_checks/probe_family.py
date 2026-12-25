"""Development seeds only: spread and linearity at the one minimum of each case in the 7-number family."""
import gzip
import json, sys
from collections import defaultdict
from pathlib import Path
from experiments.fit_space_time_shapes.parallel import one_thread
one_thread()
import numpy as np
from experiments.tell_missed_from_ambiguous import label as L, line_fit as X, line_scene as S, checks as C
from experiments.tell_missed_from_ambiguous.line_data import make_case
sys.path.insert(0, str(Path(__file__).parent))
import family_refit as F

run, fam = Path(sys.argv[1]), 'no_c2'
rows = [json.loads(l) for l in (gzip.open if sys.argv[2].endswith('.gz') else open)(sys.argv[2], 'rt')]
by = defaultdict(list)
for r in rows: by[r['seed'], r['layout']].append(r)
for case, some in sorted(by.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    kept = L.prepare(L.case_folder(run, case), case)
    best = min(some, key=lambda r: r[fam]['S'])[fam]
    q = np.array(best['q']); context = X.physics(X.DEFAULT)
    S0, r0, J, state = F.evaluate(q, fam, kept['traces'], kept['data'], kept['eta'], context)
    H = J.T@J; Cov = np.linalg.inv(H)
    c = F.coefficients(q, fam); area = state.area
    grad = np.zeros(8); grad[2] = 2*np.pi*q[2]; grad[3:5] = -2*np.pi*q[3:5]; grad[5:7] = -4*np.pi*q[5:7]; grad /= area
    sdA, sdE = np.sqrt(grad@Cov@grad), np.sqrt(Cov[-1, -1]); rho = grad@Cov[:, -1]/(sdA*sdE)
    stored = np.array([r['stored_misfit'] for r in some])
    # probes along the principal axes of the scaled matrix, at +-2 standard deviations
    d = np.sqrt(np.diag(H)); values, vectors = np.linalg.eigh(H/np.outer(d, d))
    ratios, invalid = [], 0
    for value, vector in zip(values, vectors.T):
        u = vector/d/np.sqrt(value)                    # u^T H u = 1
        for sign in (2., -2.):
            out = F.evaluate(q+sign*u, fam, kept['traces'], kept['data'], kept['eta'], context, jacobian=False)
            if out is None: invalid += 1
            else: ratios.append((out[0]-S0)/4.)
    ends = []
    for g, sd in ((grad, sdA), (np.eye(8)[-1], sdE)):
        u = Cov@g/sd
        for sign in (1.96, -1.96):
            out = F.evaluate(q+sign*u, fam, kept['traces'], kept['data'], kept['eta'], context, jacobian=False)
            ends.append(None if out is None else round((out[0]-S0)/3.8415, 2))
    truth = make_case(case[0], S.LAYOUTS[case[1]]).truth if case[0] < 20 else None       # development seeds: the truth may be read
    St = X.misfit(truth, kept['traces'], kept['data'], kept['eta']) if truth is not None else float('nan')
    print('%s N %d: S_min %.2f (truth %.2f) | area %.2f cm2 (truth %.2f), eps %.2f (truth %.2f) | sd log area %.4f, 95%% half-width %.3f | sd log eps %.4f | corr %.3f | growth %.2f'
          % (case, len(r0), S0, St, area*1e4, truth.area*1e4, state.permittivity, truth.permittivity, sdA, 1.96*sdA, sdE, rho, 1/np.sqrt(1-rho**2)))
    print('     stored passing ends: S - S_min min %.1f med %.1f max %.1f; above 3.84: %d of %d; above 15.51: %d' % ((stored-S0).min(), np.median(stored-S0), (stored-S0).max(), (stored-S0 > 3.84).sum(), len(stored), (stored-S0 > 15.51).sum()))
    print('     probes at 2 sd along 8 axes: rise over predicted min %.2f max %.2f, not allowed %d of 16 | end points of area and permittivity at 1.96 sd: %s' % (min(ratios), max(ratios), invalid, ends))
