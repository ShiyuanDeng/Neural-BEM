"""Reviewer's read-only check of the outline profile records (reviewer-fable, 29 December 2026).

Forward evaluations and recounts only, no fits. About 3 seconds on one thread. Run from the root with EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 python \
        docs/iterations/quantify_shape_uncertainty/13_profile_the_outline/review_check.py

Prints, for each set and case: the truth samples in the found range (counted shape by shape), the widest and the
closest-prediction separated pairs (distance, misfits, prediction distance, best two-shape error), the misfit of
the true shape on the saved readings, and for circle draw 3 the effect of shrinking the start and every side's end.
"""
import json, time
from pathlib import Path
import numpy as np, shapely
from scipy.spatial import cKDTree
from scipy.stats import norm, chi2
from experiments.choose_next_pair import scene as S, checked_fit as K, table as T
from experiments.quantify_shape_uncertainty import family as F
from experiments.profile_the_outline import run as RUN
from experiments.profile_the_outline.profile import Readings

t0 = time.time()
R = Path('results/shape_uncertainty/2026-12-29_profile_the_outline')
SRC = dict(ten='results/active_sensing/2026-12-29_ring_pairs_no_material_limit',
           zero='results/active_sensing/2026-12-29_zero_gap_start')
print('line', chi2.ppf(.95, 30), 'eta', T.ETA, 'CUSP', K.M.CUSP)

def curve(q, n):
    c = S.state(np.asarray(q)).coefficients
    band = len(c)//2
    t = 2*np.pi*np.arange(n)/n
    return np.exp(1j*np.outer(t, np.arange(-band, band+1))) @ c

def hausdorff(a, b):
    A, B = (np.column_stack((z.real, z.imag)) for z in (a, b))
    return 1000*max(cKDTree(B).query(A)[0].max(), cKDTree(A).query(B)[0].max())

def truth_q(shape):
    t = json.loads((Path('development_results/TG-002/inputs')/shape/'truth.json').read_text())
    c = S.LENGTH*(np.array(t['real'])+1j*np.array(t['imag']))
    band = len(c)//2
    full = np.zeros(7, complex)
    for k in range(-3, 4):
        if abs(k) <= band: full[3+k] = c[band+k]
    left = np.abs(np.delete(c, [band+k for k in range(-2, 3) if abs(k) <= band])).max(initial=0)
    q = S.numbers(S.State(full, 16.0))
    return c, q, left

