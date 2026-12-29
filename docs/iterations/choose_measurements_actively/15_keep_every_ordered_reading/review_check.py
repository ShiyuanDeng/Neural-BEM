"""Reviewer's read-only check of the ordered-reading records (reviewer-fable, 29 December 2026).

Recounts and forward evaluations only, no fits. Under a minute on one thread. Run from the root with EMNerf:

    PYTHONPATH=solvers:. CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 NEXT_PAIR_DEVICE=cpu python \
        docs/iterations/choose_measurements_actively/15_keep_every_ordered_reading/review_check.py

Part 1 recounts the means of A, B, C and R from the fit files. Part 2 asks, for each shape, whether the true shape
fits the readings, how close the ten-number family can come to the outline, and whether another saved answer of
the same shape and draw fits a row's readings better than the row's own fit.
"""
import json, time
from pathlib import Path
import numpy as np
from scipy.stats import chi2
from bem_inverse.io import curve_from, read
from experiments.benchmark import campaign as benchmark
from experiments.choose_next_pair import (checked_fit as K, continuous_data as D, cross_pair as X, scene as S,
                                          score as E, table as T, compare_continuous as original)
from experiments.quantify_shape_uncertainty import family as F

t0 = time.time()
OUT = Path('results/active_sensing/2026-12-29_ordered_readings')
run = json.loads((OUT/'state.json').read_text())
REF = Path(run['reference'])
shapes, draws = run['shapes'], run['draws']
data = {}
for s in shapes:
    for r in draws:
        for n in range(3, 7):
            data[s, r, n, 'A'] = json.loads((REF/'fits'/f'{s}_{r}_{n}_A.json').read_text())
            for arm in 'BR':
                data[s, r, n, arm] = json.loads((OUT/'fits'/f'{s}_{r}_{n}_{arm}.json').read_text())
            data[s, r, n, 'C'] = data[s, r, n, 'B'] if n == 3 else json.loads((OUT/'fits'/f'{s}_{r}_{n}_C.json').read_text())
print('state', run['status'], 'identical_a', run['identical_a'], 'fits', run['fits'], 'mismatch file', (OUT/'mismatch.json').exists())
area = lambda k: 100*data[k]['capped_area']

print('\nPART 1. Means by count: area %, contrast %, passes, stationary, readings')
for n in range(3, 7):
    line = [f'{n}']
    for arm in 'ABCR':
        rows = [data[s, r, n, arm] for s in shapes for r in draws]
        line.append(f"{arm} {np.mean([100*v['capped_area'] for v in rows]):.2f} {np.mean([100*abs(v['errors']['permittivity_ratio']-1) for v in rows]):.2f} "
                    f"p{sum(v['fit']['passes'] for v in rows)} s{sum(v['fit']['stationary'] for v in rows)} r{len(rows[0]['pairs'])}")
    print('  '+' | '.join(line))
print('  shapes that pass:', sorted({s for (s, r, n, a), v in data.items() if v['fit']['passes']}),
      '; shapes that ever fail:', sorted({s for (s, r, n, a), v in data.items() if not v['fit']['passes']}))

def compare(left, right, ns, keep=shapes):
    by = {s: [np.mean([area((s, r, n, a)) for r in draws for n in ns]) for a in (left, right)] for s in keep}
    m = np.mean(list(by.values()), axis=0)
    return m, sum(v[0] < v[1] for v in by.values()), by

print('\nComparisons (mean area %, first then second, wins of first):')
for left, right, ns in (('B', 'A', range(3, 7)), ('R', 'A', range(3, 7)), ('B', 'R', range(3, 7)), ('C', 'B', range(4, 7))):
    m, w, by = compare(left, right, ns)
    print(f"  {left} against {right}: {m[0]:.2f} {m[1]:.2f} wins {w}/6  by shape " + ', '.join(f"{s} {v[0]:.2f}/{v[1]:.2f}" for s, v in by.items()))
A = lambda ns, keep=shapes: compare('A', 'A', ns, keep)[0][0]
def share(ns, keep=shapes):
    a, b, r = (compare(x, x, ns, keep)[0][0] for x in 'ABR')
    return a-b, a-r
gb, gr = share(range(3, 7))
print(f"  Share explained by count, 3-6, all shapes: B saves {gb:.2f}, R saves {gr:.2f}, share {100*gr/gb:.0f}%")
for n in range(3, 7):
    gb, gr = share([n])
    print(f"    at {n} pairs: B saves {gb:+.2f}, R saves {gr:+.2f}")
for s in shapes:
    gb, gr = share(range(3, 7), [s])
    print(f"    {s}: B saves {gb:+.2f}, R saves {gr:+.2f}")
for name, keep in (('circle and kite', ['circle', 'kite']), ('the other four', [s for s in shapes if s not in ('circle', 'kite')]),
                   ('all but asymmetric', [s for s in shapes if s != 'asymmetric']), ('all but star', [s for s in shapes if s != 'star'])):
    gb, gr = share(range(3, 7), keep)
    cb = compare('C', 'B', range(4, 7), keep)[0]
    print(f"    {name}: B saves {gb:+.3f}, R saves {gr:+.3f}; C {cb[0]:.3f} against B {cb[1]:.3f} at 4-6")
# leave one shape out, and by draw
print('  Leave one shape out: share by count, and C minus B at 4-6')
for s in shapes:
    keep = [x for x in shapes if x != s]
    gb, gr = share(range(3, 7), keep)
    cb = compare('C', 'B', range(4, 7), keep)[0]
    print(f"    without {s}: share {100*gr/gb:.0f}% (B saves {gb:.2f}, R saves {gr:.2f}); C-B {cb[0]-cb[1]:+.2f}")
for r in draws:
    a, b, rr = (np.mean([area((s, r, n, x)) for s in shapes for n in range(3, 7)]) for x in 'ABR')
    c, b46 = (np.mean([area((s, r, n, x)) for s in shapes for n in range(4, 7)]) for x in 'CB')
    print(f"    draw {r}: B saves {a-b:.2f}, R saves {a-rr:.2f}, share {100*(a-rr)/(a-b):.0f}%; C-B {c-b46:+.2f}")
d = np.array([[np.mean([area((s, r, n, 'C'))-area((s, r, n, 'B')) for n in range(4, 7)]) for r in draws] for s in shapes])
print('  C minus B at 4-6 by shape and draw:', {s: np.round(v, 2).tolist() for s, v in zip(shapes, d)}, 'mean', d.mean().round(2), 'se over 12', (d.std(ddof=1)/np.sqrt(d.size)).round(2))
d = np.array([[np.mean([area((s, r, n, 'B'))-area((s, r, n, 'R')) for n in range(3, 7)]) for r in draws] for s in shapes])
print('  B minus R at 3-6 by shape and draw:', {s: np.round(v, 2).tolist() for s, v in zip(shapes, d)}, 'mean', d.mean().round(2), 'se over 12', (d.std(ddof=1)/np.sqrt(d.size)).round(2))
picks = {arm: [data[s, r, n, arm]['pick'] for s in shapes for r in draws for n in range(4, 7)] for arm in 'AC'}
for arm, ps in picks.items():
    g = np.array([p['gap_deg'] for p in ps])
    print(f"  {arm} picks {len(ps)}: gaps above 1 deg {int((g > 1).sum())}, above 90 deg {int((g > 90).sum())}, choices with a search warning "
          f"{sum(any(t['status'] != 0 for t in p['refinements']) for p in ps)}, fallbacks {sum(p['reason'] == 'fallback' for p in ps)}")
print('  readings / distinct links:', {arm: {n: sorted({(len(data[s, r, n, arm]['pairs']), data[s, r, n, arm].get('exact', n)) for s in shapes for r in draws}) for n in range(3, 7)} for arm in 'ABCR'})