for s in ('ten', 'zero'):
    cases, meta = RUN.inputs(Path(SRC[s]))
    sc = json.loads((R/s/'scores.json').read_text())
    for key in sorted(cases):
        row, fit, _ = cases[key]
        shape = key.rsplit('-', 1)[0]
        saved, combined, sides, positions = RUN.read_case(R/s/key)
        rd = Readings(row)
        # 1. coverage, counted shape by shape
        c, tq, left = truth_q(shape)
        band = len(c)//2
        tt = 2*np.pi*np.arange(4096)/4096
        tz = np.exp(1j*np.outer(tt, np.arange(-band, band+1))) @ c
        def cover(states, n=6000):
            inside = np.zeros(4096, int)
            for st in states:
                z = curve(st['q'], n)
                poly = shapely.Polygon(np.column_stack((z.real, z.imag)))
                shapely.prepare(poly)
                inside += shapely.contains_xy(poly, tz.real, tz.imag)
            return int(((inside > 0) & (inside < len(states))).sum())
        cb, ca = cover(saved), cover(combined)
        rec = sc[key]
        print(f"\n{s} {key}: covered before {cb} (saved {rec['saved']['covered']}) after {ca} (saved {rec['combined']['covered']}) = {100*ca/4096:.1f}%")
        # 2. pairs
        for nm in ('widest_found', 'closest_predictions'):
            w = rec['combined'][nm]
            i, j = w['indices']
            a, b = combined[i], combined[j]
            h = hausdorff(curve(a['q'], 20000), curve(b['q'], 20000))
            pts = [[rd.point(np.array(x['q']), False, fine, archived='mm' not in x) for fine in (False, True)] for x in (a, b)]
            Ms = [[p.S for p in pp] for pp in pts]
            gap = max(np.linalg.norm(pts[0][f].r-pts[1][f].r) for f in (0, 1))
            eps = [float(np.exp(x['q'][-1])) for x in (a, b)]
            area = [1e6*S.state(np.array(x['q'])).area for x in (a, b)]
            desc = [(x.get('mm'), x.get('status', 'saved')) for x in (a, b)]
            print(f"   {nm}: Hausdorff {h:.2f} mm (saved lower {w['lower_mm']:.2f}); misfits {np.round(Ms,2).tolist()} <= 43.77: {np.max(Ms) <= rd.line}; "
                  f"gap {gap:.3f} (saved {w['max_gap']:.3f}); best two-shape error {100*norm.cdf(-gap/2):.1f}%; eps {np.round(eps,2).tolist()}; area mm2 {np.round(area,0).tolist()}; {desc}")
        # 3. truth on these readings
        st = S.state(tq)
        tM = [rd.point(tq, False, fine, archived=True) for fine in (False, True)]
        print(f"   truth: orders left out {left:.1e}; problem {tM[0].problem}; misfit {tM[0].S:.2f} / {tM[1].S:.2f}; speed {F.slowest(tq, F.C):.3f}; centre misfit {fit['M']:.2f}; centre speed {F.slowest(np.array(fit['q']), F.C):.6f}")
        # distance fit to truth
        print(f"   fit to truth Hausdorff {hausdorff(curve(fit['q'], 20000), tz):.2f} mm; fit q {np.round(1000*np.array(fit['q'][:-1]),2).tolist()} eps {np.exp(fit['q'][-1]):.2f}")
        # 4. passing shapes: status and settled counts, speed
        tg = [t for x in sides for part in (x, x['rise']) for t in part['targets']]
        ps = [t for t in tg if t['passes']]
        settled = sum(t['status'] in ('pass',) for t in ps)
        print(f"   passing endpoints {len(ps)}: settled {settled}, unsettled {len(ps)-settled}; min speed among passing {min(t['speed'] for t in ps):.4f}; eps range {np.exp(min(t['q'][-1] for t in ps)):.2f}-{np.exp(max(t['q'][-1] for t in ps)):.2f}")
        if 'circle-3' in key:
            q = np.array(fit['q'])
            for pct in (0.1, 0.2, 0.5, 1.0, 2.0):
                q2 = q.copy(); q2[3:-1] *= 1-pct/100
                m = [rd.point(q2, False, fine, archived=True).S for fine in (False, True)]
                d = np.abs(curve(q, 8192)-curve(q2, 8192)).max()*1000
                print(f"   shrink {pct}%: speed {F.slowest(q2, F.C):.5f}; outline moves {d:.4f} mm at most; misfit {m[0]:.3f} / {m[1]:.3f}")
            for x in sides:
                last = x['targets'][-1]
                print(f"     side inner {x['inner_mm']:.3f} outcome {x['outcome']:28s} targets {len(x['targets'])} last mm {last['mm']:+.4f} status {last['status']:9s} M {last.get('M', float('nan')):.2f} speed {last.get('speed', float('nan')):.5f} shrink {last.get('seed_shrink')} notes {last['notes']}")

print()
for s in ('ten', 'zero'):
    both, rise = [], []
    for key in ('circle-2', 'circle-3', 'kite-2', 'kite-3'):
        saved, combined, sides, positions = RUN.read_case(R/s/key)
        tg = [t for x in sides for part in (x, x['rise']) for t in part['targets']]
        count = lambda values: {v: values.count(v) for v in sorted(set(values))}
        print(s, key, count([x['outcome'] for x in sides]), 'rise', count([x['rise']['outcome'] for x in sides]),
              'targets', len(tg), count([t['status'] for t in tg]), 'most evaluations', max(t['working_calls'] for t in tg))
        for x in sides:
            if x['outcome'] == 'bracket' and x['rise']['outcome'] == 'bracket':
                both.append((x['inner_mm']+x['outer_mm'])/2)
                rise.append((x['rise']['inner_mm']+x['rise']['outer_mm'])/2)
    print(s, 'sides with both crossings', len(both), 'median absolute', np.median(both), 'median rise', np.median(rise))
print('seconds', time.time()-t0)