print('\nPART 2. Why do four shapes never pass?')
def misfit(q, row, fine=False):
    pairs = S.AnglePairs(row['pairs'], repeated=True)
    value, _ = K.fields(np.asarray(q), pairs, fine=fine)
    res = S.rows(value-X.readings(row))/T.ETA
    return float(res@res)

for number, s in enumerate(shapes):
    curve = curve_from(read(benchmark.INPUTS/'inputs'/s/'truth.json'))
    truth = S.State(curve.coefficients*S.LENGTH, original.CONTRAST*S.BACKGROUND_PERMITTIVITY)
    band = len(truth.coefficients)//2
    outside = sum(abs(truth.coefficients[band+k])**2*abs(k) for k in range(-band, band+1) if k not in F.C)
    inside = sum(abs(truth.coefficients[band+k])**2*abs(k) for k in range(-band, band+1) if k in F.C)
    full = np.zeros(2*max(band, 3)+1, complex)
    full[len(full)//2-band:len(full)//2+band+1] = truth.coefficients
    stored = S.State(full, truth.permittivity)
    q_near, gap = F.nearest(stored, F.C)
    near = E.errors(S.state(q_near), truth)
    q_cut = S.numbers(stored)
    cut_problem = K.problem(q_cut)
    print(f"\n{s}: truth orders outside the family carry {100*outside/(inside+outside):.1f}% of its order-weighted size; nearest family outline: "
          f"area error {100*near['area_error']:.1f}%, largest gap {1000*gap:.1f} mm, allowed {K.problem(q_near) is None}; cut outline allowed {cut_problem is None}"
          + (f", area error {100*E.errors(S.state(q_cut), truth)['area_error']:.1f}%" if cut_problem is None else ''))
    ring = D.Ring(curve, original.CONTRAST)
    for r in draws:
        draw = X.noise(number, r)
        qs = {(n, arm): data[s, r, n, arm]['fit']['q'] for n in range(3, 7) for arm in 'ABCR'}
        for n, arm in ((3, 'A'), (3, 'B'), (6, 'A'), (6, 'B'), (6, 'C'), (6, 'R')):
            row = data[s, r, n, arm]
            N = row['fit']['N']
            line = chi2.ppf(.95, N)
            slots = [tuple(x) for x in row['slots']] if 'slots' in row else [(i, i) for i in range(n)]
            if arm == 'R':  # slot (i, j) is exposure j of pair i
                pass
            noise = np.column_stack([draw[slot] for slot in slots])
            truth_M = float((np.abs(noise)**2).sum()/T.ETA**2)
            extra = ''
            if (n, arm) == (6, 'B'):
                tic = time.time()
                clean = ring.signal(S.AnglePairs(row['pairs'], repeated=True))
                extra = f"; readings minus noise equal the true field to {np.abs(X.readings(row)-noise-clean).max():.1e} ({time.time()-tic:.1f}s)"
            own = misfit(row['fit']['q'], row)
            others = {k: misfit(q, row) for k, q in qs.items() if k != (n, arm)}
            best = min(others, key=others.get)
            m_near = misfit(q_near, row) if K.problem(q_near) is None else float('nan')
            print(f"  draw {r} {n}{arm}: N {N} limit {line:.0f}; truth (noise only) {truth_M:.0f} passes {truth_M <= line}; fit {row['fit']['M']:.0f} (recomputed {own:.0f}) = {row['fit']['M']/line:.1f}x limit, "
                  f"stationary {row['fit']['stationary']}, area {100*row['capped_area']:.1f}%; nearest family outline {m_near:.0f}; best other saved answer {others[best]:.0f} from {best[0]}{best[1]}"
                  f"{' <-- BEATS OWN FIT' if others[best] < own-1 else ''}{extra}")
print('seconds', time.time()-t0)
